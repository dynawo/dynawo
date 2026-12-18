<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# IIDM format

IIDM is the network format of PowSyBl. Dynaωo reads it with the C++ implementation of PowSyBl IIDM, and
fills the [data interface](../../01_data_interface.md) from it.

## From IIDM elements to components

Most IIDM elements have a direct equivalent among the [component types](../../02_components.md). The
differences are:

| IIDM element | Component |
|---|---|
| Battery | generator |
| Three-winding transformer | three two-winding transformers and a fictitious bus (see [Topology](topology.md)) |
| Busbar section | no component: used to compute the buses of node-breaker voltage levels |

The id of a component is the id of the IIDM element, except for the elements created by Dynaωo (fictitious
elements, calculated buses), whose ids are built from the id of the original element.

## Units and conventions

IIDM gives powers in MW and Mvar, voltages in kV and angles in degrees, and counts powers as consumed for
all elements. When the file is read, the named static values are exposed both in these units and in per unit
(base 100 MVA, nominal voltage of the voltage level), with the conventions of the dynamic models. The
reverse conversion is done when the final state is written.

## Topology

See [IIDM topology](topology.md).

## Extensions

See [IIDM extensions](extensions.md).

## Final state

The final state is written as an IIDM file, with the same structure as the input: powers and connection
states of the components, tap positions, sections of shunts, states of the switches, voltages of the buses.
