#!/usr/bin/env python3
# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source time domain
# simulation tool for power systems.
"""Drive Nordic_external_clock.jobs through a short scenario.

1. increase by 10% the active and reactive power references of loads 61_1,
   62_1 and 63_1 in a single action message,
2. open both breakers of line L4032-4042 in a single action message,
3. close them again, then stop the simulation.

Start the job with --interactive first, then run this script from any
directory. Requires pyzmq; matplotlib is only needed for --plot.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rt-testing-tools", "rt-testing-tools"))
from dynastream_client import DynaStreamClient, set_points  # noqa: E402

LOADS = ("61_1", "62_1", "63_1")
LOAD_STEP = 1.1
BREAKERS = ("L4032-4042_breaker1", "L4032-4042_breaker2")
OPEN, CLOSED = 1, 2
STEPS_BETWEEN_ACTIONS = 3


def load_step_actions(sample):
    """Action strings setting PRefPu/QRefPu of LOADS to LOAD_STEP times their current value."""
    models, values = [], []
    for load in LOADS:
        for reference in ("PRefPu", "QRefPu"):
            models.append("NETWORK_%s_%s_value" % (load, reference))
            values.append(round(LOAD_STEP * sample["values"]["NETWORK_%s_%s" % (load, reference)], 6))
    return set_points(models, values)


def breaker_actions(state):
    return set_points(["NETWORK_%s_state_value" % breaker for breaker in BREAKERS], [state] * len(BREAKERS))


def check(sample, expected):
    for name, value in expected.items():
        if abs(sample["values"][name] - value) > 1e-4:
            raise RuntimeError("action not observed at t=%g: %s=%g, expected %g"
                               % (sample["time"], name, sample["values"][name], value))


def plot(samples, output):
    import matplotlib.pyplot as plt

    times = [sample["time"] for sample in samples]
    panels = [["NETWORK_%s_P" % load for load in LOADS],
              ["NETWORK_%s_state" % breaker for breaker in BREAKERS],
              ["NETWORK_L4032-4042_P1_100x"]]
    fig, axes = plt.subplots(len(panels), 1, sharex=True, constrained_layout=True)
    for ax, names in zip(axes, panels):
        for name in names:
            ax.step(times, [sample["values"][name] for sample in samples], where="post", label=name)
        ax.legend(fontsize="small")
        ax.grid(True)
    axes[-1].set_xlabel("Simulation time (s)")
    fig.savefig(output)
    plt.close(fig)
    print("Saved %s" % output)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--control", default="tcp://localhost:5555")
    parser.add_argument("--output", default="tcp://localhost:5556")
    parser.add_argument("--timeout", type=float, default=60, help="seconds per reply or curve (default: 60)")
    parser.add_argument("--plot", metavar="FILE", help="save the streamed curves in FILE (requires matplotlib)")
    args = parser.parse_args()

    with DynaStreamClient(args.control, args.output, args.timeout) as client:
        samples = [client.first_sample()]

        def steps(count=STEPS_BETWEEN_ACTIONS):
            samples.extend(client.step() for _ in range(count))

        steps()
        actions = load_step_actions(samples[-1])
        client.action(*actions)
        steps()
        check(samples[-1], {action.split(",")[0][:-len("_value")]: float(action.split(",")[2]) for action in actions})

        client.action(*breaker_actions(OPEN))
        steps()
        check(samples[-1], {"NETWORK_%s_state" % breaker: OPEN for breaker in BREAKERS})

        client.action(*breaker_actions(CLOSED))
        steps()
        check(samples[-1], {"NETWORK_%s_state" % breaker: CLOSED for breaker in BREAKERS})

        print("All actions observed in the streamed curves")
        client.stop()

    if args.plot:
        plot(samples, args.plot)


if __name__ == "__main__":
    try:
        main()
    except (TimeoutError, RuntimeError, KeyError) as error:
        print("scenario failed: %s" % error, file=sys.stderr)
        sys.exit(1)
