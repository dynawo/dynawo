<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Inputs

This page lists the inputs of a simulation, what each of them describes, and where its role is explained.
The syntax of the files is given in the
[Dynaωo documentation](https://github.com/dynawo/dynawo/releases/latest/download/DynawoDocumentation.pdf).

## The job

The job file is the entry point: it gives the other input files and the settings of the simulation. A job
file can contain several jobs, which are run one after the other. Relative paths are read from the folder
of the job file.

A job describes:

| Part | Content | Explained in |
|---|---|---|
| modeler | network file and its parameters, `.dyd` files, folders of models, compilation folder, dump to start from | below |
| solver | solver library and its parameters | [Solvers](../solvers/README.md) |
| simulation | start and stop times, precision, maximum duration, criteria files | [Simulation loop](02_simulation_loop.md) |
| outputs | outputs to write and their format | [Outputs](03_outputs.md) |
| local initialization | settings of the solver of the local initializations | [Initialization](../models/06_initialization.md) |
| interactive settings | coupling time step, clock, channels | [Real-time simulation](05_real_time.md) |

## Input files

| File | Content | Explained in |
|---|---|---|
| network (`.iidm`) | static description of the network: components, topology, initial values | [Static models](../staticModels/README.md) |
| `.dyd` | dynamic models, their parameter sets, their connections, macros | [Models](../models/README.md), [Connections](../models/04_connections.md) |
| `.par` | values of the parameters of the models, of the network model and of the solver | [Parameters](../models/05_parameters.md) |
| Modelica models (`.mo`) and preassembled models (`.xml`) | models to compile | [Modelica models](../models/09_modelica_models.md) |
| compiled models (`.so`) | models already compiled, standard or user ones | [Modelica models](../models/09_modelica_models.md), [C++ models](../models/07_cpp_models.md) |
| curves (`.crv`) | variables to follow over time | [Outputs](03_outputs.md#curves) |
| final state values (`.fsv`) | variables to write at the end | [Outputs](03_outputs.md#final-state-values) |
| criteria (`.crt`) | limits to check during the simulation | [Criteria](../staticModels/05_criteria.md) |
| dump (`.dmp`) | state of a previous simulation | [Dump and restore](04_dump_restore.md) |

The network file is optional: a simulation can use only the models of the `.dyd` files. The network file
is read in IIDM, the only format supported today (see
[Adding a format](../staticModels/06_adding_a_format.md)).
