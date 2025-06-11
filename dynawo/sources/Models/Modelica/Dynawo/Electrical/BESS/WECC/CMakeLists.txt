# Copyright (c) 2024, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite
# of simulation tools for power systems.

add_subdirectory(BaseClasses B)

set(MODEL_FILES
  package.mo
  package.order
  BESSCurrentSource.mo
  BESSCurrentSource.extvar
  BESSCurrentSource.mandatoryParam
  BESSCurrentSourceNoPlantControl.mo
  BESSCurrentSourceNoPlantControl.extvar
  BESSCurrentSourceNoPlantControl.mandatoryParam
  BESSCurrentSource2.mo
  BESSCurrentSource2.extvar
  BESSCurrentSource2.mandatoryParam
  BESSCurrentSourceNoPlantControl2.mo
  BESSCurrentSourceNoPlantControl2.extvar
  BESSCurrentSourceNoPlantControl2.mandatoryParam
  BESSCurrentSource3.mo
  BESSCurrentSource3.extvar
  BESSCurrentSource3.mandatoryParam
  BESSCurrentSourceNoPlantControl3.mo
  BESSCurrentSourceNoPlantControl3.extvar
  BESSCurrentSourceNoPlantControl3.mandatoryParam
  )

#
# Modelica models install
#
foreach( MODEL_FILE ${MODEL_FILES} )
    install_model_file(${MODEL_FILE})
endforeach( MODEL_FILE )
