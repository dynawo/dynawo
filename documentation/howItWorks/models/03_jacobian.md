<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Jacobian

## Why the solver needs it

The solvers of Dynaωo are implicit: at each time step, they solve the residual equations with Newton
iterations. Each iteration needs the Jacobian of the residuals, which combines the derivatives with respect
to the variables and to their time derivatives:

$$J = \frac{\partial F}{\partial y} + c_j \frac{\partial F}{\partial \dot{y}}$$

The coefficient $c_j$ is given by the solver: it depends on the integration scheme and on the time step.
This is why a model provides two matrices: $\frac{\partial F}{\partial y} + c_j \frac{\partial F}{\partial \dot{y}}$
for the Newton iterations, and $\frac{\partial F}{\partial \dot{y}}$ alone, used when the solver needs the
derivatives with respect to $\dot{y}$ only.

## Structure

The Jacobian of the whole system is sparse: each equation only involves a few variables. It is stored
equation by equation, with only the non-zero terms. Each model fills the block of its own equations, and the
connections add the terms of the connection equations.

The structure of the Jacobian (which terms are non-zero) can change after an event, for example when a
component is disconnected. This is one of the cases where a model reports a mode change requiring a
Jacobian update (see [Modes](02_variables_equations.md#modes)).

## How models provide it

- **C++ models** compute their Jacobian themselves: the derivatives are written by hand, next to the
  equations.
- **Modelica models** compute it by automatic differentiation: the code that evaluates the residuals is run
  once while recording the operations, and the derivatives are obtained from this record. No derivative is
  written by hand.

A wrong Jacobian does not change the solution, but slows down or prevents the convergence of the Newton
iterations. A Jacobian that contains non-finite values (NaN, infinite) stops the simulation with an error
naming the model.
