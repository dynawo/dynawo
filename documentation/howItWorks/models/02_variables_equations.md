<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Variables and equations

## Continuous variables

Continuous variables are the unknowns of the system. Each one has a nature:

| Nature | Meaning |
|---|---|
| Differential | its time derivative appears in the equations |
| Algebraic | its time derivative does not appear in the equations |
| External | the variable belongs to the model, but its equation is given by another model through a connection |
| Optional external | like an external variable, but the connection is optional: if it is not connected, the variable is set to zero |

An external variable that is not connected makes the simulation fail when the models are assembled.

A continuous variable is also either a **potential** (voltage, angle...) or a **flow** (current, power...).
This only matters for connections: connected potentials are equal, connected flows sum to zero. See
[Connections](04_connections.md).

## Discrete variables

Discrete variables are real, integer or boolean values that only change at events: they are constant
between two events. They are not unknowns of the solver: the models compute them.

Some discrete variables do not need the solver to restart after they change:

- discrete variables that are **not used in the continuous equations** do not change the residuals;
- discrete variables that are **only used in the continuous equations** do not trigger other discrete
  changes.

These variables are called silent. When only silent discrete variables change, the solver can skip part of
the work it does after an event.

## Calculated variables

Calculated variables are computed from the other variables of the model, but are not unknowns of the
system: active power, current magnitude, internal setpoints... They are evaluated for the outputs (curves,
final state) and when they are connected to another model.

## Residual equations

Each residual equation is either:

- **differential**, if it involves the derivative of a variable;
- **algebraic**, if it does not.

The whole system is a set of differential-algebraic equations (DAE):

$$F(t, y, \dot{y}, z) = 0$$

The nature of variables and equations is given once before the simulation, and can change during the
simulation (see [Modes](#modes)).

## Root functions and events

A root function $G(t, y, \dot{y}, z)$ signals an event when it changes sign: a voltage crossing a threshold,
a timer reaching its end, a time event... A model does not give the value of its root functions, only their
state: activated or not. A root function is therefore not continuous: it jumps from one state to the other,
and it may also jump when a discrete variable it depends on changes.

The solver evaluates the root functions at each step and detects the ones whose state has changed. How it
locates the time of the change depends on the solver (see [Events and modes](../solvers/02_events_and_modes.md)).

At an event, the models whose root function changed sign update their discrete variables. As the new
discrete values may change other root functions, the update is repeated until the discrete variables are
stable.

## Modes

After an event, the structure of the equations of a model may change: an equation switches from
differential to algebraic, or its expression changes because a component was disconnected. The model
reports such a change as a **mode change**, with its consequence for the solver:

| Mode change | Consequence |
|---|---|
| None | nothing to do |
| Algebraic | the algebraic equations changed: the algebraic variables must be recomputed |
| Algebraic with Jacobian update | the algebraic equations changed so much that the Jacobian must also be recomputed |
| Differential | the differential equations changed |

How the solver handles events, discrete variables and modes is described in
[Events and modes](../solvers/02_events_and_modes.md).
