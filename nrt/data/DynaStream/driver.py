# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite of simulation tools
# for power systems.
"""Drive the DynaStream Nordic external clock NRT case.

The simulation is started and owned by the NRT runner (nrtUtils.TestCase.launch_driven),
which calls: driver.py <jobs file>. Scenario:
  1. +10% on PRefPu/QRefPu of loads 61_1, 62_1, 63_1 in one action message,
     check the references and the increase of the loads active power,
  2. opening of both L4032-4042 breakers in one action message,
     check both breaker states and the line active power,
  3. stop request, which must be sent before the simulation stop time.
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "examples", "DynaStream", "rt-testing-tools", "rt-testing-tools"))
from dynastream_client import DynaStreamClient, set_points  # noqa: E402

LOADS = ("61_1", "62_1", "63_1")
LOAD_STEP = 1.1
BREAKERS = ("L4032-4042_breaker1", "L4032-4042_breaker2")
LINE_P = "NETWORK_L4032-4042_P1_100x"  # curve exported with factor 100 (MW)
OPEN = 1
MAX_STEPS = 3  # steps allowed for an action effect to be observed
REL_TOL = 1e-5  # streamed values are printed with 6 significant digits
TIMEOUT = 60  # seconds per reply or curve, including the simulation initialization
NS = {"dyn": "http://www.rte-france.com/dynawo"}


def read_jobs(jobs_file):
    """Return (control endpoint, output endpoint, stop time) of the first job."""
    job = ET.parse(jobs_file).getroot().find("dyn:job", NS)
    endpoints = {}
    for channel in job.iterfind("dyn:interactiveSettings/dyn:channels/dyn:channel", NS):
        endpoints[channel.get("kind")] = channel.get("endpoint").replace("*", "127.0.0.1")
    return endpoints["INPUT"], endpoints["OUTPUT"], float(job.find("dyn:simulation", NS).get("stopTime"))


def step_until(client, condition, description):
    for _ in range(MAX_STEPS):
        sample = client.step()
        if condition(sample["values"]):
            return sample
    raise RuntimeError("%s not observed after %d steps (t=%g)" % (description, MAX_STEPS, sample["time"]))


def run(control, output, stop_time, timeout=TIMEOUT):
    with DynaStreamClient(control, output, timeout) as client:
        baseline = client.first_sample()["values"]

        references = {}
        for load in LOADS:
            for reference in ("PRefPu", "QRefPu"):
                references["NETWORK_%s_%s" % (load, reference)] = round(LOAD_STEP * baseline["NETWORK_%s_%s" % (load, reference)], 6)
        client.action(*set_points([name + "_value" for name in references], list(references.values())))
        step_until(client, lambda values: all(math.isclose(values[name], value, rel_tol=REL_TOL) for name, value in references.items())
                   and all(values["NETWORK_%s_P" % load] > baseline["NETWORK_%s_P" % load] for load in LOADS),
                   "load step")

        client.action(*set_points(["NETWORK_%s_state_value" % breaker for breaker in BREAKERS], [OPEN] * len(BREAKERS)))
        sample = step_until(client, lambda values: all(values["NETWORK_%s_state" % breaker] == OPEN for breaker in BREAKERS)
                            and abs(values[LINE_P]) < 1., "breakers opening")

        if sample["time"] >= stop_time:
            raise RuntimeError("actions observed too late to test the stop request (t=%g)" % sample["time"])
        client.stop()


def main():
    if len(sys.argv) != 2:
        print("usage: driver.py <jobs file>", file=sys.stderr)
        return 2
    try:
        run(*read_jobs(sys.argv[1]))
    except Exception as exc:
        print("DynaStream driver failed: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
