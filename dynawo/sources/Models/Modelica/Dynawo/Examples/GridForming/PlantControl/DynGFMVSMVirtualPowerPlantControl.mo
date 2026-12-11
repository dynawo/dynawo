within Dynawo.Examples.GridForming.PlantControl;

model DynGFMVSMVirtualPowerPlantControl "GFM with VSM control and a generic Plant Controller (compact plant model)"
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
  // Operating point at the regulated bus (plant terminal)
  parameter Types.ApparentPowerModule SNom = 1000 "Nominal apparent power module for the converter";
  parameter Types.VoltageModulePu UReg0Pu = 1.02343286532015 "Start value of voltage amplitude at the regulated bus in pu (base UNom)";
  parameter Types.Angle URegPhase0 = 0.0464048380960457 "Start value of voltage angle at the regulated bus in rad";
  parameter Types.ActivePowerPu PReg0Pu = -9.89773532110073 "Start value of active power at the regulated bus in pu (base SnRef) (receptor convention)";
  parameter Types.ReactivePowerPu QReg0Pu = -4.02696677575302 "Start value of reactive power at the regulated bus in pu (base SnRef) (receptor convention)";
  Modelica.Blocks.Sources.Constant URefPu(k = dynVSMVirtualPowerPlantControlFull.dynVSMVirtualPowerPlantControl.plantControl.URef0Pu) annotation(
    Placement(transformation(origin = {-70, -20}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant PRefPu(k = dynVSMVirtualPowerPlantControlFull.dynVSMVirtualPowerPlantControl.plantControl.PRegGen0Pu) annotation(
    Placement(transformation(origin = {-70, 20}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant omegaRefPu(k = 1) annotation(
    Placement(transformation(origin = {0, 90}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Electrical.Lines.Line line1(BPu = 0, GPu = 0, RPu = 0.0005, XPu = 0.005) annotation(
    Placement(transformation(origin = {80, 44}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Electrical.Controls.Utilities.Measurements measurements(SNom = SNom) annotation(
    Placement(transformation(origin = {81, 5}, extent = {{-5, -5}, {5, 5}}, rotation = 90)));
  Electrical.Sources.AcGridRoCoF acGridRoCoF(RoCoFPu = -0.04, tRoCoFStart = 5, deltaOmega0Pu = 0, tRoCoFDuration = 0.5, U0Pu = 1, UPhase0 = 0) annotation(
    Placement(transformation(origin = {50, 70}, extent = {{-10, -10}, {10, 10}})));
  Electrical.PEIR.Plants.General.Average.DynVSMVirtualPowerPlantControlFull dynVSMVirtualPowerPlantControlFull(Omega0Pu = 1, OmegaRef0Pu = 1, SNom = SNom, UReg0Pu = UReg0Pu, URegPhase0 = URegPhase0, PReg0Pu = PReg0Pu, QReg0Pu = QReg0Pu, kVSM = 650, H = 5, Mq = 0.2, Kff = 0, Omegaf = 31.4159, Omegaff = 60, XVIPu = 0.06, Omegac = 1000, Kfd = 0.8, Kfq = 0, tVSC = 0.0002, LambdaPu = 0.1, Kdroop = 0, tQFilt = 0.1, tPFilt = 1, tUFilt = 0.1, Kpq = 0.01, Kiq = 0.1, Kpp = 0.3, Kip = 0.3, FEMaxPu = 999, FEMinPu = -999, FDbd1Pu = 0.005, FDbd2Pu = 0.1, DbdPu = 0.0001, QMaxPu = 10, QMinPu = -10, PMaxPu = 10, PMinPu = -10, RFilterPu = 0.015, LFilterPu = 0.15, CFilterPu = 1e-5, RTransformerPu = 0.006, LTransformerPu = 0.06, OmegaPLL = 100, OmegaMaxPLLPu = 10, OmegaMinPLLPu = -10, KsiPLL = 1, RPu = 0.0005, XPu = 0.005, GPu = 0, BPu = 0, RTfoPu = 0.0005, XTfoPu = 0.005, GTfoPu = 0, BTfoPu = 0, rTfoPu = 1, IMaxPu = 1.2, IMinPu = 0, EpsUpPu = 0.01, EpsDownPu = 0.01, tSat = 0.01) annotation(
    Placement(transformation(origin = {-2, 0}, extent = {{-10, -10}, {10, 10}})));
equation
  line1.switchOffSignal1 = false;
  line1.switchOffSignal2 = false;
  connect(omegaRefPu.y, acGridRoCoF.omegaRefPu) annotation(
    Line(points = {{0, 79}, {0, 76}, {38, 76}}, color = {0, 0, 127}));
  connect(acGridRoCoF.aCPower, line1.terminal1) annotation(
    Line(points = {{62, 76}, {80, 76}, {80, 54}}, color = {0, 0, 255}));
  connect(measurements.terminal2, line1.terminal2) annotation(
    Line(points = {{81, 10}, {81, 30}, {80, 30}, {80, 34}}, color = {0, 0, 255}));
  connect(omegaRefPu.y, dynVSMVirtualPowerPlantControlFull.omegaRefPu) annotation(
    Line(points = {{0, 80}, {-2, 80}, {-2, 11}}, color = {0, 0, 127}));
  connect(PRefPu.y, dynVSMVirtualPowerPlantControlFull.PRefPu) annotation(
    Line(points = {{-58, 20}, {-13, 20}, {-13, 6}}, color = {0, 0, 127}));
  connect(URefPu.y, dynVSMVirtualPowerPlantControlFull.URefPu) annotation(
    Line(points = {{-58, -20}, {-13, -20}, {-13, -6}}, color = {0, 0, 127}));
  connect(dynVSMVirtualPowerPlantControlFull.terminal, measurements.terminal1) annotation(
    Line(points = {{8, 0}, {82, 0}}, color = {0, 0, 255}));
  annotation(
    preferredView = "diagram",
    experiment(StartTime = 0, StopTime = 25, Tolerance = 1e-06, Interval = 0.0244379),
    Diagram,
    Documentation(info = "<html><head></head><body>This test case illustrates a generic power plant controller driving one of the grid-forming converter architectures of this package (VSM, droop and current-controlled VSM).<br><br><div>The plant controller (see Dynawo.Electrical.Controls.PEIR.BaseControls.PlantController.PlantControl for more information) regulates the following quantities at a chosen bus, here the point of common coupling with the grid:</div><div>- the active power P<sub>Reg</sub>, with a frequency droop term;</div><div>- the compensated voltage U<sub>Reg</sub> + λ · Q<sub>Reg</sub>, by acting on the reactive power reference of the converter.</div><div><br></div><div>The studied GFM control is here a VSM with current saturation and virtual power. The test case is connected to \"a strong grid\" with SCR = 20 (base UNom, SNom) and undergoes a RoCoF:&nbsp;</div><div>- Starting frequency of 50 Hz</div><div>- RoCoF starting at t = 5 s</div><div>- RoCoF duration of 0.5 s</div><div>- RoCoF : -2 Hz/s (the frequency ends at 49 Hz)</div><div><br></div><div>To follow the grid frequency, the VSM has to deliver an inertial power of about -2H.RoCoF = +0.4 pu (base SNom) on top of its initial active power: the current reaches its limit IMaxPu = 1.2 pu and the current saturation is active during the ramp. The power fed to the swing equation is then the virtual power, computed from the unsaturated current references, and not the measured power, which is limited by the current saturation: the VSM keeps following the grid frequency during the saturation.</div><div><br></div><div><br></div><div><b style=\"font-family: 'DejaVu Sans Mono'; font-size: 12px;\">Fig 1 : Active virtual and measured power in p.u. from the control block. The measured power is limited by current saturation during the RoCoF.</b></div><div style=\"font-size: 12px;\"><b><br></b></div><div><div><div style=\"font-size: 12px;\"><img width=\"1000\" src=\"modelica://Dynawo/Examples/GridForming/Resources/Images/virtual_power_ppc.png\"></div><div style=\"font-size: 12px;\"><br></div><div style=\"font-size: 12px;\"><br></div></div></div></body></html>"));
end DynGFMVSMVirtualPowerPlantControl;
