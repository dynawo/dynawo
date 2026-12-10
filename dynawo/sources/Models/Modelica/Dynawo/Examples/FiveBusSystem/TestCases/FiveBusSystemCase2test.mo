within Dynawo.Examples.FiveBusSystem.TestCases;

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

model FiveBusSystemCase2test "Test case 2 : UsRefPu variation"
  extends Modelica.Icons.Example;
  extends Examples.FiveBusSystem.BaseClasses.FiveBusSystemOpt1test(infiniteBusWithVariations.tUEvtStart = 0, infiniteBusWithVariations.tUEvtEnd = 0, infiniteBusWithVariations.UEvtPu = 1.02);
  Modelica.Blocks.Sources.Ramp UsRefPu(duration = 2, height = 0.05*0, offset = gen.Efd0Pu/70 + gen.UStator0Pu, startTime = 61) annotation(
    Placement(transformation(origin = {-10, -80}, extent = {{-10, -10}, {10, 10}})));
equation
  line1_3.switchOffSignal1 = false;
  line1_3.switchOffSignal2 = false;
  connect(UsRefPu.y, voltageRegulatorPssOel.UsRefPu) annotation(
    Line(points = {{1, -80}, {19.5, -80}, {19.5, -52}, {38, -52}}, color = {0, 0, 127}));
  annotation(
    preferredView = "diagram",
    experiment(StartTime = 0, StopTime = 120, Tolerance = 1e-06, Interval = 0.01),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --allowNonStandardModelica --daeMode",
    __OpenModelica_simulationFlags(initialStepSize = "0.001", lv = "LOG_STDOUT,LOG_ASSERT,LOG_NLS,LOG_STATS", nls = "kinsol", s = "dassl", nlsLS = "klu", maxIntegrationOrder = "2", maxStepSize = "10", emit_protected = "()", variableFilter = ".*"),
    Diagram(coordinateSystem(extent = {{-200, -100}, {200, 100}})),
    Documentation(info = "<html><head></head><body><div>Test Case 2 :</div>Increase of voltage set-point UsRefPu by 0.05 pu in 2 seconds at t = 1 second.</body></html>"));
end FiveBusSystemCase2test;
