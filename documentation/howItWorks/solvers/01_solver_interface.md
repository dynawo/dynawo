<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Solver interface

The solver moves the system built by the modeler forward in time. It does not know the models: it only
sees one large system of equations, and it asks this system for residuals, Jacobians and root states.

## Available solvers

Two kinds of solvers are available:

| Solver | Time step | Method | Page |
|---|---|---|---|
| IDA | variable | variable-order BDF (SUNDIALS IDA) | [IDA](04_ida.md) |
| SIM, TRAP | fixed, reduced on difficulties | backward Euler (SIM), trapezoidal rule (TRAP) | [Fixed time step solvers](05_fixed_time_step.md) |

The simulation only uses the common interface described in this page.

## What a solver sees of the model

All the models of the simulation, with their connections, form a single system (see
[What is a model](../models/01_what_is_a_model.md)). The solver sees:

- the continuous variables $y$ and their derivatives $\dot{y}$, which are its unknowns;
- the nature of each variable and of each equation: differential or algebraic;
- the residual functions $F(t, y, \dot{y}, z) = 0$ and their Jacobian;
- the root functions $G$, as a list of states (activated or not);
- after an event, whether discrete variables changed and the type of mode change.

The solver never handles the discrete variables $z$ itself: it asks the models to update them when a root
function changes state (see [Events and modes](02_events_and_modes.md)).

## Life of a solver during a simulation

1. **Initialization.** The solver creates its internal structures for the size of the system.
2. **Global initialization.** Starting from the values given by the models (after their local
   initialization, see [Initialization](../models/06_initialization.md)), the solver computes consistent
   initial values: all residuals are zero and the discrete variables are stable. The method depends on the
   solver.
3. **Time loop.** The simulation asks the solver for one step at a time. After each step, the solver
   reports what happened during the step:
   - nothing special: the simulation stores the outputs and goes on;
   - discrete variables changed: the outputs are stored, with a point just before the change;
   - a mode changed: the simulation asks the solver to **restart** from the current point
     (see [Restart after an event](02_events_and_modes.md#restart-after-an-event)).
4. **End.** The solver prints its statistics in the logs: number of steps, of residual and Jacobian
   evaluations, of root and mode changes...

A step never goes past the end of the simulation. It also stops exactly on the linearization time when a
linearization is requested, and on the next coupling time when the simulation is driven from outside.
