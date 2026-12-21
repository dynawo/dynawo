within Dynawo.Electrical.Controls.PEIR.BaseControls.CurrentLoops;

/*
  * Copyright (c) 2026, RTE (http://www.rte-france.com)
  * See AUTHORS.txt
  * All rights reserved.
  * This Source Code Form is subject to the terms of the Mozilla Public
  * License, v. 2.0. If a copy of the MPL was not distributed with this
  * file, you can obtain one at http://mozilla.org/MPL/2.0/.
  * SPDX-License-Identifier: MPL-2.0
  *
  * This file is part of Dynawo, a hybrid C++/Modelica open source suite
  * of simulation tools for power systems.
*/

model DynCurrentLoopDelay "Current loop control for grid forming and grid following converters with delays"
  // Current loop parameters
  parameter Types.PerUnit Kpc "Proportional gain of the current loop";
  parameter Types.PerUnit Kic "Integral gain of the current loop";
  parameter Types.PerUnit RFilterPu "Filter resistance in pu (base UNom, SNom)";
  parameter Types.PerUnit LFilterPu "Filter inductance in pu (base UNom, SNom)";
  parameter Types.PerUnit Kfd "Feedforward gain on the d-axis";
  parameter Types.PerUnit Kfq "Feedforward gain on the q-axis";
  parameter Types.Time tS "Sampling period of the current controller, used as delay of the integral terms for the inverse current loop in s";

  // Inputs
  Modelica.Blocks.Interfaces.RealInput omegaPu(start = Omega0Pu) "Converter's frequency in pu (base omegaNom)" annotation(
    Placement(visible = true, transformation(origin = {-150, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {0, 110}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Blocks.Interfaces.RealInput idConvPu(start = IdConv0Pu) "d-axis current in the converter in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-150, 50}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {50, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput iqConvPu(start = IqConv0Pu) "q-axis current in the converter in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-150, -50}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {100, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput idConvRefPu(start = IdConv0Pu) "d-axis current reference in the converter in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-150, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput iqConvRefPu(start = IqConv0Pu) "q-axis current reference in the converter in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-150, -80}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput uqFilterPu(start = UqFilter0Pu) "q-axis voltage at the converter's capacitor in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-155, -161}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-22, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput udFilterPu(start = UdFilter0Pu) "d-axis voltage at the converter's capacitor in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-148, 167}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {10, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  // Outputs
  Modelica.Blocks.Interfaces.RealOutput udConvRefPu(start = UdConv0Pu) "d-axis modulation voltage reference in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {150, 86}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {110, 40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealOutput uqConvRefPu(start = UqConv0Pu) "q-axis modulation voltage reference in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {150, -86}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {110, -39}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealOutput deltaUidConvRefPu "Integral term of the d-axis current controller delayed by tS in pu (base UNom), used by the inverse current loop" annotation(
    Placement(transformation(origin = {112, 191}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {-81, 110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealOutput deltaUiqConvRefPu "Integral term of the q-axis current controller delayed by tS in pu (base UNom), used by the inverse current loop" annotation(
    Placement(transformation(origin = {110, -191}, extent = {{-10, -10}, {10, 10}}, rotation = -90), iconTransformation(origin = {-83, -110}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));

  Modelica.Blocks.Math.Gain gaind(k = Kpc) annotation(
    Placement(visible = true, transformation(origin = {-60, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Continuous.Integrator integratord(k = Kic, y_start = UdConv0Pu - Kfd*UdFilter0Pu + LFilterPu*Omega0Pu*IqConv0Pu, use_reset = false, initType = Modelica.Blocks.Types.Init.InitialOutput) annotation(
    Placement(transformation(origin = {-61, 109}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Feedback feedbackd annotation(
    Placement(visible = true, transformation(origin = {-120, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Feedback feedbackq annotation(
    Placement(visible = true, transformation(origin = {-120, -80}, extent = {{-10, 10}, {10, -10}}, rotation = 0)));
  Modelica.Blocks.Math.Gain gainq(k = Kpc) annotation(
    Placement(visible = true, transformation(origin = {-60, -80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Continuous.Integrator integratorq(k = Kic, y_start = UqConv0Pu - Kfq*UqFilter0Pu - LFilterPu*Omega0Pu*IdConv0Pu, use_reset = false, use_set = false, initType = Modelica.Blocks.Types.Init.InitialOutput) annotation(
    Placement(visible = true, transformation(origin = {-60, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Product product annotation(
    Placement(transformation(origin = {-90, 17}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Product product1 annotation(
    Placement(transformation(origin = {-89, -18}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Gain gainLfd(k = LFilterPu) annotation(
    Placement(visible = true, transformation(origin = {-10, 25}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Gain gainLfq(k = LFilterPu) annotation(
    Placement(visible = true, transformation(origin = {-10, -25}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add addd1 annotation(
    Placement(visible = true, transformation(origin = {-20, 86}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add addq1 annotation(
    Placement(visible = true, transformation(origin = {-20, -86}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add feedbackLwd annotation(
    Placement(visible = true, transformation(origin = {50, -80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add feedbackLwq(k2 = -1) annotation(
    Placement(visible = true, transformation(origin = {50, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add addd2 annotation(
    Placement(visible = true, transformation(origin = {90, 86}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add addq2 annotation(
    Placement(visible = true, transformation(origin = {90, -86}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Gain feedforwardKd(k = Kfd) annotation(
    Placement(visible = true, transformation(origin = {26, 129}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Gain feedforwardKq(k = Kfq) annotation(
    Placement(visible = true, transformation(origin = {-12, -130}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Nonlinear.FixedDelay fixedDelayd(delayTime = tS) annotation(
    Placement(transformation(origin = {80, 158}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Nonlinear.FixedDelay fixedDelayq(delayTime = tS) annotation(
    Placement(transformation(origin = {62, -150}, extent = {{-10, -10}, {10, 10}})));

  // Initial parameters
  parameter Types.PerUnit UdFilter0Pu "Start value of d-axis voltage at the converter's capacitor in pu (base UNom)";
  parameter Types.PerUnit UqFilter0Pu "Start value of q-axis voltage at the converter's capacitor in pu (base UNom)";
  parameter Types.PerUnit IdConv0Pu "Start value of d-axis current in the converter in pu (base UNom, SNom) (generator convention)";
  parameter Types.PerUnit IqConv0Pu "Start value of q-axis current in the converter in pu (base UNom, SNom) (generator convention)";
  parameter Types.PerUnit UdConv0Pu "Start value of d-axis modulation voltage in pu (base UNom)";
  parameter Types.PerUnit UqConv0Pu "Start value of q-axis modulation voltage in pu (base UNom)";
  parameter Types.AngularVelocityPu Omega0Pu "Start value of converter's frequency in pu (base omegaNom)";

equation
  connect(feedbackd.u1, idConvRefPu) annotation(
    Line(points = {{-128, 80}, {-150, 80}}, color = {0, 0, 127}));
  connect(feedbackd.u2, idConvPu) annotation(
    Line(points = {{-120, 72}, {-120, 50}, {-150, 50}}, color = {0, 0, 127}));
  connect(feedbackq.u1, iqConvRefPu) annotation(
    Line(points = {{-128, -80}, {-150, -80}}, color = {0, 0, 127}));
  connect(feedbackq.u2, iqConvPu) annotation(
    Line(points = {{-120, -72}, {-120, -50}, {-150, -50}}, color = {0, 0, 127}));
  connect(gaind.u, feedbackd.y) annotation(
    Line(points = {{-72, 80}, {-111, 80}}, color = {0, 0, 127}));
  connect(gainq.u, feedbackq.y) annotation(
    Line(points = {{-72, -80}, {-111, -80}}, color = {0, 0, 127}));
  connect(gainLfd.u, product.y) annotation(
    Line(points = {{-22, 25}, {-50.5, 25}, {-50.5, 17}, {-79, 17}}, color = {0, 0, 127}));
  connect(gainLfq.u, product1.y) annotation(
    Line(points = {{-22, -25}, {-50.5, -25}, {-50.5, -18}, {-78, -18}}, color = {0, 0, 127}));
  connect(addd1.u2, gaind.y) annotation(
    Line(points = {{-32, 80}, {-49, 80}}, color = {0, 0, 127}));
  connect(addq1.u1, gainq.y) annotation(
    Line(points = {{-32, -80}, {-49, -80}}, color = {0, 0, 127}));
  connect(feedbackLwd.u2, addq1.y) annotation(
    Line(points = {{38, -86}, {-9, -86}}, color = {0, 0, 127}));
  connect(addd2.y, udConvRefPu) annotation(
    Line(points = {{101, 86}, {150, 86}}, color = {0, 0, 127}));
  connect(addq2.u1, feedbackLwd.y) annotation(
    Line(points = {{78, -80}, {61, -80}}, color = {0, 0, 127}));
  connect(addq2.y, uqConvRefPu) annotation(
    Line(points = {{101, -86}, {150, -86}}, color = {0, 0, 127}));
  connect(idConvPu, product.u1) annotation(
    Line(points = {{-150, 50}, {-120, 50}, {-120, 23}, {-102, 23}}, color = {0, 0, 127}));
  connect(omegaPu, product.u2) annotation(
    Line(points = {{-150, 0}, {-120, 0}, {-120, 11}, {-102, 11}}, color = {0, 0, 127}));
  connect(omegaPu, product1.u1) annotation(
    Line(points = {{-150, 0}, {-120, 0}, {-120, -12}, {-101, -12}}, color = {0, 0, 127}));
  connect(iqConvPu, product1.u2) annotation(
    Line(points = {{-150, -50}, {-120, -50}, {-120, -24}, {-101, -24}}, color = {0, 0, 127}));
  connect(feedbackd.y, integratord.u) annotation(
    Line(points = {{-111, 80}, {-90, 80}, {-90, 109}, {-73, 109}}, color = {0, 0, 127}));
  connect(integratord.y, addd1.u1) annotation(
    Line(points = {{-50, 109}, {-40, 109}, {-40, 92}, {-32, 92}}, color = {0, 0, 127}));
  connect(feedbackq.y, integratorq.u) annotation(
    Line(points = {{-111, -80}, {-90, -80}, {-90, -110}, {-72, -110}}, color = {0, 0, 127}));
  connect(integratorq.y, addq1.u2) annotation(
    Line(points = {{-49, -110}, {-40, -110}, {-40, -92}, {-32, -92}}, color = {0, 0, 127}));
  connect(addd1.y, feedbackLwq.u1) annotation(
    Line(points = {{-9, 86}, {38, 86}}, color = {0, 0, 127}));
  connect(gainLfq.y, feedbackLwq.u2) annotation(
    Line(points = {{1, -25}, {10, -25}, {10, 74}, {38, 74}}, color = {0, 0, 127}, pattern = LinePattern.Dash));
  connect(feedbackLwq.y, addd2.u2) annotation(
    Line(points = {{61, 80}, {78, 80}}, color = {0, 0, 127}));
  connect(gainLfd.y, feedbackLwd.u1) annotation(
    Line(points = {{1, 25}, {10, 25}, {10, -74}, {38, -74}}, color = {0, 0, 127}));
  connect(feedforwardKq.y, addq2.u2) annotation(
    Line(points = {{-1, -130}, {70, -130}, {70, -92}, {78, -92}}, color = {0, 0, 127}));
  connect(feedforwardKd.y, addd2.u1) annotation(
    Line(points = {{37, 129}, {70, 129}, {70, 92}, {78, 92}}, color = {0, 0, 127}));
  connect(udFilterPu, feedforwardKd.u) annotation(
    Line(points = {{-148, 167}, {-64, 167}, {-64, 129}, {14, 129}}, color = {0, 0, 127}));
  connect(uqFilterPu, feedforwardKq.u) annotation(
    Line(points = {{-155, -161}, {-24, -161}, {-24, -130}}, color = {0, 0, 127}));
  connect(fixedDelayd.y, deltaUidConvRefPu) annotation(
    Line(points = {{91, 158}, {112, 158}, {112, 191}}, color = {0, 0, 127}));
  connect(integratord.y, fixedDelayd.u) annotation(
    Line(points = {{-50, 109}, {-21, 109}, {-21, 158}, {68, 158}}, color = {0, 0, 127}));
  connect(fixedDelayq.y, deltaUiqConvRefPu) annotation(
    Line(points = {{73, -150}, {110, -150}, {110, -191}}, color = {0, 0, 127}));
  connect(integratorq.y, fixedDelayq.u) annotation(
    Line(points = {{-49, -110}, {-38, -110}, {-38, -169}, {20, -169}, {20, -150}, {50, -150}}, color = {0, 0, 127}));

  annotation(
    preferredView = "diagram",
    Icon(coordinateSystem(grid = {1, 1}), graphics = {Rectangle(origin = {0, -0.5}, extent = {{-100, 99.5}, {100, -99.5}}), Text(origin = {-1, -2}, extent = {{-99, 99}, {99, -97}}, textString = "Current Loop")}),
    Diagram(coordinateSystem(grid = {1, 1}, extent = {{-170, 180}, {170, -180}})),
    Documentation(info = "<html><head></head><body>
<p>This block reproduces the current loop <b>DynCurrentLoop</b> (PI controller with cross-coupling compensation and voltage feedforward) by exposing the outputs of its two integrators delayed by tS: <b>deltaUidConvRefPu</b> and <b>deltaUiqConvRefPu</b>. These outputs are used by the inverse current loop (<b>InverseCurrentLoop</b>) of the grid-forming control with virtual power.</p>
<p>The inverse of the PI controller is derived from its discrete implementation, without any derivative action. On the d-axis, with ΔI the current error and ΔU<sup>i</sup> the integrator output:</p>
<p>ΔU(k) = Kpc · ΔI(k) + Kic · tS · ΔI(k) + ΔU<sup>i</sup>(k−1)</p>
<p>ΔI'(k) = (ΔU'(k) − ΔU<sup>i</sup>(k−1)) / (Kpc + Kic · tS)</p>
<p>The inverse function therefore needs the integrator output of the direct controller delayed by one sampling period tS, which is provided by this block. Under normal conditions, the inverse current loop is transparent: the voltage applied by the converter equals the voltage reference of the grid-forming control. When the current saturation is active, the current loop naturally takes over and limits the current.</p>
<p>In this continuous-time model, the inversion is exact in steady state only. During transients, it assumes that tS is small compared to the current loop dynamics (tS = 50 µs in the reference below).</p>
<p>Reference: Y. Laba, <i>Grid-Forming Control for Transmission System Restoration Based on the Distribution Grid</i>, PhD thesis, Centrale Lille, 2025 (HAL: tel-05494981), section 3.3.2, equations (3.9) to (3.12) and Figure 3.10.</p>
</body></html>"));
end DynCurrentLoopDelay;
