# Results

## Primary prospective contrasts

The registered primary estimate was the stress mean paired gain in each study, with 512 fresh labels per study drawn after protocol registration. Under stress, Study I tied on every queue: paired gain 0 (SE 0) with 0 wins, 512 ties and 0 losses (n=512). Study II reduced squared prevalence error under stress by 0.006412 (SE 0.0009172; 433 wins, 4 ties, 75 losses; n=512). Positive gain favors the proposed policy in each study's own units. [@tbl:prospective] collects the primary, secondary mechanism and single-factor restored contrasts; restored rows reuse the stress label and are interventions rather than fresh observations.

| Study | Setting | n | Paired gain (SE) | Wins / Ties / Losses | Recovery contrast (SE) | Changed / changed ties |
|:---|:---|---:|---:|---:|---:|---:|
| I · scheduling | Mechanism | 512 | −0.01172 (0.01226) | 76 / 335 / 101 | 0.01171 (0.006313) | 399 / 222 |
| I · scheduling | Stress (primary) | 512 | 0 (0) | 0 / 512 / 0 | 0 (0) | 0 / 0 |
| I · scheduling | Restored (`release_delay` 2→1) | 512 | 0 (0) | 0 / 512 / 0 | 0 (0) | 0 / 0 |
| II · prevalence | Mechanism | 512 | 0.006378 (0.0003162) | 431 / 0 / 81 | −0.05262 (0.001692) | 512 / 0 |
| II · prevalence | Stress (primary) | 512 | 0.006412 (0.0009172) | 433 / 4 / 75 | −0.04237 (0.003226) | 508 / 0 |
| II · prevalence | Restored (`faint_follow` 0.07→0.34) | 512 | 0.01227 (0.0004028) | 461 / 0 / 51 | −0.07618 (0.001962) | 512 / 0 |

: Prospective paired replication estimates and single-factor restorations. {#tbl:prospective}

Gain is oriented so positive always favors the proposal (lower classification loss or lower squared prevalence error). The recovery contrast is proposal minus baseline in the original recovery units: mean absolute posterior error at the two classification deadlines for Study I and absolute error against the realized full-field rapid fraction for Study II. A negative recovery contrast therefore favors the proposal; the positive Study I mechanism recovery contrast indicates slightly higher mean absolute posterior error despite the score being slightly worse as well. Changed counts compare complete reference action records before display rounding and can differ from utility changes; changed ties count identical scores whose full outputs differ.

The stress-minus-mechanism shift under Study I is +0.01172 (SE 0.01226) and under Study II is +3.421e−05 (SE 0.0008635). Restoring the single factor changes Study I gain by 0 (0) and Study II gain by +0.005858 (SE 0.0008402). These prospective estimates are distinct from the earlier generative queue and independent-validation samples summarized below; [@fig:paired] sets the paired-study validation contrasts beside the original 128-world estimates, while [@fig:protocol] shows the design that produced both.

## Deadline decisions under persistent weather

In the earlier generative queue study, held-out mean decision loss plus exposure cost is 0.439375 for rolling and contingent planning, 0.4453125 for the fixed schedule and 0.4915625 for myopic acquisition (128 held-out worlds). Rolling and contingency select identical exposures and deadline decisions in every held-out world. The paired cost difference is zero with zero sample standard error, and the development sample of 64 worlds also gives zero difference. Under the assumed model both policies have expected risk 0.34812. The equality concerns this action tree with two exposures, so sampling uncertainty alone does not explain the observed tie. [@fig:panel7] shows the held-out means and paired tie.

All four policies average two exposures per held-out world. Rolling and contingent planning average 0.875 abstentions per source pair, compared with 0.820 for the fixed rule and 0.672 for the myopic rule. Their lower cost relative to the myopic rule reflects the value of where and when exposures and abstentions occur at this loss scale. Mean held-out log loss per source is 0.44737 for rolling and contingent, 0.46780 for fixed and 0.51999 for myopic. The paired scores and raw weather and censoring counts come from each rule's matched world.

The independent conditional calculation in [@ex:retry-microcase] uses clear frequency 0.75 and persistence 0.60: the next-clear probability after an outage is 0.30, and improving the clear-branch value from 0.20 to 0.50 has conditional value 0.09. Together with [@prop:transient-conditional-retry], this establishes a possible local retry gain while the best complete rolling and contingent plans in the main cadence agree.

![Mean decision loss per pair of sources across 128 held-out worlds in the earlier generative queue study (lower is better). Rolling and contingent are the paired comparison (paired difference 0, SE 0; 128/128 ties). Whiskers extend 1.96 world standard errors of each policy mean.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Decision loss per pair of sources across 128 held-out worlds: rolling 0.43938, contingent 0.43938, fixed 0.44531, myopic 0.49156; paired difference 0 (SE 0), 128 ties."}

## Paired Study I: scheduling with delayed photometry

### Historical paired estimates

The comparator is rolling; the proposed rule is contingent. The score measures classification, abstention and exposure loss per queue, with lower scores preferred; the difference subtracts the comparator from the proposed rule, so positive values indicate that the proposal is worse on this minimization score. Matched worlds share classes, weather paths and potential photometry. [@tbl:study1-historical] gives the earlier 64-world development and 128-world held-out estimates from `evidence/primary.json`.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.4268 | 0.4268 | 0 | 0 | 64 |
| Mechanism | 128 | 0.4454 | 0.4532 | 0.007812 | 0.03269 | 66 |
| Stress | 128 | 0.4684 | 0.4684 | 0 | 0 | 128 |

: Historical paired estimates for Study I. {#tbl:study1-historical}

In the mechanism condition the proposal improves the score in 28 worlds and worsens it in 34, with 66 ties; the initial observing choice changes in 78 of 128 worlds. Each arm books 229 exposures over that sample, and stored complete decision records differ in 107 worlds. All realized scores coincide under stress: the proposal improves in 0 stress worlds, worsens in 0 and ties in 128, with 0 worlds having different decision records. The recovery endpoint is mean absolute posterior error at the two classification deadlines: its stress mean is 0.4155 for both comparator and proposal, its mechanism means are 0.3677 for rolling and 0.3781 for contingent, and its development mean is 0.3925 for both. Two sources and a calibrated symmetric binary photometric channel omit class-dependent censoring.

### Independent validation and exact enumeration

In the independent-validation sample of 512 fresh pairs, the mechanism gain (oriented so positive favors contingent) is +0.02588 (paired SE 0.01368), with 101 wins, 323 ties and 88 losses; the stress gain is 0 (0), with 512 ties and 0 action changes. Mean losses under the mechanism law are 0.46847 for rolling and 0.44259 for contingent, and full policy outputs differ in 393 mechanism worlds and 0 stress worlds. The stress-minus-mechanism shift is −0.02588 (SE 0.01368). The recovery contrast (proposal minus comparator) is −0.01120 (SE 0.006661) under mechanism and 0 (0) under stress.

Exact enumeration over 16,384 rational histories explains the tension between the mechanism and stress samples. Population losses are 0.43869305 for rolling and 0.43846246 for contingent scheduling, a contingent saving of 0.00023059. Its probability of improving the outcome is 0.17395 and its probability of worsening it is 0.19809, so larger favorable changes compensate for their lower frequency. In development and stress the full decision records agree on every history; under these discrete laws the probability of a win is zero in either condition even when a fitted model assigns positive predictive mass to an unseen win. Changing the symmetric beta shape from 0.5 to 1 changed the predicted probability of a stress win from 0.0004873 to 0.0009728, entirely from prior smoothing because no stress win or loss was observed. A tie leaves open differences on other histories.

### Single-factor restoration of release delay

The diagnostic changes `release_delay` from stress 2 to mechanism 1 and measures gain in classification, abstention and exposure loss per queue. [@tbl:study1-restored] reports the registered and restored samples.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | −0.01172 (0.01226) | 76 | 335 | 101 | 222 |
| Stress | 0 (0) | 0 | 512 | 0 | 0 |
| Restored | 0 (0) | 0 | 512 | 0 | 0 |

: Historical, restored and stress estimates for Study I. {#tbl:study1-restored}

Stress minus mechanism is 0.01172 (0.01226); restoration minus stress is 0 (0). The recovery endpoint, mean absolute posterior error at the two classification deadlines, has stress difference 0 (0). Restoring the release delay alone left the stress comparison tied because decay, weather persistence and the early deadline remained in force. By [@prop:eligibility-monotonicity] shorter lags can only expand the feasible action set; the restored tie shows that expansion need not change the optimal policy at these stressed values. The mechanism ranking is also sensitive to which rare histories were drawn.

## Paired Study II: prevalence under spectroscopic selection

### Historical paired estimates

The comparator is raw spectroscopic fraction; the proposed rule is the inverse-inclusion weighted fraction of [@eq:prevalence-estimator]. The score measures squared prevalence error per survey field, with lower scores preferred; the difference subtracts comparator from proposal, so negative values favor the proposal. [@tbl:study2-historical] gives the earlier development and held-out estimates from `evidence/second.json`.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.002298 | 0.002605 | 0.0003071 | 0.0002337 | 0 |
| Mechanism | 128 | 0.008609 | 0.00364 | −0.004969 | 0.0007477 | 0 |
| Stress | 128 | 0.02213 | 0.01613 | −0.006 | 0.001938 | 3 |

: Historical paired estimates for Study II. {#tbl:study2-historical}

Development is a negative result for weighting: the weighted estimator has higher mean loss (+0.0003071, SE 0.0002337) with 28 favorable and 36 adverse fields, consistent with bias reduction offset by increased variance when selection distortion is small. Under mechanism the proposal improves in 100 fields and worsens in 28 (0 ties), with mean recovery 0.03610 versus 0.08886 for the raw fraction; under stress it improves in 102 fields, worsens in 23 and ties in 3, with mean recovery 0.1004 versus 0.149. Complete decision records differ in 128 mechanism fields and 125 stress fields. The recovery endpoint is absolute error against the realized full-field rapid-transient fraction; stress means are 0.149 for the comparator and 0.1004 for the proposal. The joint selection function is treated as independently calibrated and class labels are noiseless.

### Independent validation and coverage diagnostics

In the independent-validation sample, the mechanism gain (oriented positive toward the weighted proposal) is +0.00655 (SE 0.0003013; 440 wins, 0 ties, 72 losses), with mean squared errors 0.009744 for the raw fraction and 0.003194 for the weighted fraction. Under stress the gain is +0.006155 (SE 0.000990; 420 wins, 2 ties, 90 losses), with means 0.02342 and 0.01727. The stress-minus-mechanism shift is −0.0003953 (SE 0.0009295). Complete outputs differ in 512 mechanism worlds and 510 stress worlds. Recovery contrasts (proposal minus comparator) are −0.05454 (SE 0.0017076) under mechanism and −0.04165 (SE 0.0034631) under stress. Changing the symmetric beta shape from 0.5 to 1 changed the predicted probability of a stress win from 0.8189 to 0.8175.

A sensitivity check multiplies assumed rapid-source efficiency by 0.6, 1 or 1.4 without changing the underlying fields. For each of 64 development fields it also computes a nominal 95% normal interval for the generating prevalence using the linearized inverse-probability ratio and zero weight for objects lacking spectra. All fields support an interval. With correct efficiency the interval covers the generating value in 59 of 64 mechanism fields and 36 of 64 stress fields (`evidence/diagnostics-second.json`). A rare class with large weights can be absent from the spectroscopic sample, making the estimated variance misleadingly small; these frequencies diagnose the approximation over a limited development experiment.

### Single-factor restoration of faint follow-up

The diagnostic changes `faint_follow` from stress 0.07 to mechanism 0.34 and measures gain in squared prevalence error per field. [@tbl:study2-restored] reports the registered and restored samples.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.006378 (0.0003162) | 431 | 0 | 81 | 0 |
| Stress | 0.006412 (0.0009172) | 433 | 4 | 75 | 0 |
| Restored | 0.01227 (0.0004028) | 461 | 0 | 51 | 0 |

: Historical, restored and stress estimates for Study II. {#tbl:study2-restored}

Stress minus mechanism is 3.421e−05 (0.0008635); restoration minus stress is 0.005858 (0.0008402). The recovery endpoint, absolute error against the realized full-field rapid-transient fraction, has stress difference −0.04237 (SE 0.003226). Improving faint-source coverage increased the advantage of weighting in the realized fields. A follow-up design should record the entire eligibility set because the observed fraction alone does not identify the missing population; by [@prop:inverse-inclusion-recovery], positive calibrated inclusion is required before weighting can recover cell masses.

## Paired comparison figure and linked controls

[@fig:paired] compares original and validation-sample contrasts on a common oriented axis for each study. Positive values favor the proposed rule; intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change, and the intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters.

![Paired policy contrasts in the original 128-pair (squares) and independent-validation 512-pair (circles) samples under mechanism and stress settings. Whiskers extend 1.96 paired standard errors either side of each oriented mean. Positive values favor the proposed rule; panels use different units and scales.](figures/paired.png){#fig:paired width=98% fig-alt="Oriented paired contrasts (positive favors proposal) with 1.96 paired SE. Study I: Mechanism · original 128 −0.00781 (SE 0.033); Mechanism · validation 512 +0.0259 (SE 0.014); Stress · original 128 0 (SE 0); Stress · validation 512 0 (SE 0). Study II: Mechanism · original 128 +0.00497 (SE 0.00075); Mechanism · validation 512 +0.00655 (SE 0.0003); Stress · original 128 +0.006 (SE 0.0019); Stress · validation 512 +0.00615 (SE 0.00099)."}

### Fixed-template pilot, influence and linked boundary studies

The frontmatter plates summarize the 10-world fixed-template pilot. [@fig:panel1] reports class-balanced log loss across the four policies (First visible 0.44219, Uncertainty 0.20587, Information/min 0.21331, Deadline 0.11981 nats per source, with fast n=7 and slow n=23 terminal decisions). [@fig:panel2] shows fast-class recall: First visible recovers 3 of 7 fast sources (0.42857), while the other three policies recover 6 of 7 (0.85714). [@fig:panel3] counts sources never attempted: First visible leaves 20 of 30 evaluations unattempted (mean 2 per world), Information/min 1 of 30 (0.1), and Uncertainty and Deadline 0. [@fig:panel4] reports exposure minutes per world against the 15-minute ceiling: First visible 12, Uncertainty 14, Information/min 13.8 and Deadline 14. The equal-spend subset (nine seeds) has ordinary log-loss difference −0.07255 (`evidence/pilot.json`).

[@fig:panel5] retains the omission diagnostics for the pilot's Deadline-minus-Uncertainty balanced log loss. The full-pilot difference is −0.08606 nats per source; omitting world 7 changes it to +0.06578, reversing the sign, while omitting world 1 gives the largest favorable contrast at −0.1614. Omitting a world measures influence within this synthetic pilot of ten worlds, not sampling uncertainty or population generalizability.

![Balanced log-loss difference (Deadline minus Uncertainty) across all 10 matched pilot worlds and after omitting each world. The full-pilot difference is −0.08606 nats per source; omitting world 7 gives +0.06578 (sign reversal) and omitting world 1 gives −0.1614. Positive values mean Deadline is worse; this is an influence diagnostic within the synthetic pilot, not sampling uncertainty.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Dot plot of balanced log-loss difference (Deadline minus Uncertainty, nats per source) for omitted world seeds 0 to 9 and all 10 worlds (−0.08606). Omitting world 1 gives −0.1614; omitting world 7 gives +0.06578, the only reversal above zero."}

[@fig:panel6] shows the earlier fixed-template extension that varies the last viable window for a short-lived target. Fully contingent minus rolling-plan expected class information is 0 at windows 0 and 1, 0.0024903 at window 2 and 0.02459 expected nats at window 3, with equal source weights and a 15-exposure-minute ceiling. The ceiling and equal weighting apply per history; the display uses the equal-weight 15-minute rows of the 16 enumerated deadline, budget and weight conditions.

![Fully contingent minus rolling-plan expected class information across four flash-deadline windows. All sources have equal weight and the ceiling is 15 exposure minutes; positive values favor contingent scheduling. Values are zero for windows 0 and 1 and appear at windows 2 and 3.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Expected class-information difference (contingent minus rolling, expected nats) by flash deadline window: Window 0 0, Window 1 0, Window 2 0.0024903, Window 3 0.02459."}

[@fig:retry] isolates the shared-weather mechanism behind [@prop:outage-retry-information]. At fixed marginal failure 3/20 and 8 exposure minutes, the retry-minus-fallback information contrast falls from 0.022039 nats at persistence 0 to 0.016529 at 1/4, 0.011019 at 1/2, 0.0055097 at 3/4 and 0 at persistence 1, while the joint first-failed second-clear probability falls from 0.1275 to 0. The local retry value depends on weather dependence even when each visit has the same marginal failure probability.

![Retry-minus-fallback information advantage (nats) as a function of shared-outage persistence at fixed failure marginal 3/20 and 8 exposure minutes. The contrast declines from 0.02204 nats under independent visits to 0 under a fully shared outage; annotations give the joint first-failed, second-clear probability.](figures/retry.png){#fig:retry width=94% fig-alt="Line chart of retry-minus-fallback nats versus shared-outage persistence: r=0: 0.02204 nats, joint first-failed second-clear 51/400; r=0.25: 0.01653 nats, joint first-failed second-clear 153/1600; r=0.5: 0.01102 nats, joint first-failed second-clear 51/800; r=0.75: 0.00551 nats, joint first-failed second-clear 51/1600; r=1: 0 nats, joint first-failed second-clear 0."}

## Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the 512 public labels; they describe what happens inside the simulators and supply no independent replication. The paired interaction in [@eq:two-factor-interaction] has gain units and its standard error is computed from paired per-label interactions.

### Study I: release delay and exposure capacity

The exploratory question asks whether allowing just one exposure reveals a scheduling difference. Across the 2×2 grid of release delay (2 or 1) and capacity (2 or 1), every cell has mean gain 0 (SE 0) with 512 ties, 0 decisive pairs and 0 arms differing; the paired interaction is 0 (0). At capacity 2, moving from delay 2 to delay 1 changes released observation records for 366 labels, both complete policy outputs and scores for 12 labels, and oriented gains for 0 labels, with 0 strict preference reversals. In every cell, exact enumeration over 16,384 weather, class and photometry paths gives zero probability of different policy records (`finite_support.distinct` 0 in `exploratory/primary.json`). This tie is structural within the tested laws, and integer release times admit only the two endpoints on this grid.

### Study II: faint follow-up and rapid-source efficiency

The exploratory question asks whether broader faint follow-up can compensate for class-dependent detection. [@tbl:sensitivity-grid] gives paired gains in squared prevalence error per survey field across five faint-follow levels and two assumed rapid-efficiency settings, each cell using 512 matched labels.

| `faint_follow` | `rapid_efficiency` 0.5: gain (SE) | `rapid_efficiency` 0.7: gain (SE) |
|:---|---:|---:|
| 0.07 | 0.0064124 (0.00091717) | 0.0041894 (0.0007269) |
| 0.1375 | 0.012677 (0.00059147) | 0.0081121 (0.0004628) |
| 0.205 | 0.013035 (0.00049805) | 0.0078875 (0.00039719) |
| 0.2725 | 0.012891 (0.0004216) | 0.0072409 (0.00033831) |
| 0.34 | 0.01227 (0.0004028) | 0.0063782 (0.00031619) |

: Exploratory Study II two-factor sensitivity grid. {#tbl:sensitivity-grid}

The original endpoint change (faint follow 0.07→0.34 at assumed efficiency 0.5) is 0.0058579 (SE 0.00084018); the alternative endpoint change at efficiency 0.7 is 0.0021888 (SE 0.00065719); their paired interaction is −0.0036691 (SE 0.00058523). At the original efficiency setting, moving between endpoints changes released observations, complete policy outputs and scores for 512 labels and gains for 512 labels, with 84 strict preference reversals. The gain from weighting peaks inside the sampled grid in both efficiency settings: at faint follow 0.205 for efficiency 0.5 and at faint follow 0.1375 for efficiency 0.7. Bringing more faint objects into follow-up improves access but also changes the selected-sample composition; these sampled maxima do not estimate an optimal survey policy. [@fig:sensitivity] displays both exploratory grids with paired standard errors and the exact-enumeration note.

![Exploratory two-factor sensitivity grids over 512 matched labels. Left: Study II paired gain in squared prevalence error avoided across faint-follow levels 0.07, 0.1375, 0.205, 0.2725, 0.34 and rapid-efficiency settings 0.5, 0.7; cells show gain (paired SE) with sampled peaks outlined (faint follow 0.1375, 0.205). Right: Study I release-delay by capacity grid; all cells tie at 0 (SE 0) and exact enumeration over 16384 paths gives zero probability of distinct policy records. Positive gain favors the proposal; grids are post hoc.](figures/sensitivity.png){#fig:sensitivity width=98% fig-alt="Two-panel exploratory sensitivity figure. Study II heatmap of paired gain (paired SE): faint follow 0.07, rapid efficiency 0.5: 0.006412 (0.000917); faint follow 0.07, rapid efficiency 0.7: 0.004189 (0.000727); faint follow 0.1375, rapid efficiency 0.5: 0.01268 (0.000591); faint follow 0.1375, rapid efficiency 0.7: 0.008112 (0.000463); faint follow 0.205, rapid efficiency 0.5: 0.01304 (0.000498); faint follow 0.205, rapid efficiency 0.7: 0.007888 (0.000397); faint follow 0.2725, rapid efficiency 0.5: 0.01289 (0.000422); faint follow 0.2725, rapid efficiency 0.7: 0.007241 (0.000338); faint follow 0.34, rapid efficiency 0.5: 0.01227 (0.000403); faint follow 0.34, rapid efficiency 0.7: 0.006378 (0.000316). Study I release-delay by capacity grid: all four cells 0 (SE 0), 0 decisive with 16384 exact paths and distinct probability 0."}

### What recovery is worth and how concentrated a lead is

Equation [@eq:recovery-tradeoff] shows that a nonnegative recovery weight cannot overturn a strict lead unless the primary gain is positive and the proposed policy's mean recovery loss is nonpositive; it follows by testing zero weight and taking arbitrarily large weights. Recovery may already enter the primary score, so the weight is an additional preference requiring separate justification.

Equation [@eq:omit-bound] bounds the contribution any set of at most $k$ omitted labels can remove. [@tbl:omissions] gives the smallest prefix of pairs that can erase a strict lead while retaining at least one label (0 denotes an initial tie) from `exploratory/margins.json`.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 7 | 301 |
| Stress | 0 | 130 |
| Restored | 0 | 383 |

: Smallest targeted omission prefix that erases a lead. {#tbl:omissions}

In the Study I mechanism setting, deleting the six pairs that most favor the baseline leaves only a floating-point residue in its lead; exact arithmetic on the stored binary values requires a seventh omission to erase it. The Study II mechanism advantage survives any 300 omissions. These counts describe the recorded sample and distinguish numerical residue from a meaningful performance margin. The accompanying Lean development proves the conditional inequalities and checks recorded comparisons; the proofs do not establish field validity or the appropriateness of any recovery weight.

## What the evidence supports—and what it does not

**Supported within the tested models.** (i) Under the stressed scheduling law, contingent and rolling planning produce identical stress outcomes on all 512 prospective labels, all 512 validation labels and all 128 earlier held-out worlds; exact enumeration gives zero probability of distinct records on the tested action tree, and restoring the release lag alone leaves the tie unchanged. (ii) Inverse-inclusion weighting reduces squared prevalence error in both mechanism and stress settings in the prospective sample, the independent-validation sample and the earlier held-out sample; restoring faint-source coverage increases its advantage. (iii) The formal results establish the shared-weather retry law, eligibility monotonicity, expected cell-mass recovery under positive calibrated inclusion and the midpoint ranking boundary for squared and absolute error. (iv) The earlier fixed-template pilot shows that deadline-aware acquisition can improve balanced log loss, recall and attempted-source coverage relative to simple heuristics on its synthetic fixtures.

**Not supported or only weak.** (i) There is no prospective evidence that contingent scheduling improves the stressed queue score; the prospective mechanism contrast is slightly adverse (−0.01172, SE 0.01226) while the independent validation gives a positive mechanism contrast under a different generator, so neither sign is a general scheduling law. The stress tie is structural only within the tested action trees and weather laws; it does not prove global non-identifiability or equivalence of schedulers in other regimes. (ii) The weighting result is conditional on calibrated positive inclusion and noiseless labels; it does not establish field prevalence, real-world follow-up propensities or coverage of nominal intervals. The development sample actually favored the raw fraction, and coverage with correct assumed efficiency was 59 of 64 mechanism fields and 36 of 64 stress fields in the limited diagnostic. (iii) Exploratory grid maxima are sampled descriptive features, not optimal policies; no multiplicity adjustment was applied. (iv) The outlier sensitivity in the 10-world pilot shows that a single world can reverse a pilot ranking, and the independent validation, prospective replication, exploratory grids and original controls are separate ledgers that cannot be pooled. (v) No empirical weather, telescope or spectroscopic calibration data are analyzed here; claims about operational surveys require the empirical tests described in the Discussion.
