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

model Example1Event "Example1 with a step on the input of f4: tests the algebraic restoration after a mode change"
  extends Modelica.Icons.Example;

  // At tEvent, der(v2) jumps by -uStepPu / (1 - k): the stored derivative becomes wrong and the restoration has to correct it.
  // Generated typing (f1'' DIFFERENTIAL -> der(v2), f4 ALGEBRAIC -> der(v1)): the iterated restoration multiplies
  // the error on der(v2) by 1/k at each pass. It converges if |k| > 1 (k = 2 as in the paper)
  // and diverges if |k| < 1 (k = 0.5). k = 1 makes the system singular.

  parameter Real k = 2 "Coefficient of der(v1) in f4 (2 in the paper)";
  parameter Real tEvent = 0.5 "Time of the step in s";
  parameter Real uStepPu = 5 "Amplitude of the step on the input of f4";

  // Unknowns
  Real x1;
  Real x2;
  Real x3;
  Real x4;
  // Auxiliary variables for the second order derivatives (der(der(x)) is not allowed in Modelica)
  Real v1;
  Real v2;
  Real v3;
  // Input of f4, with the step
  Real u4;

equation
  x1 + x2 + sin(time) = 0.0;
  x3 + cos(time) - sin(time) = 0.0; // f2 - f1, as in Example1
  x1 + der(x3) + x4 + sin(2 * time) = 0.0;
  v1 = der(x1);
  v2 = der(x2);
  v3 = der(x3);
  // Step on the input of f4: f4 is not differentiated by the index reduction, so OMC does not have to differentiate the if
  u4 = if time < tEvent then cos(2 * time) else cos(2 * time) + uStepPu;
  k * der(v1) + der(v2) + der(v3) + der(x4) + u4 = 0.0;

  annotation(
    preferredView = "text",
    experiment(StartTime = 0, StopTime = 2, Tolerance = 1e-4, Interval = 0.002),
    __OpenModelica_simulationFlags(initialStepSize = "0.001", lv = "LOG_STATS", s = "ida", maxIntegrationOrder = "2", maxStepSize = "10"),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --daeMode");
end Example1Event;
