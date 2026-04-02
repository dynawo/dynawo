# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, a hybrid C++/Modelica open source suite
# of simulation tools for power systems.

add_subdirectory(Auxiliaries A)
add_subdirectory(CurrentLoops C)
add_subdirectory(DER D)
add_subdirectory(GFL GFL)
add_subdirectory(GFM GFM)
add_subdirectory(Plant Pl)
add_subdirectory(InnerControls I)
add_subdirectory(OuterLoops O)
add_subdirectory(PlantController P)

set(MODEL_FILES
  # Converter control elements models
  package.mo
  package.order
  VirtualImpedance2.mo
  )

#
# Modelica models install
#
foreach(MODEL_FILE ${MODEL_FILES})
  install_model_file(${MODEL_FILE})
endforeach(MODEL_FILE)
