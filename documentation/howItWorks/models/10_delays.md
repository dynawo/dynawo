<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Delays

A delay gives the value that an expression had some time ago: $x(t - \tau)$. Delays are written in Modelica
models with the `delay()` operator, with a delay time $\tau$ and a maximum delay.

![Delays: principle, buffer of past values and start of a delay](../images/delay.jpeg)

## How past values are kept

The solver does not keep the history of the variables, so each delayed expression has its own buffer of past
values:

- at each accepted time step, the current value of the expression is recorded with its time;
- values older than the maximum delay are dropped;
- the delayed value is obtained by linear interpolation between the two recorded values around
  $t - \tau$.

A delay time larger than the maximum delay, or negative, stops the simulation with an error.

## Start of a delay

During the first $\tau$ seconds of the simulation, there is no past value yet: the delayed expression
keeps its initial value.

Each delay adds a root function to its model, which changes state when the time reaches the delay time. At
this event, the delay starts giving the recorded past values, and the model reports a mode change with a
Jacobian update (see [Modes](02_variables_equations.md#modes)).

## Dumps

The buffers of past values are part of the state of the model: they are saved in a dump and restored when a
simulation restarts from it.
