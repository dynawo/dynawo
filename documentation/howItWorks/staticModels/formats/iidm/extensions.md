<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# IIDM extensions

IIDM extensions add data to the elements of a network. Dynaωo uses two kinds of extensions.

## PowSyBl extensions

Standard extensions, defined by PowSyBl. They are read with the IIDM file, through libraries found in the
paths given by the `DYNAWO_LIBIIDM_EXTENSIONS` environment variable. Dynaωo uses:

| Extension | Element | Use |
|---|---|---|
| Active power control | generator, battery | participation and droop in frequency control |
| Coordinated reactive control | generator | share of reactive power in coordinated voltage control |
| HVDC angle droop active power control | HVDC line | emulation of an AC line |
| HVDC operator active power range | HVDC line | active power limits |
| Voltage per reactive power control | static var compensator | slope of the voltage control |
| Slack terminal | voltage level | slack bus of the network |

The values they carry are used like the other IIDM data: read by the network model, or exposed as static
values of the components (for example `kGover`, derived from the droop of a generator).

## External extensions

Some data are not covered by a standard extension:

- the active season and the current limits per season;
- an active power control for generators, used in addition to the PowSyBl one;
- the standby mode of static var compensators, written in the final state.

For those, Dynaωo only defines what it needs to read or write, and the extension itself is provided by an
external library, given by the `DYNAWO_IIDM_EXTENSION` environment variable.

Without this library, these extensions are considered absent: the simulation runs with the default
behaviour, for example with the current limits of the IIDM file instead of the seasonal ones.

## Adding an extension

- **For a PowSyBl extension**, the library of the extension must be available in
  `DYNAWO_LIBIIDM_EXTENSIONS`, and the component reading it must expose the new values as static values.
- **For an external extension**, Dynaωo defines the data it needs to read; the library that provides it is
  developed and distributed outside of Dynaωo.
