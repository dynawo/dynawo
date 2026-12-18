# -*- coding: utf-8 -*-

# Copyright (c) 2015-2019, RTE (http://www.rte-france.com)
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
import shutil
import sys
import tempfile
import unittest


nrtDiff_dir = os.environ["DYNAWO_NRT_DIFF_DIR"]
sys.path.append(nrtDiff_dir)
import curvesUtils
import nrtDiff
import settings

##
# Write a Dynawo HDF5 curves file (datasets of CRVHdf5Exporter) from a Dynawo csv curves file
def csvToHdf5Curves(csv_path, h5_path):
    import h5py
    with open(csv_path) as csv_file:
        header = csv_file.readline().rstrip("\n").split(";")
        while header and header[-1] == "":
            header.pop()
        rows = []
        for line in csv_file:
            fields = line.rstrip("\n").split(";")
            if fields[0] != "":
                rows.append([float(field) for field in fields[:len(header)]])
    with h5py.File(h5_path, "w") as h5_file:
        h5_file["time"] = [row[0] for row in rows]
        h5_file["data"] = [row[1:] for row in rows]
        h5_file["curve_names"] = [name.encode("utf-8") for name in header[1:]]

# The tests below check the DTW distance messages: the time-aligned error is checked in TestnrtDiffTimeAlignedError
class DTWOnlyTestCase(unittest.TestCase):
    def setUp(self):
        self.max_time_aligned_error = settings.max_time_aligned_error
        settings.max_time_aligned_error = None

    def tearDown(self):
        settings.max_time_aligned_error = self.max_time_aligned_error

class TestnrtDiffTimeAlignedError(unittest.TestCase):
    def test_step(self):
        times = [0., 1., 2., 2., 3., 10.]
        values = [0., 0., 0., 1., 1., 1.]
        self.assertEqual(nrtDiff.TimeAlignedError(times, values, times, values), 0.)
        # same curve with other intermediate points: no error
        self.assertAlmostEqual(nrtDiff.TimeAlignedError(times, values, [0., 0.3, 1.7, 2., 2., 2.4, 10.], [0., 0., 0., 0., 1., 1., 1.]), 0.)
        # step shifted by 0.5 s on a 10 s time range
        self.assertAlmostEqual(nrtDiff.TimeAlignedError(times, values, [0., 1., 2.5, 2.5, 3., 10.], values), 0.05)
        # step shifted by 1e-5 s: negligible
        self.assertLess(nrtDiff.TimeAlignedError(times, values, [0., 1., 2.00001, 2.00001, 3., 10.], values), 1e-5)
        # large values are compared relatively
        self.assertAlmostEqual(nrtDiff.TimeAlignedError(times, [100. * v for v in values], [0., 1., 2.5, 2.5, 3., 10.], [100. * v for v in values]), 0.05)

    def test_shifted_curves_csv(self):
        # a step shifted in time is within the DTW tolerance but not within the time-aligned error tolerance
        tmp_dir = tempfile.mkdtemp()
        try:
            path_left = os.path.join(tmp_dir, "curves.csv")
            path_right = os.path.join(tmp_dir, "curves_shifted.csv")
            with open(path_left, "w") as f:
                f.write("time;MODEL_running;\n0;1;\n1;1;\n2;1;\n2;-1;\n3;-1;\n10;-1;\n")
            with open(path_right, "w") as f:
                f.write("time;MODEL_running;\n0;1;\n1;1;\n2;1;\n3;1;\n3;-1;\n10;-1;\n")
            max_time_aligned_error = settings.max_time_aligned_error
            settings.max_time_aligned_error = None
            (return_value, message) = nrtDiff.CompareTwoFiles(path_left, '|', path_right, '|')
            self.assertNotEqual(return_value, nrtDiff.DIFFERENT)
            settings.max_time_aligned_error = max_time_aligned_error
            (return_value, message) = nrtDiff.CompareTwoFiles(path_left, '|', path_right, '|')
            self.assertEqual(return_value, nrtDiff.DIFFERENT)
            self.assertTrue("1 time-aligned errors , MODEL_running (time-aligned error 2.00e-01)" in message)
            self.assertTrue(" , max time-aligned error 2.00e-01 (tolerance " in message)
        finally:
            shutil.rmtree(tmp_dir)

class TestnrtDiffHdf5Curves(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp_dir)

    def copyCurves(self, name):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        case_dir = os.path.join(self.tmp_dir, name)
        os.mkdir(case_dir)
        shutil.copyfile(os.path.join(dir_path, name + ".csv"), os.path.join(case_dir, "curves.csv"))
        if curvesUtils.isHdf5Available():
            csvToHdf5Curves(os.path.join(dir_path, name + ".csv"), os.path.join(case_dir, "curves.h5"))
        return case_dir

    @unittest.skipUnless(curvesUtils.isHdf5Available(), "h5py is not installed")
    def test_same_results_as_csv(self):
        left_dir = self.copyCurves("curves")
        for name in ["curves", "curves2", "curves3"]:
            right_dir = left_dir if name == "curves" else self.copyCurves(name)
            self.assertEqual(nrtDiff.H5CloseEnough(os.path.join(left_dir, "curves.h5"), os.path.join(right_dir, "curves.h5")),
                             nrtDiff.CSVCloseEnough(os.path.join(left_dir, "curves.csv"), os.path.join(right_dir, "curves.csv"), True))
            (status_csv, message_csv) = nrtDiff.CompareTwoFiles(os.path.join(left_dir, "curves.csv"), '|', os.path.join(right_dir, "curves.csv"), '|')
            (status_h5, message_h5) = nrtDiff.CompareTwoFiles(os.path.join(left_dir, "curves.h5"), '|', os.path.join(right_dir, "curves.h5"), '|')
            self.assertEqual(status_h5, status_csv)
            self.assertEqual(message_h5, message_csv.replace("curves.csv", "curves.h5"))

    @unittest.skipUnless(curvesUtils.isHdf5Available(), "h5py is not installed")
    def test_missing_curves(self):
        import h5py
        for side, names in [("left", ["A", "B"]), ("right", ["A", "C"])]:
            os.mkdir(os.path.join(self.tmp_dir, side))
            with h5py.File(os.path.join(self.tmp_dir, side, "curves.h5"), "w") as h5_file:
                h5_file["time"] = [0., 1., 2., 2., 3.]
                h5_file["data"] = [[0., 1.], [0., 1.], [0., 1.], [1., 1.], [1., 1.]]
                h5_file["curve_names"] = [name.encode("utf-8") for name in names]
        (status, message) = nrtDiff.CompareTwoFiles(os.path.join(self.tmp_dir, "left", "curves.h5"), '|', os.path.join(self.tmp_dir, "right", "curves.h5"), '|')
        self.assertEqual(status, nrtDiff.MISSING_DATA_BOTH_SIDES)
        self.assertEqual(message, "B, C missing in one file")

    def test_without_h5py(self):
        # without h5py, HDF5 curves cannot be compared: the comparison must fail instead of passing silently
        left_dir = os.path.join(self.tmp_dir, "left")
        right_dir = os.path.join(self.tmp_dir, "right")
        for (directory, content) in [(left_dir, b"left"), (right_dir, b"right")]:
            os.mkdir(directory)
            with open(os.path.join(directory, "curves.h5"), "wb") as h5_file:
                h5_file.write(content)
        is_hdf5_available = curvesUtils.isHdf5Available
        curvesUtils.isHdf5Available = lambda: False
        try:
            (status, message) = nrtDiff.CompareTwoFiles(os.path.join(left_dir, "curves.h5"), '|', os.path.join(right_dir, "curves.h5"), '|')
        finally:
            curvesUtils.isHdf5Available = is_hdf5_available
        self.assertEqual(status, nrtDiff.DIFFERENT)
        self.assertTrue("h5py" in message)

class TestnrtDiffCompareTwoFiles(DTWOnlyTestCase):
    def test_log(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "dynawo.log"), '|', os.path.join(dir_path, "dynawo2.log"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        message = message.replace(":  ", ": ")
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        self.assertEqual(message, "nrt_diff/test/dynawo.log: 2 differences")

    def test_curves_different(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "curves.csv"), '|', os.path.join(dir_path, "curves2.csv"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        self.assertEqual(set(message.split(' , ')), {"nrt_diff/test/curves.csv: 6 absolute errors coming from more than 5 curves", "max DTW 72.8 (tolerance 0.1), comparison stopped after 6 curves out of tolerance: other curves may need a higher tolerance"})

    def test_curves_xml(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "curves.xml"), '|', os.path.join(dir_path, "curves2.xml"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        self.assertEqual(message, "nrt_diff/test/curves.xml: 1 absolute errors , NETWORK_BELLAP41_U_value (DTW 49.499) , max DTW 49.499 (tolerance 0.1)")

    def test_curves_max_dtw(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        settings.dtw_exceptions = {"curves3.csv" : 73, "curves3.xml" : 50}
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "curves.csv"), '|', os.path.join(dir_path, "curves3.csv"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "curves.xml"), '|', os.path.join(dir_path, "curves3.xml"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        settings.dtw_exceptions = {}
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "curves.csv"), '|', os.path.join(dir_path, "curves3.csv"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        self.assertEqual(set(message.split(' , ')), {"nrt_diff/test/curves.csv: 6 absolute errors coming from more than 5 curves", "max DTW 72.8 (tolerance 0.1), comparison stopped after 6 curves out of tolerance: other curves may need a higher tolerance"})
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "curves.xml"), '|', os.path.join(dir_path, "curves3.xml"), '|')
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        self.assertEqual(message, "nrt_diff/test/curves.xml: 1 absolute errors , NETWORK_BELLAP41_U_value (DTW 49.499) , max DTW 49.499 (tolerance 0.1)")


    def test_timeline_log(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "timeline.log"), '|', os.path.join(dir_path, "timeline2.log"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "timeline.log"), '|', os.path.join(dir_path, "timeline3.log"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        message = message.replace(":  ", ": ")
        self.assertEqual(message, "nrt_diff/test/timeline.log: 1 difference")

    def test_timeline_xml(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "timeline.xml"), '|', os.path.join(dir_path, "timeline2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "timeline.xml"), '|', os.path.join(dir_path, "timeline3.xml"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        message = message.replace(":  ", ": ")
        self.assertEqual(message, "nrt_diff/test/timeline.xml: 1 difference")

    def test_other_xml(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "result.xml"), '|', os.path.join(dir_path, "result2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(message, "Problem with result.xml")

    def test_output_iidm(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "outputIIDM.xml"), '|', os.path.join(dir_path, "outputIIDM2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(message, "nrt_diff/test/outputIIDM.xml: 2 different output values\n[ERROR] attribute bus of object BVIL7T 1 (type generator) value: FSLACK11 is not in the equivalent object on right side\n[ERROR] attribute v of object FF11 (type bus) has different values (delta = 1) \n")

    def test_output_iidm_powsybl(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "outputIIDMPowSybl.xml"), '|', os.path.join(dir_path, "outputIIDMPowSybl2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)

    def test_output_iidm_powsybl_nbk(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "outputIIDMPowSyblNbk.xml"), '|', os.path.join(dir_path, "outputIIDMPowSyblNbk2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.maxDiff = None
        self.assertEqual(message, "nrt_diff/test/outputIIDMPowSyblNbk.xml: 7 different output values\n\
[ERROR] attribute nodes of object S1VL2_0 (type bus) value: 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23 \
has another value on right side (value: 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,18,19,20,21,22,23)\n\
[ERROR] attribute node2 of object S1VL2_BBS1_TWT_DISCONNECTOR (type switch) value: 2 has another value on right side (value: 3)\n\
[ERROR] attribute tapPosition of object TWT_phaseTapChanger (type phaseTapChanger) has different values (delta = 2) \n\
[ERROR] attribute v of object S1VL1_0 (type bus) has different values (delta = 1) \n\
[ERROR] attribute p of object LD1 (type load) has different values (delta = 0.2) \n\
[ERROR] attribute p2 of object TWT (type twoWindingsTransformer) has different values (delta = 0.0091) \n\
[ERROR] attribute q1 of object LINE_S2S3 (type line) has different values (delta = 0.0071) \n")

    def test_constraints_xml(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "constraints.xml"), '|', os.path.join(dir_path, "constraints2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "constraints.xml"), '|', os.path.join(dir_path, "constraints3.xml"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(message, "nrt_diff/test/constraints.xml: 14 different output values\n\
[ERROR] object BUS_DESC_DIFF_787_U < Umin is in left path but not in right one\n\
[ERROR] object BUS_NAME_DIFF_781_U < Umin is in left path but not in right one\n\
[ERROR] object BUS_TIME_DIFF_787_U < Umin is in left path but not in right one\n\
[ERROR] object BUS_DESC_DIFF_787_U < Umin2 is in right path but not in left one\n\
[ERROR] object BUS_NAME_DIFF2_781_U < Umin is in right path but not in left one\n\
[ERROR] object BUS_ONLY_ON_RIGHT_SIDE_778_U < Umin is in right path but not in left one\n\
[ERROR] object BUS_TIME_DIFF_789_U < Umin is in right path but not in left one\n\
[ERROR] object BUS_DIFFLIMIT_NAME_787_U < Umin has different limitName in the two files\n\
[ERROR] object BUS_DURATION_DIFF_787_U < Umin has different acceptable durations in the two files\n\
[ERROR] object BUS_KIND_DIFF_787_U < Umin has different kinds in the two files\n\
[ERROR] object BUS_LIMIT_DIFF_787_U < Umin has different limits in the two files\n\
[ERROR] object BUS_SIDE_DIFF_787_U < Umin has different sides in the two files\n\
[ERROR] object BUS_TYPE_DIFF_787_U < Umin has different types in the two files\n\
[ERROR] values of object BUS_LARGE_VALUE_DIFF_778_U < Umin are different (delta = 2.0) \n")

    def test_constraints_txt(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "constraints.txt"), '|', os.path.join(dir_path, "constraints2.txt"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "constraints.txt"), '|', os.path.join(dir_path, "constraints3.txt"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(message, "nrt_diff/test/constraints.txt: 18 different output values\n\
[ERROR] object BUS_DESC_DIFF_787_U &lt; Umin is in left path but not in right one\n\
[ERROR] object BUS_NAME_DIFF_781_U &lt; Umin is in left path but not in right one\n\
[ERROR] object BUS_TIME_DIFF_787_U &lt; Umin is in left path but not in right one\n\
[ERROR] object BUS_DESC_DIFF_787_U &lt; Umin2 is in right path but not in left one\n\
[ERROR] object BUS_NAME_DIFF2_781_U &lt; Umin is in right path but not in left one\n\
[ERROR] object BUS_ONLY_ON_RIGHT_SIDE_778_U &lt; Umin is in right path but not in left one\n\
[ERROR] object BUS_TIME_DIFF_789_U &lt; Umin is in right path but not in left one\n\
[ERROR] object BUS_DIFFLIMIT_NAME_787_U &lt; Umin has different limitName in the two files\n\
[ERROR] object BUS_DURATION_DIFF_787_U &lt; Umin has different acceptable durations in the two files\n\
[ERROR] object BUS_DURATION_DIFF_NO_TYPE_787_U &lt; Umin has different acceptable durations in the two files\n\
[ERROR] object BUS_KIND_DIFF_787_U &lt; Umin has different kinds in the two files\n\
[ERROR] object BUS_KIND_DIFF_NO_TYPE_787_U &lt; Umin has different kinds in the two files\n\
[ERROR] object BUS_LIMIT_DIFF_787_U &lt; Umin has different limits in the two files\n\
[ERROR] object BUS_LIMIT_DIFF_NO_TYPE_787_U &lt; Umin has different limits in the two files\n\
[ERROR] object BUS_SIDE_DIFF_787_U &lt; Umin has different sides in the two files\n\
[ERROR] object BUS_SIDE_DIFF_NO_TYPE_787_U &lt; Umin has different sides in the two files\n\
[ERROR] object BUS_TYPE_DIFF_787_U &lt; Umin has different types in the two files\n\
[ERROR] values of object BUS_LARGE_VALUE_DIFF_778_U &lt; Umin are different (delta = 2.0) \n")

    def test_fsv_xml(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "finalStateValues.xml"), '|', os.path.join(dir_path, "finalStateValues2.xml"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "finalStateValues.xml"), '|', os.path.join(dir_path, "finalStateValues3.xml"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(message, "nrt_diff/test/finalStateValues.xml: 6 different output values\n\
[ERROR] object modelDifferentName_variable is in left path but not in right one\n\
[ERROR] object modelDifferentVariable_variable is in left path but not in right one\n\
[ERROR] object modelDifferentName2_variable is in right path but not in left one\n\
[ERROR] object modelDifferentVariable_variable2 is in right path but not in left one\n\
[ERROR] object modelNotThere_variable is in right path but not in left one\n\
[ERROR] values of object modelDifferentValue_variable are different (delta = 3.0) \n")

    def test_fsv_csv(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "finalStateValues.csv"), '|', os.path.join(dir_path, "finalStateValues2.csv"), '|')
        self.assertEqual(return_value, nrtDiff.IDENTICAL)
        (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "finalStateValues.csv"), '|', os.path.join(dir_path, "finalStateValues3.csv"), '|')
        self.assertEqual(return_value, nrtDiff.DIFFERENT)
        message = message.replace("<font color=\"red\">", "")
        message = message.replace("</font>", "")
        self.assertEqual(message, "nrt_diff/test/finalStateValues.csv: 6 different output values\n\
[ERROR] object modelDifferentName_variable is in left path but not in right one\n\
[ERROR] object modelDifferentVariable_variable is in left path but not in right one\n\
[ERROR] object modelDifferentName2_variable is in right path but not in left one\n\
[ERROR] object modelDifferentVariable_variable2 is in right path but not in left one\n\
[ERROR] object modelNotThere_variable is in right path but not in left one\n\
[ERROR] values of object modelDifferentValue_variable are different (delta = 3.0) \n")

    def test_linearization_within_tolerance(self):
        dir_path = os.path.join(os.path.dirname(os.path.realpath(__file__)), "linearization")
        for file_name in ["linearization_10.txt", "linearization_10_Ax.txt", "linearization_10_Ai.txt", "linearization_variables_name_10.txt",
                          "linearization_equations_type_10.txt"]:
            (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "reference", file_name), '|',
                                                              os.path.join(dir_path, "withinTolerance", file_name), '|')
            self.assertEqual(return_value, nrtDiff.IDENTICAL, file_name)

    def test_linearization_different(self):
        dir_path = os.path.join(os.path.dirname(os.path.realpath(__file__)), "linearization")

        def compare(file_name):
            (return_value, message) = nrtDiff.CompareTwoFiles(os.path.join(dir_path, "reference", file_name), '|',
                                                              os.path.join(dir_path, "different", file_name), '|')
            self.assertEqual(return_value, nrtDiff.DIFFERENT, file_name)
            return message.replace("<font color=\"red\">", "").replace("</font>", "")

        # value out of tolerance and different column index
        self.assertEqual(compare("linearization_10.txt"), "linearization/reference/linearization_10.txt: 2 different output values\n\
[ERROR] line 2 is different in the two files: 0;3;2.25 / 0;2;2.25\n\
[ERROR] values of line 1 are different (delta = 0.25) \n")
        self.assertEqual(compare("linearization_10_Ax.txt"), "linearization/reference/linearization_10_Ax.txt: 1 different output values\n\
[ERROR] values of line 2 are different (delta = 0.25) \n")
        # indexes are compared without tolerance
        self.assertEqual(compare("linearization_10_Ai.txt"), "linearization/reference/linearization_10_Ai.txt: 1 different output values\n\
[ERROR] line 2 is different in the two files: 3 / 2\n")
        self.assertEqual(compare("linearization_variables_name_10.txt"), "linearization/reference/linearization_variables_name_10.txt: \
1 different output values\n\
[ERROR] line 2 is different in the two files: 1;LOAD_P;LOAD / 1;LOAD_Q;LOAD\n")
        self.assertEqual(compare("linearization_equations_type_10.txt"), "linearization/reference/linearization_equations_type_10.txt: \
1 different output values\n\
[ERROR] different number of lines (2 in left path, 3 in right one)\n")

class TestnrtDiffDirectoryDiff(DTWOnlyTestCase):
    def test_directory_diff(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (diff_statuses, return_message_str, file_names, left_paths, right_paths, diff_messages) = nrtDiff.DirectoryDiff (os.path.join(dir_path, "initValues"), os.path.join(dir_path, "initValues2"), True)
        for i in range(len(file_names)):
            if file_names[i] == "globalInit/dumpInitValues-_LOAD___3_EC.txt":
                self.assertEqual(diff_statuses[i], nrtDiff.IDENTICAL)
            else:
                self.assertEqual(diff_statuses[i], nrtDiff.DIFFERENT)
        return_message_str = return_message_str.replace("<font color=\"red\">", "")
        return_message_str = return_message_str.replace("</font>", "")
        if return_message_str.startswith("globalInit/dumpInitValues-GEN____1_SM.txt") :
            self.assertEqual(return_message_str, "globalInit/dumpInitValues-GEN____1_SM.txt DIFFERENT (initValues/globalInit/dumpInitValues-GEN____1_SM.txt: 1 different initial values)\nglobalInit/dumpInitValues-_LOAD___2_EC.txt DIFFERENT (initValues/globalInit/dumpInitValues-_LOAD___2_EC.txt: 1 different initial values)\n(all other files are identical)\n")
        else:
            self.assertEqual(return_message_str, "globalInit/dumpInitValues-_LOAD___2_EC.txt DIFFERENT (initValues/globalInit/dumpInitValues-_LOAD___2_EC.txt: 1 different initial values)\nglobalInit/dumpInitValues-GEN____1_SM.txt DIFFERENT (initValues/globalInit/dumpInitValues-GEN____1_SM.txt: 1 different initial values)\n(all other files are identical)\n")
        self.assertEqual(len(file_names), 3)
        for file in file_names:
            if "GEN" in file:
                self.assertEqual(file, "globalInit/dumpInitValues-GEN____1_SM.txt")
            elif "LOAD___2" in file:
                self.assertEqual(file, "globalInit/dumpInitValues-_LOAD___2_EC.txt")
            elif "LOAD___3" in file:
                self.assertEqual(file, "globalInit/dumpInitValues-_LOAD___3_EC.txt")
            else:
                assert(0)
        i = 0
        for file in left_paths:
            self.assertEqual(file, os.path.join(dir_path, os.path.join("initValues",file_names[i])))
            i += 1
        i = 0
        for file in right_paths:
            self.assertEqual(file, os.path.join(dir_path, os.path.join("initValues2",file_names[i])))
            i += 1
        i = 0
        for msg in diff_messages:
            if len(msg) > 0:
                self.assertTrue("1 different initial values" in msg)
            i += 1

    def test_reference_diff(self):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        (diff_statuses, return_message_str) = nrtDiff.DirectoryDiffReferenceDataJob (os.path.join(dir_path, "test.jobs"))
        self.assertEqual(diff_statuses, nrtDiff.DIFFERENT)
        self.assertEqual(len(return_message_str), 1)
        return_message_str[0] = return_message_str[0].replace("<font color=\"red\">", "")
        return_message_str[0] = return_message_str[0].replace("</font>", "")
        if "output/Job2/curves.csv: 6 absolute errors coming from more than 5 curves" not in return_message_str[0]:
            self.assertTrue(False)

    ##
    # Several jobs files in the same directory: each case is only compared with the reference data of its own jobs file
    def test_reference_diff_several_jobs_files_in_same_directory(self):
        class FakeTestCase:
            def __init__(self, name, jobs_file, ok):
                self.name_ = name
                self.jobs_file_ = jobs_file
                self.ok_ = ok
                self.diff_ = None
                self.diff_messages_ = None
                self.diff_files_ = []

        dir_path = os.path.dirname(os.path.realpath(__file__))
        tmp_dir = tempfile.mkdtemp()
        try:
            shutil.copytree(os.path.join(dir_path, "output"), os.path.join(tmp_dir, "output"))
            shutil.copytree(os.path.join(dir_path, "reference"), os.path.join(tmp_dir, "reference"))
            jobs_files = {}
            for job in ["Job1", "Job2"]:
                jobs_files[job] = os.path.join(tmp_dir, job + ".jobs")
                with open(jobs_files[job], "w") as jobs_file:
                    jobs_file.write('<?xml version="1.0"?>\n'
                        '<dyn:jobs xmlns:dyn="http://www.rte-france.com/dynawo">\n'
                        '  <dyn:job name="' + job + '">\n'
                        '    <dyn:outputs directory="output/' + job + '"/>\n'
                        '  </dyn:job>\n'
                        '</dyn:jobs>\n')

            # the case with a difference comes first: its status must not be given to the other cases of the directory
            case_different = FakeTestCase("Job2", jobs_files["Job2"], True)
            case_identical = FakeTestCase("Job1", jobs_files["Job1"], True)
            case_same_jobs_file = FakeTestCase("Job1 again", jobs_files["Job1"], True)
            case_failed = FakeTestCase("Job1 failed", jobs_files["Job1"], False)
            test_cases = [case_different, case_identical, case_same_jobs_file, case_failed]
            nrtDiff.CompareTestCasesWithReferences(test_cases, 2)

            self.assertEqual(case_different.diff_, nrtDiff.DIFFERENT)
            self.assertEqual([f["path"] for f in case_different.diff_files_], [os.path.join("output", "Job2", "curves.csv")])

            self.assertIn(case_identical.diff_, nrtDiff.diff_ok_statuses(True))
            self.assertEqual(case_identical.diff_messages_, [])
            self.assertEqual([f["path"] for f in case_identical.diff_files_], [os.path.join("output", "Job1", "curves.csv")])

            self.assertEqual(case_same_jobs_file.diff_, case_identical.diff_)
            self.assertEqual(case_same_jobs_file.diff_files_, case_identical.diff_files_)

            self.assertEqual(case_failed.diff_, nrtDiff.UNABLE_TO_CHECK)
            self.assertIsNone(case_failed.diff_messages_)
        finally:
            shutil.rmtree(tmp_dir)


# the main function
if __name__ == "__main__":
    unittest.main()
