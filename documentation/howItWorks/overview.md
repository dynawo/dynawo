<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Overview

Dynaωo simulates the dynamic behavior of a power system. It solves over time a system of
differential-algebraic equations built from a description of the network and from dynamic models.

## One core, several tools

The Dynaωo suite contains several tools, each for one kind of study:

| Tool | Study |
|---|---|
| DynaFlow | steady state |
| DySym | short circuits |
| DynaWaltz | long-term stability |
| DynaSwing | short-term stability |
| DynaWave | systems with many power electronics converters (quasi-EMT) |
| DynaStream | real time, digital twins, hardware in the loop |

They all use the core described in these pages. What changes from one tool to the other is the choice of
the models (more or less detailed, with or without the fast dynamics) and of the solver: a fixed time step
solver is usually chosen for long simulations where only the slow dynamics matter, and IDA when the fast
dynamics matter (see [Solvers](solvers/README.md)). The examples of the repository are sorted by tool.

## Main building blocks

| Block | Role | Explained in |
|---|---|---|
| static models | description of the network independent of its input format: components, topology, static values | [Static models](staticModels/README.md) |
| models | dynamic behavior of the components: variables, equations, events; written in C++ or in Modelica | [Models](models/README.md) |
| modeler | assembly of all the models and of their connections into a single system | [Connections](models/04_connections.md) |
| solvers | time integration of the system, handling of events | [Solvers](solvers/README.md) |
| simulation | reading of the inputs, initialization, time loop, outputs | [Simulation](simulation/README.md) |

## From the inputs to a solved system

1. The simulation reads its inputs (see [Inputs](simulation/01_inputs.md)).
2. The network file gives the static description of the network. Components without a dynamic model of
   their own are simulated by the network model (see [Network model](models/08_network_model.md)).
3. The `.dyd` files give the other dynamic models and their connections; the `.par` files give the values
   of their parameters. Modelica models are compiled if needed.
4. All the models are assembled into one system: their variables are put end to end, and the connections
   add equations between them (see [Connections](models/04_connections.md)).
5. The solver sees only this system: residuals $F$, Jacobian $J$, root functions $G$ (see
   [Solver interface](solvers/01_solver_interface.md)). The models handle their discrete variables
   themselves.
6. The simulation initializes the system, then asks the solver for one step after the other, and writes the
   outputs (see [Simulation loop](simulation/02_simulation_loop.md)).
7. At the end, the state of the dynamic models can be copied back into the static description, to write
   the final state of the network (see [Static and dynamic link](staticModels/04_static_dynamic_link.md)).

## Where things are in the sources

| Folder of `dynawo/sources` | Content | Explained in |
|---|---|---|
| `API` | readers and writers of the input and output files | [Inputs](simulation/01_inputs.md), [Outputs](simulation/03_outputs.md) |
| `Common` | utilities shared by all parts: messages and dictionaries, errors, sparse matrices | |
| `Modeler/DataInterface` | static models and input formats | [Static models](staticModels/README.md) |
| `Modeler/Common` | common description of a model, assembly, connections, delays | [Models](models/README.md) |
| `Modeler/ModelManager` | link with the models compiled from Modelica | [Modelica models](models/09_modelica_models.md) |
| `Models/CPP` | C++ models, including the network model | [C++ models](models/07_cpp_models.md), [Network model](models/08_network_model.md) |
| `Models/Modelica` | Modelica library and preassembled models | [Modelica models](models/09_modelica_models.md) |
| `ModelicaCompiler` | compilation of Modelica models | [Modelica models](models/09_modelica_models.md) |
| `Solvers` | time integration and algebraic solvers | [Solvers](solvers/README.md) |
| `Simulation` | simulation loop, dumps, interactive simulation | [Simulation](simulation/README.md) |
| `RT` | exchanges with other programs in interactive simulation | [Real-time simulation](simulation/05_real_time.md) |
| `Launcher` | command-line entry point | |
