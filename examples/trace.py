"""Inspect a paired stress world. Use --historical for the frozen primary row."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def primary_trace(hidden, p):
    """Score after each arm has finished, hashing only that arm's public transcript."""
    from gnn_execute.study import canonical, encode, sha

    from studies.primary import operators, sequential

    arms = {}
    for arm in (operators.SPEC["baseline"], operators.SPEC["proposal"]):
        observation, decision = sequential.play(hidden, p, arm)
        arms[arm] = {
            "observation": observation,
            "inputs": sha(encode(canonical(observation))),
            "decision": decision,
            "action": sha(encode(canonical(decision))),
            **operators.score(hidden, decision, p),
        }
    return canonical({"schema": "primary-trace/v2", "arms": arms})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("primary", "second"), nargs="?", default="primary")
    parser.add_argument("--historical", action="store_true", help="replay the original ledger row")
    args = parser.parse_args()
    sys.path[:0] = [str(ROOT / "vendor"), str(ROOT)]
    from gnn_execute.study import admit, world

    plan, module = admit(ROOT, args.study)
    seed = 60000
    if args.study == "primary" and not args.historical:
        p = plan["parameters"] | plan["settings"]["stress"]
        row = {"seed": seed, **primary_trace(module.generate(seed, p), p)}
    else:
        row = world(plan, module, "stress", seed)
    print(json.dumps(row, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
