within Dynawo.Electrical.Controls.PEIR.Converters.Average;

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

model DynGridFormingControlTailorInertia "Control block of a Virtual Synchronous Machine (VSM) with tailored inertia (Schittek et al.)"

  // Tailored inertia parameters
  parameter Types.Time TpBase "Acceleration time constant of the VSM core, referred to SNom in s (TP,base in eq. 2 of Schittek et al., equivalent to 2H)";
  parameter Types.Time tLowPass "Time constant of the low-pass filter of the feedback loop in s (Tl in Schittek et al., about 1.3 ms)";
  parameter Types.Time k_df "Angular feedforward damping gain in s: the angle is advanced by omegaNom*k_df*fdot (0.1 s in the AGISTIN model)";
  parameter String TpFile "Text file that contains the table TP(fdot): column 1 = fdot in Hz/s (strictly increasing), column 2 = internal TP in s (>= 0)";
  parameter String TpTableName = "TP" "Name of the table TP(fdot) in the file";
  parameter Modelica.Blocks.Types.Smoothness TpSmoothness = Modelica.Blocks.Types.Smoothness.LinearSegments "Interpolation of TP between the points of the file (ConstantSegments: the value of a point holds up to the next point on its right)";
  parameter Real DeltaFdotHz(unit = "Hz/s") = 0.01 "Step of the integration grid of TP in Hz/s (structural parameter)";
  parameter Real FdotMaxHz(unit = "Hz/s") = 10 "Half-width of the integration grid of TP in Hz/s: TP = 0 for |fdot| > FdotMaxHz (structural parameter)";
  parameter Types.ActivePowerPu PLimRisePu "Lowest active power the inertia may reach when the frequency rises in pu (base SNom) (generator convention)";
  parameter Types.ActivePowerPu PLimFallPu "Highest active power the inertia may reach when the frequency falls in pu (base SNom) (generator convention)";
  // Voltage reference control parameters
  parameter Types.PerUnit Mq "Reactive power droop control coefficient";
  parameter Types.AngularVelocity Omegaf "Cutoff pulsation of the active and reactive filters (in rad/s)";
  parameter Types.AngularVelocity Omegaff "Cutoff pulsation of the active damping (in rad/s)";
  parameter Types.PerUnit Kff "Gain of the active damping";
  // QSEM parameter
  parameter Types.PerUnit XVIPu "Virtual impedance in pu (base UNom, SNom), directly included into the QSEM control";
  // Current loop parameters
  parameter Types.PerUnit Kpc "Proportional gain of the current loop";
  parameter Types.PerUnit Kic "Integral gain of the current loop";
  parameter Types.PerUnit Kfd "Feedforward gain on the d-axis";
  parameter Types.PerUnit Kfq "Feedforward gain on the q-axis";
  // Filter parameters
  parameter Types.PerUnit RFilterPu "Filter resistance in pu (base UNom, SNom)";
  parameter Types.PerUnit LFilterPu "Filter inductance in pu (base UNom, SNom)";
  // Transformer parameters
  parameter Types.PerUnit RTransformerPu "Transformer resistance in pu (base UNom, SNom)";
  parameter Types.PerUnit LTransformerPu "Transformer inductance in pu (base UNom, SNom)";
  Modelica.Blocks.Interfaces.RealInput PFilterPu(start = PFilter0Pu) "Active power generated at the converter's capacitor in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-108, 86}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {-109, -73}, extent = {{-9, -9}, {9, 9}})));
  Modelica.Blocks.Interfaces.RealInput QFilterPu(start = QFilter0Pu) "Reactive power generated at the converter's capacitor in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-108, 40}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {-109, -93}, extent = {{-9, -9}, {9, 9}})));
  Modelica.Blocks.Interfaces.RealInput iqConvPu(start = IqConv0Pu) "q-axis current in the converter in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(transformation(origin = {108, 4}, extent = {{-8, -8}, {8, 8}}, rotation = 180), iconTransformation(origin = {-85, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput idConvPu(start = IdConv0Pu) "d-axis current in the converter in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(transformation(origin = {108, -8}, extent = {{-8, -8}, {8, 8}}, rotation = 180), iconTransformation(origin = {-65, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput uqFilterPu(start = UqFilter0Pu) "q-axis voltage at the converter's capacitor in pu (base UNom)" annotation(
    Placement(transformation(origin = {40, -108}, extent = {{-8, -8}, {8, 8}}, rotation = 90), iconTransformation(origin = {-37, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput udFilterPu(start = UdFilter0Pu) "d-axis voltage at the converter's capacitor in pu (base UNom)" annotation(
    Placement(transformation(origin = {20, -108}, extent = {{-8, -8}, {8, 8}}, rotation = 90), iconTransformation(origin = {-17, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput udFilteredPccPu(start = UdPcc0Pu) "Filtered d-axis voltage at the PCC in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-108, -78}, extent = {{-8, -8}, {8, 8}}, rotation = 0), iconTransformation(origin = {37, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput uqFilteredPccPu(start = UqPcc0Pu) "Filtered q-axis voltage at the PCC in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-108, -92}, extent = {{-8, -8}, {8, 8}}, rotation = 0), iconTransformation(origin = {17, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput iqPccPu(start = IqPcc0Pu) "q-axis current in the grid in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-108, -34}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {67, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput idPccPu(start = IdPcc0Pu) "d-axis current in the grid in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-108, -20}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {87, -109}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput PFilterRefPu(start = PFilterRef0Pu) "Active power reference at the converter's capacitor in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-108, 96}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {-109, 77}, extent = {{-9, -9}, {9, 9}})));
  Modelica.Blocks.Interfaces.RealInput omegaRefPu(start = OmegaRef0Pu) "Frequency reference in pu (base omegaNom)" annotation(
    Placement(transformation(origin = {-108, 76}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {-109, 33}, extent = {{-9, -9}, {9, 9}})));
  Modelica.Blocks.Interfaces.RealInput URefPu(start = URef0Pu) "Voltage module reference in pu (base UNom)" annotation(
    Placement(transformation(origin = {-108, 22}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {-109, 3}, extent = {{-9, -9}, {9, 9}})));
  Modelica.Blocks.Interfaces.RealInput QFilterRefPu(start = QFilterRef0Pu) "Reactive power reference at the converter's capacitor in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-108, 6}, extent = {{-8, -8}, {8, 8}}), iconTransformation(origin = {-109, -19}, extent = {{-9, -9}, {9, 9}})));
  Modelica.Blocks.Interfaces.RealOutput udConvRefPu(start = UdConv0Pu) "d-axis modulation voltage reference in pu (base UNom)" annotation(
    Placement(transformation(origin = {109, 29}, extent = {{-7, -7}, {7, 7}}), iconTransformation(origin = {110, 42}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealOutput uqConvRefPu(start = UqConv0Pu) "q-axis modulation voltage reference in pu (base UNom)" annotation(
    Placement(transformation(origin = {107, 19}, extent = {{-7, -7}, {7, 7}}), iconTransformation(origin = {110, -40}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealOutput theta(start = Theta0) "Phase shift between the converter's rotating frame and the grid rotating frame in rad" annotation(
    Placement(transformation(origin = {106, 86}, extent = {{-6, -6}, {6, 6}}), iconTransformation(origin = {-50, 110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealOutput omegaPu(start = Omega0Pu) "Converter's frequency in pu (base omegaNom)" annotation(
    Placement(transformation(origin = {106, 76}, extent = {{-6, -6}, {6, 6}}), iconTransformation(origin = {50, 110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Electrical.Controls.PEIR.BaseControls.GFM.VoltageControls.VoltageReferenceControl voltageReferenceControl(DeltaVVId0Pu = 0, DeltaVVIq0Pu = 0, IdPcc0Pu = IdPcc0Pu, IqPcc0Pu = IqPcc0Pu, Kff = Kff, Mq = Mq, QFilter0Pu = QFilter0Pu, QFilterRef0Pu = QFilterRef0Pu, URef0Pu = URef0Pu, Omegaf = Omegaf, Omegaff = Omegaff) annotation(
    Placement(transformation(origin = {-66, 22}, extent = {{-16, -16}, {16, 16}})));
  Electrical.Controls.PEIR.BaseControls.GFM.VoltageControls.DynQSEM QSEM(IdConv0Pu = IdConv0Pu, IqConv0Pu = IqConv0Pu, LFilterPu = LTransformerPu, RFilterPu = RTransformerPu, UdFilter0Pu = voltageReferenceControl.UdRef0Pu, UdPcc0Pu = UdPcc0Pu, UqFilter0Pu = voltageReferenceControl.UqRef0Pu, UqPcc0Pu = UqPcc0Pu, XVIPu = XVIPu, Omega0Pu = Omega0Pu) annotation(
    Placement(transformation(origin = {-14, 22}, extent = {{-16, -16}, {16, 16}})));
  Electrical.Controls.PEIR.BaseControls.GFM.PowerAngleControls.TailorInertia tailorInertia(TpBase = TpBase, tLowPass = tLowPass, k_df = k_df, TpFile = TpFile, TpTableName = TpTableName, TpSmoothness = TpSmoothness, DeltaFdotHz = DeltaFdotHz, FdotMaxHz = FdotMaxHz, PLimRisePu = PLimRisePu, PLimFallPu = PLimFallPu, Omega0Pu = Omega0Pu, Theta0 = Theta0, PRef0Pu = PFilterRef0Pu) annotation(
    Placement(transformation(origin = {-17, 85}, extent = {{-15, -15}, {15, 15}})));
  Electrical.Controls.PEIR.BaseControls.GFM.VoltageControls.AvoidCurrent avoidCurrent(RFilterPu = RTransformerPu, LFilterPu = LTransformerPu, XVIPu = XVIPu, UdFilter0Pu = UdFilter0Pu, UqFilter0Pu = UqFilter0Pu, Omega0Pu = Omega0Pu) "Correction of the QSEM current references realizing PAvoid" annotation(
    Placement(transformation(origin = {38, 58}, extent = {{-12, -12}, {12, 12}})));
  Modelica.Blocks.Math.Feedback feedbackIdConvRef "d-axis current reference of the QSEM minus the PAvoid correction" annotation(
    Placement(transformation(origin = {50, 28}, extent = {{-6, -6}, {6, 6}})));
  Modelica.Blocks.Math.Feedback feedbackIqConvRef "q-axis current reference of the QSEM minus the PAvoid correction" annotation(
    Placement(transformation(origin = {52, 16}, extent = {{-6, -6}, {6, 6}})));
  BaseControls.CurrentLoops.DynCurrentLoop currentLoop(Kpc = Kpc, Kic = Kic, LFilterPu = LFilterPu, Kfd = Kfd, Kfq = Kfq, UdFilter0Pu = UdFilter0Pu, UqFilter0Pu = UqFilter0Pu, IdConv0Pu = IdConv0Pu, IqConv0Pu = IqConv0Pu, UdConv0Pu = UdConv0Pu, UqConv0Pu = UqConv0Pu, IdConvRef0Pu = IdConv0Pu, IqConvRef0Pu = IqConv0Pu, Omega0Pu = Omega0Pu) annotation(
    Placement(transformation(origin = {72, 24}, extent = {{-12, -12}, {12, 12}})));
  // Initial parameters
  parameter Types.PerUnit UdConv0Pu "Start value of d-axis modulation voltage reference in pu (base UNom)";
  parameter Types.PerUnit UqConv0Pu "Start value of q-axis modulation voltage reference in pu (base UNom)";
  parameter Types.PerUnit UdFilter0Pu "Start value of d-axis voltage at the converter's capacitor in pu (base UNom)";
  parameter Types.PerUnit UqFilter0Pu "Start value of q-axis voltage at the converter's capacitor in pu (base UNom)";
  parameter Types.PerUnit UdPcc0Pu "Start value of d-axis voltage at the PCC in pu (base UNom)";
  parameter Types.PerUnit UqPcc0Pu "Start value of q-axis voltage at the PCC in pu (base UNom)";
  parameter Types.PerUnit IdConv0Pu "Start value of d-axis current in the converter in pu (base UNom, SNom) (generator convention)";
  parameter Types.PerUnit IqConv0Pu "Start value of q-axis current in the converter in pu (base UNom, SNom) (generator convention)";
  parameter Types.PerUnit IdPcc0Pu "Start value of d-axis current in the grid in pu (base UNom, SNom) (generator convention)";
  parameter Types.PerUnit IqPcc0Pu "Start value of q-axis current in the grid in pu (base UNom, SNom) (generator convention)";
  parameter Types.Angle Theta0 "Start value of phase shift between the converter's rotating frame and the grid rotating frame in rad";
  parameter Types.AngularVelocityPu Omega0Pu "Start value of converter's frequency in pu (base omegaNom)";
  parameter Types.AngularVelocityPu OmegaRef0Pu = SystemBase.omegaRef0Pu "Start value of the rotation speed of the RI reference frame (omegaRefPu input) in pu (base omegaNom)";
  parameter Types.ActivePowerPu PFilter0Pu "Start value of active power generated at the converter's capacitor in pu (base SNom) (generator convention)";
  parameter Types.ActivePowerPu PFilterRef0Pu "Start value of active power reference at the converter's capacitor in pu (base SNom) (generator convention)";
  parameter Types.ReactivePowerPu QFilter0Pu "Start value of reactive power generated at the converter's capacitor in pu (base SNom) (generator convention)";
  parameter Types.ReactivePowerPu QFilterRef0Pu "Start value of reactive power reference at the converter's capacitor in pu (base SNom) (generator convention)";
  parameter Types.VoltageModulePu URef0Pu "Start value of voltage module reference in pu (base UNom): module of the internal EMF, consistent with QFilterRefPu = QFilter0Pu";
  Modelica.Blocks.Sources.Constant zero(k = 0) annotation(
    Placement(transformation(origin = {-78, -8}, extent = {{-4, -4}, {4, 4}}, rotation = 90)));
equation
  connect(tailorInertia.omegaPu, omegaPu) annotation(
    Line(points = {{-0.5, 76}, {106, 76}}, color = {0, 0, 127}));
  connect(voltageReferenceControl.idPccPu, idPccPu) annotation(
    Line(points = {{-66, 4}, {-66, -20}, {-108, -20}}, color = {85, 170, 255}, pattern = LinePattern.Dash));
  connect(QSEM.uqFilteredPCCPu, uqFilteredPccPu) annotation(
    Line(points = {{-9, 4}, {-9, -92}, {-108, -92}}, color = {85, 170, 255}));
  connect(tailorInertia.theta, theta) annotation(
    Line(points = {{-0.5, 85}, {54, 85}, {54, 86}, {106, 86}}, color = {0, 0, 127}));
  connect(voltageReferenceControl.udFilterRefPu, QSEM.udFilterRefPu) annotation(
    Line(points = {{-48, 28}, {-31, 28}, {-31, 29}}, color = {85, 170, 0}, thickness = 0.5));
  connect(URefPu, voltageReferenceControl.URefPu) annotation(
    Line(points = {{-108, 22}, {-84, 22}}, color = {85, 170, 0}, thickness = 0.5));
  connect(QFilterRefPu, voltageReferenceControl.QFilterRefPu) annotation(
    Line(points = {{-108, 6}, {-84, 6}}, color = {85, 170, 0}, thickness = 0.5));
  connect(PFilterRefPu, tailorInertia.PrefPu) annotation(
    Line(points = {{-108, 96}, {-71, 96}, {-71, 94}, {-33.5, 94}}, color = {85, 170, 0}));
  connect(PFilterPu, tailorInertia.PmeasPu) annotation(
    Line(points = {{-108, 86}, {-71, 86}, {-71, 85}, {-33.5, 85}}, color = {230, 97, 0}));
  connect(QFilterPu, voltageReferenceControl.QFilterPu) annotation(
    Line(points = {{-108, 40}, {-74, 40}}, color = {230, 97, 0}));
  connect(voltageReferenceControl.uqFilterRefPu, QSEM.uqFilterRefPu) annotation(
    Line(points = {{-48, 16}, {-32, 16}}, color = {85, 170, 0}));
  connect(udFilteredPccPu, QSEM.udFilteredPCCPu) annotation(
    Line(points = {{-108, -78}, {-18, -78}, {-18, 4}}, color = {98, 160, 234}));
  connect(QSEM.idConvRefPu, feedbackIdConvRef.u1) annotation(
    Line(points = {{4, 28}, {45, 28}}, color = {85, 170, 0}, pattern = LinePattern.Dash));
  connect(QSEM.iqConvRefPu, feedbackIqConvRef.u1) annotation(
    Line(points = {{4, 16}, {47, 16}}, color = {85, 170, 0}, pattern = LinePattern.Dash));
  connect(feedbackIdConvRef.y, currentLoop.idConvRefPu) annotation(
    Line(points = {{55, 28}, {58, 28}}, color = {85, 170, 0}, pattern = LinePattern.Dash));
  connect(feedbackIqConvRef.y, currentLoop.iqConvRefPu) annotation(
    Line(points = {{57, 16}, {60, 16}, {60, 20}, {58, 20}}, color = {85, 170, 0}, pattern = LinePattern.Dash));
  connect(omegaRefPu, tailorInertia.omegaRefPu) annotation(
    Line(points = {{-108, 76}, {-33.5, 76}}, color = {85, 170, 0}));
  connect(zero.y, voltageReferenceControl.DeltaVVIdPu) annotation(
    Line(points = {{-78, -4}, {-82, -4}, {-82, 4}}, color = {0, 0, 127}));
  connect(zero.y, voltageReferenceControl.DeltaVVIqPu) annotation(
    Line(points = {{-78, -4}, {-74, -4}, {-74, 4}}, color = {0, 0, 127}));
  connect(iqConvPu, currentLoop.iqConvPu) annotation(
    Line(points = {{108, 4}, {84, 4}, {84, 10}}, color = {0, 0, 127}, pattern = LinePattern.Dash));
  connect(idConvPu, currentLoop.idConvPu) annotation(
    Line(points = {{108, -8}, {78, -8}, {78, 10}}, color = {0, 0, 127}, pattern = LinePattern.Dash));
  connect(iqPccPu, voltageReferenceControl.iqPccPu) annotation(
    Line(points = {{-108, -34}, {-58, -34}, {-58, 4}}, color = {98, 160, 234}, pattern = LinePattern.Dash));
  connect(udFilterPu, currentLoop.udFilterPu) annotation(
    Line(points = {{20, -108}, {20, -49}, {60, -49}, {60, 10}}, color = {230, 97, 0}));
  connect(currentLoop.udConvRefPu, udConvRefPu) annotation(
    Line(points = {{86, 28}, {94, 28}, {94, 29}, {109, 29}}, color = {85, 170, 0}));
  connect(currentLoop.uqConvRefPu, uqConvRefPu) annotation(
    Line(points = {{86, 20}, {107, 20}, {107, 19}}, color = {85, 170, 0}));
  connect(tailorInertia.PavoidPu, avoidCurrent.PavoidPu) annotation(
    Line(points = {{0, 94}, {25, 94}, {25, 65}}, color = {0, 0, 127}));
  connect(avoidCurrent.DeltaIdConvRefPu, feedbackIdConvRef.u2) annotation(
    Line(points = {{51, 63}, {50, 63}, {50, 23}}, color = {0, 0, 127}, pattern = LinePattern.Dash));
  connect(avoidCurrent.DeltaIqConvRefPu, feedbackIqConvRef.u2) annotation(
    Line(points = {{51, 53}, {52, 53}, {52, 11}}, color = {0, 0, 127}, pattern = LinePattern.Dash));
  connect(tailorInertia.omegaPu, avoidCurrent.omegaPu) annotation(
    Line(points = {{0, 76}, {4, 76}, {4, 51}, {25, 51}}, color = {0, 0, 127}));
  connect(tailorInertia.omegaPu, QSEM.omegaPu) annotation(
    Line(points = {{0, 76}, {4, 76}, {4, 40}, {-14, 40}}, color = {0, 0, 127}));
  connect(tailorInertia.omegaPu, currentLoop.omegaPu) annotation(
    Line(points = {{0, 76}, {72, 76}, {72, 38}}, color = {0, 0, 127}));
  connect(uqFilterPu, currentLoop.uqFilterPu) annotation(
    Line(points = {{40, -108}, {40, -60}, {66, -60}, {66, 10}}, color = {230, 97, 0}));
  connect(udFilterPu, avoidCurrent.udFilterPu) annotation(
    Line(points = {{20, -108}, {20, 60}, {25, 60}}, color = {230, 97, 0}));
  connect(uqFilterPu, avoidCurrent.uqFilterPu) annotation(
    Line(points = {{40, -108}, {40, -20}, {25, -20}, {25, 56}}, color = {230, 97, 0}));
  annotation(
    preferredView = "diagram",
    Diagram(graphics = {Text(origin = {33, 33}, textColor = {85, 170, 0}, extent = {{-13, 1}, {13, -1}}, textString = "idConvRefPu", fontSize = 5, textStyle = {TextStyle.Bold}), Text(origin = {33, 21}, textColor = {85, 170, 0}, extent = {{-13, 1}, {13, -1}}, textString = "iqConvRefPu", fontSize = 5, textStyle = {TextStyle.Bold}), Text(origin = {-11, 35}, textColor = {85, 170, 0}, extent = {{-13, 1}, {13, -1}}, textString = "udFilterRefPu", fontSize = 5, textStyle = {TextStyle.Bold}), Text(origin = {-11, 23}, textColor = {85, 170, 0}, extent = {{-13, 1}, {13, -1}}, textString = "uqFilterRefPu", fontSize = 5, textStyle = {TextStyle.Bold}), Text(origin = {-39, 33}, textColor = {85, 170, 0}, extent = {{-13, 1}, {13, -1}}, textString = "udFilterRefPu", fontSize = 5, textStyle = {TextStyle.Bold}), Text(origin = {-39, 19}, textColor = {85, 170, 0}, extent = {{-13, 1}, {13, -1}}, textString = "uqFilterRefPu", fontSize = 5, textStyle = {TextStyle.Bold})}),
    Documentation(info = "<html><head></head><body>
<p>Control of a current-controlled Virtual Synchronous Machine with tailored inertia (Schittek et al., <i>How to Tailor Power-Electronic Inertia to the Constraints of its Resource</i>).&nbsp;</p>
<ul>
<li>The power-angle control VSM is replaced by the tailored inertia (TailorInertia). The VSM core follows the acceleration rule <p>ḟ = P<sub>accel,base</sub> / T<sub>P,base</sub>, with P<sub>accel,base</sub> = ΔP + P<sub>accel,diff</sub></p> where ΔP = P<sub>ref</sub> − P<sub>Filter</sub> is the deviation of the active power from its reference. The first-order filter of time constant tLowPass, closed on P<sub>accel,base</sub>, is equivalent to a pure integrator of the error between ΔP and the tailored inertia power P<sub>controlled</sub>: <p>tLowPass · dP<sub>accel,diff</sub>/dt = ΔP − P<sub>controlled</sub></p> In steady state, ΔP = P<sub>controlled</sub>, while the VSM core still accelerates with its own time constant T<sub>P,base</sub>. The difference P<sub>avoid</sub> = P<sub>controlled</sub> − P<sub>accel,base</sub> is the active power subtracted from the converter injection (P<sub>avoid</sub> = −P<sub>accel,diff</sub> in steady state).</li>
<li>The active power P<sub>avoid</sub> of the tailored inertia is realized by the AvoidCurrent block: an active current, in phase with the capacitor voltage, is converted into a correction of the QSEM current references (dual of the injection of Fig. 8 of the article in a voltage-controlled converter).</li>
</ul>
<p>The power measured by the tailored inertia is the power at the capacitor PFilterPu: the loop PAvoid → current references → PFilterPu goes through the current loop and the filter dynamics and is therefore not algebraic.</p><p><b>Color code&nbsp;</b></p><p>Current dashed, voltages and other quantities are displayed in a plan line</p><p>References are displayed in Green</p><p>Quantities from the PCC in Blue</p><p>Quantities from the RLC Filter of the converter in Orange</p>

<h4>Interaction with the current loop when TP &gt; TpBase</h4>
<p>The tailored inertia closes a fast active power loop: PFilterPu → DeltaP → PAccelBase → PAvoid → current references (AvoidCurrent) → PFilterPu. This loop contains the low-pass filter of the tailored inertia (time constant tLowPass ≈ 1.3 ms, T<sub>l</sub> in Schittek et al.), the current loop and the filter: its bandwidth is therefore close to that of the current loop.</p>
<p>In steady state on a frequency ramp, the avoided power is:</p>
<p>P<sub>avoid</sub> = (T<sub>P</sub> − T<sub>P,base</sub>) · ḟ = (r − 1) · P<sub>accel,base</sub>, with r = T<sub>P</sub> / T<sub>P,base</sub></p>
<ul>
<li>r &lt; 1 (TP &lt; TpBase, e.g. dead bands): PAvoid acts as a negative feedback on the current deviations and adds damping to the current-loop mode;</li>
<li>r &gt; 1 (TP &gt; TpBase): PAvoid acts as a positive feedback and removes damping from the current-loop mode.</li>
</ul>
<p>With a fast current loop (e.g. Omegac = 1000 rad/s, tVSC = 0.4 ms), the current-loop mode is already poorly damped without the tailored inertia (damping ratio ≈ 0.005 for r = 1), and a sustained oscillation at about 260 Hz appears as soon as r is slightly above 1 (observed with TP = 12.5 s, TpBase = 10 s and a frequency ramp of 1 Hz/s). The electromechanical mode of the VSM is not affected.</p>
<p>Recommended tuning: Omegac · tVSC ≈ 0.1 and Omegac · tLowPass &lt; 1, e.g. Omegac = 300 rad/s with tVSC = 0.4 ms and tLowPass = 1.3 ms (damping ratio of the current-loop mode 0.25 for r = 1.25 and 0.09 for r = 6.25). tLowPass should not be increased to slow down this loop: tLowPass = 3 to 5 ms makes the case r = 6.25 unstable.</p>
</body></html>"));
end DynGridFormingControlTailorInertia;