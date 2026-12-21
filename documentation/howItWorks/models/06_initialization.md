<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Initialization

Before the simulation, all variables must have values that satisfy the equations: the system starts from a
steady state. This is done in two steps: each model first initializes itself, then the whole system is
solved once.

## Step 1: local initialization

Each model computes initial values for its own variables, from its parameters and from the static data.

- **Models with an initialization model.** The initialization model is a separate set of variables and
  equations, solved alone before the simulation. Its results are copied to the parameters of the model that
  have the same name (for example the initial internal angle of a machine, computed from the initial power
  and voltage of its terminal), and the initial values of its variables are deduced from these parameters.
- **Models without an initialization model.** The initial values come directly from the parameters and from
  the start values written in the model.
- **The network model** initializes itself from the steady state of the static data: voltages of the buses,
  flows in the branches.

An initialization model is solved like any square system: it must have as many equations as variables. If
its root functions change sign at its solution, its discrete variables are updated and it is solved again,
until the discrete variables are stable.

Local initialization does not take the connections into account: each model is initialized on its own.

## Step 2: global initialization

The whole system, with its connections, is then solved once at the initial time. This corrects the small
inconsistencies left by the local initializations, for example between a machine and the network it is
connected to. The algebraic variables and the derivatives of the differential variables are adjusted so
that all residuals are zero. See [Algebraic solvers](../solvers/03_algebraic_solvers.md).

Before this step, the initial values of connected variables are made equal (see
[Connections](04_connections.md#initial-values-of-connected-variables)).

## Starting from a dump

When the simulation starts from a dump, the values of the variables and parameters of the models are
restored from the dump instead of being computed by the local initialization. The global initialization is
still done, as the network may differ from the one of the dump.

## Debugging an initialization

The values after each step can be written in the outputs:

- values of the initialization models;
- values after the local initialization;
- values after the global initialization.

Comparing them shows which model is not initialized as expected.
