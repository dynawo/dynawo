<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Glossary

| Term | Meaning | See |
|---|---|---|
| algebraic restoration | after a mode change, computation of the algebraic variables (and of the derivatives) consistent with the new equations, before the time integration starts again | [Events and modes](solvers/02_events_and_modes.md#restart-after-an-event) |
| algebraic variable, equation | variable whose derivative does not appear in the equations; equation without derivatives | [Variables and equations](models/02_variables_equations.md) |
| BDF | backward differentiation formula, the variable-order integration method of IDA | [IDA](solvers/04_ida.md) |
| calculated variable | value computed from the other variables of a model, which is not an unknown of the system | [Variables and equations](models/02_variables_equations.md#calculated-variables) |
| connection | equation added between two variables of two models: equal potentials, or flows that sum to zero | [Connections](models/04_connections.md) |
| constraint | message of a model when a limit is reached (overload, voltage out of range...), written in the constraints output | [Outputs](simulation/03_outputs.md#constraints) |
| coupling time step | in interactive simulation, period at which the simulation exchanges with other programs | [Real-time simulation](simulation/05_real_time.md#coupling-time-step) |
| criteria | limits checked on the whole simulation (voltages, powers...); a criterion not respected stops the simulation | [Criteria](staticModels/05_criteria.md) |
| curves | values of chosen variables over time | [Outputs](simulation/03_outputs.md#curves) |
| differential variable, equation | variable whose derivative appears in the equations; equation that contains derivatives | [Variables and equations](models/02_variables_equations.md) |
| discrete variable | real, integer or boolean value that only changes at events, computed by the models | [Variables and equations](models/02_variables_equations.md#discrete-variables) |
| dummy derivative | derivative of a state turned into an ordinary unknown by the index reduction of OpenModelica | [Modelica models](models/09_modelica_models.md#index-reduction) |
| dump | binary save of the state of a simulation, from which another simulation can start | [Dump and restore](simulation/04_dump_restore.md) |
| event | instant where a root function changes state and the discrete variables are updated | [Events and modes](solvers/02_events_and_modes.md) |
| external variable | variable of a model whose equation is given by a connection to another model | [Variables and equations](models/02_variables_equations.md#continuous-variables) |
| final state values | values of chosen variables at the end of the simulation | [Outputs](simulation/03_outputs.md#final-state-values) |
| flat start, warm start | initial values of the network taken from the setpoints and nominal voltages (flat), or from the load flow results (warm) | [Network model](models/08_network_model.md#starting-point) |
| global initialization | computation of initial values consistent for the whole system, by the solver | [Initialization](models/06_initialization.md#step-2-global-initialization) |
| IDA | variable time step solver, based on SUNDIALS IDA | [IDA](solvers/04_ida.md) |
| initialization model | second model of a component, used only to compute its initial values | [What is a model](models/01_what_is_a_model.md#initialization-model) |
| Jacobian | matrix of the derivatives of the residuals with respect to the variables, used by the Newton method | [Jacobian](models/03_jacobian.md) |
| KINSOL | algebraic solver of SUNDIALS, used for the restorations, the local initialization and the fixed time step solvers | [Algebraic solvers](solvers/03_algebraic_solvers.md) |
| linearization | export, at a given time, of the system linearized around the current point | [Outputs](simulation/03_outputs.md#linearization) |
| local initialization | computation of the initial values of each model on its own, from its parameters and the static data | [Initialization](models/06_initialization.md#step-1-local-initialization) |
| mode, mode change | set of equations used by a model; a mode change means the equations changed after an event | [Variables and equations](models/02_variables_equations.md#modes) |
| model compiled on the fly | Modelica model described in the `.dyd` file and compiled at the start of the simulation | [Modelica models](models/09_modelica_models.md#preassembled-models-and-models-compiled-on-the-fly) |
| network model | C++ model of all the static components that have no dynamic model of their own | [Network model](models/08_network_model.md) |
| Newton method | iterative method used to solve the nonlinear equations at each step | [Algebraic solvers](solvers/03_algebraic_solvers.md#newton-method) |
| potential, flow | kinds of continuous variables: connected potentials are equal, connected flows sum to zero | [Connections](models/04_connections.md) |
| precision | global precision of the simulation, used to compare values, build the Jacobian and write the outputs | [Simulation loop](simulation/02_simulation_loop.md#precision) |
| preassembled model | Modelica model compiled when Dynaωo is built, used as a `blackBoxModel` in the `.dyd` file | [Modelica models](models/09_modelica_models.md#preassembled-models-and-models-compiled-on-the-fly) |
| residual | value $F(t, y, \dot{y}, z)$ of an equation written as $F = 0$; zero when the equation is satisfied | [Variables and equations](models/02_variables_equations.md#residual-equations) |
| root function | function whose change of state triggers an event | [Variables and equations](models/02_variables_equations.md#root-functions-and-events) |
| silent discrete variable | discrete variable whose change does not require all the work of a restart | [Variables and equations](models/02_variables_equations.md#discrete-variables) |
| SIM, TRAP | fixed time step solvers: backward Euler (SIM) and trapezoidal rule (TRAP) | [Fixed time step solvers](solvers/05_fixed_time_step.md) |
| static model | description of a network component independent of the input format | [Static models](staticModels/README.md) |
| `staticId` | identifier of a component of the network, used to link a dynamic model to it | [Static and dynamic link](staticModels/04_static_dynamic_link.md) |
| timeline | list of the events of the simulation (disconnections, tap changes, protections...) with their time | [Outputs](simulation/03_outputs.md#timeline) |
