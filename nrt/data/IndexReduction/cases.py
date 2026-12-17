# -*- coding: utf-8 -*-

# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite
# of simulation tools for power systems.

import os

test_cases = []
standardReturnCode = [0]
standardReturnCodeType = "ALLOWED"

######################################################################
#     Index Reduction with dummy derivatives - Mattsson & Söderlind   #
######################################################################

case_name = "Example1 - No Event"
case_description = "DAE system of the example 1 in the Mattsson & Söderlind paper"
job_file = os.path.join(os.path.dirname(__file__), "Example1", "NoEvent", "example1.jobs")

test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))

##################################################################################################
#     Index Reduction with dummy derivatives - Mattsson & Söderlind  with algebraic restoration   #
##################################################################################################

case_name = "Example1 - Event"
case_description = "DAE system of the example 1 in the Mattsson & Söderlind paper with algebraic restoration"
job_file = os.path.join(os.path.dirname(__file__), "Example1", "Event", "example1event.jobs")

test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))

###############################################################
#     Index Reduction with dummy derivatives - M. Beaugrain   #
###############################################################

case_name = "TestIndex - NoEvent"
case_description = "DAE system with dummy derivatives"
job_file = os.path.join(os.path.dirname(__file__), "TestIndex", "NoEvent", "testIndex2.jobs")

test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))

##########################################################################################
#     Index Reduction with dummy derivatives - M. Beaugrain with algebraic restoration   #
##########################################################################################

case_name = "TestIndex - Event"
case_description = "DAE system with dummy derivatives and algebraic restoration"
job_file = os.path.join(os.path.dirname(__file__), "TestIndex", "Event", "testIndexEvent.jobs")

test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))
