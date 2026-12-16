# Optional sensing for Time-domain astronomy / two-step observation control

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
06-transients optional sensing

## ModelAnnotation
The binary state distinguishes rapid from slow fading across two scheduled exposures. The observing model must also contend with visibility, multiple targets and lost opportunities.
The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant.
State order matches reference.gnn.md. Read choices are skip or buy. Each sensor law is conditional on the corresponding hidden state. The fixed comparator must decide both purchases before any observations.

## StateSpaceBlock
state[2,type=float]
belief[2,type=float]
sensor[2,2,2,type=float]
transition[2,2,type=float]
read[2,type=int]
signal[2,type=int]
fee[2,type=float]
risk[1,type=float]

## Connections
state>sensor
read>sensor
sensor>signal
signal>belief
belief>transition
transition>state
fee>risk
belief>risk
risk>read

## InitialParameterization
prior_yes=0.2
early_cost=0.05
late_cost=0.05
outcomes=2

## Equations
observed_posterior=normalize(belief*likelihood)
predictive_belief=transition*observed_posterior
conditional_risk=minimum(skip_entropy,late_cost+expected_terminal_entropy)
initial_risk=minimum_over_early_choice(early_fee+expected_conditional_risk)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=2

## Footer
The observation laws come from the linked v1 reference. scripts/acquisition.py implements backward induction and exhaustive latent trajectory enumeration. Each cost scale multiplies both fees. No domain outcomes are used in fitting.
