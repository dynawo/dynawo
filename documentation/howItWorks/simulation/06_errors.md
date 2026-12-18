<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Errors

This page explains how to find why a simulation failed. The ways a simulation can end, normally or not,
are listed in [How a simulation ends](02_simulation_loop.md#how-a-simulation-ends).

## Where to look

| Output | What it shows |
|---|---|
| main log | the error message, and the step of the simulation where it happened |
| solver log | for each time step: time, time step, number of Newton iterations, events |
| timeline | the events before the failure: disconnections, limits, timers... |
| curves | the evolution of the variables up to the failure |

The outputs are written even when the simulation fails during the time loop, up to the failure. When it
fails during the model building or the initialization, only the logs are written.

The detailed logs are enabled by topic, at the debug level (see [Outputs](03_outputs.md#logs-and-messages)).

## Errors during the model building

These errors come from the description of the case:

- an unknown model, variable or connection point; for an unknown connection point, the logs list the
  connection points of the model, the closest names first;
- a connection that is not possible, for example between variables of different types (see
  [Connections](../models/04_connections.md));
- a missing parameter or parameter file (see [Parameters](../models/05_parameters.md#checks)).

| Message in the log | Cause |
|---|---|
| `element <name> not found in subModel <model> (type <type>)` | unknown variable or connection point in a connection |
| `connection between model <model1> variable( <var1> ) of type <type1> and model <model2> variable (<var2>) of type <type2> is impossible` | connection between variables of incompatible types |
| `missing connection for one/several external variable(s)` | a variable that must be connected is not |
| `an error happened during the load of the library <lib>` | unknown or not loadable model library |
| `static id  '<id>' does not exist in the iidm import` | `staticId` not found in the network |
| `parameters set <id> not found` | unknown parameter set in a `.par` file |
| `parameter <name> not found in set <id>` | parameter missing from its parameter set |
| `parameter <name> has no value` | parameter used by a model but given nowhere |
| `unable to find the parFile : <file> in the parDir : <dir>` | missing `.par` file |

## Errors during the initialization

**Local initialization.** The initialization model of a model did not converge: the message gives the
model. The values of its initialization model can be written in the outputs, and the parameters it
received in the parameters log. A wrong or missing parameter is the most frequent cause (see
[Initialization](../models/06_initialization.md)).

**Global initialization.** The solver did not find values where all the residuals are zero. Writing the
values after the local and after the global initialization, and comparing them, shows which models moved
the most: they are usually not consistent with the models they are connected to. The largest residuals of
each Newton iteration can be written in the solver log.

**Unstable root functions.** Root functions that keep changing state after the discrete variables are
updated stop the initialization after 10 iterations. The root functions that change state can be written in
the logs, with the model and the equation they come from.

| Message in the log | Cause |
|---|---|
| `error happened during the initialization of model <type> named <name>` | local initialization failed; the message before it gives the reason |
| `model's initialisation <model> :  Variables number <n> not equals to the equations number <m>` | initialization model without as many variables as equations |
| `KINSOL fails to solve the problem` | algebraic restoration failed (global initialization, or restart after an event) |
| `IDA fails to solve the equations` | IDA failed; the message before it gives the reason, such as `IDA_CONV_FAIL : ...` |
| `roots are unstable during the solve of the equation by the solver IDA` | unstable root functions (IDA) |
| `roots are unstable during the solve of the equation by the <solver>` | unstable root functions (SIM or TRAP) |
| `the number of algebraic/differential variables is different from the number of algebraic/differential equations in the simulated problem` | the nature of the variables and of the equations does not match |

## Errors during the time loop

**Divergence.** The solver fails to do a step, even with a small time step (see [IDA](../solvers/04_ida.md#difficulties) and
[Fixed time step solvers](../solvers/05_fixed_time_step.md#time-step)). The following logs help to find the model involved:

- the largest residuals at each Newton iteration, with the name of the equation;
- for IDA, the variables with the largest weighted error at each step;
- the largest derivatives, at the first step and after each mode change;
- the timeline and the curves just before the failure: a divergence often follows an event.

**Time step too small.** The time step stays below the minimal acceptable step for too many steps: the
simulation cannot progress. The causes are the same as for a divergence, often a fast oscillation of a
model.

**Unstable root functions or discrete variables.** A root function or a discrete variable keeps changing at
the same time (see [Events and modes](../solvers/02_events_and_modes.md)). The root functions that change
state can be written in the logs: a missing hysteresis or a threshold reached exactly at equilibrium are
frequent causes.

**Error raised by a model.** A model checks its values and stops the simulation when they are out of their
domain (`assert` in Modelica). The message gives the model and the check.

| Message in the log | Cause |
|---|---|
| `IDA fails to solve the equations` | divergence with IDA; the message before it gives the reason |
| `<solver> fails to converge while minimum step size is reached` | divergence with SIM or TRAP at the minimum time step |
| `<solver> fails to converge while the max number of try (<n>) is reached` | too many consecutive failures with SIM or TRAP |
| `KINSOL fails to solve the problem` | algebraic restoration failed after an event |
| `A numerical error occurs during the call of the function 'pow'` | divergence: the solver tried values for which a power has no finite result (zero raised to a negative exponent, or a negative number raised to a non-integer exponent) |
| `time step <= <step> s for more than <n> iterations` | time step too small |
| `roots are unstable during the solve of the equation by ...` | unstable root functions |
| `discrete events are unstable during the solve of the equation` | unstable discrete variables |
| `<model> : <message>` | error raised by a model (`assert`) |
| `one simulation's criteria is not respected` | a criterion is not respected |
| `simulation interrupted by external signal` | interruption signal |

A model that requests the end of the simulation (`terminate` in Modelica) writes
`simulation interrupted by model <model> : <message>` as a warning: it is not an error.

## Errors in the Jacobian

A wrong Jacobian makes the Newton method converge slowly or not at all, without any explicit error. In
debug builds, the Jacobian is checked at the initialization: a row or a column with only zeros, that is an
equation that depends on no variable or a variable that appears in no equation, stops the simulation with
the name of the equation or of the variable:

- `jacobian has zero column <index>: equation '<equation>' is ill-formed`;
- `jacobian has zero row <index>: variable '<variable>' is ill-formed`.

Modelica models have an exact Jacobian computed by automatic differentiation (see
[Jacobian](../models/03_jacobian.md)). For a C++ model, the Jacobian is written by hand and should be
checked in its unit tests, for example by comparing it with finite differences of the residuals.
