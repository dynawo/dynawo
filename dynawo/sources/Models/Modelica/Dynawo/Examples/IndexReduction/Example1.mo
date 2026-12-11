within Dynawo.Examples.IndexReduction;

/*
* Copyright (c) 2026, RTE (http://www.rte-france.com)
* See AUTHORS.txt
* All rights reserved.
* This Source Code Form is subject to the terms of the Mozilla Public
* License, v. 2.0. If a copy of the MPL was not distributed with this
* file, you can obtain one at http://mozilla.org/MPL/2.0/.
* SPDX-License-Identifier: MPL-2.0
*
* This file is part of Dynawo, an hybrid C++/Modelica open source suite
* of simulation tools for power systems.
*/

model Example1 "Example 1 of Mattsson and Soderlind (1993): index reduction with dummy derivatives"
  extends Modelica.Icons.Example;

  // Unknowns
  Real x1;
  Real x2;
  Real x3;
  Real x4;
  // Auxiliary variables for the second order derivatives (der(der(x)) is not allowed in Modelica)
  Real v1;
  Real v2;
  Real v3;

equation
  x1 + x2 + sin(time) = 0.0;
  x3 + cos(time)-sin(time) = 0.0; // f2 - f1, mathematically equivalent: with f2 of the paper, the matrix M selected by OMC contains x1 and x2 and the example fails
  x1 + der(x3) + x4 + sin(2 * time) = 0.0;
  v1 = der(x1);
  v2 = der(x2);
  v3 = der(x3);
  2 * der(v1) + der(v2) + der(v3) + der(x4) + cos(2 * time) = 0.0;

  annotation(
    preferredView = "text",
    experiment(StartTime = 0, StopTime = 2, Tolerance = 1e-4, Interval = 0.002),
    __OpenModelica_simulationFlags(initialStepSize = "0.001", lv = "LOG_STATS", s = "ida", maxIntegrationOrder = "2", maxStepSize = "10"),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --daeMode");
end Example1;
