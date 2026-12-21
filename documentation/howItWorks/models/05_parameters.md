<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Parameters

## Scope of a parameter

Each parameter of a model has a scope, which says where its value may come from:

| Scope | Value |
|---|---|
| External | must be given from outside the model: `.par` file or static data |
| Internal | computed by the model itself, cannot be given from outside |
| Shared | has a default value in the model, which can be overridden from outside |

## Where values come from

A parameter can receive values from several origins. When several are available, the one with the highest
priority is used:

| Priority | Origin |
|---|---|
| lowest | default value of the Modelica model |
| | value loaded from a dump |
| | `.par` file |
| | static data (reference to the network file) |
| | result of the local initialization |
| highest | final value used for the simulation |

A parameter is therefore first set from the files, then possibly overwritten by the initialization of the
model (see [Initialization](06_initialization.md)).

## `.par` files

A `.par` file contains parameter sets, each identified by an id. A model of the `.dyd` file points to one set
with `parFile` and `parId`. A set contains:

- **values** (`par`), with their type: `DOUBLE`, `INT`, `BOOL` or `STRING`;
- **references** (`reference`), whose value is taken elsewhere:
  - `origData="IIDM"`: from the static data of the component, see
    [Link between static and dynamic data](../staticModels/04_static_dynamic_link.md);
  - `origData="PAR"`: from another parameter set;
- **tables** (`parTable`), for parameters given as tables;
- **macro parameter sets** (`macroParSet`), which include the content of a set shared by several models.

References are resolved when the models are created, before the initialization.

## Parameters with several instances

Some models have a variable number of identical elements, for example a frequency model with one weight per
generator. Their parameters are declared once in the model, and given in the `.par` file with an index
(`weight_gen_0`, `weight_gen_1`...).

## Checks

- A parameter given with a type different from the one expected by the model stops the simulation with an
  error.
- A parameter without value is only reported in the debug logs of the parameters.
- Each model can also check the coherence of its parameter values (ranges, consistency between
  parameters) at the end of its initialization, and stop the simulation with an error naming the model.
