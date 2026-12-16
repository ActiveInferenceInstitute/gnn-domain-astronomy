"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def astronomy(rows, p, proposed):
    rates = (
        as_float([1.0, p["rapid_efficiency"]])[:, None]
        * as_float([p["faint_follow"], p["bright_follow"]])[None, :]
    )
    if proposed and not bool(jnp.all((rates > 0) & (rates <= 1))):
        raise ValueError("inclusion probabilities must lie in (0, 1]")

    def estimate(counts):
        mass = jnp.sum(counts / rates if proposed else counts, axis=1)
        total = jnp.sum(mass)
        return jnp.where(total > 0, mass[1] / jnp.maximum(total, 1.0), 0.5)

    packed = as_float([o["spectra"] for o in rows])
    return [{"prevalence": value} for value in batched(estimate, packed)]

KERNELS = {"astronomy": astronomy}
