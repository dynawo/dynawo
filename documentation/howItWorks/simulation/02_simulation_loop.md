<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Simulation loop

The simulation brings together the static description of the network, the models and the solver, and drives
them from the initial time to the end of the simulation.

![Simulation loop: steps of a simulation and iteration of the time loop](../images/simulation_loop.jpeg)

## Steps of a simulation

1. **Model building.**
   - The static description of the network is read (see [Static models](../staticModels/README.md)).
   - The dynamic models are read, and the Modelica models are compiled if needed (see
     [Modelica models](../models/09_modelica_models.md)).
   - All the models and their connections are assembled into a single system (see
     [Connections](../models/04_connections.md)), and the connections are checked.
   - The solver is created with its parameters.
2. **Loading of a dump**, when the simulation starts from the state of a previous simulation (see
   [Dump and restore](04_dump_restore.md)).
3. **Initialization**: local initialization of each model, then global initialization of the whole
   system by the solver (see [Initialization](../models/06_initialization.md)). The models check the
   consistency of their values after each step.
4. **Time loop**, described below, until the end of the simulation.
5. **End**: the outputs are written (see [Outputs](03_outputs.md)).

## Time loop

Each iteration of the time loop does the following:

1. the solver does one time step (see [Solvers](../solvers/README.md));
2. if a mode changed, a point of the curves is stored just before the event, then the solver restarts
   (see [Events and modes](../solvers/02_events_and_modes.md)); if only discrete variables changed, a
   point of the curves is also stored;
3. a point of the curves is stored, at every step or at the requested period;
4. the models check the consistency of their values, and their messages are written in the logs and the
   timeline;
5. the criteria are checked, at the requested period (see [Criteria](../staticModels/05_criteria.md));
6. the models are told that the step is accepted: for example, the past values of the delays are saved
   (see [Delays](../models/10_delays.md));
7. at the requested times, the linearized system is exported and intermediate states are dumped.

## How a simulation ends

| Cause | Result | Outputs |
|---|---|---|
| the end time is reached | success, after a last check of the criteria | written |
| a model requests the end of the simulation (`terminate` in Modelica) | success, after a last check of the criteria; the request is written in the timeline | written |
| the maximum duration of the simulation (real time spent computing) is reached | success, without a last check of the criteria; a warning is written in the logs | written |
| a criterion is not respected | error; an event is written in the timeline | written |
| the solver fails (divergence, unstable roots, time step too small...) | error | written, up to the failure |
| a model raises an error (`assert` in Modelica, inconsistent values...) | error | written, up to the error |
| the simulation receives an interruption signal | error | written, up to the interruption |
| an error occurs during the model building or the initialization | error | not written |

When a simulation fails, the criteria are still checked at the time of the failure. A criterion that is
not respected is then written in the timeline.

## Precision

The simulation has one global precision, $10^{-6}$ by default. It is not the tolerance of the solvers, which have their own. It is used:

- to compare real values everywhere in Dynaωo: two values are considered equal when their difference is below a fifth of the precision, in absolute or relative terms;
- to build the Jacobian: the terms smaller than a fifth of the precision are not stored (see
  [Jacobian](../models/03_jacobian.md));
- to write the outputs: the values are written with as many decimals as the precision (6 decimals for $10^{-6}$);
- by IDA, as the default value of its rounding precision; when IDA tries alternative strategies after a divergence, the global precision is divided by 100 until the time step becomes large again (see [IDA](../solvers/04_ida.md)).

A coarser precision can therefore change the Jacobian, the events detected by comparisons and the precision of the outputs.
