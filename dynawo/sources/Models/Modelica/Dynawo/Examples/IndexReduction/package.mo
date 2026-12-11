within Dynawo.Examples;

/*
* Copyright (c) 2026, RTE (http://www.rte-france.com)
* See AUTHORS.txt
* All rights reserved.
* This Source Code Form is subject to the terms of the Mozilla Public
* License, v. 2.0. If a copy of the MPL was not distributed with this
* file, you can obtain one at http://mozilla.org/MPL/2.0/.
* SPDX-License-Identifier: MPL-2.0
*
* This file is part of Dynawo, an hybrid C++/Modelica open source time domain simulation tool for power systems.
*/

package IndexReduction "Test cases with an index reduction by the dummy derivative method"
  extends Icons.Package;
  annotation(
    Documentation(info = "<html><head></head><body>This package contains test cases of high index systems, reduced by OpenModelica with the dummy derivative method of Mattsson and Soderlind (1993): Example 1 of the paper, with and without an event, and TestIndex, an index 2 system with two constraints.</body></html>"));
end IndexReduction;
