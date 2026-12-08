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
import runpy
import sys
import unittest
from unittest import mock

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
        interactive_job = os.path.join(root, "examples", "DynaStream", "Nordic", "Nordic_external_clock_nrt.jobs")
        internal_job = os.path.join(root, "examples", "DynaStream", "Nordic", "Nordic_internal_clock_nrt.jobs")
        regular_job = os.path.join(os.path.dirname(__file__), "cases", "IEEE14.jobs")
        interactive = nrtUtils.TestCase("0", "interactive", "", interactive_job, 1, "ALLOWED", [0])
        internal = nrtUtils.TestCase("1", "internal", "", internal_job, 1, "ALLOWED", [0])
        regular = nrtUtils.TestCase("1", "regular", "", regular_job, 1, "ALLOWED", [0])
        self.assertTrue(interactive.interactive_)
        self.assertTrue(internal.interactive_)
        self.assertFalse(regular.interactive_)

    def test_dynastream_job_names_and_output_directories(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        expected = [
            ("Nordic_external_clock_nrt.jobs", "outputs_external_clock_nrt"),
            ("Nordic_internal_clock_nrt.jobs", "outputs_internal_clock_nrt"),
        ]
        for job_name, output_name in expected:
            jobs_file = os.path.join(root, "examples", "DynaStream", "Nordic", job_name)
            self.assertTrue(os.path.isfile(jobs_file))
            test_case = nrtUtils.TestCase("0", "DynaStream", "", jobs_file, 1, "ALLOWED", [0])
            self.assertEqual(len(test_case.jobs_), 1)
            job = test_case.jobs_[0]
            self.assertEqual(os.path.basename(job.output_dir_), output_name)
            self.assertEqual(os.path.basename(job.compilation_dir_), "compilation")
            self.assertEqual(os.path.basename(os.path.dirname(job.compilation_dir_)), output_name)

        cases_file = os.path.join(root, "nrt", "data", "DynaStream", "cases.py")
        cases = runpy.run_path(cases_file)["test_cases"]
        self.assertEqual([os.path.basename(case[2]) for case in cases], [job[0] for job in expected])

    def test_dynastream_clock_launcher_dispatch(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        jobs_dir = os.path.join(root, "examples", "DynaStream", "Nordic")
        external = nrtUtils.TestCase("0", "external", "", os.path.join(
            jobs_dir, "Nordic_external_clock_nrt.jobs"), 1, "ALLOWED", [0])
        internal = nrtUtils.TestCase("1", "internal", "", os.path.join(
            jobs_dir, "Nordic_internal_clock_nrt.jobs"), 1, "ALLOWED", [0])

        with mock.patch.dict(os.environ, {"DYNAWO_ENV_DYNAWO": "dynawo"}):
            with mock.patch.object(external, "launch_dynastream", return_value=(0, "", "")) as dynastream_launcher:
                with mock.patch.object(external, "launch_command") as regular_launcher:
                    external.launch(1)
            dynastream_launcher.assert_called_once()
            regular_launcher.assert_not_called()

            with mock.patch.object(internal, "launch_dynastream") as dynastream_launcher:
                with mock.patch.object(internal, "launch_command", return_value=(0, "", "")) as regular_launcher:
                    internal.launch(1)
            dynastream_launcher.assert_not_called()
            regular_launcher.assert_called_once()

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
