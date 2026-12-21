<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Dump and restore

A dump saves the state of a simulation, so that another simulation can start from it: for example, a first
simulation reaches a steady state, and several simulations start from this state with different events.

## Content of a dump

A dump contains:

- the time of the dump;
- the name of the solver and its last time step;
- for each model, the values of its parameters and of its variables (continuous variables, their
  derivatives, discrete variables), with the past values of its delays (see [Delays](../models/10_delays.md)).

The values of each model come with a checksum of the model, which identifies the version of the model
that produced them.

A dump can be written at the end of the simulation and at intermediate times.

## Restoring a simulation from a dump

The simulation starts at the time of the dump. If the solver is the same as in the dump, its first time
step is the last time step of the dump.

For each model found in the dump:

- the parameters of the dump are loaded. They have a low priority: a value given in a `.par` file or by
  the static data replaces them (see [Parameters](../models/05_parameters.md#where-values-come-from));
- the variables of the dump are loaded and used as initial values;
- the local initialization is skipped, as the values are already consistent.

A model that is not in the dump is initialized as usual (see [Initialization](../models/06_initialization.md)).

The global initialization is always done: the dump may come from a different case, and the models
initialized as usual must be made consistent with the restored ones.

## Checks

The values of a Modelica model are restored as a whole: if the checksum of the model differs from the one
of the dump, the simulation stops with an error.

The values of the network model are restored component by component, using their ids: the network of the
simulation can therefore be different from the one of the dump. If the checksum differs, a warning is
written and the values of the dump are not used. A component of the dump that is not in the network is
skipped, with a warning.
