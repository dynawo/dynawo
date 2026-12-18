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

model FiveBusSystemCase2 "Test case 2 : UsRefPu variation"
  extends Icons.Example;
  extends Dynawo.Examples.FiveBusSystem.BaseClasses.FiveBusSystemOpt1(infiniteBusWithVariations.tUEvtStart = 0, infiniteBusWithVariations.tUEvtEnd = 0, infiniteBusWithVariations.UEvtPu = 1.02);

  Modelica.Blocks.Sources.Ramp UsRefPu(duration = 2, height = 0.05, offset = gen.Efd0Pu / 70 + gen.UStator0Pu, startTime = 1)  annotation(
    Placement(transformation(origin = {-10, -80}, extent = {{-10, -10}, {10, 10}})));

equation
  line1_3.switchOffSignal1 = false;
  line1_3.switchOffSignal2 = false;

  connect(UsRefPu.y, voltageRegulatorPssOel.UsRefPu) annotation(
    Line(points = {{1, -80}, {19.5, -80}, {19.5, -52}, {38, -52}}, color = {0, 0, 127}));

  annotation(
    preferredView = "diagram",
    experiment(StartTime = 0, StopTime = 60, Tolerance = 1e-06, Interval = 0.01),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --allowNonStandardModelica --daeMode",
    __OpenModelica_simulationFlags(initialStepSize = "0.001", lv = "LOG_STDOUT,LOG_ASSERT,LOG_NLS,LOG_STATS", nls = "kinsol", s = "ida", nlsLS = "klu", maxIntegrationOrder = "2", maxStepSize = "10", emit_protected = "()", variableFilter = ".*"),
    Diagram(coordinateSystem(extent = {{-200, -100}, {200, 100}})),
        Documentation(info = "<html><head></head><body>
<h3>Test case 2: step of the generator voltage set-point</h3>

<p>This test case simulates the response of the five-bus system to an increase of the voltage set-point of the synchronous generator connected at bus 5.</p>

<h4>Initial operating point</h4>
<p>The system starts from the load-flow solution: the generator produces 450 MW and about 68.5 Mvar, the load at bus 2 consumes 150 MW and 30 Mvar, and the voltage at bus 3 is 1.0154 pu. The load tap changer of the transformer between bus 3 and bus 2 starts on tap 13 and regulates the voltage at bus 2 around 1.0038 pu, with a dead band of &plusmn;0.01 pu, a first time delay of 25 s and a delay of 10 s between subsequent tap changes.</p>

<h4>Event</h4>
<p>At t = 1 s, the voltage set-point <code>UsRefPu</code> of the automatic voltage regulator is increased by 0.05 pu with a 2-second ramp (from t = 1 s to t = 3 s). The line 1-3 stays connected during the whole simulation.</p>

<h4>Results</h4>
<p><b>Voltage at bus 3.</b> The voltage rises from 1.0154 pu to a peak of about 1.050 pu at t &asymp; 3.7 s, then settles at about 1.048 pu after a few damped oscillations (t &asymp; 8 s).</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case2_UPu_bus3.png\" alt=\"Voltage at bus 3\"></p>

<p><b>Generator reactive power.</b> To raise the voltage, the generator increases its reactive power from about 68.5 Mvar to a peak of about 123 Mvar at t &asymp; 3.8 s, and settles at about 119 Mvar.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case2_QGen.png\" alt=\"Generator reactive power\"></p>

<p><b>Generator active power.</b> The active power stays close to its 450 MW set-point. The voltage change excites the electromechanical mode of the generator (peak of about 451.8 MW at t &asymp; 1.6 s), which the power system stabilizer damps within about 10 s. The power then returns slowly to 450 MW under the action of the speed governor.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case2_PGen.png\" alt=\"Generator active power\"></p>

<p><b>Load tap changer.</b> The higher transmission voltage pushes the voltage at bus 2 above the upper limit of the tap changer dead band. After the first delay of 25 s, the tap changer lowers the tap at t &asymp; 27 s, then again at t &asymp; 37 s and t &asymp; 47 s (10 s apart), which brings the voltage at bus 2 back into the dead band. Each tap change is visible as a short transient on the generator active power (dip to about 448.9 MW followed by a damped oscillation) and as small steps on the reactive power and on the voltage at bus 3.</p>

<p>At the end of the simulation, the system has reached a new steady state with a higher transmission voltage (about 1.048 pu at bus 3), a higher reactive power production (about 119 Mvar) and an unchanged active power (450 MW).</p>
</body></html>"));
end FiveBusSystemCase2;
