"""Finite Gaussian observation channels, Bayesian classification, and scores."""

import math
from collections.abc import Sequence
from itertools import product

from .lightcurves import OUTCOMES, Config, Exposure, Reading, expected_flux

type Mass = tuple[float, ...]
type Channel = tuple[Mass, ...]


def class_marginal(weights: Mass, n_phases: int) -> Mass:
    return tuple(
        math.fsum(weights[offset : offset + n_phases])
        for offset in range(0, len(weights), n_phases)
    )


def entropy(weights: Mass) -> float:
    return -math.fsum(p * math.log(p) for p in weights if p > 0)


def condition(weights: Mass, likelihood: Mass) -> tuple[Mass, float]:
    joint = tuple(a * b for a, b in zip(weights, likelihood, strict=True))
    evidence = math.fsum(joint)
    return (tuple(p / evidence for p in joint), evidence) if evidence else (weights, 0.0)


def channel(config: Config, exposure: Exposure) -> Channel:
    source = next(source for source in config.sources if source.id == exposure.source)
    band_index = next(index for index, band in enumerate(config.bands) if band.id == exposure.band)
    band = config.bands[band_index]
    result = []
    for template, phase in product(config.classes, config.phases):
        flux = expected_flux(template, band_index, source, phase + exposure.window)
        cdf = [
            0.0,
            *(0.5 * math.erfc((flux - edge) / (math.sqrt(2) * band.sigma)) for edge in band.edges),
            1.0,
        ]
        result.append(
            (
                band.missing_probability,
                *(
                    (1 - band.missing_probability) * (b - a)
                    for a, b in zip(cdf[:-1], cdf[1:], strict=True)
                ),
            )
        )
    return tuple(result)


def posterior(config: Config, observations: Sequence[Reading]) -> dict[str, Mass]:
    weights = {
        source.id: tuple(c * p for c, p in product(source.class_prior, source.phase_prior))
        for source in config.sources
    }
    for obs in observations:
        if obs.outcome == "missing":
            continue
        column = tuple(row[OUTCOMES.index(obs.outcome)] for row in channel(config, obs.exposure))
        updated, evidence = condition(weights[obs.source], column)
        if evidence == 0:
            raise ValueError(f"Impossible observation for {obs.source}")
        weights[obs.source] = updated
    return weights


def expected_entropy(weights: Mass, channels: Sequence[Channel], phases: int) -> float:
    if not channels:
        return entropy(class_marginal(weights, phases))
    terms = []
    for outcome in zip(*channels[0], strict=True):
        updated, chance = condition(weights, outcome)
        if chance > 0:
            terms.append(chance * expected_entropy(updated, channels[1:], phases))
    return math.fsum(terms)


def information(weights: Mass, channels: Sequence[Channel], phases: int) -> float:
    return max(
        0.0, entropy(class_marginal(weights, phases)) - expected_entropy(weights, channels, phases)
    )


def terminal(config: Config, weights: dict[str, Mass]) -> dict:
    predictions = {}
    for source, joint in weights.items():
        pmf = class_marginal(joint, len(config.phases))
        phase = [math.fsum(joint[i :: len(config.phases)]) for i in range(len(config.phases))]
        values = {kind.id: p for kind, p in zip(config.classes, pmf, strict=True)}
        predictions[source] = {
            "class_probabilities": values,
            "phase_probabilities": phase,
            "predicted_class": max(values, key=values.get),
        }
    return predictions


def score(predictions: dict, labels: dict[str, str], rare: str) -> dict:
    by_class = {
        label: {"count": 0, "loss_sum": 0.0, "correct": 0}
        for label in next(iter(predictions.values()))["class_probabilities"]
    }
    for source, label in labels.items():
        row = by_class[label]
        row["count"] += 1
        row["loss_sum"] -= math.log(predictions[source]["class_probabilities"][label])
        row["correct"] += predictions[source]["predicted_class"] == label
    return {
        "by_class": by_class,
        "mean_log_loss": math.fsum(row["loss_sum"] for row in by_class.values()) / len(labels),
        "rare_recall": by_class[rare]["correct"] / by_class[rare]["count"]
        if by_class[rare]["count"]
        else None,
    }
