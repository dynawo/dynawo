<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Real-time simulation

In an interactive simulation, Dynaωo exchanges with other programs while it runs: it publishes its results,
and receives actions that change the models. The time of the simulation can follow the real time.

![Real-time simulation: coupling periods, end-of-period cycle and messages](../images/real_time.jpeg)

## Coupling time step

The simulation is divided into periods of fixed length, the coupling time step. The solver never goes past
the end of the current period (see [Solver interface](../solvers/01_solver_interface.md)). At the end of
each period:

1. the results of the period are published: last values of the curves, events of the timeline,
   constraints;
2. a dump of the state is published if one was requested (see [Dump and restore](04_dump_restore.md));
3. the simulation waits for the clock;
4. the actions received during the period are applied;
5. the next period starts.

Without coupling time step, the results are only published at the end.

## Clock

| Clock | The next period starts |
|---|---|
| internal | when the real time catches up with the time of the simulation, optionally accelerated by a speed-up factor |
| external | when a step message is received from another program |

## Messages

The simulation receives messages from other programs at any time:

| Message | Effect | Taken into account |
|---|---|---|
| action | changes the values of parameters of a model | at the end of the current period |
| step | starts the next period (external clock) | when the simulation waits for the clock |
| stop | ends the simulation | after the current time step |
| dump | requests a dump of the state | at the end of the current period |

## Actions

An action changes parameters of a model, for example the setpoint of a generator.
The new values replace all the other values of these parameters (see
[Parameters](../models/05_parameters.md#where-values-come-from)), and the model updates the values that
depend on them.

The actions are stored until the end of the period, then applied all together. If two actions target the
same model during one period, only the last one is kept, with a warning; the actions on the network model
are merged instead.

## Outputs

The curves are not stored over time: only their last values are kept and published at each period. A curve
with the computation time of each period is added. The timeline is cleared after each publication, and only
the constraints that appeared since the previous period are published.

The messages are exchanged with ZeroMQ, when Dynaωo is built with it.
