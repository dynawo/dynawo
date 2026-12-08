# Copyright (c) 2023, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite
# of simulation tools for power systems.


import sys
import unittest


from TestDyd.TestDyd.TestDyd import TestDyd
from TestDyd.TestBBM.TestBBM import TestBBM
from TestDyd.TestModelicaModel.TestModelicaModel import TestModelicaModel
from TestDyd.TestModelTemplate.TestModelTemplate import TestModelTemplate
from TestDyd.TestModelTemplateExpansion.TestModelTemplateExpansion import TestModelTemplateExpansion
from TestJob.TestJob.TestJob import TestJob
from TestJob.TestSolver.TestSolver import TestSolver
from TestJob.TestNetwork.TestNetwork import TestNetwork
from TestJob.TestCurves.TestCurves import TestCurves
from TestJob.TestFinalStateValues.TestFinalStateValues import TestFinalStateValues
from TestPar.TestPar import TestPar
from TestTicket.TestTicket import TestTicket


if __name__ == '__main__':
    test_suite = unittest.TestSuite()
    loader = unittest.TestLoader()

    test_suite.addTests(loader.loadTestsFromTestCase(TestDyd))
    test_suite.addTests(loader.loadTestsFromTestCase(TestBBM))
    test_suite.addTests(loader.loadTestsFromTestCase(TestModelicaModel))
    test_suite.addTests(loader.loadTestsFromTestCase(TestModelTemplate))
    test_suite.addTests(loader.loadTestsFromTestCase(TestModelTemplateExpansion))
    test_suite.addTests(loader.loadTestsFromTestCase(TestJob))
    test_suite.addTests(loader.loadTestsFromTestCase(TestSolver))
    test_suite.addTests(loader.loadTestsFromTestCase(TestNetwork))
    test_suite.addTests(loader.loadTestsFromTestCase(TestCurves))
    test_suite.addTests(loader.loadTestsFromTestCase(TestFinalStateValues))
    test_suite.addTests(loader.loadTestsFromTestCase(TestPar))
    test_suite.addTests(loader.loadTestsFromTestCase(TestTicket))

    runner = unittest.TextTestRunner()
    result = runner.run(test_suite)
    sys.exit(0 if result.wasSuccessful() else 1)
