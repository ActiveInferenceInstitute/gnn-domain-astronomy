# Results

## Deadline decisions under persistent weather

Held-out mean decision loss plus exposure cost is 0.44531 for the fixed schedule, 0.49156 for myopic acquisition, and 0.43938 for both rolling and contingent planning. Rolling and contingency select identical exposures and deadline decisions in all held-out worlds. The paired cost difference is zero with zero sample standard error, and the development sample also gives zero difference. Under the assumed model both policies have expected risk 0.34812. The equality concerns this action tree with two exposures, so sampling uncertainty alone does not explain the observed tie.

All four policies average two exposures per held-out world. Rolling and contingent planning average 0.875 abstentions per source pair, compared with 0.820 for the fixed rule and 0.672 for the myopic rule. Their lower cost relative to the myopic rule reflects the value of where and when exposures and abstentions occur at this loss scale. Mean held-out log loss per source is 0.44737 for rolling and contingent, 0.46780 for fixed, and 0.51999 for myopic. The paired scores and the raw weather and censoring counts come from each rule's matched world.

An independent conditional calculation takes clear frequency 0.75 and persistence 0.60. The next-clear probability after an outage is 0.30. Improving the clear-branch value from 0.20 to 0.50 has conditional value 0.09. This establishes a possible local gain, while the best complete rolling and contingent plans in the main cadence agree.

## Earlier controls

In the fixed-template pilot, the equal-spend deadline advantage changed sign after omitting one world. The plot retains that influence calculation for comparison with the whole-world evaluation above.


![The largest and smallest omission contrasts show that one world reverses the deadline advantage.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Loss difference (nats/source). All worlds −0.086, Omit world 1 −0.161, Omit world 7 0.066."}

The prior expected-information study varies the last viable window for a short-lived target. Additional opportunities can change the benefit of contingency under its information objective and photometry templates.


![Fully contingent minus rolling-plan expected class information. All sources have equal weight and the ceiling is 15 exposure minutes.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="expected nats. Window 0 0, Window 1 0, Window 2 0.0024903, Window 3 0.02459."}
