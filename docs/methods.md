# Transient scheduling methods

## Fixture and inference

The [versioned fixture](../fixtures/small.json) binds three source labels, two classes, two initial phases, two photometric bands and six observing windows. The [domain model](../models/transient-cadence.gnn.md) and [binding](../models/transient-cadence.binding.json) map these axes and the observing clock to Python. For source scale $a$, starting phase $p$, template amplitude $A$ and retention $r$, the mean flux is $aAr^{t+p}$ at window $t$. Flux uses an arbitrary linear unit and decay uses the six-minute window as its exponent step. Each source has a factorized prior over class and phase. The seeded generator first draws these states and then draws Gaussian noise and a separate failure uniform for every valid exposure in cadence order. Common seeds provide the same hidden world across policy choices.

Successful exposures return one of four half-open bins based on the noisy flux. A non-detection has an upper bound and contributes the Gaussian probability below the threshold. Low, medium and high detection bins carry their threshold bounds. A missing acquisition has an absent flux interval and a likelihood constant over latent states. It leaves the posterior unchanged. The instrument's band-specific uncertainty remains public in both cases. The independent scorer directly multiplies interval probabilities for each class-phase state before normalizing, and checks the terminal forecast against the sequential conditional update in the experiment.

A telescope starts at most one attempt per window. Every attempt costs the configured band minutes even when photometry is missing. An attempt takes at most one window, and waiting has zero exposure cost. The one-telescope budget caps the sum of attempted exposure minutes. Classifying at the horizon has no exposure cost. It uses the highest class probability, breaking exact ties by class declaration order. Phase forecasts are distributions over the starting-age offset.

## Public event order

For a decoded pre-action record, use the [opt-in parsing example](api/index.md#public-history-and-decisions). Pass a dictionary with exactly `window`, `remaining_minutes` and `observations`. Use a list or tuple of photometry dictionaries for earlier attempts, in strictly increasing window order. The example checks container and numeric types before calling the original parsers. Replay uses the original parsers directly.

1. Construct a public view with the current window, remaining exposure minutes and validated photometry from previous attempts. The configuration supplies known visibility, the model and timing. The public interface rejects unexpected fields and disallows photometry from the current or future windows.
2. Compute a choice from the pre-action view and record it with the window's start minute. If the best next feasible action is later, wait. Otherwise validate the current selected exposure against visibility, slot capacity and remaining minutes. Log its full charge before fetching its outcome.
3. Reveal exactly the selected public record with its timestamp, band, source ID, uncertainty, outcome, and bin limits. Charge its budget even for a missing acquisition. Advance the clock by one window for either a wait or an attempt.
4. At the end of window 5, close the queue at the window 6 boundary and classify all sources using the accumulated public photometry. Only the evaluator reads true classes and scores the forecast. The full evaluator trace carries latent states and all counterfactual photometry separately.

Changing unrevealed flux or outcomes leaves preceding decisions unchanged. Changing an allowed detected or non-detected interval may change a posterior and later actions. The schedule cannot replay an earlier window. Distinct observables for the same window cannot overlap. An observation below the detection threshold can be evidence for a rapidly fading source. Treating an acquisition failure as that interval would spuriously favor such a source. The tests cover this counterexample as well as a hand-calculated binary channel and a class-independent channel with zero information.

## Search, scores, and replay

The deadline rule recursively enumerates each affordable plan, taking visibility, one exposure per window and the original budget into account. For each plan it computes expected total class-entropy reduction by branching over possible results for each source. It selects gains with a tolerance of `1e-12`, then lower exposure cost and lexicographic `(window, source, band)` order. Other policies choose the first visible feasible entry in fixture order, highest current source entropy with information rate as a secondary rank, or best current information per minute. Remaining ties for the greedy rules use fixture order. The planner repeats the search with the remaining public view and makes one next choice. A full adaptive policy optimum would depend on the outcomes that trigger later branches.

Replay the default policy and independently verify its results.

```sh
PYTHON=python3.14 sh run.sh
PYTHON=python3.15 sh run.sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3 tests/independent_scorer.py fixtures/small.json output/run-17.json output/run-17.evaluator.json
python3 scripts/paper_data.py
```

Negative natural log probability scores forecasts. The class-balanced pilot score averages class-specific mean loss equally, while fast-source recall uses argmax predictions. Unvisited sources and total exposure minutes measure allocation. `scripts/paper_data.py` retains all matched world rows and compares world-level paired ordinary log losses. The independent scorer tests config and public digests, the event ledger and selected data, all class and phase posteriors, and the evaluator score. The synthetic fixture assumes known priors and templates, independent photometric noise and missingness, and one telescope with no extra travel overhead. The replay seed is intended for experimenters and should be withheld alongside evaluator truth from any policy operating outside the software's public-view boundary.

## Independent GNN reader check

For the source check, set `GNN` to the standalone Generalized Notation Notation checkout at `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. Run `python3 -I bind.py "$GNN"` for the original v1 control and `python3 -I scripts/verify_model.py "$GNN"` for the new domain declaration. Each command authenticates the parser files against the repository pin before loading them. The domain record in `models/domain-reader.json` captures source digest, declared axes, parameter names and connection count. Parsing establishes the declared graph structure. Tests and independent calculations separately exercise the executable semantics.

The linked study model records (`studies/primary/binding.json`, `studies/second/binding.json`, and their matching `model.record.json` files) were produced with GNN reader commit `65363ceda82a1ee5e048e307bef96078de625829` (version 2026.12.12). This is a historical record-reader revision, not the current v6.0.0 repository pin `574a43ed25670d52e1e6c0a8418ab25cb2f47041`; its parser subset is not covered by `models/binding.json`. Because those records are frozen in both prospective protocols, re-parsing them under the current pin would change binding and model hashes and would require a new dated protocol. They remain documented provenance records rather than first-class checks under the current pin.

## From passive readings to contingent acquisition

The [generic model](../models/reference.gnn.md) filters a fixed sequence of two readings about a static class. The [domain model](../models/transient-cadence.gnn.md) maintains joint class and age-offset probabilities. The exposure decision changes which future readings can still be obtained. A failed acquisition leaves the posterior unchanged but consumes an entire opportunity.

Run `python3 scripts/model_study.py` for the [decision-tree benchmark](../evidence/model-study.json). The script compares the initially committed schedule, the pilot's deadline scheduler and full contingent planning. Each tree edge carries its own predictive probability. Each value adds immediate class information to the probability-weighted continuation gain. At a tie within `1e-12` nats the contingent rule favors fewer expected minutes and then the lexicographically earliest visit. The record retains the first decision, expected spend and conditional next actions for every possible first result. The visibility challenge changes only the last allowed flash window. The reference test computes single-visit information directly as a joint log ratio and checks the retry branch separately. The search is exhaustive for this bounded queue and its tree grows rapidly with the available budget.

## Optional sensing and the domain experiment

The binary state distinguishes rapid from slow fading across two scheduled exposures. The observing model must also contend with visibility, multiple targets and lost opportunities. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant.

[The model](../models/acquisition.gnn.md) extends the [frozen control](../models/reference.gnn.md). Its reader receipt records the graph variables and edges. [The executable solver](../scripts/acquisition.py) evaluates all 6 deterministic policies, including schedules that ignore the first outcome. It checks the optimum against a separate recursion. The input prior and observation parameters come from the source-bound reference record. Each loss combines terminal log loss and read fees in nats. A positive saving measures the value of waiting for information before committing to a second purchase.

| Multiplier | Early fee | Late fee | Fixed loss | Conditional loss | Saving |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.239574 | 0.239574 | 0.000000 |
| 0.5 | 0.0250 | 0.0250 | 0.289574 | 0.289574 | 0.000000 |
| 1 | 0.0500 | 0.0500 | 0.339574 | 0.329835 | 0.009740 |
| 2 | 0.1000 | 0.1000 | 0.439574 | 0.399035 | 0.040540 |
| 4 | 0.2000 | 0.2000 | 0.503163 | 0.503163 | 0.000000 |
| 8 | 0.4000 | 0.4000 | 0.503163 | 0.503163 | 0.000000 |

At the base fees the best fixed schedule scored 0.339574 nats and the conditional rule scored 0.329835 nats. The largest reduction on the fee grid was 0.040540 nats at a multiplier of 2. The [branch probabilities and latent-path scores](../evidence/acquisition.json) are reproducible with `python3 scripts/acquisition.py`. Check the regression against the v1 likelihoods in [the reduction test](../tests/test_acquisition.py). The model comparison uses exact enumeration, so the fee grid has no sampling error. Its conclusions depend on the stated channels and prices.
