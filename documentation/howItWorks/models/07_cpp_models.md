<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# C++ models

Some models are written directly in C++. They implement the same interface as the models generated from
Modelica (see [What a model is](01_what_is_a_model.md)), but everything is written by hand: equations, root
functions, discrete equations, Jacobian, initialization.

## Why some models are written in C++

- **The network model**: its size and structure depend on the network read from the static data, which
  cannot be described by a fixed Modelica model. See [Network model](08_network_model.md).
- **Models with arrays whose size is only known at the simulation**, for example the model computing the
  reference frequency from all the generators of the network.
- **Models that need direct access to the static data or to the topology.**

## Existing C++ models

| Family | Examples |
|---|---|
| Network | the network model |
| Frequency | reference frequency computed from the generators |
| Controls | voltage control, shunt control |
| Events | load variation on an area, area shedding, voltage setpoint change |
| Components | restorative load with limits |
| Updatable values | values that can be changed from outside during the simulation (continuous, discrete, integer, boolean) |

## Loading

Each C++ model is compiled into its own library, loaded at the start of the simulation when a model of the
`.dyd` file uses it. The network model is loaded automatically when it is needed.
