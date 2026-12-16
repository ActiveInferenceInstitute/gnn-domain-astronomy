"""Multinomial survey fields with inverse-probability ratio uncertainty."""
from itertools import product
from math import sqrt
from random import Random
from statistics import fmean


def generate(seed, p):
    cells = list(product((0, 1), repeat=3))
    probs = []
    for c, b, s in cells:
        z = p["prevalence"]
        light = p["rapid_bright" if c else "slow_bright"]
        chance = p["bright_follow" if b else "faint_follow"] * (p["rapid_efficiency"] if c else 1)
        probs.append((z if c else 1-z)*(light if b else 1-light)*(chance if s else 1-chance))
    return dict(objects=[list(v) for v in Random(seed).choices(cells, probs, k=p["population"])])


def score(world, decision, p):
    rapid = sum(c for c, _, _ in world["objects"])
    n = len(world["objects"])
    theta = decision["prevalence"]
    err = theta-p["prevalence"]
    return dict(score=err*err, recovery=abs(rapid-n*theta)/n,
                signed_error=err, spectra=sum(s for _, _, s in world["objects"]))


def diagnostics(op):
    # Linearized ratio interval for the generating prevalence, with zero weights
    # on unlabeled objects. Empty samples count as unavailable intervals.
    output = {}
    for setting in ("mechanism", "stress"):
        p = op.SPEC["parameters"] | op.SPEC["settings"][setting]
        fields = [generate(i, p) for i in range(10000, 10064)]
        for factor in (.6, 1., 1.4):
            nominal = p | dict(rapid_efficiency=p["rapid_efficiency"]*factor)
            errors, covered, widths = [], [], []
            for field in fields:
                rate = op.decide(op.observe(field, p), nominal, op.SPEC["proposal"])["prevalence"]
                errors.append(rate-p["prevalence"])
                labels = [(c, 1/(nominal["bright_follow" if b else "faint_follow"] *
                                 (nominal["rapid_efficiency"] if c else 1)))
                          for c, b, selected in field["objects"] if selected]
                if labels:
                    n = p["population"]
                    se = sqrt(n/(n-1)*sum(((c-rate)*w)**2 for c,w in labels))/sum(w for _,w in labels)
                    lower, upper = max(0, rate-1.96*se), min(1, rate+1.96*se)
                    widths.append(upper-lower)
                    covered.append(lower <= p["prevalence"] <= upper)
            key = f"{setting}_eff{factor}_"
            output.update({key+"bias": fmean(errors), key+"width": fmean(widths),
                           key+"coverage": fmean(covered), key+"available": len(covered)})
    return output
