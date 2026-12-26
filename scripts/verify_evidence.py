"""Recompute derived evidence records and verify byte equality with retained files."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("primary", "second")


def public_summary():
    studies = {}
    for key in KEYS:
        ledger = json.loads((ROOT / "evidence" / f"public-{key}.json").read_bytes())
        studies[key] = {
            "labels": ledger["labels"],
            "phases": {
                phase: group["summary"] for phase, group in ledger["phases"].items()
            },
            "protocol": ledger["protocol"],
            "restoration": ledger["restoration"],
            "schema": ledger["schema"],
            "shift": ledger["shift"],
            "study": ledger["study"],
        }
    return (
        json.dumps(
            {"studies": studies},
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            indent=2,
        )
        + "\n"
    ).encode()


def check():
    return {
        "evidence/public-summary.json": (ROOT / "evidence/public-summary.json").read_bytes()
        == public_summary()
    }


if __name__ == "__main__":
    result = check()
    print(json.dumps(result, sort_keys=True))
    if not all(result.values()):
        raise SystemExit(1)
