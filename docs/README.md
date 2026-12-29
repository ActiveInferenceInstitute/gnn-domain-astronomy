# Developer guide

[Project entry](../README.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md) · [Transient cadence API](api/index.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-domain-astronomy.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. The [study descriptions](../studies/synthesis.md) explain the paired comparisons. Use `--sample` to select the dataset independently of the backend. The original control and its fixtures are documented below.

The [methods note](methods.md) describes the visibility clock, photometry bins, censoring, charge for missing acquisitions, and the scheduling objectives. The [GNN binding](../models/transient-cadence.binding.json) maps the notation to code. `tests/independent_scorer.py` independently replays the exposure ledger and checks posterior and evaluator scores from the serialized files.

```sh
python3 scripts/paper_data.py
```

This regenerates the [pilot evidence](../evidence/pilot.json) from the matched simulated worlds and the separate documented seed. See the [reproducibility chapter](manuscript/05_reproducibility.md) for artifact and verification details.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
