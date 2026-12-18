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

model FiveBusSystemCase3 "Test case 3 : voltage dip"
  extends Icons.Example;
  extends Dynawo.Examples.FiveBusSystem.BaseClasses.FiveBusSystemOpt1(infiniteBusWithVariations.tUEvtStart = 1, infiniteBusWithVariations.tUEvtEnd = 1.04, infiniteBusWithVariations.UEvtPu = 0.82);

  Modelica.Blocks.Sources.Constant UsRefPu(k = gen.Efd0Pu / 70 + gen.UStator0Pu)  annotation(
    Placement(transformation(origin = {2, -80}, extent = {{-10, -10}, {10, 10}})));

equation
  line1_3.switchOffSignal1 = false;
  line1_3.switchOffSignal2 = false;

  connect(UsRefPu.y, voltageRegulatorPssOel.UsRefPu) annotation(
    Line(points = {{13, -80}, {19.5, -80}, {19.5, -52}, {38, -52}}, color = {0, 0, 127}));

  annotation(
    preferredView = "diagram",
    experiment(StartTime = 0, StopTime = 7, Tolerance = 1e-06, Interval = 0.01),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --allowNonStandardModelica --daeMode",
    __OpenModelica_simulationFlags(initialStepSize = "0.001", lv = "LOG_STDOUT,LOG_ASSERT,LOG_NLS,LOG_STATS", nls = "kinsol", s = "ida", nlsLS = "klu", maxIntegrationOrder = "2", maxStepSize = "10", emit_protected = "()", variableFilter = ".*"),
    Diagram(coordinateSystem(extent = {{-200, -100}, {200, 100}})),
        Documentation(info = "<html><head></head><body>
<h3>Test case 3: voltage dip in the external grid, with and without power system stabilizer</h3>

<p>This test case simulates the response of the five-bus system to a short voltage dip in the external grid, and shows the effect of the power system stabilizer (PSS) of the generator on the damping of the electromechanical oscillations.</p>

<h4>Initial operating point</h4>
<p>The system starts from the load-flow solution: the generator produces 450 MW and about 68.5 Mvar, the load at bus 2 consumes 150 MW and 30 Mvar, the voltage at bus 3 is 1.0154 pu and the generator rotates at its nominal speed (1 pu). The external grid is represented by a Th&eacute;venin equivalent (short-circuit power 6000 MVA) connected at bus 1.</p>

<h4>Event</h4>
<p>At t = 1 s, the Th&eacute;venin voltage of the external grid drops from 1.027 pu to 0.82 pu for 40 ms (from t = 1 s to t = 1.04 s), then recovers its initial value. The voltage set-point of the generator is kept constant and the line 1-3 stays connected during the whole simulation.</p>
<p>This model is simulated <b>with the PSS</b> in service. To reproduce the case <b>without PSS</b>, set <code>voltageRegulatorPssOel(KPss = 0)</code>.</p>

<h4>Results with PSS (this model)</h4>
<p><b>Voltage at bus 3.</b> During the dip, the voltage falls from 1.0154 pu to about 0.88 pu. When the external voltage recovers, it jumps back to about 1.0 pu, overshoots slightly (about 1.0195 pu at t &asymp; 1.9 s), shows one small undershoot (about 1.014 pu at t &asymp; 3 s) and returns to its initial value of 1.0154 pu after about 5 s.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case3_UPu_bus3.png\" alt=\"Voltage at bus 3 with PSS\"></p>

<p><b>Generator speed.</b> The dip reduces the electrical power delivered by the generator, so the rotor accelerates (speed about 1.0008 pu just after the dip). The first backswing reaches about 0.9995 pu at t &asymp; 1.4 s. The PSS then damps the electromechanical oscillation within about two periods, and the speed is back to 1 pu after about 5 s.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case3_omegaPu_PSS.png\" alt=\"Generator speed with PSS\"></p>

<h4>Results without PSS (KPss = 0)</h4>
<p><b>Voltage at bus 3.</b> The dip itself is identical (minimum of about 0.88 pu). After the recovery, the voltage overshoots more (about 1.027 pu at t &asymp; 1.7 s) and then oscillates around its initial value with a period of about 1 s. These oscillations are still visible at the end of the simulation (about &plusmn;0.0015 pu at t = 7 s).</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case3_UPu_bus3_NoPSS.png\" alt=\"Voltage at bus 3 without PSS\"></p>

<p><b>Generator speed.</b> The first acceleration is the same as with the PSS (about 1.0008 pu), but the rotor then swings around the synchronous speed with a period of about 1 s (electromechanical mode of about 1 Hz), between about 0.9989 pu and 1.0012 pu during the first oscillations, twice the amplitude obtained with the PSS. The mode is poorly damped: the amplitude decreases slowly and is still about &plusmn;0.0002 pu at t = 7 s.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case3_omegaPu_NoPSS.png\" alt=\"Generator speed without PSS\"></p>

<h4>Conclusion</h4>
<p>The voltage dip excites the electromechanical mode of the generator (about 1 Hz). With the PSS, which acts on the excitation through the speed signal, the oscillations are damped within about two periods and the system returns to its initial operating point after about 5 s. Without the PSS, this mode is lightly damped and the speed and voltage oscillations last for several seconds.</p>
</body></html>"));
end FiveBusSystemCase3;
