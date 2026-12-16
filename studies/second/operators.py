"""Selection correction for a population of transients with spectroscopic labels."""

from random import Random

SPEC = dict(
    name="Transient prevalence under spectroscopic selection",
    question="Can calibrated follow-up propensities recover the rapid-transient population fraction?",
    unit="squared prevalence error per survey field",
    direction="min", baseline="spectroscopic_fraction", proposal="weighted_fraction",
    latent="population_classes", observation="spectroscopic_sample", action="prevalence_estimate",
    mechanism="Inverse inclusion weights correct dependence of spectroscopic follow-up on class and brightness.",
    stress="A steep faint-source completeness drop leaves very few selected rare transients.",
    recovery="Absolute error against the realized full-field rapid-transient fraction.",
    limitation="The joint selection function is treated as independently calibrated and classification is noiseless.",
    parameters=dict(population=160, prevalence=0.22, rapid_bright=0.30,
                    slow_bright=0.64, faint_follow=0.34, bright_follow=0.82,
                    rapid_efficiency=0.70),
    settings=dict(development=dict(rapid_efficiency=1, slow_bright=0.30),
                  mechanism=dict(), stress=dict(faint_follow=0.07, rapid_efficiency=0.50)),
)


def inclusion(p, kind, bright):
    return p["bright_follow" if bright else "faint_follow"] * (p["rapid_efficiency"] if kind else 1)


def generate(seed, p):
    rng = Random(seed)
    objects = []
    for _ in range(p["population"]):
        kind = int(rng.random() < p["prevalence"])
        bright = int(rng.random() < p["rapid_bright" if kind else "slow_bright"])
        selected = rng.random() < inclusion(p, kind, bright)
        objects.append([kind, bright, selected])
    return dict(objects=objects)


def observe(world, p):
    observed = [[0, 0], [0, 0]]
    for kind, bright, selected in world["objects"]:
        if selected:
            observed[kind][bright] += 1
    return dict(spectra=observed)


def decide(obs, p, arm):
    counts = obs["spectra"]
    if arm == "weighted_fraction":
        masses = [sum(n / inclusion(p, kind, bright) for bright, n in enumerate(row) if n)
                  for kind, row in enumerate(counts)]
    else:
        masses = [sum(row) for row in counts]
    # The common no-spectrum fallback deliberately uses no simulation prevalence.
    fraction = masses[1] / sum(masses) if sum(masses) else 0.5
    return dict(prevalence=fraction)


def score(world, decision, p):
    full_fraction = sum(obj[0] for obj in world["objects"]) / len(world["objects"])
    estimate = decision["prevalence"]
    return dict(score=(estimate - p["prevalence"]) ** 2, recovery=abs(estimate - full_fraction))
