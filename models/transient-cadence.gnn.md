# Budgeted follow-up of fading sources

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Budgeted follow-up of fading sources

## ModelAnnotation
Three independent source states each combine a class and a phase at the start of the night. Each phase gives an integer age offset. Two photometric bands quantize a noisy flux into one censored interval and three detection intervals. A class-independent acquisition failure has no flux interval and consumes the same exposure minutes as any other selected outcome. Six consecutive windows each allow one observable exposure or waiting. The fixture specifies priors, band thresholds, fading templates, visibility intervals, window duration and an observing budget. After the last window the agent classifies all sources.

## StateSpaceBlock
kind[3,2,type=float]
phase[3,2,type=float]
flux[3,2,type=float]
visibility[3,6,type=int]
photometry[5,type=float]
window[1,type=int]
remaining[1,type=int]
action[1,type=int]
classification[3,2,type=float]

## Connections
kind>flux
phase>flux
window>flux
window>visibility
visibility>action
remaining>action
action>photometry
flux>photometry
action>remaining
photometry>classification

## InitialParameterization
source_count=3
band_count=2
class_count=2
phase_count=2
outcome_count=5
window_count=6
window_minutes=6
budget_minutes=15

## Equations
age[source,window] = window + phase[source]
flux[source,band] = scale[source]*amplitude[kind[source],band]*retention[kind[source]]^age[source,window]
photometry = interval_of_normal_flux_or_missing(action,flux)
remaining_next = remaining - exposure_minutes[action]
classification = posterior_class_marginal(photometry)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=6

## Footer
The deadline planner enumerates legal open-loop schedules and compares expected reduction in class entropy via finite photometry channels, then replans after a result arrives. Class and phase truth and unselected photometry are evaluator-only.
