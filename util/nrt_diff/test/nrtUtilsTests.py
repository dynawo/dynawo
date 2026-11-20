# -*- coding: utf-8 -*-

# Copyright (c) 2021, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source time domain
# simulation tool for power systems.

import os
import sys
import unittest

try:
    nrtDiff_dir = os.environ["DYNAWO_NRT_DIFF_DIR"]
    sys.path.append(nrtDiff_dir)
    import nrtUtils
except:
    print("Failed to import non-regression test diff")
    sys.exit(1)


class TestBasicNrtUtils(unittest.TestCase):
    def test_interactive_job_detection(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        interactive_job = os.path.join(root, "examples", "DynaStream", "Nordic", "Nordic_nrt.jobs")
        regular_job = os.path.join(os.path.dirname(__file__), "cases", "IEEE14.jobs")
        interactive = nrtUtils.TestCase("0", "interactive", "", interactive_job, 1, "ALLOWED", [0])
        regular = nrtUtils.TestCase("1", "regular", "", regular_job, 1, "ALLOWED", [0])
        self.assertTrue(interactive.interactive_)
        self.assertFalse(regular.interactive_)

    def test_launch(self):
        # launching a job without an installed launcher would trigger a full (silent) Dynawo build
        launcher = os.path.join(os.environ.get("DYNAWO_INSTALL_DIR", ""), "bin", "launcher")
        if not os.access(launcher, os.X_OK):
            self.skipTest("Dynawo launcher not installed: " + launcher)
        case_path = os.path.join(os.path.dirname(__file__), "cases")
        test = nrtUtils.TestCase("case_0", "cases", "Test case", os.path.join(
            case_path, "IEEE14.jobs"), 1, "ALLOWED", [0])
        test.launch(5)
        self.assertFalse(test.tooLong_)
        self.assertEqual(test.code_, 0)


# the main function
if __name__ == "__main__":
    unittest.main()
