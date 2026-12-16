"""Legality, exhaustive cadence enumeration, and public-data schedulers."""

import math
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache

from .classify import channel, class_marginal, entropy, information, posterior
from .lightcurves import Config, Exposure, Reading, band_for, cadence

POLICIES = ("first-visible", "uncertainty", "information-rate", "deadline")


@dataclass(frozen=True, slots=True)
class PublicView:
    window: int
    remaining_minutes: int
    observations: tuple[Reading, ...]

    @classmethod
    def from_public(cls, record: dict, config: Config) -> "PublicView":
        if set(record) != set(cls.__dataclass_fields__):
            raise ValueError("Public view contains missing or forbidden fields")
        window, budget = record["window"], record["remaining_minutes"]
        if (
            type(window) is not int
            or not 0 <= window <= config.windows
            or type(budget) is not int
            or not 0 <= budget <= config.budget_minutes
        ):
            raise ValueError("Invalid public clock or budget")
        observations = tuple(Reading.from_public(row, config) for row in record["observations"])
        schedule = tuple(obs.exposure for obs in observations)
        spent = validate_schedule(config, schedule)
        if budget != config.budget_minutes - spent or any(row.window >= window for row in schedule):
            raise ValueError("Public observation history disagrees with clock or budget")
        return cls(window, budget, observations)


def validate_schedule(
    config: Config, plan: tuple[Exposure, ...], start: int = 0, budget: int | None = None
) -> int:
    allowed = set(cadence(config))
    if any(exposure not in allowed or exposure.window < start for exposure in plan):
        raise ValueError("Exposure outside the requested window or visibility")
    windows = [exposure.window for exposure in plan]
    if len(set(windows)) != len(windows) or windows != sorted(windows):
        raise ValueError("Exposures overlap or are out of order")
    elapsed = sum(band_for(config, exposure.band).minutes for exposure in plan)
    if elapsed > (config.budget_minutes if budget is None else budget):
        raise ValueError("Exposure schedule exceeds its budget")
    return elapsed


def enumerate_schedules(config: Config, start: int, budget: int) -> Iterator[tuple[Exposure, ...]]:
    choices = tuple(item for item in cadence(config) if item.window >= start)
    costs = {band.id: band.minutes for band in config.bands}

    def extend(position: int, remaining: int) -> Iterator[tuple[Exposure, ...]]:
        yield ()
        for index in range(position, len(choices)):
            exposure = choices[index]
            cost = costs[exposure.band]
            if cost <= remaining:
                following = next(
                    (
                        i
                        for i in range(index + 1, len(choices))
                        if choices[i].window > exposure.window
                    ),
                    len(choices),
                )
                for suffix in extend(following, remaining - cost):
                    yield (exposure, *suffix)

    yield from extend(0, budget)


def decide(
    config: Config, view: PublicView, policy: str
) -> tuple[Exposure | None, tuple[Exposure, ...], float | None]:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")
    available = tuple(
        exposure
        for exposure in cadence(config)
        if exposure.window == view.window
        and band_for(config, exposure.band).minutes <= view.remaining_minutes
    )
    if policy == "first-visible" or view.window == config.windows:
        choice = next(iter(available), None)
        return choice, (choice,) if choice is not None else (), None
    weights = posterior(config, view.observations)
    phases = len(config.phases)
    costs = {band.id: band.minutes for band in config.bands}

    @cache
    def exposure_channel(exposure: Exposure):
        return channel(config, exposure)

    @cache
    def gain(source: str, plan: tuple[Exposure, ...]) -> float:
        return information(weights[source], tuple(exposure_channel(item) for item in plan), phases)

    if policy != "deadline":
        if not available:
            return None, (), None

        def rate(exposure: Exposure) -> float:
            return gain(exposure.source, (exposure,)) / costs[exposure.band]

        if policy == "uncertainty":
            pick = max(
                available,
                key=lambda item: (
                    entropy(class_marginal(weights[item.source], phases)),
                    rate(item),
                ),
            )
        else:
            pick = max(available, key=rate)
        return pick, (pick,), gain(pick.source, (pick,))
    best: tuple[Exposure, ...] = ()
    best_gain = 0.0
    best_cost = 0
    for plan in enumerate_schedules(config, view.window, view.remaining_minutes):
        value = math.fsum(
            gain(source.id, tuple(item for item in plan if item.source == source.id))
            for source in config.sources
        )
        cost = sum(costs[item.band] for item in plan)
        if value > best_gain + 1e-12 or (
            abs(value - best_gain) <= 1e-12 and (cost, plan) < (best_cost, best)
        ):
            best, best_gain, best_cost = plan, value, cost
    choice = best[0] if best and best[0].window == view.window else None
    return choice, best, best_gain
