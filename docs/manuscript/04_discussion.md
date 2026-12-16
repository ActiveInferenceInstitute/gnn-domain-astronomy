# Interpretation of the original control

The main cadence gives rolling replanning and full contingency enough flexibility to choose the same policy despite correlated weather and uncertain source properties. The contrast with myopic scheduling shows that planning ahead can help even when explicitly planning future branches adds no value. A value for the single retry branch and equality of two overall scheduling policies can both occur because the former holds the rest of the decision pattern fixed.

The synthetic grid, categorical flux bins and weather model make exact planning feasible. Real weather can vary by field and telescope, and cloudy conditions can produce partially usable measurements. Costs for a wrong rapid or slow classification may differ, and alert streams have more source varieties and time windows. This study uses equal target losses and a specified abstention cost. It cannot establish recall for rare transients under operational weather or class priors.

An empirical replay should freeze catalog and alert versions, observability windows, processing delays and the target deadlines before releasing each observation to the scheduler. Use time-ordered observations and hold out nights or fields to preserve shared weather dependence. Retain nonrequests, pending visits, outages and clear nondetections as distinct records. Evaluate decision loss, coverage and class-wise calibration with whole observing runs as the uncertainty units. Comparing unexecuted exposures will require a validated observation model or an approved randomized allocation of spare follow-up slots.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## Contingent telescope scheduling with delayed releases

A follow-up queue can commit scarce exposures before it knows which measurements will return in time. We ask when the first observing choice changes if the telescope plans for those contingencies. A finite simulator contains two independent transient classes, one telescope, and four observing slots. The sources have separate classification deadlines. A paid exposure returns a binary photometric indicator in clear weather. Conditional on class, source, and slot, exposure errors are independent. In the stress setting, the photometric indicator becomes less discriminating with age. The weather process either retains its current state or redraws from the stationary clear fraction.

$$
\Pr(W_{t+1}=1\mid W_t=w)=\rho w+(1-\rho)\pi
$$ {#eq:m5736d24bb34b}

For a source with posterior class probability $q$, the terminal decision incurs the least expected loss among either classification and abstention, namely $\min(q,1-q,c_a)$ for abstention loss $c_a$. Both planners observe the current weather and condition on acquired measurements whose release clock has elapsed. The planner knows the release delay and drops options whose releases would miss a deadline. The rolling arm optimizes an open-loop schedule, executes its first choice, and recalculates at the next slot. The contingent arm evaluates decision branches for future weather and releases before selecting the current exposure. Both arms pay the same cost per exposure and obey the same cap.

The comparison uses matched classes, weather paths and potential measurements. A single-exposure development condition limits the use of contingent retries. The mechanism condition allows a second exposure. The stress condition increases weather persistence and release lag while tightening the early deadline. We expect the additional exposure to reveal more policy differences, while long lags and tight deadlines should narrow the set of actionable branches. The simulation estimates realized loss and posterior error under calibrated channels. For empirical validation, independently calibrate release delays and class-conditional photometry on earlier seasons, then evaluate fixed-cap policies against chronological logs from held-out objects and nights. Weather outages and failed releases must remain in the denominator. [@almualla2020]

### Paired estimates

The comparator is rolling. The proposed rule is contingent. The score measures classification, abstention and exposure loss per queue, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.4268 | 0.4268 | 0 | 0 | 64 |
| Mechanism | 128 | 0.4454 | 0.4532 | 0.007812 | 0.03269 | 66 |
| Stress | 128 | 0.4684 | 0.4684 | 0 | 0 | 128 |

All realized scores coincide under stress. The proposed rule improves the score in 0 stress worlds and worsens it in 0. Stored decision records differ in 0 worlds. The recovery measure is defined as follows. Mean absolute posterior error at the two classification deadlines. Its stress means are 0.4155 for the comparator and 0.4155 for the proposal.

Two sources and a calibrated symmetric binary photometric channel omit class-dependent censoring.

## Estimating transient prevalence from selected spectra

Spectroscopic samples support class labels for a subset of a survey's detections. Their class proportions can differ from those of the detected population when follow-up favors bright sources and classification completeness varies by type. This simulation asks whether external calibration of both selection factors recovers the rapid-transient fraction in a new field. The target population is the field's detected transients. This population quantity serves a different scientific goal from class-probability scoring in the PLAsTiCC challenge [@malz2019]. The simulator generates rapid or slow classes and bright or faint strata conditional on each class. Each object independently enters the spectroscopic sample with a calibrated inclusion probability (pi_{kb}) for its class (k) and brightness stratum (b).

$$
\widehat\theta =
\frac{\sum_b N_{1b}/\pi_{1b}}
     {\sum_{k,b} N_{kb}/\pi_{kb}}
$$ {#eq:mcb9f22ac0983}

The policy sees (N_{kb}), the counts with released spectroscopic labels. The weighted estimate divides each cell count by its inclusion probability before forming a fraction. The baseline computes the rapid fraction directly from the same spectra. Both use the same fixed fallback when a field yields zero spectra. The shared target is the generating prevalence under squared error, and the recovery diagnostic compares the estimate with the realized fraction in the complete simulated field.

The development law makes the selected fraction representative in expectation by equating the two brightness mixes and removing the class penalty. The mechanistic contrast introduces class-dependent brightness and lower rapid-source completeness. The stress condition reduces the probability of obtaining a faint spectrum to test whether sparse, high-weight observations offset the correction. Inverse inclusion weights recover each population cell in expectation under positive calibrated inclusion. The ratio of those corrected totals can retain finite-sample bias and increasing variance in sparse fields.

An empirical validation would estimate inclusion on a separate, probability-sampled follow-up subset, including failed targets, then freeze that calibration before comparing estimates on held-out survey fields. A small adjudicated sample of faint sources could directly test whether the extrapolation is supported at the lower completeness boundary. The simulation assumes exact class labels and independent selection after stratification.

### Paired estimates

The comparator is spectroscopic fraction. The proposed rule is weighted fraction. The score measures squared prevalence error per survey field, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.002298 | 0.002605 | 0.0003071 | 0.0002337 | 0 |
| Mechanism | 128 | 0.008609 | 0.00364 | -0.004969 | 0.0007477 | 0 |
| Stress | 128 | 0.02213 | 0.01613 | -0.006 | 0.001938 | 3 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 102 stress worlds and worsens it in 23. Stored decision records differ in 125 worlds. The recovery measure is defined as follows. Absolute error against the realized full-field rapid-transient fraction. Its stress means are 0.149 for the comparator and 0.1004 for the proposal.

The joint selection function is treated as independently calibrated and classification is noiseless.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Schedule | 0.2192 | 0.001938 | 0.007812 | 0.03243 |
| Prevalence | 0.7761 | 0.7914 | 0.001031 | 0.001794 |

Every stressed scheduling pair ties. The apparent scheduling disadvantage in the first sample disappears under stress. Full enumeration below reverses the original ranking under the mechanism law. It offers no evidence that contingent scheduling improves the stress outcome. Selection correction retains a positive average benefit for population inference. That contrast depends on the inclusion model for faint sources, which requires independent completeness measurements.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

Enumerating all possible scheduling histories puts the expected saving at just 0.000231 per queue. Population estimation remains sensitive to the completeness model for faint objects. In the following table, study I measures classification and exposure loss and study II measures squared prevalence error. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 0.02588 | 0.01368 | 101 | 323 | 88 |
| I · stress | 0 | 0 | 0 | 512 | 0 |
| II · mechanism | 0.00655 | 0.0003013 | 440 | 0 | 72 |
| II · stress | 0.006155 | 0.00099 | 420 | 2 | 90 |

## Study I. Scheduling with delayed photometry

The Zwicky Transient Facility scheduler assigns targets to observing blocks over a night and controls exposure counts and filter changes [@bellm2019scheduler]. The present model holds telescope logistics fixed and asks how a measurement released between decisions changes expected classification loss. Scheduling gains here are expressed in that loss, so they do not imply a higher survey speed.

Four class assignments, sixteen weather paths and 256 potential reading arrays give 16,384 histories per setting. Summing their probabilities as rational numbers yields unit mass. The validation applies the implemented policies with their existing numerical tie rules and weighs the resulting costs exactly. Neither scheduler receives unreleased photometry.

For the mechanism setting, population losses are 0.43869305 for rolling and 0.43846246 for contingent scheduling. The contingent saving of 0.00023059 reverses the observed disadvantage in the historical sample. Its probability of improving the outcome is 0.17395 and its probability of worsening it is 0.19809. Larger favorable changes compensate for their lower frequency. In development and stress the full decision records agree on every history. Under these discrete laws the probability of a win in either condition is zero, even when a fitted model assigns positive predictive mass to an unseen win.

A prospective telescope comparison should log forecast revisions, release times and missed exposures. Hold out observing nights and evaluate both schedules against a separately calibrated weather and detection model before requesting a randomized allocation of time.

Stress changed the mean gain by -0.02588 (paired SE 0.01368). The complete policy outputs differed in 393 mechanism worlds and 0 stress worlds. The recovery endpoint was mean absolute posterior error at the two classification deadlines. Its proposed-minus-comparator contrast was -0.0112 under the mechanism and 0 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.0004873 to 0.0009728. Both positive estimates come entirely from smoothing. No stress win or loss was observed.

## Study II. Transient prevalence under spectroscopic selection

Horvitz and Thompson showed how unequal inclusion probabilities enter estimation of population totals [@horvitz1952]. Here the rapid and overall counts are estimated separately and divided. The denominator is random, so unbiased estimation of either total does not guarantee an unbiased ratio or accurate interval coverage.

A joint multinomial generator draws class, brightness and inclusion together for each object. The primary quadratic loss concerns the generating prevalence. The recovery diagnostic concerns the realized class fraction in the field, which fluctuates around that prevalence even under full follow-up.

A sensitivity check multiplies the assumed efficiency for rapid objects by 0.6, 1 or 1.4 without changing the underlying fields. For each of 64 development fields it also computes a nominal 95 percent normal interval for the generating prevalence using the linearized inverse-probability ratio and zero weight for objects lacking spectra. All fields support an interval. With correct efficiency the interval covers the generating value in 59 of 64 mechanism fields and 36 of 64 stress fields. A rare class with large weights can be absent from the spectroscopic sample. The estimated variance can then be misleadingly small. These frequencies diagnose the approximation over a limited development experiment.

A calibration program would assign some faint objects to deeper follow-up independently of the routine selection process. Compare estimated efficiency by brightness and class, then measure bias and coverage across independently observed sky regions.

Stress changed the mean gain by -0.0003953 (paired SE 0.0009295). The complete policy outputs differed in 512 mechanism worlds and 510 stress worlds. The recovery endpoint was absolute error against the realized full-field rapid-transient fraction. Its proposed-minus-comparator contrast was -0.05454 under the mechanism and -0.04165 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.8189 to 0.8175.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Scheduling with delayed photometry

Can earlier release restore the contingent scheduling advantage when observation deadlines are tight? The diagnostic changes `release_delay` from 2 to 1. We measure gain in classification, abstention and exposure loss per queue.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | −0.01172 (0.01226) | 76 | 335 | 101 | 222 |
| Stress | 0 (0) | 0 | 512 | 0 | 0 |
| Restored | 0 (0) | 0 | 512 | 0 | 0 |

Stress minus mechanism was 0.01172 (0.01226). Restoration minus stress was 0 (0). The recovery endpoint was mean absolute posterior error at the two classification deadlines. Its stress difference, proposed minus baseline, was 0 (0).

Restoring the release delay alone left the stress comparison tied. Decay, weather persistence and the early deadline remained in force. The ranking in the mechanism sample is also sensitive to which rare histories were drawn.

**Decision boundary.** For one target with equal prior odds and a timely symmetric reading, classifying from that reading beats abstention exactly when the reading error probability plus the exposure cost falls below the abstention loss. This comparison assumes a free exposure slot.

## Transient prevalence under spectroscopic selection

How sensitive is population recovery to sparse follow-up of faint events? The diagnostic changes `faint_follow` from 0.07 to 0.34. We measure gain in squared prevalence error per survey field.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.006378 (0.0003162) | 431 | 0 | 81 | 0 |
| Stress | 0.006412 (0.0009172) | 433 | 4 | 75 | 0 |
| Restored | 0.01227 (0.0004028) | 461 | 0 | 51 | 0 |

Stress minus mechanism was 3.421e−05 (0.0008635). Restoration minus stress was 0.005858 (0.0008402). The recovery endpoint was absolute error against the realized full-field rapid-transient fraction. Its stress difference, proposed minus baseline, was −0.04237 (0.003226).

Improving faint-source coverage increased the advantage of weighting in the realized fields. A follow-up design should record the entire eligibility set because the observed fraction alone does not identify the missing population.

**Decision boundary.** For two ordered prevalence estimates, the larger has lower squared error when population prevalence exceeds their midpoint. Absolute error against the realized field uses the field fraction at that same boundary, so the two criteria can rank estimates differently.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Queue loss avoided

Does allowing just one exposure reveal a scheduling difference?

The proposal `contingent` competes with `rolling`. Gain is measured in classification, abstention and exposure loss per queue. The two gain columns vary `capacity`.

| Release delay | Original 2, gain (SE) | Alternate 1, gain (SE) |
| --- | --- | --- |
| 2 | 0 (0) | 0 (0) |
| 1 | 0 (0) | 0 (0) |

The original endpoint change was 0 (0). The alternative change was 0 (0). Their paired interaction was **0 (0)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 366 labels, the pair of policy outputs for 12 and the pair of scores for 12. The gain changed for 0 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

Earlier delivery changes 366 observation records at capacity two. Twelve labels change their arm scores, with the same change in each arm. In every cell, enumerating 16,384 weather, class and photometry paths gives zero probability of different policy records. This tie is structural within the tested laws. Integer release times admit only the two endpoints.

## Prevalence error avoided

Can broader faint follow-up compensate for class-dependent detection?

The proposal `weighted_fraction` competes with `spectroscopic_fraction`. Gain is measured in squared prevalence error per survey field. The two gain columns vary `rapid_efficiency`.

| Faint follow | Original 0.5, gain (SE) | Alternate 0.7, gain (SE) |
| --- | --- | --- |
| 0.07 | 0.0064124 (0.00091717) | 0.0041894 (0.0007269) |
| 0.1375 | 0.012677 (0.00059147) | 0.0081121 (0.0004628) |
| 0.205 | 0.013035 (0.00049805) | 0.0078875 (0.00039719) |
| 0.2725 | 0.012891 (0.0004216) | 0.0072409 (0.00033831) |
| 0.34 | 0.01227 (0.0004028) | 0.0063782 (0.00031619) |

The original endpoint change was 0.0058579 (0.00084018). The alternative change was 0.0021888 (0.00065719). Their paired interaction was **-0.0036691 (0.00058523)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 512 and the pair of scores for 512. The gain changed for 512 labels. The winning policy switched strictly for 84. A policy output can include a probability even when the terminal action stays the same.

The gain from weighting peaks inside the sampled grid in both efficiency settings. Bringing more faint objects into follow-up improves access but also changes the composition of the selected sample. The peak shifts from 0.205 to 0.1375 on this grid. These sampled maxima do not estimate an optimal survey policy.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 7 | 301 |
| Stress | 0 | 130 |
| Restored | 0 | 383 |

In the first mechanism setting, deleting six selected pairs reduces the baseline’s lead to about 1.1e−19 per remaining pair. Exact arithmetic on the stored binary values requires a seventh omission to erase it. The survey estimator’s mechanism advantage survives any 300 omissions. These counts describe the recorded sample and distinguish numerical residue from a meaningful performance margin.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## A useful spectrum for an object can be a poor sample of the sky

A classification program can direct spectroscopy to objects whose labels are especially informative [@astudillo2020]. A prevalence survey needs to account for the objects that such a rule rarely selects. The distinction appears sharply here. The stressed queue supplied no paired separation between the schedulers, while a sampling correction reduced error in the estimated class fraction. The queue result places no restriction on the size of the survey bias.

Two explanations for the scheduling ties are worth separating. A deadline can leave only one feasible continuation, or several continuations can survive while all available reports favor the same one. In a future replay, log the feasible actions immediately before each decision and the time at which each exposure became informative. Freeze a set of nights before tuning the policy. Count branches where an alternative action was feasible and a different observation could have changed its ranking. Earlier reports should matter principally in those branches.

For prevalence, reserve a small probability sample for spectroscopy across brightness strata and record both targeting and successful classification. A targeted object with an unusable spectrum creates a second selection stage. Compare the weighted survey estimate with the reserved sample on held-out fields, reporting the largest weights and field-to-field variability. The inclusion argument requires positive probabilities [@horvitz1952]. A stratum with no chance of classification calls for bounds or a narrower target population. Persistent bias among well-covered strata would challenge the assumed selection model.
