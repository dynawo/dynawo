<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Components

The static description of the network is a set of components. A component is one element of the network
(a bus, a line, a generator...), identified by its id. This id is the `staticId` that dynamic models use in
the `.dyd` file to say which component they represent.

## Component types

Dynaωo knows a fixed list of component types. Whatever the input format, each element read from the
file is turned into one of these types.

| Category | Types |
|---|---|
| Nodes and topology | bus, switch |
| Injections | load, generator, shunt compensator, static var compensator, dangling line |
| Branches | line, two-winding transformer, three-winding transformer |
| HVDC | HVDC line, VSC converter, LCC converter |

An input format may have element types that Dynaωo does not know as such: they are mapped onto the
closest type. For example, a battery is seen as a generator.

## Organization

Components are organized in two levels:

- **Voltage levels** group the elements at the same nominal voltage: buses, switches, injections and HVDC
  converters.
- **The network** holds the voltage levels and the elements that link them: lines, transformers and HVDC
  lines. An HVDC line knows its two converters, which belong to the voltage levels at its ends.

How buses and switches describe the topology inside a voltage level is explained in
[Topology](03_topology.md).

## What a component carries

Each component carries two kinds of information.

### Static values

The values read from the input file: nominal values, limits, setpoints, initial steady state (voltage,
active and reactive power, tap positions, connection state...). Some of them are also exposed by name, in
physical units and in per unit, so that `.par` files can reference them as initial values of dynamic
model parameters. For example, a generator exposes `p`, `p_pu`, `pMin_pu`, `qMax_pu`...

Other values are only used by the network model or by the criteria, and are not exposed by name: current
limits of lines and transformers, tap changer steps, reactive capability curves of generators...

### State variables

The values that change during the simulation and are written back to the static description at the end:
typically the active and reactive power, the connection state, and for some types the tap position or
the current section of a shunt. For example, a load has the state variables `p`, `q` and `state`.

Each state variable is linked to a variable of the dynamic model that represents the component. This
link is described in [Link between static and dynamic data](04_static_dynamic_link.md).

## Names by component type

The table below gives, for each component type:

- the **state variables**, to use as `staticVar` in the `staticRef` entries of the `.dyd` file;
- the **static values**, to use as `origName` in the references of `.par` files, in physical units;
- the static values also available **in per unit**, with the `_pu` suffix (`p_pu`, `v1_pu`...). The
  bases are listed in [Per-unit bases](04_static_dynamic_link.md#per-unit-bases).

| Component | State variables | Static values | Also in per unit |
|---|---|---|---|
| Bus | `v`, `angle` | `U`, `UNom`, `Theta`, `Umin`, `Umax` | `Theta`, `Umin`, `Umax`, and `Upu` for `U` |
| Switch | `state` | | |
| Load | `p`, `q`, `state` | `p`, `q`, `p0`, `q0`, `sn`, `v`, `angle`, `UNom` | `p`, `q`, `p0`, `q0`, `sn`, `v`, `angle` |
| Generator | `p`, `q`, `state` | `p`, `q`, `pMin`, `pMax`, `qMin`, `qMax`, `targetP`, `targetQ`, `targetV`, `uc`, `v`, `angle`, `vNom`, `sNom`, `qNom`, `kGover` | `p`, `q`, `pMin`, `pMax`, `qMin`, `qMax`, `targetP`, `targetQ`, `targetV`, `uc`, `v`, `angle` |
| Shunt compensator | `q`, `state`, `currentSection` | `q`, `isCapacitor` | `q`, `v`, `angle` |
| Static var compensator | `p`, `q`, `state`, `regulatingMode` | `p`, `q`, `v`, `angle`, `UNom`, `regulatingMode` | `p`, `q`, `v`, `angle` |
| Dangling line | `p`, `q`, `state` | `p`, `q` | `p`, `q` |
| Line | `p1`, `q1`, `i1`, `p2`, `q2`, `i2`, `state` | `p1`, `q1`, `v1`, `angle1`, `v1Nom`, `p2`, `q2`, `v2`, `angle2`, `v2Nom`, `r`, `x`, `g1`, `b1`, `g2`, `b2` | `p1`, `q1`, `v1`, `angle1`, `p2`, `q2`, `v2`, `angle2`, `r`, `x`, `g1`, `b1`, `g2`, `b2` |
| Two-winding transformer | `p1`, `q1`, `i1`, `p2`, `q2`, `i2`, `state`, `tapIndex` | `p1`, `q1`, `i1`, `v1`, `angle1`, `v1Nom`, `ratedU1`, `p2`, `q2`, `i2`, `v2`, `angle2`, `v2Nom`, `ratedU2`, `r`, `x`, `g`, `b`, `ratio`, `tapPosition`, `lowTapPosition`, `highTapPosition`, `regulating`, `increasePhase`, `iMax`, `iStop`, `pTarget` | `p1`, `q1`, `v1`, `angle1`, `p2`, `q2`, `v2`, `angle2`, `r`, `x`, `g`, `b` |
| HVDC line | `p1`, `q1`, `state1`, `p2`, `q2`, `state2` | `p1`, `q1`, `v1`, `angle1`, `v1Nom`, `p2`, `q2`, `v2`, `angle2`, `v2Nom`, `pMax`, `droop`, `isACEmulationEnabled` | `p1`, `q1`, `v1`, `angle1`, `p2`, `q2`, `v2`, `angle2`, `pMax`, and `p0ACEmulationPu` |
| VSC converter | | `p`, `q`, `v`, `angle`, `qMax`, `targetQ`, `targetV` | all |
| LCC converter | | `p`, `q`, `v`, `angle`, `powerFactor` | `p`, `q`, `v`, `angle` |

Notes:

- Indices 1 and 2 refer to the two sides of a branch or of an HVDC line.
- Converters have no state variables: their powers and connection states are those of the HVDC line, on
  the corresponding side.
- Some static values only exist when the data exists: `pTarget`, `iMax`, `iStop`, `regulating` and
  `increasePhase` only for a transformer with a phase tap changer, voltage limits only for a bus that is
  not calculated, `kGover` and `qNom` not for a battery.
- `pTarget`, `iMax` and `iStop` are given in per unit, although they have no `_pu` suffix.
- Three-winding transformers do not appear: they are represented by two-winding transformers (see
  [formats/iidm/topology.md](formats/iidm/topology.md#three-winding-transformers)).
