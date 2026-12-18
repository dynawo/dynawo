<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Topology

The topology says how the components are electrically connected. It is described inside each voltage
level, with buses and switches. Lines, transformers and HVDC lines then connect buses of different
voltage levels.

## Two ways of describing a voltage level

A voltage level is described in one of two ways.

- **Bus-breaker.** The voltage level is a set of buses, and switches connect pairs of buses. Each
  component is connected to a bus. This is the description the simulation works with.
- **Node-breaker.** The voltage level is a set of numbered nodes, closer to the physical substation:
  busbar sections, breakers, disconnectors and the components are attached to nodes, and switches connect
  pairs of nodes. There is no bus in the input data.

Both kinds can coexist in the same network.

## Calculated buses

The network model only works with buses. For a node-breaker voltage level, buses are therefore calculated
from the nodes and the state of the switches:

- nodes linked by closed switches form one bus;
- an open switch separates nodes;
- some switches are **retained**: they are kept as switches between two calculated buses, whether they are
  open or closed, so that the simulation can operate them. A switch that is neither retained nor closed
  does not appear in the simulation.

Each calculated bus gets its initial voltage from the steady state of the input data.

After this step, a node-breaker voltage level looks like a bus-breaker one: buses, retained switches
between them, and components connected to the buses.

![From a node-breaker voltage level to calculated buses](../images/calculated_bus.jpeg)

## Connection changes in the final state

During the simulation, only the retained switches of a node-breaker voltage level exist: the other ones
are merged into the calculated buses. A model that disconnects a component only changes the connection
state of this component. When the final state is written, such a change is therefore translated into
switch operations: the data interface closes the breakers on a path from the component's node to a busbar section,
or opens the first breakers between them.

## Connections in the `.dyd` file

A dynamic model does not know the name of the bus it is connected to: the bus may be calculated, and its
name depends on the topology. The `.dyd` file therefore uses macros, replaced when the models are created:

- `@NODE@`, `@NODE1@`, `@NODE2@`: the bus where the component given by the `staticId` is connected (on
  side 1 or 2 for a branch);
- `@VOLTAGE_LEVEL@`: the voltage level of a component;
- a voltage level id followed by `@NODE@` and a node number: the bus containing this node, in a
  node-breaker voltage level.

In a node-breaker voltage level, a bus can also be reached through the id of one of its busbar sections,
without any macro: the network model exposes the variables of each calculated bus under the names of the
busbar sections it contains (`<busbar section id>_ACPIN`, `<busbar section id>_U`...). Unlike the name of
the calculated bus, the id of a busbar section does not depend on the topology. The current of the bus is
only exposed if the bus is flagged as connected to a dynamic model (see below), or if the
`hasShortCircuitCapabilities` parameter of the network is set to true for this bus: it can be given for one
busbar section (`<busbar section id>_hasShortCircuitCapabilities`), for one bus
(`<bus id>_hasShortCircuitCapabilities`) or for all buses (`bus_hasShortCircuitCapabilities`). A model
connected to the current of a bus only through a busbar section id must therefore set
`hasShortCircuitCapabilities` for this bus.

The buses that dynamic models connect to are flagged, so that the network model knows that something
outside of it is connected to them.

## Topology queries

The data interface also answers topology questions for tools built on Dynaωo, without running a
simulation:

- which buses are connected to a given bus through closed switches;
- whether a bus is connected to the rest of the network;
- which bus a component (for example a generator) regulates the voltage of.
