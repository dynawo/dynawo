<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# IIDM topology

The general concepts are described in [Topology](../../03_topology.md). This page describes how they are
obtained from an IIDM file.

## Bus-breaker voltage levels

The buses and switches of the IIDM bus-breaker view are used as they are.

## Node-breaker voltage levels

Buses are calculated as described in [Topology](../../03_topology.md#calculated-buses), with these IIDM
specifics:

- internal connections of the node-breaker view link nodes like closed switches;
- the initial voltage of a calculated bus is taken from a busbar section electrically connected to it if
  there is one, from one of its nodes otherwise;
- calculated buses are named `calculatedBus_<voltage level id>_<index>`.

## Three-winding transformers

A three-winding transformer is replaced by a star of three two-winding transformers, connected to a
fictitious bus in a fictitious voltage level:

- the fictitious voltage level is named `<transformer id>_FictVL` and the fictitious bus
  `<transformer id>_FictBUS`; their nominal voltage is the rated voltage of the star point;
- each leg becomes a two-winding transformer named `<transformer id>_1`, `_2` and `_3`, between the
  fictitious bus and the bus of the leg, with the tap changers of the leg.

Dynamic models therefore refer to these two-winding transformers, not to the three-winding transformer.
