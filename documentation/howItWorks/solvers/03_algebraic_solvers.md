<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Algebraic solvers

Every nonlinear system solved outside of the IDA steps is solved with a Newton method, using the KINSOL
library of [SUNDIALS](https://computing.llnl.gov/projects/sundials) and the KLU sparse linear solver.

## Uses

| Use | Unknowns | Equations | Fixed |
|---|---|---|---|
| algebraic restoration (global initialization, restart after an event) | algebraic variables | algebraic equations | time, differential variables |
| derivatives restoration (global initialization, restart after an event) | derivatives of the differential variables | differential equations | time, variables |
| step of a fixed time step solver (see [Fixed time step solvers](05_fixed_time_step.md)) | all variables | all equations | time |
| local initialization of a model (see [Initialization](../models/06_initialization.md)) | variables of the initialization model | equations of the initialization model | time |

For the restorations, the variables whose value comes from another model (external variables) are handled
as algebraic variables. The number of unknowns must be equal to the number of equations: if the nature of
the variables and equations does not give a square system, the simulation stops with an error.

## Newton method

Starting from the current values, the Newton method iterates until the residuals are small enough. The
residuals and the variables are scaled by their initial value when it is greater than 1, so that large
values do not hide small ones.

The Jacobian is factorized at the start of the resolution, then reused over several iterations: it is
only recomputed when the convergence is too slow, or after a given number of iterations. Recomputing it at
each iteration gives an exact Newton method, more robust but more expensive.

With `multipleStrategiesForAlgebraicRestoration`, a failed restoration is retried from the same starting
point with a line search, which limits the length of each Newton step. If the restoration still fails, the
simulation stops with an error.

Each use has its own settings: tolerances on the residuals and on the Newton step, maximum number of
iterations, maximum number of iterations without recomputing the Jacobian... The restorations after an
algebraic mode change, after a mode change with Jacobian update, and during the global initialization also
have separate settings.

## Local initialization of a model

The local initialization solves the initialization model of a single model, alone (see
[Initialization](../models/06_initialization.md)). The resolution is repeated as long as root functions of
the initialization model change state. A failure stops the simulation.

The network model also solves a small system at its initialization, to compute the currents in the
switches of node-breaker voltage levels. This resolution is limited to 5 iterations; a failure is only a
warning.
