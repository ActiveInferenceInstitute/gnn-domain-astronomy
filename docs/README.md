# Developer guide

[Project entry](../README.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline gate with `sh run.sh` on Python 3.12 or later. Use `uv run --frozen --offline python -m unittest discover -s tests` for a locked environment. No credentials, network or sibling clone are required. The offline gate checks the original filter and the observing queue independently.

The [methods note](methods.md) describes the visibility clock, photometry bins, censoring, charge for missing acquisitions, and the scheduling objectives. The [GNN binding](../models/transient-cadence.binding.json) maps the notation to code. `tests/independent_scorer.py` independently replays the exposure ledger and checks posterior and evaluator scores from the serialized files.

```sh
python3 scripts/paper_data.py
```

This regenerates the [pilot evidence](../evidence/pilot.json) from the matched simulated worlds and the separate documented seed. See the [reproducibility chapter](manuscript/05_reproducibility.md) for artifact and verification details.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
