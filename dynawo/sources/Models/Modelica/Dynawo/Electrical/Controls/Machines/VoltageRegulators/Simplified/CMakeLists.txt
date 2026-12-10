# Copyright (c) 2015-2019, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source time domain simulation tool for power systems.

# Simplified voltage regulators models

add_subdirectory(BaseClasses B)

set(MODEL_FILES
  package.mo
  package.order
  VRDTRI8.mo
  VRDTRI8.extvar
  VRDTRI8.mandatoryParam
  VRDTRI8_INIT.mo
  VRDTRI8_INIT.mandatoryParam
  VoltageRegulatorPssOel.mo
  VoltageRegulatorPssOel.extvar
  VoltageRegulatorPssOel.mandatoryParam
  VoltageRegulatorPssOel_INIT.mo
  VRNordic.mo
  VRNordic.extvar
  VRNordic.mandatoryParam
  VRNordic_INIT.mo
  VRProportional.extvar
  VRProportional.mandatoryParam
  VRProportional.mo
  VRProportional_INIT.mo
  VRProportional_INIT.mandatoryParam
  VRProportionalIntegral.extvar
  VRProportionalIntegral.mandatoryParam
  VRProportionalIntegral.mo
  VRProportionalIntegral_INIT.mo
  VRProportionalIntegral_INIT.mandatoryParam
  VRProportionalReactiveFeedback.extvar
  VRProportionalReactiveFeedback.mo
  )

#
# Modelica models install
#
foreach(MODEL_FILE ${MODEL_FILES})
  install_model_file(${MODEL_FILE})
endforeach(MODEL_FILE)
