<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Events and modes

An event is handled in four stages: the solver detects that root functions changed state, the models update
their discrete variables, the models report their mode changes, and the solver restarts if needed.

![Events and modes: root detection, discrete propagation, mode evaluation and algebraic restoration](../images/events_and_modes.jpeg)

The model side (root functions, discrete variables, modes) is described in
[Variables and equations](../models/02_variables_equations.md).

## Root detection

After each step, the solver compares the state of every root function with its state at the previous step.
If at least one of them changed, an event happened during the step.

| Solver | Time of the event |
|---|---|
| IDA | located inside the step: the step ends at the time of the change |
| SIM, TRAP | end of the step in which the change is detected |

## Propagation of discrete variables

When an event is detected, the models update their discrete variables. A new discrete value can activate
other root functions, which change other discrete variables... The update is therefore repeated:

1. the models update their discrete variables;
2. if a discrete variable used by the discrete equations changed, the root functions are evaluated again
   and the update starts again;
3. otherwise the discrete variables are stable.

The simulation stops with an error if the discrete variables are still not stable after 10 updates.

With `enableSilentZ` (default), the solver uses the silent discrete variables: a change of a discrete
variable that is not used by any discrete equation does not trigger a new update.

The solver then tells the simulation which kind of discrete variables changed:

| Change | Consequence |
|---|---|
| discrete variables used in the continuous equations | the outputs are stored; the residuals changed |
| discrete variables only used in the discrete equations | the outputs are stored; the residuals did not change |

## Mode changes

Once the discrete variables are stable, each model evaluates its modes. The mode change of the whole
system is the most demanding one among all models:

| Mode change | What changed | What the solver does |
|---|---|---|
| none | nothing in the structure of the equations | goes on |
| differential | the differential equations | IDA is restarted (see [IDA](04_ida.md#restart-after-a-mode-change)); nothing for SIM and TRAP |
| algebraic | the algebraic equations | the algebraic variables are recomputed; IDA is then restarted |
| algebraic with Jacobian update | the algebraic equations, so much that the Jacobian must be recomputed | same, starting with a new Jacobian; SIM and TRAP also recompute the Jacobian at the next step |

On a mode change, the simulation stores the outputs just before the event, then asks the solver to
restart.

## Restart after an event

The restart after a mode change is an **algebraic restoration**: the time is frozen, the differential
variables are fixed, and the algebraic variables are recomputed so that the algebraic equations are
satisfied again (see [Algebraic solvers](03_algebraic_solvers.md)). Then, depending on the solver, the
derivatives are recomputed from the new values.

The nature of each variable and equation (differential or algebraic) is updated before the restoration:
it can change with the mode.

`minimumModeChangeTypeForAlgebraicRestoration` gives the lowest mode change that triggers a restoration:
`ALGEBRAIC_MODE` (default) or `ALGEBRAIC_J_UPDATE_MODE`. Lower mode changes do not trigger any
restoration.

The new values may change the state of root functions. After each restoration, the root functions are
evaluated again; if some of them changed, the discrete variables are propagated, the modes are evaluated,
and a new restoration is done if the mode change requires it. The simulation stops with an error after 10
restorations at the same time.

The restorations after an algebraic mode change, after a mode change with Jacobian update, and during the
global initialization each have their own settings (see [Algebraic solvers](03_algebraic_solvers.md)).

With `optimizeReinitAlgebraicResidualsEvaluations` (default), the first evaluation of the residuals of a
restoration only computes the equations of the models whose mode changed: the other residuals are already
zero.
