within Dynawo.Electrical.Combined.WECC.BaseClasses;

/*
* Copyright (c) 2027, RTE (http://www.rte-france.com)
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

partial model BaseREPCd2 "WECC Plant Control type D connectable to two injectors"
  extends Dynawo.Electrical.Controls.PLL.ParamsPLL;
  extends Dynawo.Electrical.Controls.WECC.Parameters.REPC.ParamsREPCd;
  extends Dynawo.Electrical.Wind.WECC.BaseClasses.BasePCS;

  // Interface
  Dynawo.Connectors.ACPower terminal(V(re(start = u0Pu.re), im(start = u0Pu.im)), i(re(start = i0Pu.re), im(start = i0Pu.im))) annotation(
    Placement(visible = true, transformation(origin = {140, 0}, extent = {{10, -10}, {-10, 10}}, rotation = 0), iconTransformation(extent = {{120, -10}, {100, 10}}, rotation = 0)));

  // Input variables
  Modelica.Blocks.Interfaces.RealInput omegaRefPu(start = SystemBase.omegaRef0Pu) "Frequency reference in pu (base omegaNom)" annotation(
    Placement(transformation(origin = {-190, 38}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {-110, -60}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput PAuxPu(start = 0) "Auxiliary power in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-125, -70}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {50, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput pf(start = wecc_repc.PF0) "Power factor : positive if P and Q have the same sign (generator convention), negative otherwise" annotation(
    Placement(transformation(origin = {-100, -70}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {80, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput PRefPu(start = PControl0Pu) "Active power reference in pu (base SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-190, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput QRefPu(start = QControl0Pu) "Reactive power reference in pu (base SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-190, -20}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.BooleanInput switchOffSignal1(start = false) "Switch-off signal 1 for the injector" annotation(
    Placement(transformation(extent = {{0, 0}, {0, 0}}), iconTransformation(origin = {-80, 110}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Blocks.Interfaces.BooleanInput switchOffSignal2(start = false) "Switch-off signal 2 for the injector" annotation(
    Placement(transformation(extent = {{0, 0}, {0, 0}}), iconTransformation(origin = {-60, 110}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Blocks.Interfaces.BooleanInput switchOffSignal3(start = false) "Switch-off signal 3 for the injector" annotation(
    Placement(transformation(extent = {{0, 0}, {0, 0}}), iconTransformation(origin = {-40, 110}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Blocks.Interfaces.RealInput UAuxPu(start = 0) "Auxiliary voltage in pu (base UNom)" annotation(
    Placement(transformation(origin = {-155, -70}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {-70, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput URefPu(start = wecc_repc.URef0Pu) "Voltage setpoint for plant level control in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-190, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {0, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));

  Dynawo.Electrical.Controls.WECC.REPC.REPCd wecc_repc(
    DDn = DDn,
    DUp = DUp,
    DbdPu = DbdPu,
    EMaxPu = EMaxPu,
    EMinPu = EMinPu,
    FDbd1Pu = FDbd1Pu,
    FDbd2Pu = FDbd2Pu,
    FEMaxPu = FEMaxPu,
    FEMinPu = FEMinPu,
    FreqFlag = FreqFlag,
    Kc = Kc,
    Ki = Ki,
    Kig = Kig,
    Kp = Kp,
    Kpg = Kpg,
    NbConv = 2,
    PControl0Pu = PControl0Pu,
    PConv0Pu = PConv0Pu,
    PMaxREPCPu = PMaxREPCPu,
    PMinREPCPu = PMinREPCPu,
    QControl0Pu = QControl0Pu,
    QConv0Pu = QConv0Pu,
    QMaxREPCPu = QMaxREPCPu,
    QMinREPCPu = QMinREPCPu,
    RcPu = RPu * SystemBase.SnRef / SNom,
    RefFlag = RefFlag,
    VCompFlag = VCompFlag,
    VFrzPu = VFrzPu,
    XcPu = XPu * SystemBase.SnRef / SNom,
    iControl0Pu = iControl0Pu,
    tFilterPC = tFilterPC,
    tFt = tFt,
    tFv = tFv,
    tLag = tLag,
    tpREPC = tpREPC,
    uControl0Pu = uControl0Pu,
    tC = tC,
    tFrz = tFrz,
    PiMaxPu = PiMaxPu,
    PiMinPu = PiMinPu,
    PrMaxPu = PrMaxPu,
    PrMinPu = PrMinPu,
    DPrMaxPu = DPrMaxPu,
    DPrMinPu = DPrMinPu,
    URefMaxPu = URefMaxPu,
    URefMinPu = URefMinPu,
    QRefMaxPu = QRefMaxPu,
    QRefMinPu = QRefMinPu,
    DQRefMaxPu = DQRefMaxPu,
    DQRefMinPu = DQRefMinPu,
    QvrMaxPu = QvrMaxPu,
    QvrMinPu = QvrMinPu,
    PfMax = PfMax,
    PfMin = PfMin,
    tFrq = tFrq,
    FfwrdFlag = FfwrdFlag,
    PefdFlag = PefdFlag,
    UFreqPu = UFreqPu,
    QVFlag = QVFlag,
    DfMaxPu = DfMaxPu,
    DfMinPu = DfMinPu,
    SNom = SNom) annotation(
    Placement(visible = true, transformation(origin = {-120, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.Electrical.Controls.PLL.PLL pll(
    Ki = KiPLL,
    Kp = KpPLL,
    OmegaMaxPu = OmegaMaxPu,
    OmegaMinPu = OmegaMinPu,
    u0Pu = uConv0Pu) annotation(
    Placement(visible = true, transformation(origin = {-160, 44}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));

  // Initial parameters
  parameter Types.ActivePowerPu PConv0Pu "Start value of active power at converter terminal in pu (generator convention) (base SNom)";
  parameter Types.ReactivePowerPu QConv0Pu "Start value of reactive power at converter terminal in pu (generator convention) (base SNom)";
  parameter Types.ComplexPerUnit uConv0Pu "Start value of complex voltage at converter terminal in pu (base UNom)";

equation
  connect(omegaRefPu, pll.omegaRefPu) annotation(
    Line(points = {{-190, 38}, {-171, 38}}, color = {0, 0, 127}));
  connect(PRefPu, wecc_repc.PRefPu) annotation(
    Line(points = {{-190, 0}, {-160, 0}, {-160, -2}, {-131, -2}}, color = {0, 0, 127}));
  connect(QRefPu, wecc_repc.QRefPu) annotation(
    Line(points = {{-190, -20}, {-160, -20}, {-160, -6}, {-131, -6}}, color = {0, 0, 127}));
  connect(URefPu, wecc_repc.URefPu) annotation(
    Line(points = {{-190, -40}, {-120, -40}, {-120, -11}}, color = {0, 0, 127}));
  connect(pll.omegaPLLPu, wecc_repc.omegaPu) annotation(
    Line(points = {{-149, 49}, {-140, 49}, {-140, 8}, {-131, 8}}, color = {0, 0, 127}));
  connect(PAuxPu, wecc_repc.PAuxPu) annotation(
    Line(points = {{-125, -70}, {-125, -11}}, color = {0, 0, 127}));
  connect(UAuxPu, wecc_repc.UAuxPu) annotation(
    Line(points = {{-155, -70}, {-155, -20}, {-128, -20}, {-128, -11}}, color = {0, 0, 127}));
  connect(pf, wecc_repc.pf) annotation(
    Line(points = {{-100, -70}, {-100, -54}, {-112, -54}, {-112, -10}}, color = {0, 0, 127}));
  connect(i.y, wecc_repc.iPu) annotation(
    Line(points = {{-20, 93}, {-128, 93}, {-128, 11}}, color = {85, 170, 255}));
  connect(u.y, wecc_repc.uPu) annotation(
    Line(points = {{-20, 63}, {-123, 63}, {-123, 11}}, color = {85, 170, 255}));
  connect(switch5.y, wecc_repc.QRegPu) annotation(
    Line(points = {{20, 39}, {-117, 39}, {-117, 11}}, color = {0, 0, 127}));
  connect(switch.y, wecc_repc.PRegPu) annotation(
    Line(points = {{20, 23}, {-112, 23}, {-112, 11}}, color = {0, 0, 127}));

  annotation(
    preferredView = "diagram",
    Diagram(coordinateSystem(extent = {{-180, -60}, {130, 120}})));
end BaseREPCd2;
