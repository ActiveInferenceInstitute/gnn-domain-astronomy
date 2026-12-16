# Scheduling with delayed photometry

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Scheduling with delayed photometry

## ModelAnnotation
When do contingent and rolling schedules diverge under exposure caps and release deadlines? Contingent schedules anticipate future weather and released measurements before they arrive. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
source_classes[1,type=float]
released_photometry[1,type=float]
exposure_schedule[1,type=float]
outcome[1,type=float]

## Connections
source_classes>released_photometry
released_photometry>exposure_schedule
exposure_schedule>outcome
source_classes>outcome

## InitialParameterization
capacity=2
release_delay=1
early_deadline=3
clear_rate=0.6
weather_persistence=0.3
accuracy=0.82
early_decay=0.0
late_decay=0.0
exposure_cost=0.035
abstention=0.25

## Equations
released_photometry=observe(source_classes)
exposure_schedule=decide(released_photometry)
outcome=score(source_classes,exposure_schedule)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
source_classes=HiddenState
released_photometry=Observation
exposure_schedule=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
