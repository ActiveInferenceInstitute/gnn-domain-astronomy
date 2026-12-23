# Methods

## Design at a glance

| Design element | Study I: scheduling with delayed photometry | Study II: prevalence under spectroscopic selection |
|:---|:---|:---|
| Question | When do contingent and rolling schedules diverge under exposure caps and release deadlines? | Can calibrated follow-up propensities recover the rapid-transient population fraction? |
| Unit of analysis | One synthetic world: a queue of two fading sources and four observing windows | One synthetic survey field of 160 detected transients |
| Arms and comparator | Rolling replanning (comparator) versus fully contingent planning (proposal); fixed and myopic rules also evaluated in the earlier queue study | Raw spectroscopic fraction (comparator) versus inverse-inclusion weighted fraction (proposal) |
| Information boundary | Public weather and photometry released before each decision; the planner knows the release delay and drops actions whose release misses a deadline | Released spectroscopic labels by class and brightness stratum plus the calibrated inclusion probabilities; hidden classes and unobserved objects remain hidden |
| Primary outcome | Classification, abstention and exposure loss per queue (lower is better) | Squared prevalence error per survey field (lower is better) |
| Secondary and recovery outcomes | Mean absolute posterior error at the two classification deadlines; stress-minus-mechanism shift; single-factor restoration | Absolute error against the realized full-field rapid fraction; stress-minus-mechanism shift; single-factor restoration |
| Pairing and uncertainty | Same world label, classes, weather path and potential readings across arms within a setting; labels reused across settings; one paired difference per world; sample standard error of within-world differences | Same field label, realized objects and released spectra across arms within a setting; labels reused across settings; one paired difference per field; sample standard error of within-world differences |
| Sample sizes | 64 development, 128 earlier held-out, 512 independent-validation and 512 prospective fresh labels per study | 64 development, 128 earlier held-out, 512 independent-validation and 512 prospective fresh labels per study |
| Mechanism and stress laws | Mechanism: capacity 2, release delay 1, early deadline 3, late deadline 4, clear rate 0.60, persistence 0.30, accuracy 0.82, fee 0.035, abstention 0.25. Stress: clear rate 0.62, persistence 0.85, release delay 2, early deadline 2, early decay 0.14, late decay 0.06 | Mechanism: prevalence 0.22, bright follow 0.82, faint follow 0.34, rapid efficiency 0.70, rapid bright 0.30, slow bright 0.64. Stress: faint follow 0.07, rapid efficiency 0.50 |
| Single-factor restoration | Release delay restored from stress 2 to mechanism 1 | Faint-source follow-up restored from stress 0.07 to mechanism 0.34 |
| Key limitations | Two sources, binary symmetric channel, fixed costs and no class-dependent censoring | Calibrated selection assumed known and independent; noiseless class labels; finite-field ratio bias |

: Design at a glance for the two paired synthetic studies. {#tbl:design-glance}

Values in [@tbl:design-glance] come from `studies/primary/design.json`, `studies/second/design.json` and the two registered protocol records. The two studies share a paired design but not a unit, score or generator. [@fig:protocol] shows the action timing, information boundaries and estimator paths; the remainder of this chapter specifies each layer of the evidence record.

![Design of the two paired synthetic studies. Left: four-window scheduling queue with two source deadlines, Markov weather, delayed photometry release, exposure cap 2, fee 0.035 and abstention loss 0.25; mechanism and stress values come from the design record. Right: two-class, two-brightness survey field with calibrated inclusion probabilities and competing raw-fraction and inverse-inclusion estimators. Both studies pair policies on the same world and reuse one label across settings.](figures/protocol.png){#fig:protocol width=96% fig-alt="Two-panel design schematic. Study I: four observing windows with release delay 1 mechanism / 2 stress, early deadline 3 / 2, late deadline 4, weather clear 0.60 / 0.62, persistence 0.30 / 0.85, capacity 2, fee 0.035, abstention 0.25. Study II: field of 160 objects, generating rapid prevalence 0.22, bright follow 0.82, faint follow 0.34 / 0.07, rapid efficiency 0.70 / 0.50; raw spectroscopic fraction compared with inverse-inclusion weighted fraction, fallback 0.5."}

## Evidence layers and study map

Five layers coexist in this paper and must not be pooled. Each has its own ledger, sample size and scientific role:

| Layer | Committed records | Sample and implementation | Role in the paper |
|:---|:---|:---|:---|
| Fixed-template pilot and linked controls | `evidence/pilot.json`, `evidence/robustness.json`, `evidence/extension.json`, `evidence/domain-check.json` | 10 matched worlds × 3 sources, 15-minute budget, 4 policies; 16 extension conditions; 5 outage laws | Frontmatter plates [@fig:panel1]–[@fig:panel4]; influence check [@fig:panel5]; deadline extension [@fig:panel6]; retry sensitivity [@fig:retry] |
| Earlier generative queue study | `evidence/generative.json`, `evidence/primary.json`, `evidence/second.json` | 64 development and 128 held-out labels per paired study, evaluated under mechanism and stress; the earlier queue study also compares fixed, myopic, rolling and contingent schedulers and raw and weighted prevalence estimators | Paired estimates and held-out ranking [@fig:panel7]; negative development result for weighting |
| Independent validation | `evidence/validation-primary.json`, `evidence/validation-second.json`, `evidence/validation-summary.json`, diagnostics ledgers | 512 fresh paired worlds per study from a second generator and evaluator; exact enumeration of 16,384 histories for Study I | Independent check of direction, magnitude and structural ties [@fig:paired] |
| Prospective public replication | `evidence/public-primary.json`, `evidence/public-second.json`, `evidence/public-summary.json`, `evidence/inference.json`, `evidence/jax-primary.json`, `evidence/jax-second.json` | 512 fresh labels per study drawn after protocol registration; mechanism, stress and restored settings sharing labels; JAX and RxInfer numerical checks | Preregistered primary and secondary estimates; posterior predictive win probabilities |
| Exploratory sensitivity | `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json` | 512 reused labels per study; two-factor grids and exact deletion bounds | Post hoc sensitivity [@fig:sensitivity], recovery trade-off and influence bounds; no new replication |

: Evidence layers and their separate roles. {#tbl:evidence-layers}

The layers in [@tbl:evidence-layers] are never pooled in the analysis; comparisons between them are interpreted as different generators or samples.

## Source, weather and observation model

### Earlier generative queue model

Two sources have independent priors on rapid or slow fading, two phases, two amplitudes and two color offsets. The Cartesian grid contains 16 latent states per source. Given class $k$, phase $\phi$, amplitude $a$ and color $c$, the two band means are $a\exp[-\gamma_k(t+\phi+0.35i)](1\pm(\delta_k+c))$ for target $i$. The decline rates are 0.62 and 0.14 per window. A Gaussian channel with standard deviation 0.14 is binned by band-specific detection and separation thresholds. Integration below the lower threshold is the censored likelihood, and two bins retain detected flux information.

A single latent weather state is shared by both targets. On each step it remains unchanged with probability $\rho$ and otherwise refreshes from a clear prior $\pi$. The earlier generative study uses $\pi=0.73$ and $\rho=0.58$; held-out worlds use 0.65 and 0.80 with greater weight on phase offset one and low amplitudes. The transition law is

$$
\Pr(W_{t+1}=1\mid W_t=w)=\rho w+(1-\rho)\pi.
$$ {#eq:weather-transition}

The generating weather path is shared across policies. A visited source produces a weather outage or clear photometry. An idle window changes only the weather predictive belief. A record from window $t$ is released before decisions in window $t+1$. Combining the weather forecast and the source posterior update gives

$$
q_{t+1}=\rho q_t^+ +(1-\rho)\pi,\qquad
p_i^+(\theta)=
\frac{p_i^-(\theta)K_{t,b}(y\mid\theta)}
{\sum_{\theta'}p_i^-(\theta')K_{t,b}(y\mid\theta')}.
$$ {#eq:transient-release-filter}

Here $q_t^+$ is one after any clear measurement, zero after an outage, and the weather forecast itself after an idle window; [@eq:transient-release-filter] is the update used by both the earlier queue model and the paired scheduling study. The source update occurs only on a released clear record. Other sources retain their current class and nuisance beliefs. A no-exposure window and a pending exposure produce neither a flux likelihood nor a weather reading, whereas censored nondetections still constrain flux.

### Deadlines and policy families

::: {#def:decision-window .definition title="Latest scored observing window"}
A source's decision window is the last clock at which the scheduler can incorporate a released observation before issuing its class or abstention.
:::

Under [@def:decision-window], the earlier generative queue closes sources at windows 2 and 4. There are four exposure windows indexed 0 through 3, and an exposure is feasible only if its release can meet the source deadline. At most one source-band pair fits per window and each world allows two exposures costing 0.025 loss units apiece. A deadline decision has realized loss one for error, zero for a correct label, and 0.32 for abstention. The posterior Bayes risk $R_i$ is the lower of 0.32 and one minus the largest class probability. For an open queue, the contingent value satisfies the finite recursion

$$
V_t(b,q,r)=\sum_{i:d_i=t}R_i(b_i)
  +\min_{a\in\mathcal A_t(r)}
       \left[c(a)+\mathbb E_{o\mid b,q,a}\big[V_{t+1}(b',q',r-c_r(a))\big]\right].
$$ {#eq:transient-deadline-recursion}

The fixed rule commits the lowest-risk action sequence at the start. The myopic rule minimizes the immediate expected Bayes risk for open sources plus one exposure charge. The rolling rule reoptimizes an open-loop action sequence after each release. The contingent rule solves [@eq:transient-deadline-recursion], allowing future choices to vary by every reachable released outcome. Mean score adds both deadline losses and exposure fees. Recovery is mean class log loss across both sources, including abstentions. Each paired standard error uses variation at the whole-world level across 64 development and 128 held-out worlds.

### Shared weather and the value of a retry

::: {#prop:transient-conditional-retry .proposition title="Clear probability after an outage"}
At a positive-probability first outage, the next visit is clear with probability $(1-\rho)\pi$. If the retry and fallback differ only when the next visit is clear, their conditional value difference is $(1-\rho)\pi$ times their clear-branch difference. Choosing the better feasible continuation cannot lower that conditional value.
:::

For [@prop:transient-conditional-retry], the shared-shock law formalized in `formal/Domain.lean` gives the normalized clear probability after an outage. The file also proves nonnegative conditional option value when the fallback remains available. If the first visit failed, a repeat can succeed only when the weather refreshes and the new draw is clear. The same file isolates the fixed-branch contrast:

::: {#prop:outage-retry-information .proposition title="Retry advantage under a shared outage"}
The two fixed branch rules differ in their information only when the first visit fails and the second is clear. At unchanged marginal failure probability, their contrast is the independent-failure contrast multiplied by $1-\rho$.
:::

[@prop:outage-retry-information] is checked by the rational-arithmetic outage experiment in `evidence/domain-check.json`: at a 15% marginal failure probability and eight exposure minutes, the class-information gain of retrying after failure falls from 0.022039 nats with independent outages to zero with a fully shared outage, while conditional clear probability after an outage declines monotonically. The balance is a conditional statement about two fixed branch rules, not evidence that an operational retry schedule improves survey yield.

::: {#ex:retry-microcase .example title="Retry value in the admissible-weather microcase"}
Take persistence $\rho=3/5$ and clear frequency $\pi=3/4$, the independent microcase parameters in `scripts/generative.py` whose outputs (`clear_after_outage`, `retry_value`) are recorded in `evidence/generative.json`. Following an outage, the next visit is clear only on refresh, so the conditional clear probability is $(1-\rho)\pi=(2/5)(3/4)=3/10$. If the clear branch is worth $0.50$ under retry and $0.20$ under the fallback, the conditional retry value is $(3/10)(0.50-0.20)=0.09$.
:::

[@ex:retry-microcase] records the independent threshold calculation (`clear_after_outage` 0.3 and `retry_value` 0.09 in `evidence/generative.json`). A value for the single retry branch and equality of two complete scheduling policies can both hold because the former fixes the rest of the decision pattern while the latter reoptimizes every branch.

### Paired Study I: finite delayed-photometry queue

The paired scheduling study uses a finite simulator with two binary transient classes drawn independently per source, one telescope, four observing slots and two sources with separate classification deadlines. A paid exposure returns a binary photometric indicator in clear weather. Conditional on class, source and slot, exposure errors are independent; the channel accuracy is 0.82 under the mechanism law and under stress moves toward chance as $0.5+0.32(1-0.14)^t$ for the early source and $0.5+0.32(1-0.06)^t$ for the late source, where $t$ is the observing slot. The weather process follows [@eq:weather-transition] with clear rate 0.60 and persistence 0.30 under mechanism, and clear rate 0.62 and persistence 0.85 under stress. Release delay is one slot under mechanism and two slots under stress; the early deadline is 3 under mechanism and 2 under stress, while the late deadline remains 4. Each arm pays exposure fee 0.035 and abstention loss 0.25 and shares an exposure cap of 2.

For a source with posterior class probability $q$, the terminal decision incurs the least expected loss among classification and abstention, namely $\min(q,1-q,c_a)$ for abstention loss $c_a$. Both planners observe current weather and condition only on acquired measurements whose release clock has elapsed; the planner knows the release delay and drops options whose releases would miss a deadline. The rolling arm optimizes an open-loop schedule, executes its first choice and recalculates at the next slot. The contingent arm evaluates decision branches for future weather and releases before selecting the current exposure. Matched worlds share classes, weather paths and potential measurements. Development uses capacity 1; mechanism uses capacity 2; stress adds persistent cloud, a two-slot release lag, channel decay and the tighter early deadline. These factors are read directly from `studies/primary/design.json` and described by [@fig:protocol].

::: {#prop:eligibility-monotonicity .proposition title="Shorter release lags preserve eligibility"}
If an exposure taken at slot $t$ with release lag $L_{\mathrm{long}}$ satisfies $t+L_{\mathrm{long}}\le d$ for a source deadline $d$, and $L_{\mathrm{short}}\le L_{\mathrm{long}}$, then $t+L_{\mathrm{short}}\le d$. Restoring a shorter release lag therefore weakly expands the feasible action set.
:::

[@prop:eligibility-monotonicity] is the Lean theorem `shorter_release_preserves_eligibility` in `formal/Paired.lean`. It bounds what a single-factor restoration of `release_delay` can change: the stress comparison can only gain weakly feasible actions, never lose them. It does not assert that the expanded set changes the optimal action, which is an empirical question answered by the restoration sample in the next chapter.

## Study II: prevalence under spectroscopic selection

Spectroscopic samples support class labels for a subset of a survey's detections. Their class proportions can differ from those of the detected population when follow-up favors bright sources and classification completeness varies by type. The paired prevalence study asks whether external calibration of both selection factors recovers the rapid-transient fraction in a new field. The target is the rapid fraction of the detected-transient population, a population quantity distinct from class-probability scoring in the PLAsTiCC challenge [@malz2019]. To make the target explicit:

::: {#def:prevalence-estimand .definition title="Prevalence target and inverse-inclusion estimator"}
Let $N_{kb}$ be the number of released spectroscopic labels in class $k\in\{0,1\}$ (1 = rapid) and brightness stratum $b\in\{0,1\}$ (1 = bright), and let $\pi_{kb}\in(0,1]$ be the calibrated inclusion probability for that cell. The generating prevalence $\theta$ is the rapid-source probability used to draw each field's 160 detected objects, while the realized field fraction $F$ is the realized rapid fraction among those 160 objects. The inverse-inclusion estimator is
$$
\widehat\theta =
\frac{\sum_b N_{1b}/\pi_{1b}}
     {\sum_{k,b} N_{kb}/\pi_{kb}},
$$ {#eq:prevalence-estimator}
with the shared fallback $\widehat\theta=0.5$ when $\sum_{kb}N_{kb}=0$. The comparator replaces each $\pi_{kb}$ by one, returning the raw spectroscopic fraction.
:::

[@def:prevalence-estimand] fixes the two distinct targets used in the paper: the primary score is squared error $(\widehat\theta-\theta)^2$ against the generating prevalence, while the recovery diagnostic is absolute error against the realized field fraction $F$. Both arms see the same counts $(N_{kb})$ and use the same fallback. Because the field populations fluctuate around $\theta$, the two criteria can rank estimates differently. The inclusion model and positive-support requirement are formalized next.

::: {#prop:inverse-inclusion-recovery .proposition title="Inverse-inclusion cell-mass recovery"}
For a cell with population mass $m$ and calibrated inclusion probability $0<\pi\le 1$, if each object enters the released spectroscopic sample independently with probability $\pi$, then the expected inverse-weight total equals the population mass:
$$
\mathbb E\!\left[\sum_{\text{selected in cell}}\frac{1}{\pi}\right]=m.
$$ {#eq:inverse-inclusion-expectation}
[@eq:inverse-inclusion-expectation] states the cell-mass identity. Equivalently, $m\pi/\pi=m$ for every positive $\pi$. The ratio estimator [@eq:prevalence-estimator] divides two such random totals, so cell-mass recovery does not by itself remove finite-sample bias or guarantee nominal interval coverage.
:::

[@prop:inverse-inclusion-recovery] corresponds to `expected_inverse_completeness` in `formal/Paired.lean`; the independent Horvitz–Thompson logic explains why unequal inclusion probabilities enter *separately* for rapid and overall counts before division [@horvitz1952]. Positivity is load-bearing: a stratum with zero selection probability cannot be recovered by weighting and calls for bounds or a narrower target population. A rare class with large weights can also be absent from the spectroscopic sample, making an estimated variance misleadingly small.

::: {#prop:squared-error-boundary .proposition title="Ranking boundary for prevalence estimates"}
For two ordered estimates $a<b$ and a target $t$, squared error ranks the larger estimate first exactly when the target lies above their midpoint: $(b-t)^2<(a-t)^2$ if and only if $a+b<2t$. The same threshold holds for absolute error against a realized field fraction: $|b-t|<|a-t|$ if and only if $a+b<2t$. Consequently the generating-prevalence and realized-field criteria rank two estimates differently whenever $\theta$ and $F$ fall on opposite sides of $(a+b)/2$.
:::

::: {#ex:field-versus-population .example title="A field criterion and a population criterion disagree"}
Take estimates $a=0.20$ and $b=0.30$, generating prevalence $\theta=0.22$ and realized field fraction $F=0.30$, the boundary case checked by `second_population`, `second_field` and `second_reversal` in `formal/Integrated.lean`. Against $\theta$, the smaller estimate wins: $(0.30-0.22)^2=0.0064>0.0004=(0.20-0.22)^2$. Against the realized field, the larger estimate wins: $|0.30-0.30|=0<0.1=|0.20-0.30|$. The proximal realized field is not the generating prevalence, so recovery scores and primary scores need not share a ranking.
:::

[@prop:squared-error-boundary] and [@ex:field-versus-population] clarify why the paper reports both squared error against $\theta$ and absolute error against $F$ rather than treating one as a proxy for the other.

The paired prevalence simulator generates rapid or slow classes and bright or faint strata conditional on each class. Each object independently enters the spectroscopic sample with calibrated inclusion probability $\pi_{kb}=\mathrm{follow}(b)\,\eta(k)$, where $\mathrm{follow}$ depends on brightness and $\eta(1)$ is the rapid-source efficiency ($\eta(0)=1$). Mechanism parameters are population 160, prevalence 0.22, bright follow 0.82, faint follow 0.34, rapid efficiency 0.70, rapid bright fraction 0.30 and slow bright fraction 0.64. Stress lowers faint follow to 0.07 and rapid efficiency to 0.50; development sets rapid efficiency to 1 and slow bright fraction to 0.30, making the selected fraction representative in expectation by equating brightness mixes and removing the class penalty. The policy sees only $(N_{kb})$, and the shared fallback 0.5 applies when no spectra are released. Inverse inclusion weights recover each population cell in expectation under positive calibrated inclusion; the ratio of those corrected totals can retain finite-sample bias and increasing variance in sparse fields. Both arms are paired on the same multinomial field draw, and the primary outcome is squared error against the generating prevalence. The design is summarized alongside Study I in [@fig:protocol].

## Independent simulation protocol

The validation protocol separates aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from realized decisions. The experiment shares model assumptions and policy definitions with the earlier study, but the generator and evaluator are independent implementations checked against rational enumeration where available.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across mechanism and stress conditions. The unit of uncertainty is the paired world. For $n$ paired labels we estimate the mean paired difference and its Monte Carlo variance by

$$
d_i=g_{i,S}-g_{i,M},\qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i,\qquad
\widehat{\mathrm{Var}}(\widehat{\Delta})=
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:paired-variance}

[@eq:paired-variance] is the estimator used throughout the validation and prospective tables: the reported standard error is $\sqrt{\widehat{\mathrm{Var}}(\widehat{\Delta})}$ and intervals in figures extend 1.96 standard errors either side of the mean. The estimator retains within-label dependence across settings; subtracting marginal standard errors across settings is invalid. Differences between settings can combine several changes to the world law, and sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.

Study I also admits exact finite calculation. Four class assignments, sixteen weather paths and 256 potential reading arrays give 16,384 histories per setting; summing probabilities as exact rational fractions checks unit mass and yields population losses for the implemented policies with their numerical tie rules. The paired-study validation sample uses 512 fresh labels per study from this independent generator. The earlier generative queue study predates this validation and reports separately; the prospective replication is newer still.

## Prospective replication and single-factor restoration

The prospective protocol was registered before any label was drawn. The public registration commit fixes both protocols, identifies the primary outcome (mean gain under stress), the comparator and proposal, the direction of improvement and the recovery endpoint. The 512 fresh labels per study were generated after that commitment; each label defines a matched comparison under mechanism, stress and a single-factor restored setting. A diagnostic run restores one factor of the stress model to its mechanism value and reuses that label, contributing no extra independent observation.

The primary estimate is the mean gain under stress, written $g_i(s)$ for signed gain on label $i$ in setting $s$. If $r$ restores a single factor of stress setting $s$, the paired restoration contrast and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:paired-restoration}

The contrast in [@eq:paired-restoration] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. For the magnitude comparison across mechanism and stress, each score difference is oriented so positive favors the proposal and the same seed label is kept across settings:

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:setting-shift}

Shift is the mean of the changes in [@eq:setting-shift] in each study's own score units. Its standard deviation is the posterior standard deviation of the mean under uniform simplex weights on the observed labels; it describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations. For posterior predictive win probabilities, a score improvement counts as a win; the chance of a decisive pair and the conditional chance of a win receive independent symmetric beta priors with shape parameter $0.5$ (sensitivity shape $1$). When every pair ties, the conditional win probability remains at its prior.

The public prospective analyses were also replayed with JAX [@jaxteam] for paired moments and predictive probabilities and with RxInfer [@bagaev2023] for independent factor fits. Both use the same outcome records. Agreement checks the computations; the simulation assumptions require separate validation. The registered implementation, draw and evidence files are listed in the final chapter and in `docs/registration.md`.

## Exploratory sensitivity and margin analysis

After examining registered outcomes we computed additional diagnostics on the same 512 public labels. They describe what happens inside the simulators and supply no independent replication. For two factors, let $g_i(a,b)$ be the oriented gain on label $i$ where the registered parameter moves from stressed value $a_0$ to restored value $a_1$ and a second parameter moves from $b_0$ to $b_1$. The per-label interaction is

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:two-factor-interaction}

[@eq:two-factor-interaction] has gain units; it is averaged over 512 labels with its paired standard error. A small interaction can coexist with different gains throughout the grid, and in a sequential simulation the same random stream can yield a different event sequence after the first parameter change. Grid maxima are sampled maxima, not optimal policies, and no multiplicity correction is applied.

To express how recovery would trade against primary score, let $g$ denote mean gain and $r$ the proposed policy's mean recovery loss minus the baseline's. A nonnegative weight $t$ converts recovery units into score units:

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recovery-tradeoff}

The equivalence in [@eq:recovery-tradeoff] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score; the weight measures an additional preference and needs separate justification before practical use.

For concentration of a strict lead, orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omit-bound}

Each term is at most its capped part plus its positive excess; sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label; zero denotes an initial tie, and if every pair favors one policy no such prefix exists. The bound in [@eq:omit-bound] holds regardless of the probability that a particular pair goes missing.

## Formal scope and decision boundaries

The Lean development states conditional identities and implications used in this paper. `formal/Domain.lean` proves `retry_information_contrast`, `fixed_marginals`, `changed_branch`, `clear_given_outage` and `nonnegative_retry_option`; `formal/Paired.lean` proves eligibility monotonicity and expected inverse-completeness recovery; `formal/PairedRisk.lean` proves net-contrast separation, exact decision thresholds, paired shift algebra, predictive simplex structure and the tied-prior result; `formal/Integrated.lean` proves the terminal classification boundary and the squared-error and absolute-error ranking boundaries; `formal/Validation.lean` proves last-usable-exposure and selection-recovery statements. For one target with equal prior odds and a timely symmetric reading, classifying from that reading beats abstention exactly when the reading error probability plus the exposure cost falls below the abstention loss, assuming a free exposure slot (`primary_terminal`, with `primary_break_even` checking the break-even arithmetic in `formal/Integrated.lean`). These statements are conditional reductions; the Lean theorems do not certify simulation accuracy, implementation fidelity or field validity.
