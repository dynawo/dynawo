within Dynawo.Electrical.Photovoltaics.WECC;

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

model PVCurrentSource2 "WECC PV model with a current source as interface with the grid (REPC-C REEC-A REGC-A)"
  extends Dynawo.Electrical.Photovoltaics.WECC.BaseClasses.BasePVCurrentSource(LvTfo(RPu = RPu, XPu = XPu));
  extends Dynawo.Electrical.Controls.WECC.Parameters.REEC.ParamsREECa(omegaRefWTGQ0Pu = 1);
  extends Dynawo.Electrical.Controls.WECC.Parameters.REPC.ParamsREPC;
  extends Dynawo.Electrical.Controls.WECC.Parameters.REPC.ParamsREPCc;
  extends Dynawo.Electrical.Wind.WECC.BaseClasses.BasePCS;

  // Input variables
  Modelica.Blocks.Interfaces.RealInput PAuxPu(start = 0) "Auxiliary power in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-125, -70}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {50, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput pf(start = wecc_repc.PF0) "Power factor : positive if P and Q have the same sign (generator convention), negative otherwise" annotation(
    Placement(transformation(origin = {-100, -70}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {80, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput PRefPu(start = PControl0Pu) "Active power reference in pu (base SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-190, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput QRefPu(start = QControl0Pu) "Reactive power reference in pu (base SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-190, -20}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealInput UAuxPu(start = 0) "Auxiliary voltage in pu (base UNom)" annotation(
    Placement(transformation(origin = {-155, -70}, extent = {{-10, -10}, {10, 10}}, rotation = 90), iconTransformation(origin = {-70, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput URefPu(start = wecc_repc.URef0Pu) "Voltage setpoint for plant level control in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-190, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {0, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));

  Dynawo.Electrical.Controls.WECC.REEC.REECa wecc_reec(
    DPMaxPu = DPMaxPu,
    DPMinPu = DPMinPu,
    Dbd1Pu = Dbd1Pu,
    Dbd2Pu = Dbd2Pu,
    IMaxPu = IMaxPu,
    Id0Pu = Id0Pu,
    Iq0Pu = Iq0Pu,
    IqFrzPu = IqFrzPu,
    Iqh1Pu = Iqh1Pu,
    Iql1Pu = Iql1Pu,
    Kqi = Kqi,
    Kqp = Kqp,
    Kqv = Kqv,
    Kvi = Kvi,
    Kvp = Kvp,
    PF0 = PF0,
    PFlag = PFlag,
    PMaxREECPu = PMaxREECPu,
    PMinREECPu = PMinREECPu,
    PQFlag = PQFlag,
    PfFlag = PfFlag,
    QFlag = QFlag,
    QMaxREECPu = QMaxREECPu,
    QMinREECPu = QMinREECPu,
    UInj0Pu = UInj0Pu,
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
    VRef1Pu = VRef1Pu,
    VUpPu = VUpPu,
    tHoldIpMax = tHoldIpMax,
    tHoldIq = tHoldIq,
    tIq = tIq,
    tpREEC = tpREEC,
    tPord = tPord,
    tRv = tRv,
    SNom = SNom,
    PConv0Pu = PConv0Pu,
    QConv0Pu = QConv0Pu,
    s0Pu = s0Pu,
    u0Pu = u0Pu,
    uConv0Pu = uConv0Pu,
    UConv0Pu = UConv0Pu) annotation(
    Placement(visible = true, transformation(origin = {-80.1315, -0.1384}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.Electrical.Controls.WECC.REPC.REPCc wecc_repc(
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
  Modelica.Blocks.Sources.Constant omegaGPu(k = 1) annotation(
    Placement(transformation(origin = {-105, -40}, extent = {{-5, -5}, {5, 5}}, rotation = 0)));

equation
  connect(HvTfo.switchOffSignal1, injector.switchOffSignal1);
  connect(HvTfo.switchOffSignal2, injector.switchOffSignal2);
  connect(PRefPu, wecc_repc.PRefPu) annotation(
    Line(points = {{-190, 0}, {-160, 0}, {-160, -2}, {-131, -2}}, color = {0, 0, 127}));
  connect(QRefPu, wecc_repc.QRefPu) annotation(
    Line(points = {{-190, -20}, {-160, -20}, {-160, -6}, {-131, -6}}, color = {0, 0, 127}));
  connect(URefPu, wecc_repc.URefPu) annotation(
    Line(points = {{-190, -40}, {-120, -40}, {-120, -11}}, color = {0, 0, 127}));
  connect(pll.omegaPLLPu, wecc_repc.omegaPu) annotation(
    Line(points = {{-149, 49}, {-140, 49}, {-140, 8}, {-131, 8}}, color = {0, 0, 127}));
  connect(LvMeasurements.terminal2, HvTfo.terminal2) annotation(
    Line(points = {{70, 0}, {80, 0}}, color = {0, 0, 255}));
  connect(wecc_repc.PConvRefPu, wecc_reec.PConvRefPu) annotation(
    Line(points = {{-109, 6}, {-91, 6}}, color = {0, 0, 127}));
  connect(wecc_repc.QConvRefPu, wecc_reec.QConvRefPu) annotation(
    Line(points = {{-109, -6}, {-91, -6}}, color = {0, 0, 127}));
  connect(i.y, wecc_repc.iPu) annotation(
    Line(points = {{-20, 93}, {-128, 93}, {-128, 11}}, color = {85, 170, 255}));
  connect(u.y, wecc_repc.uPu) annotation(
    Line(points = {{-20, 63}, {-123, 63}, {-123, 11}}, color = {85, 170, 255}));
  connect(switch5.y, wecc_repc.QRegPu) annotation(
    Line(points = {{20, 39}, {-117, 39}, {-117, 11}}, color = {0, 0, 127}));
  connect(switch.y, wecc_repc.PRegPu) annotation(
    Line(points = {{20, 23}, {-112, 23}, {-112, 11}}, color = {0, 0, 127}));
  connect(PAuxPu, wecc_repc.PAuxPu) annotation(
    Line(points = {{-125, -70}, {-125, -11}}, color = {0, 0, 127}));
  connect(UAuxPu, wecc_repc.UAuxPu) annotation(
    Line(points = {{-155, -70}, {-155, -20}, {-128, -20}, {-128, -11}}, color = {0, 0, 127}));
  connect(pf, wecc_repc.pf) annotation(
    Line(points = {{-100, -70}, {-100, -54}, {-112, -54}, {-112, -10}}, color = {0, 0, 127}));
  connect(omegaGPu.y, wecc_reec.omegaGPu) annotation(
    Line(points = {{-100, -40}, {-85, -40}, {-85, -11}}, color = {0, 0, 127}));
  connect(wecc_reec.iqCmdPu, wecc_regc.iqCmdPu) annotation(
    Line(points = {{-69, -6}, {-51, -6}}, color = {0, 0, 127}));
  connect(wecc_reec.frtOn, wecc_regc.frtOn) annotation(
    Line(points = {{-69, 0}, {-51, 0}}, color = {255, 0, 255}));
  connect(wecc_reec.idCmdPu, wecc_regc.idCmdPu) annotation(
    Line(points = {{-69, 6}, {-51, 6}}, color = {0, 0, 127}));
  connect(PFaRef, wecc_reec.PFaRef) annotation(
    Line(points = {{-190, 60}, {-79, 60}, {-79, 11}}, color = {0, 0, 127}));
  connect(LvMeasurements.UPu, wecc_reec.UPu) annotation(
    Line(points = {{60, -6}, {60, -16}, {-74, -16}, {-74, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.PPu, wecc_reec.PConvPu) annotation(
    Line(points = {{62, -6}, {62, -20}, {-80, -20}, {-80, -11}}, color = {0, 0, 127}));
  connect(LvMeasurements.QPu, wecc_reec.QConvPu) annotation(
    Line(points = {{64, -6}, {64, -25}, {-89, -25}, {-89, -11}}, color = {0, 0, 127}));

  annotation(
    preferredView = "diagram",
    Documentation(info = "<html><head></head><body>
    <p>This model is the generic WECC photovoltaic plant model with a current source interface with the grid. It combines the plant controller REPC_C, the electrical control REEC_A and the generator/converter model REGC_A, as described in the EPRI <i>Model User Guide for Generic Renewable Energy System Models</i> (3002027129, 2023), sections 4.1 to 4.3 and 4.5.</p>

    <p><b>Control blocks</b></p>
    <ul>
      <li><b>REPC_C (plant controller)</b>: controls the active power (with optional frequency response) and the reactive power, voltage or power factor at the controlled point, and sends the active and reactive power setpoints to REEC_A. See Dynawo.Electrical.Controls.WECC.REPC.REPCc.</li>
      <li><b>REEC_A (electrical control)</b>: converts the power setpoints into active and reactive current commands, with local reactive power, power factor or voltage control, reactive current injection during voltage dips and current limitation. See Dynawo.Electrical.Controls.WECC.REEC.REECa.</li>
      <li><b>REGC_A (generator/converter)</b>: emulates the converter dynamics with a lag on the current commands, active current recovery rate limit and low voltage power logic, and sends the current setpoints to the injector. See Dynawo.Electrical.Controls.WECC.REGC.REGCa.</li>
    </ul>

    <p><b>Structure</b></p>
    <p>From the converter to the grid, the model contains:</p>
    <ul>
      <li><b>injector</b>: a current source injecting the d- and q-axis currents computed by REGC_A, in the frame given by the PLL.</li>
      <li><b>LvTfo</b>: the impedance between the injector and the converter terminal (RPu + jXPu, base SNom). With ConverterLVControl = true, this impedance is negligible (1e-5) and the converter terminal is the LV side of the LV transformer. With ConverterLVControl = false, it is the LV transformer (RLvTrPu, XLvTrPu) and the converter terminal is its MV side.</li>
      <li><b>LvMeasurements</b>: measurement of the voltage, active and reactive power at the converter terminal, used by REEC_A, REGC_A and the PLL.</li>
      <li><b>HvTfo</b>: the equivalent impedance between the converter terminal and the model's output terminal (RPcsPu, XPcsPu, GPcsPu, BPcsPu, ratio rTfoPu). It contains the LV transformer if ConverterLVControl = true, and the internal MV network and MV/HV transformer (RMvHvPu, XMvHvPu, GMvHvPu, BMvHvPu) if PPCLocal = true.</li>
      <li><b>HvMeasurements</b>: measurement of the voltage, current, active and reactive power at the model's output terminal.</li>
      <li><b>PLL</b>: estimates the phase and frequency of the converter terminal voltage (KpPLL, KiPLL, OmegaMinPu, OmegaMaxPu). The phase is used by the injector and the frequency by REPC_C.</li>
    </ul>

    <p><b>Plant controller point of control</b></p>
    <ul>
      <li>PPCLocal = true: REPC_C controls the model's output terminal, using HvMeasurements.</li>
      <li>PPCLocal = false: REPC_C controls an external bus (PCC). The voltage uPccPu and the powers PPccPu, QPccPu (receptor convention, base SnRef) are given as inputs, and the current is computed as -conj((PPccPu + jQPccPu) / uPccPu). In this case the MV network and the MV/HV transformer are modelled outside of this model.</li>
    </ul>
    <p>The output UControlPu is the voltage magnitude at the controlled point. The power factor reference of REPC_C is constant, equal to its initial value at the controlled point. The line drop compensation impedance of REPC_C is the impedance of LvTfo (RPu + jXPu), converted to the SnRef base.</p>

    <p><b>Disconnection</b></p>
    <p>switchOffSignal1 and switchOffSignal2 disconnect the injector and both transformers. switchOffSignal3 disconnects the injector only.</p>

    <p><b>Conventions and initialization</b></p>
    <ul>
      <li>At the model's output terminal, the current is in receptor convention on the SnRef base. Inside the controls, powers and currents are in generator convention on the SNom base. Voltages are on the UNom base.</li>
      <li>The initial values at the output terminal, at the converter terminal, at the injector and at the controlled point come from the associated initialization model. The model then starts in steady state, provided the initial values lie within the controller limits.</li>
    </ul>
    </body></html>"),
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}}), Text(origin = {-24, 11}, extent = {{-48, 27}, {98, -53}}, textString = "WECC PV")}, coordinateSystem(initialScale = 0.1)),
    Diagram(coordinateSystem(extent = {{-180, -60}, {130, 120}})));
end PVCurrentSource2;
