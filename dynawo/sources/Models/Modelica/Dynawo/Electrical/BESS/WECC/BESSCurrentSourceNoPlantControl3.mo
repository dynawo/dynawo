within Dynawo.Electrical.BESS.WECC;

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

model BESSCurrentSourceNoPlantControl3 "WECC BESS with REEC-D and REGC-A with no plant controller"
  extends Dynawo.Electrical.BESS.WECC.BaseClasses.BaseBESSCurrentSourceDE(LvTfo(RPu = RPu, XPu = XPu));
  extends Dynawo.Electrical.Controls.WECC.Parameters.ParamsLvTfo;
  extends Dynawo.Electrical.Controls.WECC.Parameters.ParamsOperatingPoint;
  extends Dynawo.Electrical.Controls.WECC.Parameters.REEC.ParamsREECe;

  Dynawo.Connectors.ACPower terminal(V(re(start = u0Pu.re), im(start = u0Pu.im)), i(re(start = i0Pu.re), im(start = i0Pu.im))) annotation(
    Placement(visible = true, transformation(origin = {130, 0}, extent = {{10, -10}, {-10, 10}}, rotation = 0), iconTransformation(origin = {110, 0}, extent = {{10, -10}, {-10, 10}}, rotation = 0)));

  // Input variables
  Modelica.Blocks.Interfaces.RealInput PConvRefPu(start = PConv0Pu) "Active power setpoint at converter terminal in pu (generator convention) (base SNom)" annotation(
    Placement(transformation(origin = {-190, 20}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput QConvRefPu(start = QConv0Pu) "Reactive power setpoint at converter terminal in pu (generator convention) (base SNom)" annotation(
    Placement(transformation(origin = {-190, -20}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {-110, 60}, extent = {{-10, -10}, {10, 10}})));

  // Output variable
  Modelica.Blocks.Interfaces.RealOutput UConvPu(start = UConv0Pu) "Voltage amplitude at converter terminal in pu (base UNom)" annotation(
    Placement(transformation(origin = {130, -40}, extent = {{10, 10}, {-10, -10}}, rotation = -180), iconTransformation(origin = {80, 110}, extent = {{10, -10}, {-10, 10}}, rotation = -90)));

  Dynawo.Electrical.Controls.WECC.REEC.REECe reecE(
    DPMaxPu = DPMaxPu,
    DPMinPu = DPMinPu,
    Dbd1Pu = Dbd1Pu,
    Dbd2Pu = Dbd2Pu,
    IMaxPu = IMaxPu,
    Id0Pu = Id0Pu,
    Iq0Pu = Iq0Pu,
    Iqh1Pu = Iqh1Pu,
    Iql1Pu = Iql1Pu,
    Kpi = Kpi,
    Kpp = Kpp,
    Kqi = Kqi,
    Kqp = Kqp,
    Kqv = Kqv,
    Kvi = Kvi,
    Kvp = Kvp,
    PConv0Pu = PConv0Pu,
    PEFlag = PEFlag,
    PF0 = PF0,
    PMaxREECPu = PMaxREECPu,
    PMinREECPu = PMinREECPu,
    PQFlag = PQFlag,
    PQFlagFRT = PQFlagFRT,
    PfFlag = PfFlag,
    QFlag = QFlag,
    QConv0Pu = QConv0Pu,
    QMaxREECPu = QMaxREECPu,
    QMinREECPu = QMinREECPu,
    SNom = SNom,
    UConv0Pu = UConv0Pu,
    VDLIp11 = VDLIp11,
    VDLIp12 = VDLIp12,
    VDLIp21 = VDLIp21,
    VDLIp22 = VDLIp22,
    VDLIp31 = VDLIp31,
    VDLIp32 = VDLIp32,
    VDLIp41 = VDLIp41,
    VDLIp42 = VDLIp42,
    VDLIp51 = VDLIp51,
    VDLIp52 = VDLIp52,
    VDLIp61 = VDLIp61,
    VDLIp62 = VDLIp62,
    VDLIp71 = VDLIp71,
    VDLIp72 = VDLIp72,
    VDLIp81 = VDLIp81,
    VDLIp82 = VDLIp82,
    VDLIp91 = VDLIp91,
    VDLIp92 = VDLIp92,
    VDLIp101 = VDLIp101,
    VDLIp102 = VDLIp102,
    VDLIq11 = VDLIq11,
    VDLIq12 = VDLIq12,
    VDLIq21 = VDLIq21,
    VDLIq22 = VDLIq22,
    VDLIq31 = VDLIq31,
    VDLIq32 = VDLIq32,
    VDLIq41 = VDLIq41,
    VDLIq42 = VDLIq42,
    VDLIq51 = VDLIq51,
    VDLIq52 = VDLIq52,
    VDLIq61 = VDLIq61,
    VDLIq62 = VDLIq62,
    VDLIq71 = VDLIq71,
    VDLIq72 = VDLIq72,
    VDLIq81 = VDLIq81,
    VDLIq82 = VDLIq82,
    VDLIq91 = VDLIq91,
    VDLIq92 = VDLIq92,
    VDLIq101 = VDLIq101,
    VDLIq102 = VDLIq102,
    VDipPu = VDipPu,
    VFlag = VFlag,
    VMaxPu = VMaxPu,
    VMinPu = VMinPu,
    VRef0Pu = VRef0Pu,
    VUpPu = VUpPu,
    tIq = tIq,
    tpREEC = tpREEC,
    tPord = tPord,
    tRv = tRv,
    PFlag = PFlag,
    VRef1Pu = VRef1Pu,
    Kc = Kc,
    VCompFlag = VCompFlag,
    tR1 = tR1,
    Ke = Ke,
    XcPu = XcPu,
    RcPu = RcPu,
    u0Pu = uInj0Pu,
    i0Pu = i0Pu,
    s0Pu = s0Pu,
    tHoldIpMax = tHoldIpMax,
    tHoldIq = tHoldIq,
    IqFrzPu = IqFrzPu,
    UBlkHPu = UBlkHPu,
    UBlkLPu = UBlkLPu,
    uConv0Pu = uConv0Pu,
    UInj0Pu = UInj0Pu,
    tBlkDelay = tBlkDelay) annotation(
    Placement(visible = true, transformation(origin = {-80, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));

equation
  injector.terminal.i = reecE.iPu;

  connect(PConvRefPu, reecE.PConvRefPu) annotation(
    Line(points = {{-190, 20}, {-160, 20}, {-160, 6}, {-91, 6}}, color = {0, 0, 127}));
  connect(QConvRefPu, reecE.QConvRefPu) annotation(
    Line(points = {{-190, -20}, {-160, -20}, {-160, -6}, {-91, -6}}, color = {0, 0, 127}));
  connect(LvMeasurements.terminal2, terminal) annotation(
    Line(points = {{70, 0}, {130, 0}}, color = {0, 0, 255}));
  connect(LvMeasurements.UPu, UConvPu) annotation(
    Line(points = {{60, -6}, {60, -40}, {130, -40}}, color = {0, 0, 127}));
  connect(LvMeasurements.UPu, regcA.UPu) annotation(
    Line(points = {{60, -6}, {60, -20}, {-46, -20}, {-46, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.UPu, reecE.UPu) annotation(
    Line(points = {{60, -6}, {60, -20}, {-74, -20}, {-74, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.PPu, reecE.PConvPu) annotation(
    Line(points = {{62, -6}, {62, -25}, {-80, -25}, {-80, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.QPu, reecE.QConvPu) annotation(
    Line(points = {{64, -6}, {64, -30}, {-89, -30}, {-89, -11}}, color = {0, 0, 127}));
  connect(reecE.idCmdPu, regcA.idCmdPu) annotation(
    Line(points = {{-69, 6}, {-51, 6}}, color = {0, 0, 127}));
  connect(reecE.iqCmdPu, regcA.iqCmdPu) annotation(
    Line(points = {{-69, -6}, {-51, -6}}, color = {0, 0, 127}));
  connect(reecE.frtOn, regcA.frtOn) annotation(
    Line(points = {{-69, 0}, {-51, 0}}, color = {255, 0, 255}));
  connect(PFaRef, reecE.PFaRef) annotation(
    Line(points = {{-70, 130}, {-70, 20}, {-79, 20}, {-79, 11}}, color = {0, 0, 127}));
  connect(PAuxPu, reecE.PAuxPu) annotation(
    Line(points = {{-90, 130}, {-90, 20}, {-83, 20}, {-83, 11}}, color = {0, 0, 127}));
  connect(omegaRefPu, reecE.omegaGPu) annotation(
    Line(points = {{-190, 38}, {-175, 38}, {-175, -23}, {-85, -23}, {-85, -11}}, color = {0, 0, 127}));
  connect(injector.uPu, reecE.uPu) annotation(
    Line(points = {{12, 4}, {20, 4}, {20, 16}, {-86, 16}, {-86, 12}}, color = {85, 170, 255}));

  annotation(
    preferredView = "diagram",
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}})}, coordinateSystem(initialScale = 0.1)),
    Diagram(coordinateSystem(extent = {{-180, -60}, {120, 120}})));
end BESSCurrentSourceNoPlantControl3;
