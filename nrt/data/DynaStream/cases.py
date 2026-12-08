# -*- coding: utf-8 -*-
# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
# -*- coding: utf-8 -*-
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite of simulation tools
# for power systems.

import os

test_cases = []
standardReturnCode = [0]
standardReturnCodeType = "ALLOWED"
forbiddenReturnCodeType = "FORBIDDEN"

#########################################
#          Nordic Dynastream            #
#########################################
case_name = "DynaStream - Nordic external clock action"
case_description = "Drive an action, verify the resulting curve, and confirm the stop signal is honored"
job_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "examples", "DynaStream", "Nordic", "Nordic_external_clock_nrt.jobs")
test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))

case_name = "DynaStream - Nordic internal clock"
case_description = "Interactive Nordic simulation with an accelerated internal clock"
job_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "examples", "DynaStream", "Nordic", "Nordic_internal_clock_nrt.jobs")
test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))
