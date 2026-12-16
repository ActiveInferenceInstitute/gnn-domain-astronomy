# Methods

## Source and acquisition model

Two sources have independent priors on rapid or slow fading, two phases, two amplitudes and two color offsets. The Cartesian grid contains 16 latent states per source. Given class $k$, phase $\phi$, amplitude $a$ and color $c$, the two band means are $a\exp[-\gamma_k(t+\phi+0.35i)](1\pm(\delta_k+c))$ for target $i$. The decline rates are 0.62 and 0.14 per window. A Gaussian channel with standard deviation 0.14 is binned by band-specific detection and separation thresholds. Integration below the lower threshold is the censored likelihood, and two bins retain detected flux information.

A single latent weather state is shared by both targets. On each step it remains unchanged with probability $\rho$ and otherwise refreshes from a clear prior $\pi$. The scheduler uses $\pi=0.73$ and $\rho=0.58$ throughout. In held-out worlds those quantities are 0.65 and 0.80, with greater weight on phase offset one and low amplitudes. The generating weather path is shared across policies. A visited source produces a weather outage or clear photometry. An idle window changes only the weather predictive belief. A record from window $t$ is released before decisions in window $t+1$.

$$
q_{t+1}=\rho q_t^+ +(1-\rho)\pi,\qquad
p_i^+(\theta)=
\frac{p_i^-(\theta)K_{t,b}(y\mid\theta)}
{\sum_{\theta'}p_i^-(\theta')K_{t,b}(y\mid\theta')}.
$$ {#eq:transient-release-filter}

Here $q_t^+$ is one after any clear measurement, zero after an outage, and the weather forecast itself after an idle window. The source update occurs only on a released clear record. Other sources retain their current class and nuisance beliefs.

## Deadlines and policy families

::: {#def:decision-window .definition title="Latest scored observing window"}
A source's decision window is the last clock at which the scheduler can incorporate a released observation before issuing its class or abstention.
:::

Under [@def:decision-window], sources close at windows 2 and 4. There are four exposure windows indexed 0 through 3, and an exposure is feasible only if its release can meet the source deadline. At most one source-band pair fits per window and each world allows two exposures costing 0.025 loss units apiece. A deadline decision has realized loss one for error, zero for a correct label, and 0.32 for abstention. The posterior Bayes risk $R_i$ is the lower of 0.32 and one minus the largest class probability.

$$
V_t(b,q,r)=\sum_{i:d_i=t}R_i(b_i)
  +\min_{a\in\mathcal A_t(r)}
       \left[c(a)+\mathbb E_{o\mid b,q,a}\big[V_{t+1}(b',q',r-c_r(a))\big]\right].
$$ {#eq:transient-deadline-recursion}

The fixed rule commits the lowest-risk action sequence at the start. The myopic rule minimizes the immediate expected Bayes risk for open sources plus one exposure charge. The rolling rule reoptimizes an action sequence after each release. The contingent rule solves [@eq:transient-deadline-recursion], allowing future choices to vary by every reachable released outcome. Mean score adds both deadline losses and exposure fees. Recovery is mean class log loss across both sources, including abstentions. Each paired standard error uses variation at the whole-world level across 64 development and 128 held-out worlds.

## Retry under shared weather

::: {#prop:transient-conditional-retry .proposition title="Clear probability after an outage"}
At a positive-probability first outage, the next visit is clear with probability $(1-\rho)\pi$. If the retry and fallback differ only when the next visit is clear, their conditional value difference is $(1-\rho)\pi$ times their clear-branch difference. Choosing the better feasible continuation cannot lower that conditional value.
:::

For [@prop:transient-conditional-retry], the shared-shock law formalized in the domain Lean file gives the normalized clear probability after an outage. The file also proves nonnegative conditional option value when the fallback remains available. If the first visit failed, a repeat can succeed only when the weather refreshes and the new draw is clear.

## Earlier fixed-template experiment


::: {#prop:outage-retry-information .proposition title="Retry advantage under a shared outage"}
The two fixed branch rules differ in their information only when the first visit fails and the second is clear. At unchanged marginal failure probability, their contrast is the independent-failure contrast multiplied by $1-\rho$.
:::

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
