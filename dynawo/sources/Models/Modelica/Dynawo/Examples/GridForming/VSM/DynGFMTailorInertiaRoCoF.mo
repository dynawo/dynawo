within Dynawo.Examples.GridForming.VSM;

model DynGFMTailorInertiaRoCoF "Grid-forming VSM converter with uni-directional tailored inertia (TP,rise > 0, TP,fall = 0): rising then falling grid frequency ramp"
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
  extends Modelica.Icons.Example;
  // Grid connection
  parameter Types.ApparentPowerModule SNom = 100 "Nominal apparent power of the converter in MVA";
  parameter Types.PerUnit SCR = 5 "Short-circuit ratio at the PCC (base SNom)";
  final parameter Types.PerUnit XLinePu = Electrical.SystemBase.SnRef/(SCR*SNom) "Line reactance in pu (base UNom, SnRef)";
  final parameter Types.PerUnit RLinePu = XLinePu/10 "Line resistance in pu (base UNom, SnRef)";
  // Scenario
  parameter Types.PerUnit RoCoFValue = 0.02 "Rate of change of frequency of the grid in pu/s (base omegaNom): 0.02 pu/s = 1 Hz/s";
  parameter Types.Time tRoCoF = 1 "Start time of the rising frequency ramp in s";
  parameter Types.Time tRoCoFDuration = 2 "Duration of the rising ramp, and of the falling ramp back to the initial frequency, in s";
  // Tailored inertia
  parameter String TpFile = "/home/gottardopie/Documents/Projects/dynawo_4371_GFM_TailorInertia/dynawo/sources/Models/Modelica/Dynawo/Examples/GridForming/VSM/TailorInertiaTpRiseOnly.txt" "Text file of the table of internal TP(fdot): TP,rise = 12.5 s, TP,fall = 0 s (Fig. 4 of Schittek et al.)";
  parameter Types.ActivePowerPu PLimRisePu = -0.5 "Lowest active power the inertia may reach when the frequency rises in pu (base SNom) (generator convention): margin of 1 pu, so that internal TP = regular TP";
  parameter Types.ActivePowerPu PLimFallPu = 1.5 "Highest active power the inertia may reach when the frequency falls in pu (base SNom) (generator convention)";
  // Operating point at the PCC
  parameter Types.VoltageModulePu U0Pu = 1 "Start value of voltage module at the PCC in pu (base UNom)";
  parameter Types.Angle UPhase0 = 0 "Start value of voltage angle at the PCC in rad";
  parameter Types.ActivePowerPu P0Pu = -0.5 "Start value of active power at the PCC in pu (base SnRef) (receptor convention)";
  parameter Types.ReactivePowerPu Q0Pu = 0 "Start value of reactive power at the PCC in pu (base SnRef) (receptor convention)";
  final parameter Types.ComplexVoltagePu u0Pu = Modelica.ComplexMath.fromPolar(U0Pu, UPhase0) "Start value of the complex voltage at the PCC in pu (base UNom)";
  final parameter Types.ComplexCurrentPu i0Pu = Modelica.ComplexMath.conj(Complex(P0Pu, Q0Pu)/u0Pu) "Start value of the complex current at the PCC in pu (base UNom, SnRef) (receptor convention)";
  final parameter Types.ComplexVoltagePu uGrid0Pu = u0Pu + Complex(RLinePu, XLinePu)*i0Pu "Grid voltage consistent with the operating point at the PCC in pu (base UNom)";
  // Post processing variables
  Types.Frequency fGridHz = Electrical.SystemBase.fNom*Grid.omegaPu "Grid frequency in Hz";
  Types.Frequency fConvHz = Electrical.SystemBase.fNom*dynGFMTailorInertia.omegaVSMPu "Internal frequency of the converter in Hz";
  Real fdotHzPerS = Electrical.SystemBase.fNom*dynGFMTailorInertia.Control.tailorInertia.fdotPu "Rate of change of the internal frequency of the converter in Hz/s";
  Types.ActivePowerPu PFilterPu = dynGFMTailorInertia.Control.PFilterPu "Active power at the converter's capacitor in pu (base SNom) (generator convention)";
  Types.ActivePowerPu DeltaPPu = dynGFMTailorInertia.Control.tailorInertia.feedback1.y "Active power deviation PRef - PFilter in pu (base SNom)";
  Types.ActivePowerPu PAccelBasePu = dynGFMTailorInertia.Control.tailorInertia.add.y "Accelerating power of the VSM core in pu (base SNom)";
  Types.ActivePowerPu PControlledPu = dynGFMTailorInertia.Control.tailorInertia.PControlledPu "Active power variation intended by the inertia in pu (base SNom)";
  Types.ActivePowerPu PAvoidPu = dynGFMTailorInertia.Control.tailorInertia.PavoidPu "Active power to be subtracted from the converter active power in pu (base SNom)";
  Types.Time TpInternal = dynGFMTailorInertia.Control.tailorInertia.tpSelection.TpInternal "Internal TP read from the file at the current fdot in s";
  Types.Time TpApplied = dynGFMTailorInertia.Control.tailorInertia.TpApplied "Tailored inertia time constant applied by the converter, referred to SNom in s";
  // Grid
  Electrical.Sources.AcGridRoCoF Grid(U0Pu = Modelica.ComplexMath.abs(uGrid0Pu), UPhase0 = Modelica.ComplexMath.arg(uGrid0Pu), tRoCoFStart = tRoCoF, tRoCoFDuration = tRoCoFDuration, RoCoFPu = RoCoFValue, deltaOmega0Pu = 0, ReturnRoCoF = true) annotation(
    Placement(transformation(origin = {26, -60}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Lines.Line line(BPu = 0, GPu = 0, RPu = RLinePu, XPu = XLinePu) annotation(
    Placement(transformation(origin = {98, -54}, extent = {{-10, -10}, {10, 10}})));
  // Converter (filter, transformer and inner loops of DynGFMVSMSmib, tailored inertia of the AGISTIN model)
  Electrical.PEIR.Converters.General.Average.GridForming.DynGFMTailorInertia dynGFMTailorInertia(SNom = SNom, U0Pu = U0Pu, UPhase0 = UPhase0, P0Pu = P0Pu, Q0Pu = Q0Pu, TpBase = 10, tLowPass = 1.3e-3, k_df = 0.1, TpFile = TpFile, PLimRisePu = PLimRisePu, PLimFallPu = PLimFallPu, Mq = 0.2, Omegaf = 31.4159, Omegaff = 60, Kff = 0.2, XVIPu = 0.06, Omegac = 300, Kfd = 0.8, Kfq = 0, RFilterPu = 0.015, LFilterPu = 0.15, CFilterPu = 1e-5, RTransformerPu = 0.006, LTransformerPu = 0.06, tVSC = 4e-4) annotation(
    Placement(transformation(origin = {17, 45}, extent = {{-39, -39}, {39, 39}})));
  // References equal to the initial values of the control: the simulation starts in steady state
  Modelica.Blocks.Sources.Constant PRefPu(k = dynGFMTailorInertia.Control.PFilterRef0Pu) annotation(
    Placement(transformation(origin = {-136, 76}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant omegaRefPu(k = Electrical.SystemBase.omegaRef0Pu) annotation(
    Placement(transformation(origin = {-136, 48}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant QRefPu(k = dynGFMTailorInertia.Control.QFilterRef0Pu) annotation(
    Placement(transformation(origin = {-136, 18}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant URefPu(k = dynGFMTailorInertia.Control.URef0Pu) annotation(
    Placement(transformation(origin = {-136, -12}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Controls.Utilities.Measurements measurements(SNom = SNom) annotation(
    Placement(transformation(origin = {110, 46}, extent = {{-10, -10}, {10, 10}})));

equation
  line.switchOffSignal1 = false;
  line.switchOffSignal2 = false;
  dynGFMTailorInertia.switchOffSignal1 = false;
  dynGFMTailorInertia.switchOffSignal2 = false;
  dynGFMTailorInertia.switchOffSignal3 = false;
  connect(Grid.aCPower, line.terminal1) annotation(
    Line(points = {{38, -54}, {88, -54}}, color = {0, 0, 255}));
  connect(PRefPu.y, dynGFMTailorInertia.PFilterRefPu) annotation(
    Line(points = {{-124, 76}, {-26, 76}}, color = {0, 0, 127}));
  connect(omegaRefPu.y, dynGFMTailorInertia.omegaRefPu) annotation(
    Line(points = {{-124, 48}, {-26, 48}, {-26, 60}}, color = {0, 0, 127}));
  connect(omegaRefPu.y, Grid.omegaRefPu) annotation(
    Line(points = {{-124, 48}, {-110, 48}, {-110, -55}, {14, -55}}, color = {0, 0, 127}));
  connect(QRefPu.y, dynGFMTailorInertia.QFilterRefPu) annotation(
    Line(points = {{-124, 18}, {-48, 18}, {-48, 30}, {-26, 30}}, color = {0, 0, 127}));
  connect(URefPu.y, dynGFMTailorInertia.UFilterRefPu) annotation(
    Line(points = {{-124, -12}, {-26, -12}, {-26, 14}}, color = {0, 0, 127}));
  connect(dynGFMTailorInertia.terminal, measurements.terminal1) annotation(
    Line(points = {{60, 46}, {100, 46}}, color = {0, 0, 255}));
  connect(line.terminal2, measurements.terminal2) annotation(
    Line(points = {{108, -54}, {140, -54}, {140, 46}, {120, 46}}, color = {0, 0, 255}));

  annotation(
    preferredView = "diagram",
    Diagram(coordinateSystem(extent = {{-160, 100}, {200, -80}})),
    experiment(StartTime = 0, StopTime = 8, Tolerance = 1e-06, Interval = 0.001),
    Documentation(info = "<html><head></head><body>
<p>This test case illustrates the uni-directional tailored inertia of Fig. 4 of Schittek et al., <i>How to Tailor Power-Electronic Inertia to the Constraints of its Resource</i>: the converter contributes to the inertia when the frequency rises (TP,rise = 12.5 s) and does not change its active power when the frequency falls (TP,fall = 0 s).</p>
<p>The converter (DynGFMTailorInertia, SNom = 100 MVA, TP,base = 10 s, P = 0.5 pu) is connected to a grid source through a line (SCR = 5, X/R = 10). The TP values are internal values; with the P limits PLimRisePu = -0.5 pu and PLimFallPu = 1.5 pu, the available P variation ranges are 1 pu in both directions, so that the internal TP values are equal to the regular TP values.</p>
<h4>Scenario</h4>
<ul>
<li>t = 1 s to 3 s: rising frequency ramp of the grid, +1 Hz/s (50 Hz to 52 Hz);</li>
<li>t = 3 s to 5 s: falling frequency ramp of the grid, -1 Hz/s (52 Hz back to 50 Hz).</li>
</ul>
<h4>Expected quasi-steady values during the ramps</h4>
<ul>
<li>Rising ramp (fdot = +0.02 pu/s): PAccelBase = TP,base &middot; fdot = 0.2 pu, PControlled = TP,rise &middot; fdot = 0.25 pu, so DeltaP = 0.25 pu (PFilter &asymp; 0.25 pu) and PAvoid = PControlled - PAccelBase = 0.05 pu.</li>
<li>Falling ramp (fdot = -0.02 pu/s): PControlled = 0, so DeltaP &rarr; 0 (PFilter &asymp; 0.5 pu) and PAvoid = 0 - (-0.2) = 0.2 pu.</li>
<li>Angular feedforward damping: the internal frequency differs from the grid frequency by -k_df &middot; fdot, i.e. -0.1 Hz during the rising ramp and +0.1 Hz during the falling ramp.</li>
</ul>
</body></html>"));
end DynGFMTailorInertiaRoCoF;