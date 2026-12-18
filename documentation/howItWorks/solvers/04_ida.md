<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# IDA

The IDA solver uses the IDA library of [SUNDIALS](https://computing.llnl.gov/projects/sundials). It is a
variable time step and variable order solver, suited to simulations where the time step must follow fast
dynamics: electromechanical transients, short-circuits...

## Time integration

IDA uses backward differentiation formulas (BDF), from order 1 to the maximum order given by `order`. At
each step, it chooses the time step and the order so that the estimated local error stays within the
tolerances `relAccuracy` and `absAccuracy`. Only the differential variables are taken into account in this
error estimation.

Each step solves a nonlinear system with a Newton method. The Jacobian is the one given by the models
(see [Jacobian](../models/03_jacobian.md)), stored as a sparse matrix and factorized with the KLU sparse
linear solver. IDA reuses the factorized Jacobian over several steps and only asks for a new one when the
Newton method converges badly.

The time step stays between `minStep` and `maxStep`. The first step is `initStep`.

## Global initialization

IDA needs initial values where the residuals are zero, for both the variables and their derivatives. The
global initialization repeats the following sequence until the root functions are stable:

1. the algebraic variables are recomputed, the differential variables being fixed (algebraic restoration);
2. the derivatives of the differential variables are recomputed, the variables being fixed;
3. IDA computes its own consistent initial values from this point;
4. the root functions are evaluated: if some of them changed state, the discrete variables are updated
   (see [Events and modes](02_events_and_modes.md)) and the sequence starts again.

The simulation stops with an error if the root functions are still not stable after 10 iterations.

## Events

IDA evaluates the root functions during its steps and locates in time the change of state of a root
function. As the root functions only give a state, the location is done by reducing the interval in which
the change happens. The step then ends exactly at the time of the event.

With `activateTimeScaledURound`, the precision of this location is scaled with the current time, using
`timeScaledURoundPrecision` (by default the precision of the simulation).

After the event, the discrete variables are updated and the modes are evaluated (see
[Events and modes](02_events_and_modes.md)).

## Restart after a mode change

IDA relies on the history of the previous steps. After a mode change, this history is no longer valid:

1. if the mode change requires it, the algebraic variables then the derivatives are recomputed
(see [Restart after an event](02_events_and_modes.md#restart-after-an-event)), as long as the root functions change state;
2. IDA is restarted from the new point, at order 1 and with a small time step.

`AlgebraicRestorationReinitMode` chooses when IDA is restarted:

| Value | Restart of IDA |
|---|---|
| `ALWAYS` (default) | after every mode change |
| `ONLY_ON_ALGEBRAIC_RESTORATION` | only when an algebraic restoration was done |

## Difficulties

When IDA fails to do a step (the Newton method does not converge, or the error test keeps failing at the
minimum step), the simulation stops with an error, unless `activateAlternativeStrategiesOnDivergence` is
set. In that case:

1. on the first failure, an algebraic restoration is forced, with a Jacobian update at each Newton
   iteration, and IDA is restarted;
2. on a second failure, the minimum time step, the precision and the minimal acceptable step are divided
   by 100;
3. on a third failure, the simulation stops with an error.

The nominal values are restored once the time step is large again.

The simulation also stops when the time step stays below `minimalAcceptableStep` for more than
`maximumNumberSlowStepIncrease` consecutive steps.
