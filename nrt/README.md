<!--
    Except where otherwise noted, content in this documentation is Copyright (c)
    2026, RTE (http://www.rte-france.com) and licensed under a
    CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)
    license. All rights reserved.
-->

# Non-regression tests

The non-regression tests (NRT) run a set of simulation cases and compare their results with references, to
detect any change of behavior of Dynaωo.

- Each folder of `data` gathers cases on one topic (a network, a family of models, a solver feature...),
  declared in its `cases.py` file. Some cases of `examples` are also run.
- Each case has its reference results, compared with the new results: curves, timeline, constraints, final
  state values...
- The results are gathered in an HTML report; the viewer displays the curves of the cases that differ.

When a change of behavior is expected, the references of the cases involved are updated with the change.
