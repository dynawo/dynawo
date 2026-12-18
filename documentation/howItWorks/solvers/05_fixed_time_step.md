<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Fixed time step solvers

The SIM (simplified) and TRAP (trapezoidal) solvers use a large time step, reduced only when the
resolution fails. They are suited to long simulations where fast dynamics are not studied: voltage
stability, steady-state calculations...

## Time integration

At each step, from $t_n$ to $t_{n+1} = t_n + h$, the derivatives of the differential variables are written
as a function of the variables:

| Solver | Derivative at $t_{n+1}$ |
|---|---|
| SIM (backward Euler) | $\dot{y}_{n+1} = \dfrac{y_{n+1} - y_n}{h}$ |
| TRAP (trapezoidal rule) | $\dot{y}_{n+1} = \dfrac{2}{h}(y_{n+1} - y_n) - \dot{y}_n$ |

The residuals $F(t_{n+1}, y_{n+1}, \dot{y}_{n+1}, z) = 0$ then form a nonlinear system in $y_{n+1}$ only,
solved with a Newton method (see [Algebraic solvers](03_algebraic_solvers.md)).

The Newton method starts from the values of the previous step. With `order1Prediction`, SIM starts instead
from an extrapolation of the differential variables with their derivatives.

The Jacobian is not recomputed at each step. It is recomputed at the first step, after a failed step, after
a mode change with Jacobian update, and when the Newton method converges badly.

## Time step

The time step starts at `hMax`. Then:

- when the Newton method fails, the step is redone from the previous point with a time step multiplied by
  `kReduceStep`, without going below `hMin`;
- when it converges, the next time step is divided by `kReduceStep`, without going above `hMax`.

The simulation stops with an error when the Newton method fails with the time step `hMin`, or after
`maxNewtonTry` consecutive failures.

## Events

The root functions are evaluated at the end of each step. Their change of state is not located in time:
the event happens at the end of the step in which it is detected. The precision of the time of an event is
therefore the time step.

After the event, the discrete variables are updated and the modes are evaluated (see
[Events and modes](02_events_and_modes.md)). After a mode change with Jacobian update, the next step keeps
the same time step and recomputes the Jacobian.

## Restart after a mode change

These solvers do not keep a history of the previous steps: they do not need to be restarted. After a mode
change, the algebraic variables are recomputed if the mode change requires it (see
[Restart after an event](02_events_and_modes.md#restart-after-an-event)). With `order1Prediction`, the
derivatives are also recomputed. If the values before the restoration are already a solution, nothing
changes.

## Steady state

When the Newton method finds that the starting point is already a solution, the system is in a steady
state. With `skipNRIfInitialGuessOK` (default), the following steps keep the same values without solving
anything, until a discrete variable or a mode changes.

With `optimizeAlgebraicResidualsEvaluations` (default), after a step that converged without event, the
first evaluation of the residuals of the next step only computes the differential equations: the
algebraic residuals are already zero.

## Global initialization

The global initialization repeats the following sequence until the root functions are stable:

1. the algebraic variables are recomputed, the differential variables being fixed;
2. for TRAP, and for SIM with `order1Prediction`, the derivatives are recomputed;
3. the root functions are evaluated: if some of them changed state, the discrete variables are updated and
   the sequence starts again.

With `minimumModeChangeTypeForAlgebraicRestorationInit`, the sequence stops as soon as the mode change is
lower than the given type. The simulation stops with an error if the root functions are still not stable
after 10 iterations.
