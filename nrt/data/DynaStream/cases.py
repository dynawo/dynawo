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

examples_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "examples", "DynaStream", "Nordic")
driver = os.path.join(os.path.dirname(os.path.abspath(__file__)), "driver.py")

#########################################
#          Nordic Dynastream            #
#########################################
case_name = "DynaStream - Nordic external clock actions"
case_description = "Drive a load step and the opening of a line breakers through updatables, verify their effect on the streamed curves and the stop request"
job_file = os.path.join(examples_dir, "Nordic_external_clock_nrt.jobs")
# 7th field: driver script run alongside the interactive simulation
test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode, driver))

case_name = "DynaStream - Nordic internal clock"
case_description = "Interactive Nordic node-breaker simulation with an accelerated internal clock"
job_file = os.path.join(examples_dir, "Nordic_internal_clock_nrt.jobs")
test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))
