"""Compare two same-spend follow-up policies under persistent observing outages."""

import json
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_transients.classify import channel, information, posterior  # noqa: E402
from gnn_transients.lightcurves import Exposure, load_config  # noqa: E402

PERSISTENCE = (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1))


def outage_law(p, persistence):
    """Mix independent failures with a shared Bernoulli failure for both visits."""
    result = {}
    for first in (False, True):
        for second in (False, True):
            px = p if first else 1 - p
            py = p if second else 1 - p
            shared = px if first == second else 0
            result[first, second] = (1 - persistence) * px * py + persistence * shared
    return result


def study():
    config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
    config = replace(config, sources=tuple(
        replace(source, last=2) if source.id == "flash" else source for source in config.sources
    ))
    visits = Exposure(1, "flash", "g"), Exposure(2, "flash", "g"), Exposure(2, "ember", "g")
    band = next(b for b in config.bands if b.id == "g")
    p = Fraction(str(band.missing_probability))
    prior = posterior(config, ())

    def clear_gain(visit):
        source = next(s for s in config.sources if s.id == visit.source)
        if not source.first <= visit.window <= source.last:
            raise ValueError("Test exposure outside visibility")
        clear_channel = tuple(tuple(v / (1 - float(p)) for v in row[1:]) for row in channel(config, visit))
        return information(prior[visit.source], (clear_channel,), len(config.phases))

    first, flash, fallback = map(clear_gain, visits)
    rows = []
    for persistence in PERSISTENCE:
        law = outage_law(p, persistence)
        first_gain = (1 - float(p)) * first
        always_fallback = first_gain + (1 - float(p)) * fallback
        retry_after_failure = first_gain + float(law[False, False]) * fallback + float(law[True, False]) * flash
        rows.append({
            "persistence": str(persistence),
            "failure_marginal": str(p),
            "first_failed_second_clear": str(law[True, False]),
            "always_fallback_nats": always_fallback,
            "retry_after_failure_nats": retry_after_failure,
            "retry_minus_fallback_nats": retry_after_failure - always_fallback,
        })
    return {
        "schema": "gnn-transients/correlated-outage-v1",
        "question": "How much is a reserved retry worth when neighboring exposures can fail together?",
        "finding": (
            f"The same-spend retry contrast changes from {rows[0]['retry_minus_fallback_nats']:+.6f} "
            "nats with independent failures to zero under a shared outage."
        ),
        "limitation": (
            "This compares two fixed branch rules for equal-cost g-band visits. The weather law is "
            "class-independent and common across targets, and the second decision uses only acquisition status."
        ),
        "measures": {
            "exposure_minutes": 2 * band.minutes, "clear_first_flash_nats": first,
            "clear_second_flash_nats": flash, "clear_second_ember_nats": fallback,
            "rows": rows,
        },
    }


def recompute():
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
