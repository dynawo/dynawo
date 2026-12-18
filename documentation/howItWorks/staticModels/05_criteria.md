<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Criteria

Criteria are conditions on the state of the network that must hold during or at the end of the
simulation: voltages within bounds, no excessive load or generation loss, currents below limits. They are
given in a criteria file referenced by the job, and only apply when the simulation has static data.

## What can be checked

| Criteria on | Checked value | Bounds |
|---|---|---|
| Buses | voltage | minimum and maximum voltage |
| Loads | active power | minimum and maximum active power |
| Generators | active power | minimum and maximum active power |
| Branches (lines, transformers) | current on each side | maximum current on side 1 and side 2 |

A criterion is defined by:

- **its scope**: checked only at the end of the simulation (`FINAL`), or during the whole simulation
  (`DYNAMIC`);
- **its type**: each component checked on its own (`LOCAL_VALUE`), or the sum over all the selected
  components (`SUM`), for example the total active power of the loads;
- **the components it applies to**: an explicit list of components, or all the components matching
  filters on voltage levels (minimum and maximum nominal voltage) and countries.

## Why criteria belong to the static models

Criteria are evaluated on the static description of the network, not directly on the dynamic models:

- the selection of components uses static data (component type, voltage level, nominal voltage,
  country);
- the checked values are state variables of the components, updated from the dynamic models before each
  check (see [Link between static and dynamic data](04_static_dynamic_link.md)).

A criterion therefore applies in the same way whatever the model of the component: network model or any
dynamic model with the right `staticRef` entries.

## When criteria are checked

- **During the simulation**, every given number of time steps, for the `DYNAMIC` criteria. Only the
  state variables used by the criteria are updated before the check, to limit the cost.
- **At the end of the simulation**, for all criteria.
- **When the simulation fails**, criteria are checked one last time, so that a failing criterion is
  reported even if the simulation stopped for another reason.

A failing criterion stops the simulation with an error. The failing criteria, with the crossed bound and
the value, are written in the log and in the timeline.
