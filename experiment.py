"""Replay a finite transient queue and write separate public and evaluator traces."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from gnn_transients.lightcurves import OUTCOMES, Config, generate, load_config  # noqa: E402
from gnn_transients.replay import run  # noqa: E402
from gnn_transients.schedule import POLICIES  # noqa: E402


def encode(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read_json(data: bytes) -> dict:
    def unique(pairs: list[tuple[str, object]]) -> dict:
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate key {key}")
            result[key] = value
        return result

    return json.loads(data, object_pairs_hook=unique)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_binding(config: Config, binding: dict, source: bytes) -> str:
    source_hash = digest(source)
    if binding["source_sha256"] != source_hash:
        raise ValueError("Changed domain model source digest")
    axes = {
        "source": len(config.sources),
        "band": len(config.bands),
        "class": len(config.classes),
        "phase": len(config.phases),
        "outcome": len(OUTCOMES),
        "window": config.windows,
    }
    if (
        binding["schema"] != "gnn-transients/model-binding-v1"
        or binding["config_schema"] != config.schema
        or binding["axes"] != axes
    ):
        raise ValueError("Domain schema or axis mismatch")
    if binding["clock"] != {
        "unit": "minute",
        "window_minutes": config.window_minutes,
        "rule": "replay.run",
    }:
        raise ValueError("Domain clock mismatch")
    if binding["decisions"] != {
        "observe": "schedule.validate_schedule",
        "wait": "replay.run",
        "classify": "classify.terminal",
    }:
        raise ValueError("Domain decision mismatch")
    state = source.decode().partition("## StateSpaceBlock\n")[2].partition("## Connections\n")[0]
    if {line.partition("[")[0] for line in state.splitlines() if "[" in line} != set(
        binding["factors"]
    ):
        raise ValueError("Domain factor mismatch")
    return source_hash


def revision() -> dict:
    try:
        head = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL
        )
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, stderr=subprocess.DEVNULL
        )
    except (OSError, subprocess.CalledProcessError):
        return {"git_revision": None, "git_dirty": None}
    return {"git_revision": head.decode().strip(), "git_dirty": bool(dirty)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--policy", choices=POLICIES, default="deadline")
    args = parser.parse_args()
    data = args.config.read_bytes()
    config = load_config(read_json(data))
    binding = read_json((ROOT / "models/transient-cadence.binding.json").read_bytes())
    source_hash = verify_binding(
        config, binding, (ROOT / "models/transient-cadence.gnn.md").read_bytes()
    )
    public, hidden = run(config, generate(config, args.seed), args.policy)
    public.update(
        config_sha256=digest(data), source_sha256=source_hash, seed=args.seed, execution=revision()
    )
    raw = encode(public)
    hidden["public_sha256"] = digest(raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".evaluator.json").write_bytes(encode(hidden))
    args.output.write_bytes(raw)
    print(
        f"{args.policy}: {public['terminal']['spent_minutes']}/{config.budget_minutes} exposure minutes"
    )


if __name__ == "__main__":
    main()
