<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Network model

The network model represents every static component that has no dynamic model of its own in the `.dyd` file.
It is a C++ model, built from the static data (see [Static models](../staticModels/README.md)). It is only
created if at least one such component exists.

## What it models

For each component it represents, the network model contains a simple static model:

- buses, with their voltage as unknowns;
- lines and transformers, with their admittance, and tap changers for transformers;
- switches;
- injections: loads, generators, shunt compensators, static var compensators, dangling lines;
- HVDC links.

The equations of the network are the current balance at each bus: the sum of the currents injected by the
components connected to the bus is zero.

## Components with a dynamic model

When a component has a dynamic model in the `.dyd` file, the network model does not model it, but still
knows it exists. The dynamic model connects to the buses of the network model through its terminals. For
some component types (lines, transformers, buses), the network model keeps a link with the dynamic model,
to follow its connection state for the topology.

## Topology and connected components

The network model computes the electrically connected parts of the network: sets of buses linked by closed
branches and switches. Only one of them is simulated:

- by default, the largest one;
- or the one containing a given bus, set by the `simulated_subnetwork_must_include` parameter of the
  network.

The buses of the other parts are switched off: their voltage is set to zero and the components connected
to them are not simulated.

The connected parts are computed again each time the topology changes during the simulation (opening of a
switch, disconnection of a line...).

## Events in the network

Disconnections, switch operations and tap changes are events of the network model. After such an event, it
reports a mode change:

- **algebraic**, when the state of a component changed without changing the topology;
- **algebraic with Jacobian update**, when the topology changed.

See [Modes](02_variables_equations.md#modes).

## Starting point

The initial values of the network model come from the static data. The `startingPointMode` parameter of the
network chooses which ones:

| Mode | Bus voltages | Injections (loads, generators, shunts, static var compensators, HVDC links) |
|---|---|---|
| `warm` (default) | voltage of the static data, usually the result of a load flow | active and reactive powers of the static data |
| `flat` | nominal voltage (1 pu) | setpoints: `P0`/`Q0` of the loads, target P and Q of the generators, reactive setpoint of the static var compensators, `B·Unom²` for the shunts |

In both modes, the voltage angles of the buses come from the static data. A `warm` start is close to a
steady state and is the usual choice. A `flat` start is used when the static data contains no load flow
result: the initialization then has more work to do to find a consistent point (see
[Initialization](06_initialization.md)).

When the simulation starts from a dump, the values of the dump replace the starting point (see
[Dump and restore](../simulation/04_dump_restore.md)).

## Parameters

The network model has one parameter set for the whole network. It contains parameters per component type
(for example `load_alpha` for the loads), and parameters of the whole network such as
`simulated_subnetwork_must_include`.

The complete list of the parameters is given in the
[Dynaωo documentation](https://github.com/dynawo/dynawo/releases/latest/download/DynawoDocumentation.pdf).
