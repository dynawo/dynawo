<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Outputs

All the outputs are optional. Most of them are written at the end of the simulation, also when it fails
(see [How a simulation ends](02_simulation_loop.md#how-a-simulation-ends)).

## Curves

A curve is the evolution in time of a variable of a model: continuous, discrete or calculated variable.
A point is stored:

- at the requested period: at every time step, every given number of time steps, or every given time;
- at each event, whatever the period; on a mode change, a point is stored before and after the restart of
  the solver, so that discontinuities are visible.

The curves are kept in memory and written at the end of the simulation, except in HDF5 format, where
each point is written during the simulation.

## Final state values

Final state values are the values of variables at the end of the simulation. They are stored like curves,
but only the last point is written.

## Timeline

The timeline lists the events of the simulation, with their time and the model they come from:
disconnection of a component, activation of a limit, change of a tap, end of a timer...

Before writing, the timeline can optionally be filtered:

- events repeated in the same time step are kept only once;
- an event followed in the same time step by its opposite (for example the activation then the
  deactivation of a limit) is removed with it;
- only the events up to a given priority are kept.

## Constraints

A constraint is a limit reached by a component: current limit, voltage limit... Models add a constraint
when the limit is reached, and close it when the component is back within the limit. At the end of the
simulation, the constraints are filtered:

| Filter | Constraints kept |
|---|---|
| none | all |
| keep first | only the constraints still active at the end, with the first value seen |
| DynaFlow | all, including the closed ones, with the maximum and the final values |

## Final state of the network

The state of the network at the end of the simulation can be written in the input format of the network:
the values of the static model are updated from the dynamic models (see
[Static and dynamic link](../staticModels/04_static_dynamic_link.md)). The same export can be done at
intermediate times.

The list of the components lost during the simulation can also be written: it compares the connection
state of each component at the start and at the end of the simulation.

## Values of the models

For debugging, the values of all variables and parameters of each model can be written:

- after the local initialization, and after the global initialization (see
  [Initialization](../models/06_initialization.md));
- at the end of the simulation.

## Linearization

At a given time, the system linearized around the current point can be exported, for small-signal
analysis. The solver stops exactly at this time, and the following are written in a `linearization`
folder:

- the derivative of the residuals with respect to the variables, $\partial F / \partial y$;
- the derivative of the residuals with respect to the derivatives of the variables,
  $\partial F / \partial \dot{y}$;
- the name, model and type (differential or algebraic) of each variable;
- the type of each equation.

The matrices are written as lists of non-zero terms (see [Jacobian](../models/03_jacobian.md)). Around
the point, the system is then
$\frac{\partial F}{\partial y}\,\Delta y + \frac{\partial F}{\partial \dot{y}}\,\Delta \dot{y} = 0$,
from which the eigenvalues can be computed with an external tool.

## Logs and messages

The logs are split by topic (general, solver, network, modeler, compilation, parameters, variables,
equations), each with its own level of detail: debug, info, warning, error.

The messages of the logs, of the timeline, of the constraints and of the errors are not written in the
code: the code only uses keys. The text of each key is read in dictionaries, in the language of the
simulation. A key can take arguments, such as the name of a model or a value.
