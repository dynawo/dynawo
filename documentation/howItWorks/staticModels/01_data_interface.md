<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Data interface

## Role

A Dynaωo simulation combines two descriptions of the system:

- the **static description** of the network: its components (buses, lines, transformers, generators,
  loads...), its topology and a steady state (voltages, power flows, setpoints);
- the **dynamic description**: the models given in the `.dyd` file and their parameters in `.par` files.

The data interface is the layer that holds the static description during a simulation. Dynamic models
never read a network file: everything they need from the static data, and everything they write back to
it, goes through the data interface.

An input format is only a way to fill the data interface. The rest of Dynaωo does not depend on the format
the network was read from: see [formats/](formats/).

## What the data interface provides

- **The network components and their topology.** The network model is built from them, and the
  connection macros of the `.dyd` file (`@NODE@`, `@VOLTAGE_LEVEL@`...) are resolved with them. See
  [Components](02_components.md) and [Topology](03_topology.md).
- **Initial values for the dynamic models.** A parameter in a `.par` file can reference a static value
  (for example the initial active power of a generator) instead of giving a number.
- **The final state.** At the end of the simulation, or at intermediate times, the values computed by the
  dynamic models are written back into the static description, which can then be exported in the input
  format.
- **Criteria checks.** Criteria are evaluated on the static description, updated with the current values
  of the dynamic models. See [Criteria](05_criteria.md).
- **Lost equipments.** By comparing the connection state of the components at the start and at the end of
  the simulation, the data interface lists the equipments that were disconnected.

## Link with the dynamic models

Each static component is either modelled by a dynamic model of the `.dyd` file, or by the default network
model.

- A dynamic model declares which static component it represents with its `staticId`.
- Every component that no dynamic model represents is handled by the C++ network model. This network model
  is only created if at least one such component exists.
- A dynamic model also declares, with its `staticRef` entries, which of its variables correspond to which
  static values (for example its active power to the `p` of the component). These correspondences are used
  to write the final state back.

The two directions of this link, from static to dynamic for initial values and from dynamic to static for
the final state, are described in [Link between static and dynamic data](04_static_dynamic_link.md).

## Life cycle during a simulation

1. **Reading.** The network file is read and the static description is built. A tool built on Dynaωo can
   also give a static description that is already in memory: no file is read in that case.
2. **Declaration of the dynamic models.** While the `.dyd` file is read, each component represented by a
   dynamic model is flagged. The buses these models connect to are flagged too.
3. **Creation of the models.** The network model is created if needed. Then each dynamic model gets its
   parameter values, including those referencing static values, and is linked to its static component.
4. **Connections.** The connection macros of the `.dyd` file are replaced by the actual bus and voltage
   level names found in the static description.
5. **Time loop.** When criteria are activated, the components they read are updated from the dynamic
   models at each check.
6. **End of the simulation.** When a final or intermediate state is requested, all components are updated
   from the dynamic models and the static description is exported.

Steps 5 and 6 only run when they are needed. Without criteria, state export or lost equipment export,
the data interface is not used during the time loop.

## Simulation without static data

The network file is optional. Without it, there is no data interface: the system only contains the models
of the `.dyd` file, no network model is created, and parameters cannot reference static values.
