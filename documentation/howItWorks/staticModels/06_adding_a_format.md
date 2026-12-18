<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Adding an input format

An input format is one implementation of the data interface. Adding a format means writing a new
implementation; dynamic models, `.dyd` and `.par` files do not change.

## What an implementation must do

### Read the file and build the components

Each element of the file becomes a component of one of the types known by Dynaωo (see
[Components](02_components.md)), placed in its voltage level or at the network level. Element types that
have no direct equivalent are mapped onto the closest type.

### Provide the static values and the state variables

For each component type, the implementation must expose:

- the same named static values as the other formats, in the same units, so that existing `.par` files
  keep working;
- the same state variables, so that existing `staticRef` entries keep working;
- the other static data used by the network model and the criteria: nominal values, limits, tap
  changers, reactive capability curves, current limits...

See [Names by component type](02_components.md#names-by-component-type) and
[Units and conventions](04_static_dynamic_link.md#units-and-conventions).

### Describe the topology

The implementation provides buses and switches for each voltage level. If the format describes
substations at the node level, it must compute the buses and keep the retained switches (see
[Topology](03_topology.md)). It must also resolve the connection macros of the `.dyd` file and answer the
topology queries.

### Write the final state

The implementation converts the state variables back to the units and conventions of the format, applies
the connection changes to its topology, and writes the result in the same format as the input.

### Support the outputs based on static data

Criteria and lost equipments rely on the components and their state variables. They work as soon as the
components and state variables are provided; the implementation only has to give the list of components
read by the criteria, so that only those are updated during the simulation.

## Registering the implementation

The data interface is built by a factory that receives the format of the network file and builds the
matching implementation. A new format is added as a new case of this factory, and the simulation must be
able to tell which format the network file uses.

## Testing

A new format should at least reproduce, on the same network described in both formats, the results of an
existing format: same initial values, same simulation, same final state.
