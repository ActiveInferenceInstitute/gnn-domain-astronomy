# Generative study and claim notes

The target is realized deadline decision loss plus exposure cost, paired by exogenous source parameters, weather path and potential photometry. All policies are frozen to the development source and weather law. The held-out law changes the source phase and amplitude mix, weather persistence and clear frequency. Neither latent classes nor unreleased photometry enters a policy.

## Independent microcase

Let a weather step retain the current state with probability 3/5 and otherwise refresh from a distribution with clear probability 3/4. Following a failed visit, clear is possible only on refresh. Compute `clear_after_outage` as (2/5)(3/4) = 3/10. If the second clear visit gains 1/2 under the alternative and 1/5 under the fallback, compute `retry_value` as (3/10)(1/2 − 1/5) = 9/100.

The proof calculates the normalized conditional clear probability under a shared-shock joint law. It also proves nonnegative value for a cost-matched retry option that preserves the fallback. Runtime evaluation is paired across full worlds and is allowed to reverse the assumed-model advantage under distribution shift or realized sampling variation.
