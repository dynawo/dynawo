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
import tempfile
import unittest
from unittest import mock

try:
    nrtDiff_dir = os.environ["DYNAWO_NRT_DIFF_DIR"]
    sys.path.append(nrtDiff_dir)
    import nrtUtils
except:
    print("Failed to import non-regression test diff")
    sys.exit(1)


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


class TestBasicNrtUtils(unittest.TestCase):
    def test_interactive_job_detection(self):
        jobs_dir = os.path.join(ROOT, "examples", "DynaStream", "Nordic")
        external = nrtUtils.TestCase("0", "external", "", os.path.join(jobs_dir, "Nordic_external_clock_nrt.jobs"), 1, "ALLOWED", [0])
        internal = nrtUtils.TestCase("1", "internal", "", os.path.join(jobs_dir, "Nordic_internal_clock_nrt.jobs"), 1, "ALLOWED", [0])
        regular = nrtUtils.TestCase("2", "regular", "", os.path.join(os.path.dirname(__file__), "cases", "IEEE14.jobs"), 1, "ALLOWED", [0])
        self.assertTrue(external.interactive_)
        self.assertTrue(internal.interactive_)
        self.assertFalse(regular.interactive_)

    def test_dynastream_cases(self):
        cases = runpy.run_path(os.path.join(ROOT, "nrt", "data", "DynaStream", "cases.py"))["test_cases"]
        expected = [
            ("Nordic_external_clock_nrt.jobs", "outputs_external_clock_nrt", True),
            ("Nordic_internal_clock_nrt.jobs", "outputs_internal_clock_nrt", False),
        ]
        self.assertEqual(len(cases), len(expected))
        for case, (job_name, output_name, driven) in zip(cases, expected):
            self.assertEqual(os.path.basename(case[2]), job_name)
            self.assertEqual(len(case) > 6, driven)
            if driven:
                self.assertTrue(os.path.isfile(case[6]))
            job = nrtUtils.TestCase("0", case[0], case[1], case[2], case[3], case[4], case[5]).jobs_
            self.assertEqual(len(job), 1)
            self.assertEqual(os.path.basename(job[0].output_dir_), output_name)
            self.assertEqual(os.path.relpath(job[0].compilation_dir_, job[0].output_dir_), "compilation")

    def test_driver_dispatch(self):
        jobs_file = os.path.join(os.path.dirname(__file__), "cases", "IEEE14.jobs")
        driven = nrtUtils.TestCase("0", "driven", "", jobs_file, 1, "ALLOWED", [0], driver="driver.py")
        regular = nrtUtils.TestCase("1", "regular", "", jobs_file, 1, "ALLOWED", [0])
        with mock.patch.dict(os.environ, {"DYNAWO_ENV_DYNAWO": "dynawo"}):
            for case, driven_expected in ((driven, True), (regular, False)):
                with mock.patch.object(case, "launch_driven", return_value=(0, b"", b"")) as driven_launcher, \
                        mock.patch.object(case, "launch_command", return_value=(0, b"", b"")) as regular_launcher:
                    case.launch(1)
                self.assertEqual(driven_launcher.called, driven_expected)
                self.assertEqual(regular_launcher.called, not driven_expected)
                self.assertTrue(case.ok_)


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
class TestDrivenLaunch(unittest.TestCase):
    """nrtUtils.TestCase.launch_driven with real processes: a fake simulation and a fake driver."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.case = nrtUtils.TestCase("0", "driven", "", "/nonexistent.jobs", 1, "ALLOWED", [0])

    def tearDown(self):
        self.tmp.cleanup()

    def launch(self, simulation, driver, timeout=1):
        self.case.driver_ = os.path.join(self.tmp.name, "driver.py")
        with open(self.case.driver_, "w") as f:
            f.write(driver)
        pid_file = os.path.join(self.tmp.name, "pid")
        # the fake simulation writes its pid so that the test can check it does not survive the launch
        command = [sys.executable, "-c", "import os, sys, time; open(%r, 'w').write(str(os.getpid())); %s" % (pid_file, simulation)]
        code, _, _ = self.case.launch_driven(command, timeout)
        with open(pid_file) as f:
            pid = int(f.read())
        return code, pid

    def assertNotRunning(self, pid):
        with self.assertRaises(OSError):
            os.kill(pid, 0)

    def test_simulation_code_when_driver_succeeds(self):
        code, _ = self.launch("time.sleep(0.5); sys.exit(0)", "import time; time.sleep(0.2)")
        self.assertEqual(code, 0)
        code, _ = self.launch("time.sleep(0.5); sys.exit(3)", "import time; time.sleep(0.2)")
        self.assertEqual(code, 3)

    def test_driver_failure_kills_simulation(self):
        code, pid = self.launch("time.sleep(30)", "import time, sys; time.sleep(0.2); sys.exit(1)")
        self.assertEqual(code, 1)
        self.assertNotRunning(pid)

    def test_driver_timeout_kills_simulation(self):
        code, pid = self.launch("time.sleep(30)", "import time; time.sleep(30)", timeout=0.01)
        self.assertEqual(code, nrtUtils.ERROR_TOO_LONG)
        self.assertNotRunning(pid)

    def test_simulation_ignoring_stop_is_killed(self):
        with mock.patch.object(nrtUtils, "DRIVER_STOP_GRACE", 0.5):
            code, pid = self.launch("time.sleep(30)", "import time; time.sleep(0.2)")
        self.assertEqual(code, nrtUtils.ERROR_TOO_LONG)
        self.assertNotRunning(pid)


if __name__ == "__main__":
    unittest.main()
