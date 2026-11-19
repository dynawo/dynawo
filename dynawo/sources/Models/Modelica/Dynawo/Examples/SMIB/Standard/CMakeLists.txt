# Copyright (c) 2022, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite
# of simulation tools for power systems.

set(MODEL_FILES
  package.mo
  package.order
  GovCt2St4b.mo
  GovHydro4St4b.mo
  GovHydro4Dc1c.mo
  GovSteam1St4bPss2b1.mo
  GovSteam1St4b2.mo
  GovSteam1St4bPss2b3.mo
  GovSteamEuSt4b.mo
  SMIBGovHydro4Dc1c.mo
  )

#
# Modelica models install
#
foreach(MODEL_FILE ${MODEL_FILES})
  install_model_file(${MODEL_FILE})
endforeach(MODEL_FILE)
