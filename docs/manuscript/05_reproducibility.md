# Reproducibility and provenance

## Environment and offline checks

Run the checks from the repository root with Python 3.14 or 3.15, Git and a POSIX shell; only trusted local study components should be executed. `PYTHON=python3.15 sh run.sh quick` checks receipt integrity and replays two worlds, `PYTHON=python3.15 sh run.sh check` runs the full test suite and reference digest, and `PYTHON=python3.14 sh run.sh check` repeats the checks under the second supported interpreter. `sh run.sh evidence` regenerates the committed simulation and model evidence; `git diff --exit-code -- evidence data` should show no change. `sh run.sh full` replays the earlier studies and both pairs, and `sh run.sh round verify --all` verifies the registered public ledgers. No network access is required for tests, figure generation or the offline edition.

## Evidence file map

The tables and figures in this paper draw from distinct committed records. [@tbl:evidence-map] maps each record to its role.

| Record | Role and key fields | Manuscript use |
|:---|:---|:---|
| `evidence/pilot.json`, `evidence/robustness.json` | Fixed-template pilot over 10 matched worlds; four policies; balanced log loss, recall, attempted coverage, minutes; leave-one-world-out influence | Frontmatter plates [@fig:panel1]–[@fig:panel4], [@fig:panel5] |
| `evidence/extension.json`, `evidence/domain-check.json` | Expected-information extension over 16 deadline, budget and weight conditions; shared-outage rational arithmetic check | [@fig:panel6], [@fig:retry], [@prop:outage-retry-information] |
| `evidence/generative.json`, `evidence/primary.json`, `evidence/second.json` | Earlier generative queue study and paired development/held-out estimates for Study I and Study II | Tables [@tbl:study1-historical], [@tbl:study2-historical]; [@fig:panel7] |
| `evidence/validation-primary.json`, `evidence/validation-second.json`, `evidence/validation-summary.json`, `evidence/diagnostics-primary.json`, `evidence/diagnostics-second.json` | Independent generator/evaluator with 512 paired worlds per study; exact enumeration diagnostics; sensitivity intervals | Validation results; [@fig:paired] |
| `evidence/public-primary.json`, `evidence/public-second.json`, `evidence/public-summary.json` | Preregistered 512-label replication with mechanism, stress and restored settings | Primary and secondary results; [@tbl:prospective]; cover graphical abstract |
| `evidence/inference.json`, `evidence/jax-primary.json`, `evidence/jax-second.json`, public inference outputs | Paired posterior predictive summaries and native JAX/RxInfer replays | [@tbl:posterior] and computational agreement checks |
| `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json` | Post hoc two-factor sensitivity grids and exact deletion bounds on reused labels | [@tbl:sensitivity-grid], [@tbl:omissions], [@fig:sensitivity] |
| `evidence/model-study.json`, `evidence/acquisition.json`, `evidence/report-market.json`, `evidence/integration.json` | Earlier optional-sensing, acquisition, report-pricing and ontology-integration controls | Linked controls and provenance checks |
| `formal/*.lean`, `formal/obligations.json`, `formal/integrated-obligations.json` | Conditional Lean theorems and claim-to-model binding records | Formal blocks in Methods and scope statement |

: Evidence records and their roles. {#tbl:evidence-map}

Every number in the manuscript, captions, alt text and figure pixels is read from these records or from the formal checks by `scripts/illustrate.py`; `data/measurements.json` is the derived registry used by the renderer.

## Figures, numbering and portable edition

`scripts/illustrate.py` deterministically regenerates the cover graphical abstract, the four frontmatter plates, the seven in-text evidence figures (`panel-5.png` through `panel-7.png`, `paired.png`, `protocol.png`, `sensitivity.png`, `retry.png`) and `docs/manuscript/figures/figure_registry.json` from the committed JSON. The registry records stable labels, captions, generators and explicit alt text for every figure. The cover is regenerated from `evidence/public-summary.json` and the two design records; its alt text and the paper configuration are synchronized from `publication.json`.

Display equations carry stable `{#eq:key}` labels and are numbered automatically in reading order; `python3.15 scripts/number_equations.py --check` verifies the labels before rendering. Formal Definition, Proposition and Example blocks use portable fenced-Div syntax with `title` attributes and are numbered and resolved by the pinned renderer's formalism filter; prose refers to them only through label citations using the `def:`, `prop:` and `ex:` prefixes, never hand-written numbers. `scripts/offline.py` audits that the PDF, web HTML and self-contained offline HTML carry the same numbered equations and formal blocks, embed all images, keep internal links local and verify the cover and figure backgrounds. The offline edition also records source, PDF, evidence and artifact hashes in `paper/receipt.json`.

To rebuild the paper from a clean committed revision, point `TEMPLATE_ROOT` to the pinned Template checkout described in `docs/manuscript/README.md`, install its locked rendering environment, export `PYTHON=python3.15` and run `sh run.sh paper`. The build regenerates evidence, figures and registry and refuses to proceed if generated evidence or manuscript files differ from the committed source. The tracked artifacts are `paper/gnn-domain-astronomy.pdf`, `paper/gnn-domain-astronomy.html` and `paper/receipt.json`.

## Formal and numerical scope

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The Lean modules documented in `formal/README.md` and indexed by `formal/obligations.json` and `formal/integrated-obligations.json` state the assumptions of the mathematical results and prove the stated identities and implications. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks. The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction in nats; policy rankings under other losses require their own evaluation.

`evidence/inference.json` preserves arm order, phase counts, predictive probabilities and seed-level shift summaries; the shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs with their software versions and numerical tolerances. Run `sh run.sh inference primary --sample historical` and repeat with `second`; for independent validation run `sh run.sh inference second --sample validation --backend rxinfer` or `sh run.sh validate --all`. The study folders contain each protocol, model, settings and draw record. The two validation ledgers and development diagnostics are stored separately. Reproduce the independent comparison with `sh run.sh study plan second`, `sh run.sh study verify primary` and `sh run.sh validate --all`.

## Public protocol, registration and source access

The [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy) retains the dated reservation copy and the versioned release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/tree/v2026.12.23). The paper uses simulated observations; the original controls, independent validation and prospective replication have different draw records and must be analyzed separately. The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/tree/bc7709a9b252a0ebb955f55c6bd5281f529f4c76) fixes both prospective protocols before drawing labels. Run `sh run.sh round verify --all` to regenerate the public paired ledgers; select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy, and RxInfer fits the decisive and conditional rates for each setting; a conditional rate with no decisive outcomes retains its prior. The `exploratory` directory records the additional sensitivity analysis, and the [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks. The DOI on the cover identifies this preprint and matches the manuscript reservation record.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review, external replication or empirical validation.
