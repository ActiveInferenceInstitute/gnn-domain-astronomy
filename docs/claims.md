# Claim trace for the scientific-deadline extension

- Almualla et al. (2020), abstract and the scheduling workflow discussion, describes using prior observations for coverage in successive follow-up rounds. This motivates contingent follow-up. The paper optimizes search coverage for gravitational-wave counterparts. The present benchmark uses a class-information objective for known candidate coordinates. [Caltech repository record](https://authors.library.caltech.edu/records/are9a-kf883) · [Paper](https://arxiv.org/abs/2003.09718)
- The scored scientific deadline and finite recursion are in [extension.py](../scripts/extension.py). The observation kernel and class marginal remain in [classify.py](../src/gnn_transients/classify.py). The code reuses the original legal schedule enumerator and includes the no-exposure option. The rolling and fully contingent arms use the same budget and eligible visits.
- The deadline table, plot and stated branch decisions come from [extension.json](../evidence/extension.json) under `rows`. For equal-weight 15-minute rows inspect `committed.information`, `adaptive.first`, `adaptive.branches`, and `adaptive_over_rolling`. The underlying ten-world influence claim uses [robustness.json](../evidence/robustness.json). The equal-budget ceiling applies per history and expected expenditure is a reported outcome.
- [test_extension.py](../tests/test_extension.py) checks the one-exposure expectation directly and tests an outcome-specific retry and physical visibility past the scoring deadline. These exact expectations make no estimates of empirical facility performance, correlated weather, or time needed to deliver a real classification.

## Correlated outage and the value of a retry

- At a fixed 15% marginal failure probability and eight exposure minutes, the class-information gain of retrying after failure falls from 0.022039 nats with independent outages to zero with a fully shared outage. The [measurements](../evidence/domain-check.json) give exact failure masses and floating-point photometric expectations from the [analysis](../scripts/domain_check.py).
- The [proof](../formal/Domain.lean) constructs a finite outage law, proves that each failure marginal stays fixed, and derives the changed-branch weight. It also checks the resulting contrast for supplied finite information gains. The photometry and independence assumptions enter outside the proof. The [tests](../tests/test_domain_check.py) verify the marginal and changed-branch controls. This comparison assumes a facility-wide outage independent of all source properties and holds exposure costs fixed.

## Binding the formal and numerical controls

Read [the exact domain statements](../formal/Domain.lean) alongside [the domain experiment](../evidence/domain-check.json), its [implementation](../scripts/domain_check.py) and [tests](../tests/test_domain_check.py). The proof obligation and the reproducible numerical comparison have different scopes.

The [price and classification comparison](../evidence/report-market.json) comes from [the finite experiment](../scripts/report_market.py), with [negative controls](../tests/test_report_market.py). [ReportMarket.lean](../formal/ReportMarket.lean) treats supported decoders under a finite prior. [PaidRead.lean](../formal/PaidRead.lean) handles the single reading and the inclusion of fixed plans. [Blackwell (1953)](https://doi.org/10.1214/aoms/1177729032) supplies the comparison-of-experiments context. The publication metadata and DOI were cross-checked against the local benchmark bibliography and the FEP Formal bibliography. The particular swap kernel, price rule and measurements are local derivations.

## Generative study

Does planning for released outcomes improve classification before a source deadline?

The [study protocol](generative.md) specifies the estimand and an independent small example. The [matched results](../evidence/generative.json) bind the settings, implementation, two ledgers and split-level summaries. The contrast is contingent minus rolling. Synthetic light curves and a single queue with two paid exposures model scheduling rather than a survey.
