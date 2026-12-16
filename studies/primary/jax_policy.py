"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

def _lattice(p):
    """Compile the weather/release calendar into a finite reachable graph.

    Each evidence code stores one trit per acquisition clock. Zero denotes
    no released reading, 1 and 2 the two photometric outcomes. Pending
    acquisitions contain their source and release time but no measurement.
    """
    deadlines = (p["early_deadline"], 4)
    delay = p["release_delay"]
    if delay < 1 or p["capacity"] < 0 or not 1 <= deadlines[0] <= 4:
        raise ValueError("invalid telescope calendar")
    states = [(p["capacity"], (0, 0), (), int(clear)) for clear in (False, True)]
    layers = []
    for clock in range(4):
        lookup = {}
        edges = np.zeros((len(states), 3, 4), dtype=int)
        legal = np.zeros((len(states), 3), dtype=bool)
        delivered = np.full((len(states), 3), -1, dtype=int)
        clear = np.array([s[3] for s in states])
        before = np.array([s[1] for s in states])
        for i, (capacity, codes, pending, good) in enumerate(states):
            for a, source in enumerate((-1, 0, 1)):
                if a and (capacity == 0 or clock + delay > deadlines[source]):
                    continue
                legal[i, a] = True
                queue = pending + (((clock + delay, source),) if a and good else ())
                waiting = tuple(item for item in queue if item[0] > clock + 1)
                due = next((target for t, target in queue if t == clock + 1), -1)
                delivered[i, a] = due
                for outcome, weather in product((0, 1), repeat=2):
                    revised = list(codes)
                    if due >= 0:
                        revised[due] += (1 + outcome) * 3 ** (clock + 1 - delay)
                    following = (capacity - int(a > 0), tuple(revised), waiting, weather)
                    edges[i, a, 2 * outcome + weather] = lookup.setdefault(following, len(lookup))
        states = list(lookup)
        after = np.array([s[1] for s in states])
        layers.append(tuple(map(jnp.asarray, (edges, legal, delivered, clear, before, after))))
    return layers

def _schedule(p, layers, proposed):
    """Solve one finite calendar without any access to a realized sequence."""
    delay = p["release_delay"]
    decay = jnp.array([p["early_decay"], p["late_decay"]])
    accuracy = 0.5 + (p["accuracy"] - 0.5) * (1 - decay)[:, None] ** jnp.arange(4)
    codes = (jnp.arange(3**4)[:, None] // (3 ** jnp.arange(4))) % 3
    quality = accuracy[:, None, :]
    high = jnp.where(codes == 0, 1.0, jnp.where(codes == 2, quality, 1 - quality)).prod(axis=-1)
    low = jnp.where(codes == 0, 1.0, jnp.where(codes == 1, quality, 1 - quality)).prod(axis=-1)
    tables = jnp.where(high + low > 0, high / jnp.where(high + low > 0, high + low, 1), 0.5)
    deadlines = jnp.array([p["early_deadline"], 4])
    policies = []
    # One continuation value per state for contingent control. Rolling control
    # retains every fixed suffix, then replans when the next frame arrives.
    continuation = jnp.zeros((layers[-1][-1].shape[0], 1))
    terminal = tables[jnp.arange(2), layers[-1][-1]]
    for t in reversed(range(4)):
        edges, legal, source, weather, before, after = layers[t]
        posterior = tables[jnp.arange(2), after]
        loss = jnp.minimum(jnp.minimum(posterior, 1 - posterior), p["abstention"])
        deadline_loss = jnp.where(deadlines == t + 1, loss, 0).sum(axis=-1)
        chance = (
            weather * p["weather_persistence"] + (1 - p["weather_persistence"]) * p["clear_rate"]
        )
        next_clear = jnp.stack([1 - chance, chance], 1)
        s = jnp.maximum(source, 0)
        q = tables[s, jnp.take_along_axis(before, s, axis=1)]
        sensitivity = accuracy[s, max(0, t + 1 - delay)]
        positive = jnp.where(source >= 0, 1 - sensitivity + (2 * sensitivity - 1) * q, 0.0)
        outcomes = jnp.stack([1 - positive, positive], -1)
        weights = (outcomes[..., None] * next_clear[:, None, None, :]).reshape(edges.shape)
        future = (deadline_loss[:, None] + continuation)[edges]
        costs = (weights[..., None] * jnp.where(jnp.isfinite(future), future, 0.0)).sum(axis=2)
        costs += jnp.array([0.0, p["exposure_cost"], p["exposure_cost"]])[None, :, None]
        # If one prefix precludes a future action, every outcome of that
        # prefix has the same remaining capacity. Infinity marks infeasibility.
        feasible = legal[..., None] & jnp.isfinite(future).all(axis=2)
        costs = jnp.where(feasible, costs, jnp.inf)
        if proposed:
            candidate = jnp.zeros(len(edges), dtype=jnp.int64)
            value = costs[:, 0, 0]
            for action in (1, 2):
                take = costs[:, action, 0] < value - 1e-12
                candidate = jnp.where(take, action, candidate)
                value = jnp.where(take, costs[:, action, 0], value)
            continuation = value[:, None]
        else:
            continuation = costs.reshape((len(edges), -1))
            candidate = jnp.argmin(jnp.round(continuation, 12), axis=1) // costs.shape[2]
        policies.append(candidate)
    return tuple(reversed(policies)), terminal

def astronomy(rows, p, proposed):
    layers = _lattice(p)
    policies, terminal = jax.jit(lambda graph: _schedule(p, graph, proposed))(layers)
    clear = [[int(f["clear"]) for f in r["frames"][:-1]] + [0] for r in rows]
    delay = p["release_delay"]
    deliveries = [
        [
            frame["deliveries"].get(str(t + 1 - delay), [0, 0])
            for t, frame in enumerate(r["frames"][1:])
        ]
        for r in rows
    ]

    def follow(weather, packets):
        state = weather[0]
        path = []
        for t, policy in enumerate(policies):
            action = policy[state]
            path.append(action - 1)
            edges, _, delivered, *_ = layers[t]
            source = delivered[state, action]
            reading = jnp.where(source >= 0, packets[t, jnp.maximum(0, source)], 0)
            # The next weather frame and any now-due selected packet have no
            # effect on the action already taken.
            state = edges[state, action, reading * 2 + weather[t + 1]]
        probabilities = terminal[state]
        abstain = jnp.minimum(probabilities, 1 - probabilities) > p["abstention"]
        labels = jnp.where(abstain, -1, (probabilities > 0.5).astype(jnp.int64))
        return jnp.stack(path), labels, probabilities

    return [
        dict(exposures=actions, labels=[None if x < 0 else x for x in labels], posteriors=posterior)
        for actions, labels, posterior in zip(*_batch(follow, clear, deliveries), strict=True)
    ]

KERNELS = {"astronomy": astronomy}
