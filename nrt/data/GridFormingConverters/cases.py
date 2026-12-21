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

test_cases = []
standardReturnCode = [0]
standardReturnCodeType = "ALLOWED"
forbiddenReturnCodeType = "FORBIDDEN"

##############################################################
#       Grid Forming Converters - Three buses system        #
##############################################################

case_name = "Grid Forming Converters"
case_description = "Grid Forming Converters - Three nodes system"
job_file = os.path.join(os.path.dirname(__file__),"ThreeConvISGT", "GridFormingConverters.jobs")

test_cases.append((case_name, case_description, job_file, 1, standardReturnCodeType, standardReturnCode))

###################################################################
#           GridForming - DYNGFMVSM - Voltage Angle Step          #
###################################################################

case_name = "SMIB - DynGFMVSM - Voltage Angle Step"
case_description = "SMIB  -- S_VolAngStep7_0C4 on DynGFMVSM"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMVSM", "SMIB.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))


case_name = "Grid Forming Converter - Droop control - PlayBack"
case_description = "Grid forming converter with droop control - Bolted three-phase short circuit at the high-level side of the transformer played back using an infinite bus with table data"
job_file = os.path.join(os.path.dirname(__file__), "DroopControlPlayBack", "DroopControlPlayBack.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

###################################################################
#      GridForming - DYNGFMVSMConvPLL - Voltage Angle Step        #
###################################################################

case_name = "SMIB - DynGFMVSMConvPLL - Voltage Angle Step"
case_description = "SMIB  -- S_VolAngStep7_0C4 on DynGFMVSMConvPLL"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMVSMConvPLL", "SMIB.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

###################################################################
#      GridForming - DYNGFMVSMVirtualPower - Bolted fault         #
###################################################################

case_name = "SMIB - DynGFMVSMVirtualPower - Bolted fault"
case_description = "SMIB -- 250 ms bolted fault at the PCC on DynGFMVSMVirtualPower, (Y. Laba thesis, Fig. 3.4)"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMVSMVirtualPower", "Fault", "VSMPvirt.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

###################################################################
#       GridForming - DYNGFMVSMVirtualPower - Phase jump          #
###################################################################

case_name = "SMIB - DynGFMVSMVirtualPower - Phase jump"
case_description = "SMIB -- Phase jump of -pi/3 on DynGFMVSMVirtualPower, (Y. Laba thesis, Fig. 3.5)"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMVSMVirtualPower", "PhaseJump", "VSMPvirtPhaseJump.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

###################################################################
#           GridForming - DYNGFMDroop - Voltage Angle Step        #
###################################################################

case_name = "SMIB - DynGFMDroop - Voltage Angle Step"
case_description = "SMIB  -- S_VolAngStep7_0C4 on DynGFMDroop"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMDroop", "SMIB.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))


###################################################################
#          GridForming - DYNGFMCCVSM - Voltage Angle Step         #
###################################################################

case_name = "SMIB - DynGFMCCVSM - Voltage Angle Step"
case_description = "SMIB  -- S_VolAngStep7_0C4 on DynGFMCCVSM"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMCCVSM", "SMIB.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))


###################################################################
#          GridForming - DYNGFMCCVSM - Pole slipping              #
###################################################################

case_name = "SMIB - DynGFMCCVSM - Pole slipping"
case_description = "GFM with current control- RoCoF test with VSM Wind-Up"
job_file = os.path.join(os.path.dirname(__file__), "SMIB", "DynGFMCCVSMWindUp", "CCVSMRoCoF.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))


###################################################################
#           GridForming - PlantControl with VSM - RoCoF           #
###################################################################

case_name = "GridForming - PlantControl with VSM - RoCoF"
case_description = "PlantControl -- VSM "
job_file = os.path.join(os.path.dirname(__file__), "PlantControl", "VSM", "VSMPlantControl.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

###################################################################
#           GridForming - PlantControl with CCVSM - RoCoF           #
###################################################################

case_name = "GridForming - PlantControl with CCVSM - RoCoF"
case_description = "PlantControl -- CCVSM "
job_file = os.path.join(os.path.dirname(__file__), "PlantControl", "CCVSM", "CCVSMPlantControl.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

###################################################################
#           GridForming - PlantControl with VSM - RoCoF           #
###################################################################

case_name = "GridForming - PlantControl with Droop - RoCoF"
case_description = "PlantControl -- Droop "
job_file = os.path.join(os.path.dirname(__file__), "PlantControl", "Droop", "DroopPlantControl.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

#######################################################################
#     GridForming - PlantControl with VSM & Virtual Power - Fault     #
#######################################################################

case_name = "GridForming - PlantControl with VSM & Virtual Power - Fault"
case_description = "PlantControl -- VSM & Virtual Power -- Fault"
job_file = os.path.join(os.path.dirname(__file__), "PlantControl", "VirtualPower", "Fault", "VirtualPowerFault.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))

#######################################################################
#  GridForming - PlantControl with VSM & Virtual Power - Phase Jump   #
#######################################################################

case_name = "GridForming - PlantControl with VSM & Virtual Power - Phase Jump"
case_description = "PlantControl -- VSM & Virtual Power -- Phase Jump"
job_file = os.path.join(os.path.dirname(__file__), "PlantControl", "VirtualPower", "PhaseJump", "VirtualPowerPhaseJump.jobs")

test_cases.append((case_name, case_description, job_file, 10, standardReturnCodeType, standardReturnCode))
