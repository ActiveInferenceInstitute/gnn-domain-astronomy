# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Does allowing just one exposure reveal a scheduling difference?

The proposal `contingent` competes with `rolling`. Gain is measured in classification, abstention and exposure loss per queue. The two columns vary `capacity`.

| `release_delay` | Original 2, gain (SE) | Alternative 1, gain (SE) |
| --- | --- | --- |
| 2 | 0 (0) | 0 (0) |
| 1 | 0 (0) | 0 (0) |

The original endpoint change was 0 (0). The alternative change was 0 (0). Their paired interaction was **0 (0)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 0 | 366 | 12 | 12 | 0 | 0 |

Earlier delivery changes 366 observation records at capacity two. Twelve labels change their arm scores, with the same change in each arm. In every cell, enumerating 16,384 weather, class and photometry paths gives zero probability of different policy records. This tie is structural within the tested laws. Integer release times admit only the two endpoints.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Can broader faint follow-up compensate for class-dependent detection?

The proposal `weighted_fraction` competes with `spectroscopic_fraction`. Gain is measured in squared prevalence error per survey field. The two columns vary `rapid_efficiency`.

| `faint_follow` | Original 0.5, gain (SE) | Alternative 0.7, gain (SE) |
| --- | --- | --- |
| 0.07 | 0.0064124 (0.00091717) | 0.0041894 (0.0007269) |
| 0.1375 | 0.012677 (0.00059147) | 0.0081121 (0.0004628) |
| 0.205 | 0.013035 (0.00049805) | 0.0078875 (0.00039719) |
| 0.2725 | 0.012891 (0.0004216) | 0.0072409 (0.00033831) |
| 0.34 | 0.01227 (0.0004028) | 0.0063782 (0.00031619) |

The original endpoint change was 0.0058579 (0.00084018). The alternative change was 0.0021888 (0.00065719). Their paired interaction was **-0.0036691 (0.00058523)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 512 | 512 | 512 | 512 | 512 | 84 |

The gain from weighting peaks inside the sampled grid in both efficiency settings. Bringing more faint objects into follow-up improves access but also changes the composition of the selected sample. The peak shifts from 0.205 to 0.1375 on this grid. These sampled maxima do not estimate an optimal survey policy.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
