# Transient follow-up and population inference under selective observation

[Read the paper](paper/gnn-domain-astronomy.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581070](https://doi.org/10.5281/zenodo.25581070) · [Concept DOI 10.5281/zenodo.25247907](https://doi.org/10.5281/zenodo.25247907) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/tree/v2026.12.23) · [Zenodo record 25581070](https://zenodo.org/records/25581070) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.transient-follow-up-population-inference) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-domain-astronomy.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

## Scheduling with delayed photometry

When do contingent and rolling schedules diverge under exposure caps and release deadlines?

Compare schedules that allow later choices to depend on weather and measurements released by that time. The score measures classification, abstention and exposure loss per queue. Lower raw scores are better.

[Design](studies/primary/discussion.md) · [GNN model](studies/primary/model.gnn.md) · [Sequential operators](studies/primary/sequential.py) · [Frozen operators](studies/primary/operators.py) · [Settings](settings/primary.json) · [Earlier results](evidence/primary.json) · [Validation results](evidence/validation-primary.json)

For new policy work, run the [sequential trace](examples/README.md) with `python3.15 examples/trace.py primary`. It shows the current weather and delivers a single reading for the selected source when a clear exposure reaches its release time. Each arm has its own input digest.

The frozen replay supplies future weather and potential readings of both sources at every clear eligible slot in the initial observation. The original policies restrict which fields they use, but the shared input digest covers the whole packet. Keep the original commands for reproducing the archived results.

## Transient prevalence under spectroscopic selection

Can calibrated follow-up propensities recover the rapid-transient population fraction?

Inverse inclusion weights correct dependence of spectroscopic follow-up on class and brightness. The score measures squared prevalence error per survey field. Lower raw scores are better.

[Design](studies/second/discussion.md) · [GNN model](studies/second/model.gnn.md) · [Operators](studies/second/operators.py) · [Settings](settings/second.json) · [Earlier results](evidence/second.json) · [Validation results](evidence/validation-second.json)

Both studies use paired synthetic worlds. Keep their units separate. The evaluator can use hidden states when scoring choices. A tied score can arise even when the actions differ.

[Research context](studies/synthesis.md) · [Formal assumptions](formal/README.md) · [Shared methods](https://github.com/ActiveInferenceInstitute/gnn-research) · [Independent checks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks)

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Compare the same sample across engines

Choose `primary` or `second` and specify the sample explicitly. The `historical` ledgers contain the original study runs. The `validation` ledgers use an independent generator and evaluator. The `registered` sample belongs to the subsequent public protocol. Run its full verification after the corresponding draw and evidence have been committed.

```sh
PYTHON=python3.15 sh run.sh round ancestry --all
PYTHON=python3.15 sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh inference primary --sample historical --backend reference
```

For the optional native checks, keep the same study and sample. Use a configured CPU JAX environment with 64-bit precision. RxInfer requires Julia and its pinned project dependencies. Install them before an offline run.

```sh
PYTHON=/path/to/jax/bin/python sh run.sh inference primary --sample registered --backend jax
PYTHON=python3.15 sh run.sh inference primary --sample registered --backend rxinfer
```

Compare only estimates that share the same labels, observation rules and prior. The two settings within a sample reuse worlds. Compute the change within each matched world before estimating its uncertainty. These simulations require separate empirical validation.

## Replay the earlier studies

```sh
sh run.sh study plan second
sh run.sh study verify primary
sh run.sh validate --all --quick
sh run.sh full
python3.15 examples/trace.py second
```

The earlier paired studies each use 64 development worlds and 128 worlds in each of two evaluation settings. The [validation summary](evidence/validation-summary.json) covers 512 fresh labels per study under each setting. Preserve the old ledgers when comparing new implementations.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

**Which fading object deserves telescope time?**

One telescope must choose among three fading sources. Run `python3 scripts/model_study.py` to [compare committed, replanned and fully contingent schedules](evidence/model-study.json). Adding a single opportunity to retry a failed measurement changes the best first target. The [methods](docs/methods.md) separate expected information from empirical prediction loss.

[Contribute](docs/HANDOFF.md) · [GNN model](models/reference.gnn.md) · [Source binding](.github/GNN.md) · [Developer guide](docs/README.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

### Run the synthetic control

```sh
sh run.sh
python3 reference.py
```

Use Python 3.14 or newer. No dependencies or setup credentials are needed. The reference checks the GNN digest against the stored parser record and emits one `gnn-research/reference-v1` JSON object. Inspect [the expected output](tests/expected.json).

A two-step passive filter over **rapid transient** versus **slow transient**. Observe fading and then steady. Check the state posterior and the sequence probability by enumerating four latent paths. The class is static. Both readings are conditional on a scheduled exposure, excluding missing flux. This control exercises filtering. The domain replay below exercises a complete observing policy.

### Replay the observing queue

```sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3 tests/independent_scorer.py fixtures/small.json output/run-17.json output/run-17.evaluator.json
```

The [synthetic fixture](fixtures/small.json) schedules three sources over six windows with two photometric bands. The default deadline-aware planner enumerates feasible schedules and replans from released photometry. `--policy first-visible`, `--policy uncertainty`, and `--policy information-rate` select simple comparisons. The evaluator file contains hidden classes, phases, and the simulator's full set of potential outcomes.

See the [methods](docs/methods.md), [domain GNN specification](models/transient-cadence.gnn.md), [code binding](models/transient-cadence.binding.json), and [matched pilot evidence](evidence/pilot.json).

### Research boundary

The simulator uses known light curves, fixed visibility, and one telescope. A time-ordered survey evaluation requires freezing public information at the point of decision and verifying outcomes against the recorded cadence. The fixture evaluates counterfactual observations in simulation.

[Agent instructions](AGENTS.md) · [Citation](CITATION.cff) · [License](LICENSE)

### Follow-up analysis

Is the same-spend classification advantage sensitive to individual worlds?

The full-pilot balanced log-loss difference is -0.086 nats per source, and omitting world 7 changes it to +0.066. Omitting a world measures influence within this synthetic pilot of ten worlds.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
