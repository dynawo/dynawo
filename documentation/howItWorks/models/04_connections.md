<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Connections

## One global system

The models of a simulation are assembled into one system. Each model keeps its own variables and
equations, and the connections given in the `.dyd` file add the equations that link them. The solver only
sees the result: one vector of variables, one set of residuals, one set of root functions, one Jacobian.

The total number of equations must equal the total number of continuous variables. Connections are what
makes this count right: a model with an external variable has one equation less than variables, and the
connection provides the missing one.

## What a connection means

A connection links a variable of one model to a variable of another model. Its meaning depends on the kind
of variables:

| Connected variables | Meaning | Added equations |
|---|---|---|
| Continuous (potential) | the values are equal | for $n$ connected variables, $n-1$ equations $y_1 - y_i = 0$ |
| Flow | the flows sum to zero | one equation $\sum y_i = 0$ |
| Discrete | the values are equal | no equation: the new value is copied to all connected variables at each change |

Both variables must have the same kind; otherwise the connection fails.

Connections are transitive: if A is connected to B and B to C, the three variables are merged into one
connection.

A variable can be declared as **negated** in its model: it is then connected with the opposite sign. This is
how a model in generator convention connects to a network in receptor convention without an extra equation.

## Structured connections

A connection can link two structures instead of two variables, for example two terminals made of a voltage
and a current, each with a real and an imaginary part. All the variables of the structures are then
connected one by one, matched by their name inside the structure. Both structures must have the same
content.

## Connections to calculated variables

A calculated variable is not an unknown of the system, so it cannot be connected directly. When a
connection involves a calculated variable, Dynaωo inserts a small intermediate model: it holds a continuous
variable equal to the calculated variable, and this variable is connected to the other model.

A connection between two calculated variables is ignored, with a warning.

## Initial values of connected variables

Connected variables must have the same initial value. Before the initialization, the value of the variable
that is not external is copied to the variables connected to it.

## Macros and connections to the network

Connections to the network model use the macros of the `.dyd` file (`@NODE@`, `@STATIC_ID@`...), replaced by
the actual names before the connections are created. See
[Topology](../staticModels/03_topology.md#connections-in-the-dyd-file).
