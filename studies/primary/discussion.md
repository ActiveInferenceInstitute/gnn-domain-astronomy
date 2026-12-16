## Contingent telescope scheduling with delayed releases

A follow-up queue can commit scarce exposures before it knows which measurements will return in time. We ask when the first observing choice changes if the telescope plans for those contingencies. A finite simulator contains two independent transient classes, one telescope, and four observing slots. The sources have separate classification deadlines. A paid exposure returns a binary photometric indicator in clear weather. Conditional on class, source, and slot, exposure errors are independent. In the stress setting, the photometric indicator becomes less discriminating with age. The weather process either retains its current state or redraws from the stationary clear fraction.

$$
\Pr(W_{t+1}=1\mid W_t=w)=\rho w+(1-\rho)\pi

$$

For a source with posterior class probability $q$, the terminal decision incurs the least expected loss among either classification and abstention, namely $\min(q,1-q,c_a)$ for abstention loss $c_a$. Both planners observe the current weather and condition on acquired measurements whose release clock has elapsed. The planner knows the release delay and drops options whose releases would miss a deadline. The rolling arm optimizes an open-loop schedule, executes its first choice, and recalculates at the next slot. The contingent arm evaluates decision branches for future weather and releases before selecting the current exposure. Both arms pay the same cost per exposure and obey the same cap.

The comparison uses matched classes, weather paths and potential measurements. A single-exposure development condition limits the use of contingent retries. The mechanism condition allows a second exposure. The stress condition increases weather persistence and release lag while tightening the early deadline. We expect the additional exposure to reveal more policy differences, while long lags and tight deadlines should narrow the set of actionable branches. The simulation estimates realized loss and posterior error under calibrated channels. For empirical validation, independently calibrate release delays and class-conditional photometry on earlier seasons, then evaluate fixed-cap policies against chronological logs from held-out objects and nights. Weather outages and failed releases must remain in the denominator. [@almualla2020]
