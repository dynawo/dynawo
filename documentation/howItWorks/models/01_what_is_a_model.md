<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# What a model is

The system simulated by Dynaωo is made of many models: one per dynamic equipment or controller given in the
`.dyd` file, and the network model for the static components that have no dynamic model of their own.

Whatever its origin, written by hand in C++ or generated from Modelica, every model offers the same
interface to the simulation. The simulation never knows what is inside a model: it only asks it to evaluate
its equations.

## What a model contains

### Variables

- **Continuous variables** $y$ and their time derivatives $\dot{y}$: voltages, currents, angles, internal
  states of controllers... They are the unknowns computed by the solver.
- **Discrete variables** $z$: values that only change at events, such as the position of a breaker, the
  tap of a transformer or the state of a protection.
- **Calculated variables**: values computed from the other variables, which are not unknowns of the
  system but can be plotted, connected to other models or used in the final state.

### Parameters

Values fixed for the whole simulation: they come from the `.par` file, from the static data, or are
computed by the model itself from other parameters. See [Parameters](05_parameters.md).

### Equations

- **Residual equations**, written in the implicit form

  $$F(t, y, \dot{y}, z) = 0$$

  A model gives one residual per equation. Taken together, the models and their connections give as many
  equations as continuous variables.
- **Root functions** $G(t, y, \dot{y}, z)$: their change of state signals an event, for example a voltage
  crossing a threshold.
- **Discrete equations**: they give the new values of the discrete variables when an event occurs.

How these variables and equations behave is described in
[Variables and equations](02_variables_equations.md).

## What the simulation asks a model

### Before the simulation

- **Describe itself**: the names, types and number of its variables and parameters.
- **Receive its parameters**: values from the `.par` file and from the static data.
- **Initialize**: compute the initial values of its variables, consistent with its parameters and the
  steady state of the network. See [Initialization](06_initialization.md).
- **Give the nature of each equation and variable**: differential or algebraic.

### During the simulation

At each step, the solver asks each model to:

- **evaluate its residuals** for given values of $t$, $y$ and $\dot{y}$;
- **evaluate its root functions**, to detect events;
- **update its discrete variables** when an event is detected;
- **say whether its mode has changed**, that is whether the structure of its equations has changed after
  an event (for example a variable that switches from differential to algebraic);
- **evaluate its Jacobian**, the derivatives of its residuals with respect to $y$ and $\dot{y}$, used by the
  Newton iterations of the solver. See [Jacobian](03_jacobian.md).

### For the outputs

- **evaluate its calculated variables**, for curves and the final state;
- **give the values of its variables**, so that the state variables of the static components can be
  updated (see [Link between static and dynamic data](../staticModels/04_static_dynamic_link.md));
- **save and restore its state**, to restart a simulation from a dump.

## Initialization model

A model can come with a second, separate model used only to compute its initial values: its own variables,
parameters and equations, solved once before the simulation. Its results become the initial values of the
model itself. See [Initialization](06_initialization.md).

## One global system

The solver does not see the models one by one. The variables of all models are gathered into one vector,
and their residuals, root functions and Jacobians into one global system. Connections between models add
the equations that link them. See [Connections](04_connections.md).

## Where models come from

- **C++ models** are written by hand, such as the network model. See [C++ models](07_cpp_models.md) and
  [Network model](08_network_model.md).
- **Modelica models** are written in Modelica and turned into C++ by Dynaωo, either in advance
  (preassembled models) or at the start of the simulation. See [Modelica models](09_modelica_models.md).
