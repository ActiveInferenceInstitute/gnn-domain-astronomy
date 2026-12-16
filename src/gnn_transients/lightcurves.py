"""Finite cadence, public photometry schema, and hidden potential observations."""

import math
import random
from bisect import bisect_right
from dataclasses import asdict, dataclass
from itertools import product

OUTCOMES = ("missing", "non_detection", "low", "medium", "high")


@dataclass(frozen=True, slots=True)
class Band:
    id: str
    minutes: int
    sigma: float
    missing_probability: float
    edges: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Source:
    id: str
    first: int
    last: int
    scale: float
    phase_prior: tuple[float, ...]
    class_prior: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Template:
    id: str
    retention: float
    amplitude: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Config:
    schema: str
    windows: int
    window_minutes: int
    budget_minutes: int
    flux_unit: str
    phases: tuple[int, ...]
    rare_class: str
    classes: tuple[Template, ...]
    bands: tuple[Band, ...]
    sources: tuple[Source, ...]


@dataclass(frozen=True, slots=True, order=True)
class Exposure:
    window: int
    source: str
    band: str


@dataclass(frozen=True, slots=True)
class Reading:
    window: int
    source: str
    band: str
    minute: int
    uncertainty: float
    outcome: str
    lower_flux: float | None
    upper_flux: float | None

    @classmethod
    def from_public(cls, record: dict, config: Config) -> "Reading":
        if set(record) != set(cls.__dataclass_fields__):
            raise ValueError("Photometry contains missing or forbidden fields")
        exposure = Exposure(record["window"], record["source"], record["band"])
        if type(exposure.window) is not int or exposure not in cadence(config):
            raise ValueError("Photometry is outside the visible cadence")
        if record["outcome"] not in OUTCOMES or record != asdict(
            reading(config, exposure, record["outcome"])
        ):
            raise ValueError("Photometry metadata disagrees with its public channel")
        return cls(**record)

    @property
    def exposure(self) -> Exposure:
        return Exposure(self.window, self.source, self.band)


@dataclass(frozen=True, slots=True)
class Potential:
    true_flux: float
    noisy_flux: float
    result: Reading


@dataclass(frozen=True, slots=True)
class World:
    labels: dict[str, str]
    phases: dict[str, int]
    potential: dict[Exposure, Potential]


def probability_vector(values: tuple[float, ...], size: int) -> bool:
    return len(values) == size and all(0 < p < 1 for p in values) and math.isclose(sum(values), 1)


def load_config(record: dict) -> Config:
    if (
        set(record) != set(Config.__dataclass_fields__)
        or record["schema"] != "gnn-transients/cadence-v1"
    ):
        raise ValueError("Unsupported configuration schema or fields")
    templates = tuple(
        Template(**(row | {"amplitude": tuple(row["amplitude"])})) for row in record["classes"]
    )
    bands = tuple(Band(**(row | {"edges": tuple(row["edges"])})) for row in record["bands"])
    sources = tuple(
        Source(
            **(
                row
                | {
                    "phase_prior": tuple(row["phase_prior"]),
                    "class_prior": tuple(row["class_prior"]),
                }
            )
        )
        for row in record["sources"]
    )
    phases = tuple(record["phases"])
    windows, minutes, budget = (record[k] for k in ("windows", "window_minutes", "budget_minutes"))
    if (
        type(windows) is not int
        or windows != 6
        or type(minutes) is not int
        or minutes <= 0
        or type(budget) is not int
        or not 0 < budget <= windows * minutes
    ):
        raise ValueError("Invalid cadence or budget")
    if phases != (0, 1) or any(type(phase) is not int for phase in phases):
        raise ValueError("The duration model requires phase ages 0 and 1")
    if not isinstance(record["flux_unit"], str) or not record["flux_unit"]:
        raise ValueError("Invalid flux unit")
    for rows, count in ((templates, 2), (bands, 2), (sources, 3)):
        if (
            len(rows) != count
            or len({row.id for row in rows}) != count
            or any(not isinstance(row.id, str) or not row.id for row in rows)
        ):
            raise ValueError("Invalid model axis or duplicate identifiers")
    if record["rare_class"] not in {row.id for row in templates}:
        raise ValueError("Unknown fast-class label")
    for row in templates:
        if (
            not 0 < row.retention < 1
            or len(row.amplitude) != len(bands)
            or any(not math.isfinite(amp) or amp <= 0 for amp in row.amplitude)
        ):
            raise ValueError(f"Invalid fading template: {row.id}")
    for band in bands:
        if (
            type(band.minutes) is not int
            or not 0 < band.minutes <= minutes
            or not math.isfinite(band.sigma)
            or band.sigma <= 0
            or not 0 <= band.missing_probability <= 1
            or len(band.edges) != 3
            or tuple(sorted(set(band.edges))) != band.edges
            or any(not math.isfinite(edge) for edge in band.edges)
        ):
            raise ValueError(f"Invalid instrument channel: {band.id}")
    for row in sources:
        if (
            type(row.first) is not int
            or type(row.last) is not int
            or not 0 <= row.first <= row.last < windows
            or not math.isfinite(row.scale)
            or row.scale <= 0
            or not probability_vector(row.class_prior, len(templates))
            or not probability_vector(row.phase_prior, len(phases))
        ):
            raise ValueError(f"Invalid visibility, brightness, or prior: {row.id}")
        for template in templates:
            for amplitude in template.amplitude:
                if not math.isfinite(row.scale * amplitude):
                    raise ValueError("Non-finite source flux at the start of the template")
    return Config(
        **(record | {"phases": phases, "classes": templates, "bands": bands, "sources": sources})
    )


def cadence(config: Config) -> tuple[Exposure, ...]:
    return tuple(
        Exposure(window, source.id, band.id)
        for window, source, band in product(range(config.windows), config.sources, config.bands)
        if source.first <= window <= source.last
    )


def band_for(config: Config, label: str) -> Band:
    return next(band for band in config.bands if band.id == label)


def expected_flux(template: Template, band: int, source: Source, age: int) -> float:
    return source.scale * template.amplitude[band] * template.retention**age


def reading(config: Config, exposure: Exposure, outcome: str) -> Reading:
    band = band_for(config, exposure.band)
    boundaries = (None, *band.edges, None)
    index = OUTCOMES.index(outcome)
    lower, upper = (None, None) if index == 0 else boundaries[index - 1 : index + 1]
    return Reading(
        exposure.window,
        exposure.source,
        exposure.band,
        exposure.window * config.window_minutes,
        band.sigma,
        outcome,
        lower,
        upper,
    )


def generate(config: Config, seed: int) -> World:
    """Draw shared worlds independently of which policy requests a measurement."""
    rng = random.Random(seed)
    labels = {}
    phases = {}
    for source in config.sources:
        labels[source.id] = rng.choices(config.classes, weights=source.class_prior)[0].id
        phases[source.id] = rng.choices(config.phases, weights=source.phase_prior)[0]
    sources = {source.id: source for source in config.sources}
    templates = {kind.id: kind for kind in config.classes}
    bands = {band.id: index for index, band in enumerate(config.bands)}
    outcomes = {}
    for exposure in cadence(config):
        source = sources[exposure.source]
        band_index = bands[exposure.band]
        band = config.bands[band_index]
        age = exposure.window + phases[source.id]
        flux = expected_flux(templates[labels[source.id]], band_index, source, age)
        noisy = rng.gauss(flux, band.sigma)
        if not math.isfinite(noisy):
            raise ValueError("Non-finite simulated measurement")
        outcome = (
            "missing"
            if rng.random() < band.missing_probability
            else OUTCOMES[1 + bisect_right(band.edges, noisy)]
        )
        outcomes[exposure] = Potential(flux, noisy, reading(config, exposure, outcome))
    return World(labels, phases, outcomes)
