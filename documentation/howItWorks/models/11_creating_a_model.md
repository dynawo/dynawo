<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Creating a model

This page gives the steps to add a model to Dynaωo, and what each step relies on. The
[Dynaωo graphical user interface](https://github.com/dynawo/dynawo-graphical-user-interface) can also create models, without writing the files by hand.

## Choosing between Modelica and C++

Most models are written in Modelica: the equations are written once, and the residuals, the root functions,
the discrete equations and the Jacobian are generated. A model is written in C++ only when Modelica cannot
describe it: structure depending on the network, arrays whose size is only known at the simulation,
direct access to the static data (see [C++ models](07_cpp_models.md#why-some-models-are-written-in-c)).

## A Modelica model in the library

The Modelica classes can be written and simulated in [OpenModelica](https://openmodelica.org), with the
Modelica Standard Library 4.1.0 and the Dynaωo library loaded.

1. **Write the Modelica class** in the right package of the library, and add it to the list of the
   package. Reuse the existing connectors and base classes, and follow the per-unit conventions (see
   [Static and dynamic link](../staticModels/04_static_dynamic_link.md)).
2. **Write the initialization model** if the model needs one, with the `_INIT` suffix (see
   [Initialization](06_initialization.md)). Its results are copied to the parameters of the model that have the same name.
3. **Write the external variables file** (`.extvar`) if some variables of the model get their equation
   from a connection (see [Connections](04_connections.md)).
4. **Write the mandatory parameters file** (`.mandatoryParam`): the list of the parameters that must be
   given from outside (see [Parameters](05_parameters.md#scope-of-a-parameter)).
5. **Declare the files** in the build files of the package, so that they are installed with the library.

A model of the library is not usable as is in a simulation: it must be compiled, either as a preassembled
model, or on the fly from a `.dyd` file (see [Modelica models](09_modelica_models.md#preassembled-models-and-models-compiled-on-the-fly)).

## A preassembled model

1. **Write the XML file** of the preassembled model: the Modelica classes it contains, their initialization
   models, and the connections between them.
2. **Add it to the list of the preassembled models** of the products that use it (DynaFlow, DynaWaltz,
   DynaSwing...), so that it is compiled when Dynaωo is built.

When it is built, a description file is generated from the library. It lists the variables and parameters
of the model.

## A C++ model

A C++ model provides by hand everything that is generated for a Modelica model (see [What a model is](01_what_is_a_model.md)):

- the list of its variables, with their nature (differential, algebraic, external...), and of its
  parameters, with their scope;
- the residual equations, their nature, and the Jacobian (see [Jacobian](03_jacobian.md));
- the root functions, the discrete equations and the modes (see
  [Variables and equations](02_variables_equations.md));
- the calculated variables;
- the initialization of its variables;
- the elements that can be connected (see [Connections](04_connections.md)).

The model is compiled into its own library. A checksum is computed from its sources when it is built: it
identifies the version of the model in the dumps (see [Dump and restore](../simulation/04_dump_restore.md)).

## Timeline, constraints and messages

A model can report what happens to it (see [Outputs](../simulation/03_outputs.md)):

| Output | Use | In Modelica |
|---|---|---|
| timeline | an event of the model: a limit reached, a protection tripping, a mode change... | functions of the `Timeline` package |
| constraints | a limit of the model reached, then left | functions of the `Constraint` package |
| errors | values out of their domain: the simulation stops | `assert` |
| end of the simulation | the model requests the end of the simulation | `terminate` |

C++ models can also write messages in the logs.

The messages are not written in the models: a model uses a key, and the text of the key is read in a
dictionary, with its arguments (see [Outputs](../simulation/03_outputs.md#logs-and-messages)). To add a
message, add its key and its text to the dictionary of its kind (timeline, constraint, log, error). The
keys are made available to the Modelica models when Dynaωo is built. Two timeline events that cancel each
other, such as the activation and the deactivation of a limit, can be declared as opposite, so that the
timeline filter removes them when they happen in the same time step.

## Checking the model

- **Unit tests** check the equations, the Jacobian and the events of a C++ model.
- **Example cases** show the model in a small simulation, and check it against a reference.
- **Debug options** help when the model does not behave as expected: values after the local and the global
  initialization, residuals, root functions that change state (see
  [Errors](../simulation/06_errors.md)).
