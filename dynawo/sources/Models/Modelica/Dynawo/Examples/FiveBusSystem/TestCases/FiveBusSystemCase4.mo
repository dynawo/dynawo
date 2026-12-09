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

model FiveBusSystemCase4 "Test case 4 : solid fault on line 1-3"
  extends Icons.Example;
  extends Dynawo.Examples.FiveBusSystem.BaseClasses.FiveBusSystemOpt1(infiniteBusWithVariations.tUEvtStart = 0, infiniteBusWithVariations.tUEvtEnd = 0, infiniteBusWithVariations.UEvtPu = 1.02);

  Modelica.Blocks.Sources.Constant UsRefPu(k = gen.Efd0Pu / 70 + gen.UStator0Pu)  annotation(
    Placement(visible = true, transformation(origin = {-10, -50}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.Electrical.Events.NodeFault nodeFault(RPu = 0, XPu = 0.0001, tBegin = 1, tEnd = 1.08)  annotation(
    Placement(visible = true, transformation(origin = {-80, 20}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));

equation
  line1_3.switchOffSignal1 = if time < 1.08 then false else true;
  line1_3.switchOffSignal2 = false;
  nodeFault.switchOffSignal1 = false;
  nodeFault.switchOffSignal2 = false;

  connect(UsRefPu.y, voltageRegulatorPssOel.UsRefPu) annotation(
    Line(points = {{2, -50}, {18, -50}, {18, -52}, {38, -52}}, color = {0, 0, 127}));
  connect(nodeFault.terminal, bus_3.terminal) annotation(
    Line(points = {{-80, 20}, {-48, 20}, {-48, 60}, {-40, 60}}, color = {0, 0, 255}));

  annotation(
    preferredView = "diagram",
    experiment(StartTime = 0, StopTime = 14, Tolerance = 1e-06, Interval = 0.01),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --allowNonStandardModelica --daeMode",
    __OpenModelica_simulationFlags(initialStepSize = "0.001", lv = "LOG_STDOUT,LOG_ASSERT,LOG_NLS,LOG_STATS", nls = "kinsol", s = "ida", nlsLS = "klu", maxIntegrationOrder = "2", maxStepSize = "10", emit_protected = "()", variableFilter = ".*"),
    Diagram(coordinateSystem(extent = {{-200, -100}, {200, 100}})),
    Documentation(info = "<html><head></head><body>
<h3>Test case 4: solid fault at bus 3 cleared by opening line 1-3</h3>

<p>This test case simulates a large disturbance: a solid three-phase fault at bus 3, at the end of one of the two circuits between bus 1 and bus 3. It shows the transient (angle) stability of the generator and the recovery of its terminal voltage.</p>

<h4>Initial operating point</h4>
<p>The system starts from the load-flow solution: the generator produces 450 MW and about 68.5 Mvar, its terminal voltage (bus 5) is 1.0 pu and it rotates at its nominal speed (1 pu). The load at bus 2 consumes 150 MW and 30 Mvar. The external grid is represented by a Th&eacute;venin equivalent (short-circuit power 6000 MVA) connected at bus 1. The PSS of the generator is in service.</p>

<h4>Event</h4>
<p>At t = 1 s, a solid three-phase fault (impedance 0.0001 pu) is applied at bus 3. It is cleared after 4 cycles (0.08 s at 50 Hz), at t = 1.08 s, by opening the faulted circuit 1-3. The system then operates with a single circuit between bus 1 and bus 3. The voltage set-point of the generator is kept constant.</p>

<h4>Results</h4>
<p><b>Generator terminal voltage (bus 5).</b> During the fault, the voltage collapses from 1.0 pu to about 0.36 pu. When the fault is cleared, it recovers to about 0.865 pu at t &asymp; 1.2 s, dips to about 0.82 pu at t &asymp; 1.4 s, then rises under the action of the voltage regulator and overshoots to about 1.12 pu at t &asymp; 2.1 s. It then oscillates around 1.0 pu following the rotor swings (about 0.91 pu at t &asymp; 2.7 s, 1.07 pu at t &asymp; 3.4 s, 0.97 pu at t &asymp; 4.1 s) and settles back to its set-point of 1.0 pu after about 8 s.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case4_UPu_bus5.png\" alt=\"Generator terminal voltage (bus 5)\"></p>

<p><b>Generator speed.</b> During the fault, the generator can hardly deliver its electrical power while the mechanical power is unchanged, so the rotor accelerates: the speed reaches about 1.009 pu at t &asymp; 1.1 s. The rotor then swings back to about 0.988 pu at t &asymp; 1.8 s, and swings forward again to about 1.010 pu at t &asymp; 2.3 s, slightly above the first peak. The following swings (about 0.995 pu at t &asymp; 2.9 s and 1.003 pu at t &asymp; 3.5 s) show an electromechanical oscillation with a period of about 1.15 s. The oscillation is damped, mainly by the PSS, and the speed is back to 1 pu after about 8 s.</p>
<p><img src=\"modelica://Dynawo/Examples/FiveBusSystem/Resources/Case4_omegaPu.png\" alt=\"Generator speed\"></p>

<h4>Conclusion</h4>
<p>With a clearing time of 0.08 s, the generator remains in synchronism: the rotor swings stay limited, the electromechanical oscillations are damped within a few seconds, and the voltage regulator restores the terminal voltage to its set-point of 1.0 pu. After the loss of one circuit of line 1-3, the connection between the generator and the external grid is weaker, which slightly lowers the frequency of the electromechanical mode compared with the intact network (about 1.15 s period instead of about 1 s in test case 3).</p>
</body></html>"));
end FiveBusSystemCase4;
