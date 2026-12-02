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

model BESSCurrentSource3 "WECC BESS with electrical control model type E, generator/converter model type A and plant control type A"
  extends Dynawo.Electrical.BESS.WECC.BaseClasses.BaseBESSCurrentSourceDE(LvTfo(RPu = RPu, XPu = XPu));
  extends Dynawo.Electrical.Controls.WECC.Parameters.REEC.ParamsREECe;
  extends Dynawo.Electrical.Controls.WECC.Parameters.REPC.ParamsREPC;
  extends Dynawo.Electrical.Wind.WECC.BaseClasses.BasePCS;

  // Input variables
  Modelica.Blocks.Interfaces.RealInput PRefPu(start = PControl0Pu) "Active power reference in pu (generator convention) (base SNom)" annotation(
    Placement(visible = true, transformation(origin = {-190, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput QRefPu(start = QControl0Pu) "Reactive power reference in pu (generator convention) (base SNom)" annotation(
    Placement(visible = true, transformation(origin = {-190, -20}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput URefPu(start = repcA.URef0Pu) "Voltage setpoint for plant level control in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-190, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {0, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));

  Dynawo.Electrical.Controls.WECC.REPC.REPCa repcA(DDn = DDn, DUp = DUp, DbdPu = DbdPu, EMaxPu = EMaxPu, EMinPu = EMinPu, FDbd1Pu = FDbd1Pu, FDbd2Pu = FDbd2Pu, FEMaxPu = FEMaxPu, FEMinPu = FEMinPu, FreqFlag = FreqFlag, Kc = Kc, Ki = Ki, Kig = Kig, Kp = Kp, Kpg = Kpg, PControl0Pu = PControl0Pu, PConv0Pu = PConv0Pu, PMaxREPCPu = PMaxREPCPu, PMinREPCPu = PMinREPCPu, QControl0Pu = QControl0Pu, QConv0Pu = QConv0Pu, QMaxREPCPu = QMaxREPCPu, QMinREPCPu = QMinREPCPu, RcPu = RPu, RefFlag = RefFlag, SNom = SNom, VCompFlag = VCompFlag, VFrz = VFrz, XcPu = XPu, iControl0Pu = iControl0Pu, tFilterPC = tFilterPC, tFt = tFt, tFv = tFv, tLag = tLag, tpREPC = tpREPC, uControl0Pu = uControl0Pu) annotation(
    Placement(visible = true, transformation(origin = {-120, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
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
    s0Pu = s0Pu,
    SNom = SNom,
    UInj0Pu = UInj0Pu,
    uConv0Pu = uConv0Pu,
    UConv0Pu = UConv0Pu,
    VDLIp11 = VDLIp11,
    VDLIp12 = VDLIp12,
    VDLIp21 = VDLIp21,
    VDLIp22 = VDLIp22,
    VDLIp31 = VDLIp31,
    VDLIp32 = VDLIp32,
    VDLIp41 = VDLIp41,
    VDLIp42 = VDLIp42,
    VDLIq11 = VDLIq11,
    VDLIq12 = VDLIq12,
    VDLIq21 = VDLIq21,
    VDLIq22 = VDLIq22,
    VDLIq31 = VDLIq31,
    VDLIq32 = VDLIq32,
    VDLIq41 = VDLIq41,
    VDLIq42 = VDLIq42,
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
    u0Pu = u0Pu,
    i0Pu = i0Pu,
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
    tHoldIpMax = tHoldIpMax,
    tHoldIq = tHoldIq,
    IqFrzPu = IqFrzPu,
    UBlkHPu = UBlkHPu,
    UBlkLPu = UBlkLPu,
    tBlkDelay = tBlkDelay) annotation(
    Placement(visible = true, transformation(origin = {-80, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));

equation
  injector.terminal.i = reecE.iPu;

  connect(HvTfo.switchOffSignal1, injector.switchOffSignal1);
  connect(HvTfo.switchOffSignal2, injector.switchOffSignal2);
  connect(PRefPu, repcA.PRefPu) annotation(
    Line(points = {{-190, 0}, {-160, 0}, {-160, -2}, {-131, -2}}, color = {0, 0, 127}));
  connect(QRefPu, repcA.QRefPu) annotation(
    Line(points = {{-190, -20}, {-160, -20}, {-160, -6}, {-131, -6}}, color = {0, 0, 127}));
  connect(URefPu, repcA.URefPu) annotation(
    Line(points = {{-190, -40}, {-120, -40}, {-120, -11}}, color = {0, 0, 127}));
  connect(pll.omegaPLLPu, repcA.omegaPu) annotation(
    Line(points = {{-149, 49}, {-140, 49}, {-140, 8}, {-131, 8}}, color = {0, 0, 127}));
  connect(repcA.PConvRefPu, reecE.PConvRefPu) annotation(
    Line(points = {{-109, 6}, {-91, 6}}, color = {0, 0, 127}));
  connect(repcA.QConvRefPu, reecE.QConvRefPu) annotation(
    Line(points = {{-109, -6}, {-91, -6}}, color = {0, 0, 127}));
  connect(LvMeasurements.terminal2, HvTfo.terminal2) annotation(
    Line(points = {{70, 0}, {80, 0}}, color = {0, 0, 255}));
  connect(switch.y, repcA.PRegPu) annotation(
    Line(points = {{20, 23}, {-112, 23}, {-112, 11}}, color = {0, 0, 127}));
  connect(switch5.y, repcA.QRegPu) annotation(
    Line(points = {{20, 39}, {-117, 39}, {-117, 11}}, color = {0, 0, 127}));
  connect(u.y, repcA.uPu) annotation(
    Line(points = {{-20, 63}, {-123, 63}, {-123, 11}}, color = {85, 170, 255}));
  connect(i.y, repcA.iPu) annotation(
    Line(points = {{-20, 93}, {-128, 93}, {-128, 11}}, color = {85, 170, 255}));
  connect(reecE.idCmdPu, regcA.idCmdPu) annotation(
    Line(points = {{-69, 6}, {-51, 6}}, color = {0, 0, 127}));
  connect(reecE.iqCmdPu, regcA.iqCmdPu) annotation(
    Line(points = {{-69, -6}, {-51, -6}}, color = {0, 0, 127}));
  connect(PFaRef, reecE.PFaRef) annotation(
    Line(points = {{-70, 130}, {-70, 20}, {-79, 20}, {-79, 11}}, color = {0, 0, 127}));
  connect(PAuxPu, reecE.PAuxPu) annotation(
    Line(points = {{-90, 130}, {-90, 20}, {-83, 20}, {-83, 11}}, color = {0, 0, 127}));
  connect(LvMeasurements.PPu, reecE.PConvPu) annotation(
    Line(points = {{62, -6}, {62, -25}, {-80, -25}, {-80, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.QPu, reecE.QConvPu) annotation(
    Line(points = {{64, -6}, {64, -30}, {-89, -30}, {-89, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.UPu, reecE.UPu) annotation(
    Line(points = {{60, -6}, {60, -20}, {-74, -20}, {-74, -11}}, color = {0, 0, 127}));
  connect(reecE.frtOn, regcA.frtOn) annotation(
    Line(points = {{-69, 0}, {-51, 0}}, color = {255, 0, 255}));
  connect(omegaRefPu, reecE.omegaGPu) annotation(
    Line(points = {{-190, 38}, {-175, 38}, {-175, -23}, {-85, -23}, {-85, -11}}, color = {0, 0, 127}));
  connect(injector.uPu, reecE.uPu) annotation(
    Line(points = {{12, 4}, {20, 4}, {20, 16}, {-86, 16}, {-86, 12}}, color = {85, 170, 255}));

  annotation(
    preferredView = "diagram",
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}})}, coordinateSystem(initialScale = 0.1)),
    Diagram(coordinateSystem(extent = {{-180, -60}, {130, 120}})),
    Documentation(info = "<html><head></head><body><div><br>The <b>power collection system</b> and measurement nodes are not specified in the WECC standard. Thus, we decided to make it flexible in the model.&nbsp;</div><div><br></div><div>With ConverterLVControl switch, you decide whether the inverter is controlling P,Q,U in low voltage or medium voltage.&nbsp;</div><div><br></div><div>With PPCLocal switch, you decide whether the plant controller is controlling P, Q, U at the model terminal or at a node outside the model.</div><div><br></div><div>Depending on PPCLocal and ConverterLVControl's values, the impedances of the group transformer (<span style=\"font-family: Arial, sans-serif;\">RLvTrPu, XLvTrPu) and of the main transformer (</span><span style=\"font-family: Arial, sans-serif;\">BMvHvPu ,GMvHvPu, RMvHvPu, XMvHvPu) won't be applied to the same block model. The following diagram explains it :
    <figure>
    <img width=\"800\" src=\"modelica://Dynawo/Electrical/Wind/WECC/Resources/PCSFlexibilityDiagram.png\">
    </figure>
    &nbsp;</span></div> </body></html>"));
end BESSCurrentSource3;
