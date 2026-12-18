<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Link between static and dynamic data

Static and dynamic data are linked in two directions:

- **from static to dynamic**, before the simulation: the static values give the initial values of the
  dynamic model parameters;
- **from dynamic to static**, during and after the simulation: the values computed by the dynamic models
  update the state variables of the components.

## From static to dynamic: references in `.par` files

A parameter of a dynamic model can take its value from the static data instead of a number given in the
`.par` file. It is declared as a reference:

```xml
<reference type="DOUBLE" name="generator_P0Pu" origData="IIDM" origName="p_pu"/>
```

- `name` is the parameter of the dynamic model;
- `origName` is the name of a static value of the component (see [Components](02_components.md));
- `type` is the type of the value: `DOUBLE`, `INT` or `BOOL`.

The component is the one given by the `staticId` of the dynamic model. A reference can also read a value
from another component by giving its id in `componentId`: this is how a model can be initialized from a
component it does not represent.

References are resolved once, when the dynamic models are created, before the initialization. The static
values used are those read from the input file: they are not updated afterwards.

## From dynamic to static: state variables

Each state variable of a component is linked to one variable of the model that represents the component.

- **Component represented by a dynamic model.** The link is declared in the `.dyd` file, with a
  `staticRef` entry per state variable, or with a `macroStaticRef` that groups the entries shared by
  several models:

  ```xml
  <dyn:staticRef var="generator_PGenPu" staticVar="p"/>
  <dyn:staticRef var="generator_QGenPu" staticVar="q"/>
  <dyn:staticRef var="generator_state" staticVar="state"/>
  ```

  `var` is the variable of the dynamic model, `staticVar` the state variable of the component.
- **Component represented by the network model.** The links are made automatically: the network model
  provides one variable per state variable of each component it represents.

Every state variable of a component must be linked. A component represented by a dynamic model with a
missing `staticRef` makes the simulation fail as soon as state variables are needed (criteria, lost
equipments or state export).

## Units and conventions

Values exchanged between static and dynamic data follow the conventions of the dynamic models:

- powers in per unit, with a base power of 100 MVA, and named with the `_pu` suffix on the static side
  when the physical value is also available;
- powers of a generator counted as produced (generator convention), powers of a load or a branch counted
  as consumed (receptor convention);
- connection state as an integer (open or closed).

The conversion to the units and conventions of the input format is done when the final state is written.

### Per-unit bases

| Quantity | Base | Remarks |
|---|---|---|
| Active, reactive and apparent power | SnRef = 100 MVA | |
| Voltage | nominal voltage UNom of the voltage level | for a branch, the voltage level of each side; for `targetV_pu` of a generator regulating a remote bus, the voltage level of the regulated bus |
| Angle | radian | the physical value is in degrees |
| Impedance | UNom² / SnRef | line: UNom of side 1 (side 2 if only side 2 is connected); two-winding transformer: UNom of side 2 |
| Admittance | SnRef / UNom² | same UNom as for the impedance |
| Current | SnRef / (√3 · UNom) | UNom of side 1 |

## When state variables are updated

State variables are not updated at every time step. They are read from the models only when needed:

- at each criteria check, and only those used by the criteria (see [Criteria](05_criteria.md));
- at the start of the simulation, to save the initial connection state when lost equipments are exported;
- when an intermediate or final state is written: all state variables of all components.

Writing the final state then copies the state variables into the static description, converts them, and
applies the connection changes to the topology (see [Topology](03_topology.md)).
