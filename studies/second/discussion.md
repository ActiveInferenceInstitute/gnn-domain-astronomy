## Estimating transient prevalence from selected spectra

Spectroscopic samples support class labels for a subset of a survey's detections. Their class proportions can differ from those of the detected population when follow-up favors bright sources and classification completeness varies by type. This simulation asks whether external calibration of both selection factors recovers the rapid-transient fraction in a new field. The target population is the field's detected transients. This population quantity serves a different scientific goal from class-probability scoring in the PLAsTiCC challenge [@malz2019]. The simulator generates rapid or slow classes and bright or faint strata conditional on each class. Each object independently enters the spectroscopic sample with a calibrated inclusion probability (pi_{kb}) for its class (k) and brightness stratum (b).

$$
\widehat\theta =
\frac{\sum_b N_{1b}/\pi_{1b}}
     {\sum_{k,b} N_{kb}/\pi_{kb}}

$$

The policy sees (N_{kb}), the counts with released spectroscopic labels. The weighted estimate divides each cell count by its inclusion probability before forming a fraction. The baseline computes the rapid fraction directly from the same spectra. Both use the same fixed fallback when a field yields zero spectra. The shared target is the generating prevalence under squared error, and the recovery diagnostic compares the estimate with the realized fraction in the complete simulated field.

The development law makes the selected fraction representative in expectation by equating the two brightness mixes and removing the class penalty. The mechanistic contrast introduces class-dependent brightness and lower rapid-source completeness. The stress condition reduces the probability of obtaining a faint spectrum to test whether sparse, high-weight observations offset the correction. Inverse inclusion weights recover each population cell in expectation under positive calibrated inclusion. The ratio of those corrected totals can retain finite-sample bias and increasing variance in sparse fields.

An empirical validation would estimate inclusion on a separate, probability-sampled follow-up subset, including failed targets, then freeze that calibration before comparing estimates on held-out survey fields. A small adjudicated sample of faint sources could directly test whether the extrapolation is supported at the lower completeness boundary. The simulation assumes exact class labels and independent selection after stratification.
