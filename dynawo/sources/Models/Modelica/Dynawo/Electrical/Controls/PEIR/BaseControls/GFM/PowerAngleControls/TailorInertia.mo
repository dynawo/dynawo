within Dynawo.Electrical.Controls.PEIR.BaseControls.GFM.PowerAngleControls;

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

model TailorInertia "Virtual Synchronous Machine with Tailored Inertia (from Schittek et al.)"

  // VSM core parameters
  parameter Types.Time TpBase "Acceleration time constant of the VSM core, referred to SNom in s (TP,base in eq. 2 of Schittek et al.)";
  parameter Types.Time tLowPass "Time constant of the low-pass filter of the feedback loop in s (Tl in Schittek et al., about 1.3 ms)";
  parameter Types.Time k_df "Angular feedforward damping gain in s: the angle is advanced by omegaNom*k_df*fdot (0.1 s in the AGISTIN model)";
  
  // TP selection: internal TP(fdot) given in a text file, integrated at initialization
  parameter String TpFile "Text file that contains the table TP(fdot): column 1 = fdot in Hz/s (strictly increasing), column 2 = internal TP in s (>= 0)";
  parameter String TpTableName = "TP" "Name of the table TP(fdot) in the file";
  parameter Modelica.Blocks.Types.Smoothness TpSmoothness = Modelica.Blocks.Types.Smoothness.LinearSegments "Interpolation of TP between the points of the file (ConstantSegments: the value of a point holds up to the next point on its right)";
  parameter Real DeltaFdotHz(unit = "Hz/s") = 0.01 "Step of the integration grid of TP in Hz/s (structural parameter)";
  parameter Real FdotMaxHz(unit = "Hz/s") = 10 "Half-width of the integration grid of TP in Hz/s: TP = 0 for |fdot| > FdotMaxHz (structural parameter)";

  // Active power limits of the inertia (eq. 7 of Schittek et al.)
  parameter Types.ActivePowerPu PLimRisePu "Lowest active power the inertia may reach when the frequency rises in pu (base SNom) (generator convention)";
  parameter Types.ActivePowerPu PLimFallPu "Highest active power the inertia may reach when the frequency falls in pu (base SNom) (generator convention)";
  
  // Inputs
  Modelica.Blocks.Interfaces.RealInput PrefPu(start = PRef0Pu) "Active power reference in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-120, 16}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, 60}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput PmeasPu(start = PRef0Pu) "Measured active power in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-120, -72}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput omegaRefPu(start = SystemBase.omegaRef0Pu) "Frequency of the reference rotating frame in pu (base omegaNom)" annotation(
    Placement(transformation(origin = {66, -120}, extent = {{-20, -20}, {20, 20}}, rotation = 90), iconTransformation(origin = {-110, -60}, extent = {{-10, -10}, {10, 10}})));
  
  // Outputs
  Modelica.Blocks.Interfaces.RealOutput PavoidPu(start = 0) "Active power to be subtracted from the converter active power in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {110, -34}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {110, 60}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealOutput theta(start = Theta0) "Phase shift between the converter and reference rotating frames in rad" annotation(
    Placement(transformation(origin = {138, -74}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {110, 0}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealOutput omegaPu(start = Omega0Pu) "Converter's frequency in pu (base omegaNom)" annotation(
    Placement(transformation(origin = {110, -54}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {110, -60}, extent = {{-10, -10}, {10, 10}})));
  // Blocks
  Electrical.Controls.PEIR.BaseControls.GFM.PowerAngleControls.TpSelection tpSelection(TpFile = TpFile, TpTableName = TpTableName, TpSmoothness = TpSmoothness, DeltaFdotHz = DeltaFdotHz, FdotMaxHz = FdotMaxHz) "Dimensionless integral of the internal TP over fdot (eq. 7 of Schittek et al.)" annotation(
    Placement(transformation(origin = {-48, -4}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Feedback feedback1"Active power deviation DeltaP = PrefPu - PmeasPu" annotation(
    Placement(transformation(origin = {-74, -72}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Blocks.Math.Add add "Accelerating power of the VSM core PAccelBase = DeltaP + PAccelDiff" annotation(
    Placement(transformation(origin = {-20, -78}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Feedback feedback "PAccelBase - PControlled" annotation(
    Placement(transformation(origin = {8, -22}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
  Modelica.Blocks.Continuous.FirstOrder firstOrder(T = tLowPass, y_start = 0) "Low-pass filter giving PAccelDiff" annotation(
    Placement(transformation(origin = {-28, -34}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
  Modelica.Blocks.Math.Gain gain(k = 1/TpBase) "Acceleration rule fdot = PAccelBase / TpBase (eq. 2)" annotation(
    Placement(transformation(origin = {16, -78}, extent = {{-6, -6}, {6, 6}})));
  Modelica.Blocks.Continuous.Integrator integrator(y_start = Omega0Pu) "Converter's frequency" annotation(
    Placement(transformation(origin = {42, -54}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Feedback feedbackOmega "Frequency deviation from the reference rotating frame" annotation(
    Placement(transformation(origin = {66, -68}, extent = {{-6, -6}, {6, 6}})));
  Modelica.Blocks.Math.Add addDamping(k2 = k_df) "Frequency deviation plus angular feedforward damping k_df*fdot" annotation(
    Placement(transformation(origin = {86, -74}, extent = {{-6, -6}, {6, 6}})));
  Modelica.Blocks.Continuous.Integrator integrator1(k = SystemBase.omegaNom, y_start = Theta0) "Converter's angle, with angular feedforward damping" annotation(
    Placement(transformation(origin = {114, -74}, extent = {{-8, -8}, {8, 8}})));
  Modelica.Blocks.Math.Gain gain1(k = -1) "PAvoid = PControlled - PAccelBase" annotation(
    Placement(transformation(origin = {56, -34}, extent = {{-6, -6}, {6, 6}})));
  // From the dimensionless factor to the inertia power (eq. 7): PControlled = max(PAccelInt*(Pref - PLimRise), 0) - max(PAccelInt*(Pref - PLimFall), 0)
  Modelica.Blocks.Sources.Constant constPLimRise(k = PLimRisePu) "Lowest active power the inertia may reach when the frequency rises" annotation(
    Placement(transformation(origin = {-84, 68}, extent = {{-6, -6}, {6, 6}})));
  Modelica.Blocks.Sources.Constant constPLimFall(k = PLimFallPu) "Highest active power the inertia may reach when the frequency falls" annotation(
    Placement(transformation(origin = {-84, 28}, extent = {{-6, -6}, {6, 6}})));
  Modelica.Blocks.Math.Feedback feedbackPLimRise "Available active power range when the frequency rises: PrefPu - PLimRisePu (>= 0)" annotation(
    Placement(transformation(origin = {-70, 86}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Feedback feedbackPLimFall "Available active power range when the frequency falls: PrefPu - PLimFallPu (<= 0)" annotation(
    Placement(transformation(origin = {-70, 46}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Product productRise "PAccelInt*(PrefPu - PLimRisePu)" annotation(
    Placement(transformation(origin = {-30, 86}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Product productFall "PAccelInt*(PrefPu - PLimFallPu)" annotation(
    Placement(transformation(origin = {-12, 46}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Nonlinear.Limiter limiterRise(uMax = Modelica.Constants.inf, uMin = 0) "Inertia power when the frequency rises: max(PAccelInt*(PrefPu - PLimRisePu), 0)" annotation(
    Placement(transformation(origin = {6, 86}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Nonlinear.Limiter limiterFall(uMax = Modelica.Constants.inf, uMin = 0) "Opposite of the inertia power when the frequency falls: max(PAccelInt*(PrefPu - PLimFallPu), 0)" annotation(
    Placement(transformation(origin = {20, 46}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Feedback feedbackPControlled "Active power variation intended by the inertia PControlled" annotation(
    Placement(transformation(origin = {38, 66}, extent = {{-10, -10}, {10, 10}})));
  Types.PerUnit fdotPu "Rate of change of the converter frequency in pu/s (base fNom)";
  Types.PerUnit PAccelIntPu "Dimensionless integral factor of the internal TP";
  Types.ActivePowerPu PControlledPu "Active power variation intended by the inertia in pu (base SNom), positive in the direction of the frequency acceleration";
  Types.Time TpApplied "Tailored inertia time constant applied by the converter, referred to SNom in s (post-processing): internal TP times the available active power range of the direction of fdot";
  // Initial parameters
  parameter Types.AngularVelocityPu Omega0Pu "Start value of the converter's frequency in pu (base omegaNom)";
  parameter Types.Angle Theta0 "Start value of the phase shift between the converter and reference rotating frames in rad";
  parameter Types.ActivePowerPu PRef0Pu "Start value of the active power reference in pu (base SNom) (generator convention)";
equation
  fdotPu = gain.y;
  PAccelIntPu = tpSelection.PAccelIntPu;
  PControlledPu = feedbackPControlled.y;
  TpApplied = noEvent(if fdotPu >= 0 then tpSelection.TpInternal*(PrefPu - PLimRisePu) else tpSelection.TpInternal*(PLimFallPu - PrefPu));
// TP selection
  connect(gain.y, tpSelection.fdotPu) annotation(
    Line(points = {{22.6, -78}, {25.6, -78}, {25.6, 12}, {-66.4, 12}, {-66.4, -4}, {-60.4, -4}}, color = {0, 0, 127}));
// From the dimensionless factor to the inertia power: multiplication by the available P range of each direction (eq. 7)
  connect(PrefPu, feedbackPLimRise.u1) annotation(
    Line(points = {{-120, 16}, {-96, 16}, {-96, 86}, {-78, 86}}, color = {0, 0, 127}));
  connect(PrefPu, feedbackPLimFall.u1) annotation(
    Line(points = {{-120, 16}, {-96, 16}, {-96, 46}, {-78, 46}}, color = {0, 0, 127}));
  connect(constPLimRise.y, feedbackPLimRise.u2) annotation(
    Line(points = {{-77.4, 68}, {-70.4, 68}, {-70.4, 78}}, color = {0, 0, 127}));
  connect(constPLimFall.y, feedbackPLimFall.u2) annotation(
    Line(points = {{-77.4, 28}, {-70.4, 28}, {-70.4, 38}}, color = {0, 0, 127}));
  connect(feedbackPLimRise.y, productRise.u1) annotation(
    Line(points = {{-61, 86}, {-52, 86}, {-52, 92}, {-42, 92}}, color = {0, 0, 127}));
  connect(feedbackPLimFall.y, productFall.u1) annotation(
    Line(points = {{-61, 46}, {-52, 46}, {-52, 52}, {-24, 52}}, color = {0, 0, 127}));
  connect(tpSelection.PAccelIntPu, productRise.u2) annotation(
    Line(points = {{-37, -4}, {-34, -4}, {-34, 10}, {-48, 10}, {-48, 80}, {-42, 80}}, color = {0, 0, 127}));
  connect(productRise.y, limiterRise.u) annotation(
    Line(points = {{-19, 86}, {-6, 86}}, color = {0, 0, 127}));
  connect(productFall.y, limiterFall.u) annotation(
    Line(points = {{-1, 46}, {8, 46}}, color = {0, 0, 127}));
  connect(limiterRise.y, feedbackPControlled.u1) annotation(
    Line(points = {{17, 86}, {16, 86}, {16, 66}, {30, 66}}, color = {0, 0, 127}));
  connect(limiterFall.y, feedbackPControlled.u2) annotation(
    Line(points = {{31, 46}, {38, 46}, {38, 58}}, color = {0, 0, 127}));
  connect(feedbackPControlled.y, feedback.u2) annotation(
    Line(points = {{47, 66}, {46, 66}, {46, -4}, {8, -4}, {8, -14}}, color = {0, 0, 127}));
  connect(feedback.y, firstOrder.u) annotation(
    Line(points = {{-1, -22}, {-8, -22}, {-8, -34}, {-16, -34}}, color = {0, 0, 127}));
  connect(firstOrder.y, add.u1) annotation(
    Line(points = {{-39, -34}, {-47, -34}, {-47, -72}, {-33, -72}}, color = {0, 0, 127}));
  connect(PmeasPu, feedback1.u2) annotation(
    Line(points = {{-120, -72}, {-82, -72}}, color = {0, 0, 127}));
  connect(PrefPu, feedback1.u1) annotation(
    Line(points = {{-120, 16}, {-74, 16}, {-74, -64}}, color = {0, 0, 127}));
  connect(feedback1.y, add.u2) annotation(
    Line(points = {{-74, -81}, {-74, -85}, {-32, -85}}, color = {0, 0, 127}));
  connect(add.y, gain.u) annotation(
    Line(points = {{-9, -78}, {8, -78}}, color = {0, 0, 127}));
  connect(integrator.y, feedbackOmega.u1) annotation(
    Line(points = {{53, -54}, {56, -54}, {56, -68}, {61, -68}}, color = {0, 0, 127}));
  connect(omegaRefPu, feedbackOmega.u2) annotation(
    Line(points = {{66, -120}, {66, -73}}, color = {0, 0, 127}));
  connect(feedbackOmega.y, addDamping.u1) annotation(
    Line(points = {{71.4, -68}, {71.4, -69}, {79.4, -69}, {79.4, -70}}, color = {0, 0, 127}));
  connect(gain.y, addDamping.u2) annotation(
    Line(points = {{22.6, -78}, {78.6, -78}}, color = {0, 0, 127}));
  connect(addDamping.y, integrator1.u) annotation(
    Line(points = {{92.6, -74}, {103.6, -74}}, color = {0, 0, 127}));
  connect(integrator1.y, theta) annotation(
    Line(points = {{122.8, -74}, {137.8, -74}}, color = {0, 0, 127}));
  connect(integrator.y, omegaPu) annotation(
    Line(points = {{53, -54}, {110, -54}}, color = {0, 0, 127}));
  connect(gain1.y, PavoidPu) annotation(
    Line(points = {{62.6, -34}, {109.6, -34}}, color = {0, 0, 127}));
  connect(firstOrder.u, gain1.u) annotation(
    Line(points = {{-16, -34}, {49, -34}}, color = {0, 0, 127}));
  connect(gain.y, integrator.u) annotation(
    Line(points = {{22.6, -78}, {26.6, -78}, {26.6, -54}, {30.6, -54}}, color = {0, 0, 127}));
  connect(feedback.u1, add.y) annotation(
    Line(points = {{16, -22}, {20, -22}, {20, -64}, {0, -64}, {0, -78}, {-8, -78}}, color = {0, 0, 127}));
  connect(tpSelection.PAccelIntPu, productFall.u2) annotation(
    Line(points = {{-37, -4}, {-25, -4}, {-25, 40}}, color = {0, 0, 127}));
  
  annotation(
    preferredView = "diagram",
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}}), Text(extent = {{-80, 40}, {80, -40}}, textString = "%name")}),
    Documentation(info = "<html><head></head><body>
<p>This block takes its reference from the article from <i>Schittek et al. :&nbsp;How to Tailor Power-Electronic Inertia to the Constraints of its Resource </i>and features a Virtual Synchronous Machine with Tailored Inertia.&nbsp;</p><p><b>- Inputs</b></p><p><b>- Outputs</b></p><p><b>- Architecture</b></p>
</body></html>"));
end TailorInertia;