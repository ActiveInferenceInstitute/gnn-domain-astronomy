# Reproducing Transient follow-up and population inference under selective observation

The first public commit is a reviewed source snapshot. The preceding development history remains offline. Its historical ledgers and model files are preserved for comparison. The reference to a historical registration commit is a provenance claim that requires the original archive to verify. Subsequent public registrations can be checked directly against Git history.

## Provenance limits

The public draw records and their evidence ledgers were both introduced in commit `e40efb1b7602b1c1c2124a6ec17148892ab5530e`, after protocol commit `bc7709a9b252a0ebb955f55c6bd5281f529f4c76`. Git history alone therefore does not prove that the draw preceded the public result ledger, and the frozen public records must not be rewritten. A future dated registration needs a separate draw-only commit that is an ancestor of the evidence commit.

The pinned round runner (`public_core/gnn_round`, `round.lock.json`, `run.sh`, both `protocol.json` records and the public ledgers) cannot be changed without a new dated protocol and evidence revision. The offline suite tests the ancestry invariant using synthetic Git history, checks derived-evidence byte equality (`scripts/verify_evidence.py`, including `evidence/public-summary.json`) and checks the stored native receipts. With a full-history checkout, CI verifies the actual public registrations (`sh run.sh round ancestry --all`) and replays the committed ledgers (`sh run.sh round verify --all`). Enforcing a draw-only ancestor in the frozen records, checking ancestry inside `round verify`, and invoking the derived-evidence verifier from `sh run.sh evidence` require that new revision. The study bindings and model records are likewise frozen by the prospective protocols; they record historical GNN reader commit `65363ceda82a1ee5e048e307bef96078de625829` rather than the current v6.0.0 pin and remain documented provenance records.

Run `PYTHON=python3.15 sh run.sh check` from the repository root. [Manuscript build instructions](manuscript/README.md) describe the additional rendering dependencies. The preprint is identified by [DOI 10.5281/zenodo.25581070](https://doi.org/10.5281/zenodo.25581070). The 2026.12.23 source release is [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/releases/tag/v2026.12.23) and the archived source is [Zenodo record 25581070](https://zenodo.org/records/25581070); the concept DOI is [10.5281/zenodo.25247907](https://doi.org/10.5281/zenodo.25247907). For the current title and contact see [the manuscript configuration](manuscript/config.yaml).

All results concern controlled simulations. State the study, parameter setting, direction of improvement, observation timing and sample with every estimate.

The alphaXiv AI Track discussion page is https://www.alphaxiv.org/abs/2612.transient-follow-up-population-inference.
