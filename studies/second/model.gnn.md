# Transient prevalence under spectroscopic selection

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Transient prevalence under spectroscopic selection

## ModelAnnotation
Can calibrated follow-up propensities recover the rapid-transient population fraction? Inverse inclusion weights correct dependence of spectroscopic follow-up on class and brightness. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
population_classes[1,type=float]
spectroscopic_sample[1,type=float]
prevalence_estimate[1,type=float]
outcome[1,type=float]

## Connections
population_classes>spectroscopic_sample
spectroscopic_sample>prevalence_estimate
prevalence_estimate>outcome
population_classes>outcome

## InitialParameterization
population=160
prevalence=0.22
rapid_bright=0.3
slow_bright=0.64
faint_follow=0.34
bright_follow=0.82
rapid_efficiency=0.7

## Equations
spectroscopic_sample=observe(population_classes)
prevalence_estimate=decide(spectroscopic_sample)
outcome=score(population_classes,prevalence_estimate)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
population_classes=HiddenState
spectroscopic_sample=Observation
prevalence_estimate=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
