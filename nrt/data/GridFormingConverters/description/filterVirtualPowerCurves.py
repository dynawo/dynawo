# -*- coding: utf-8 -*-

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

"""
Build small curves files for the documentation of the virtual power test cases.

The reference curves of these test cases are recorded every 0.1 ms around the events, i.e. about
5000 lines per file: plotting them directly with pgfplots makes the compilation of
GridFormingConvertersVirtualPower.tex very slow. This script writes, next to it, a filtered copy of each
reference file with the same columns and the same separator, keeping a line when:
  - it is the first or the last line of the file;
  - at least MAX_TIME_STEP seconds have elapsed since the last kept line;
  - or one of the curves has changed by more than MAX_VARIATION since the last kept line.
Slow parts of the curves are thus strongly thinned out, while fast transients (fault, phase jump,
current saturation) are kept with their full resolution.

Run it again each time the reference curves of these test cases are updated:
    python3 filterVirtualPowerCurves.py
"""

import csv
import os

MAX_TIME_STEP = 5e-3   # in s
MAX_VARIATION = 1e-2   # in the unit of each curve (p.u. or rad)

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = {
    "VirtualPowerSmibFault.csv": "../SMIB/DynGFMVSMVirtualPower/Fault/reference/outputs/curves/curves.csv",
    "VirtualPowerSmibPhaseJump.csv": "../SMIB/DynGFMVSMVirtualPower/PhaseJump/reference/outputs/curves/curves.csv",
    "VirtualPowerPlantControlFault.csv": "../PlantControl/VirtualPower/Fault/reference/outputs/curves/curves.csv",
    "VirtualPowerPlantControlPhaseJump.csv": "../PlantControl/VirtualPower/PhaseJump/reference/outputs/curves/curves.csv",
}


def filter_curves(source, destination):
    with open(source, newline="") as f:
        rows = [row for row in csv.reader(f, delimiter=";") if row]
    header, lines = rows[0], rows[1:]
    values = [[float(x) for x in line if x.strip() != ""] for line in lines]

    kept = [0]
    for i in range(1, len(values)):
        last = values[kept[-1]]
        if (i == len(values) - 1
                or values[i][0] - last[0] >= MAX_TIME_STEP
                or any(abs(a - b) > MAX_VARIATION for a, b in zip(values[i][1:], last[1:]))):
            kept.append(i)

    with open(destination, "w", newline="") as f:
        writer = csv.writer(f, delimiter=";", lineterminator="\n")
        writer.writerow(header)
        for i in kept:
            writer.writerow(lines[i])
    return len(lines), len(kept)


if __name__ == "__main__":
    for name, reference in CASES.items():
        n_in, n_out = filter_curves(os.path.join(HERE, reference), os.path.join(HERE, name))
        print("{}: {} -> {} lines".format(name, n_in, n_out))
