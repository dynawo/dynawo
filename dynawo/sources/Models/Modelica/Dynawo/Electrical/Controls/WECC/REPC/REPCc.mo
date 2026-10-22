within Dynawo.Electrical.Controls.WECC.REPC;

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

model REPCc "WECC Plant Control type C, without the MSS logic"
  extends Dynawo.Electrical.Controls.WECC.Parameters.REPC.ParamsREPCc;
  extends Dynawo.Electrical.Controls.WECC.REPC.BaseClasses.BaseREPC(add3(k2 = 1), firstOrder(UseFreeze = true, UseRateLim = true), limPID(Xi0 = if FfwrdFlag and PefdFlag and Kig > 0 then (PConv0Pu - PControl0Pu) / Kpg else PConv0Pu / Kpg, Y0 = if FfwrdFlag and PefdFlag and Kig > 0 then PConv0Pu - PControl0Pu else PConv0Pu, YMax = if FfwrdFlag and PefdFlag and Kig > 0 then PiMaxPu else PMaxREPCPu, YMin = if FfwrdFlag and PefdFlag and Kig > 0 then PiMinPu else PMinREPCPu), RefFlag0(k = if RefFlag == 2 and abs(PControl0Pu) < 0.01 then 0 else RefFlag), multiSwitch(nu = 3));

  //Input variables
  Modelica.Blocks.Interfaces.RealInput PAuxPu(start = 0) "Auxiliary power in pu (base SNom) (generator convention)" annotation(
    Placement(visible = true, transformation(origin = {-70, -60}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-50, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput pf(start = PF0) "Power factor : positive if P and Q have the same sign (generator convention), negative otherwise" annotation(
    Placement(transformation(origin = {-210, 0}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {80, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Interfaces.RealInput UAuxPu(start = 0) "Auxiliary voltage in pu (base UNom)" annotation(
    Placement(visible = true, transformation(origin = {-110, 120}, extent = {{-10, -10}, {10, 10}}, rotation = 0), iconTransformation(origin = {-82, -110}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));

  Modelica.Blocks.Sources.RealExpression PrMax0(y = PrMaxPu) annotation(
    Placement(visible = true, transformation(origin = {450, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.RealExpression PrMin0(y = PrMinPu) annotation(
    Placement(visible = true, transformation(origin = {450, -80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.BooleanConstant FfwrdFlag0(k = FfwrdFlag and PefdFlag and Kig > 0) annotation(
    Placement(visible = true, transformation(origin = {-10, -200}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.BooleanConstant PefdFlag0(k = PefdFlag) annotation(
    Placement(visible = true, transformation(origin = {-270, -100}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.BooleanConstant QVFlag0(k = QVFlag) annotation(
    Placement(visible = true, transformation(origin = {510, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Acos acos annotation(
    Placement(visible = true, transformation(origin = {-130, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add add4(k2 = -1) annotation(
    Placement(visible = true, transformation(origin = {90, -100}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add add5 annotation(
    Placement(visible = true, transformation(origin = {410, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add add6(k1 = -1) annotation(
    Placement(visible = true, transformation(origin = {30, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Continuous.FirstOrder firstOrder3(T = tFrq, y_start = SystemBase.omegaRef0Pu) annotation(
    Placement(transformation(origin = {-510, -220}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Continuous.FirstOrder firstOrder4(T = tFilterPC, y_start = ComplexMath.abs(uControl0Pu - iControl0Pu * Complex(RcPu, XcPu))) annotation(
    Placement(visible = true, transformation(origin = {-350, 220}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Continuous.FirstOrder firstOrder5(T = tFilterPC, y_start = ComplexMath.abs(uControl0Pu)) annotation(
    Placement(visible = true, transformation(origin = {-470, 120}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Continuous.FirstOrder firstOrder6(T = tC, y_start = Kc * QControl0Pu) annotation(
    Placement(visible = true, transformation(origin = {-350, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Nonlinear.Limiter limiter3(homotopyType = Modelica.Blocks.Types.LimiterHomotopy.NoHomotopy, uMax = DfMaxPu, uMin = DfMinPu) annotation(
    Placement(visible = true, transformation(origin = {-270, -180}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Nonlinear.Limiter limiter5(homotopyType = Modelica.Blocks.Types.LimiterHomotopy.NoHomotopy, uMax = PMaxREPCPu, uMin = PMinREPCPu) annotation(
    Placement(visible = true, transformation(origin = {450, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Nonlinear.Limiter limiter6(homotopyType = Modelica.Blocks.Types.LimiterHomotopy.NoHomotopy, uMax = URefMaxPu, uMin = URefMinPu) annotation(
    Placement(visible = true, transformation(origin = {-350, 260}, extent = {{10, 10}, {-10, -10}}, rotation = 180)));
  Modelica.Blocks.Nonlinear.Limiter limiter7(homotopyType = Modelica.Blocks.Types.LimiterHomotopy.NoHomotopy, uMax = QRefMaxPu, uMin = QRefMinPu) annotation(
    Placement(visible = true, transformation(origin = {-570, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Nonlinear.Limiter limiter4(homotopyType = Modelica.Blocks.Types.LimiterHomotopy.NoHomotopy, uMax = PfMax, uMin = PfMin) annotation(
    Placement(visible = true, transformation(origin = {-170, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Logical.Or or1 annotation(
    Placement(transformation(origin = {230, 280}, extent = {{-10, -10}, {10, 10}})));
  Dynawo.NonElectrical.Blocks.MathBoolean.OffDelay offDelay(tDelay = tFrz) annotation(
    Placement(transformation(origin = {170, 240}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Product product annotation(
    Placement(visible = true, transformation(origin = {-30, -20}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.NonElectrical.Blocks.NonLinear.RampLimiter rampLimiter(DuMax = DPrMaxPu, DuMin = DPrMinPu, tS = 0.01, Y0 = PControl0Pu) annotation(
    Placement(visible = true, transformation(origin = {-510, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.NonElectrical.Blocks.NonLinear.RampLimiter rampLimiter1(DuMax = DQRefMaxPu, DuMin = DQRefMinPu, tS = 0.01, Y0 = QControl0Pu) annotation(
    Placement(visible = true, transformation(origin = {-510, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.NonElectrical.Blocks.NonLinear.RampLimiter rampLimiter2(DuMax = QvrMaxPu, DuMin = QvrMinPu, tS = 0.01, Y0 = QConv0Pu) annotation(
    Placement(visible = true, transformation(origin = {510, 100}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Logical.Switch switch3 annotation(
    Placement(visible = true, transformation(origin = {-210, -100}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Logical.Switch switch4 annotation(
    Placement(visible = true, transformation(origin = {50, -200}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Logical.Switch switch5 annotation(
    Placement(visible = true, transformation(origin = {570, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Logical.Switch switch6 annotation(
    Placement(transformation(origin = {-370, -140}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Math.Tan tan annotation(
    Placement(visible = true, transformation(origin = {-90, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.Electrical.Controls.WECC.BaseControls.VoltageCheck voltageCheck1(UMaxPu = 999, UMinPu = UFreqPu) annotation(
    Placement(visible = true, transformation(origin = {-470, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant Zero2(k = QConv0Pu) annotation(
    Placement(visible = true, transformation(origin = {510, 20}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant Zero3(k = 0) annotation(
    Placement(visible = true, transformation(origin = {-270, -140}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant Zero4(k = 0) annotation(
    Placement(visible = true, transformation(origin = {-10, -240}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Dynawo.NonElectrical.Blocks.Continuous.TransferFunctionFreeze leadLag(a = {tFv, 1}, b = {tFt, 1}, initType = Modelica.Blocks.Types.Init.InitialState, x_start = {QConv0Pu}, y_start = QConv0Pu) annotation(
    Placement(transformation(origin = {390, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));

  final parameter Types.PerUnit PF0 = if Modelica.Math.isEqual(PControl0Pu ^ 2 + QControl0Pu ^ 2, 0) then 0 else (if PControl0Pu * QControl0Pu >= 0 then 1 else -1) * abs(PControl0Pu) / (sqrt(PControl0Pu ^ 2 + QControl0Pu ^ 2)) "Start value of power factor";

equation
  assert(not FfwrdFlag or (PefdFlag and Kig > 0), "FfwrdFlag = true requires PefdFlag = true and Kig > 0: feedforward path disabled", AssertionLevel.warning);
  assert(RefFlag <> 2 or abs(PControl0Pu) >= 0.01, "Active power is very small hence power factor cannot be calculated, RefFlag is set to 0 for constant Q control", AssertionLevel.warning);
//  assert(RefFlag <> 2 or (PF0 <= PfMax and PF0 >= PfMin), "Initial power factor is outside [PfMin, PfMax]: the pf reference is clipped and the initial state is not steady", AssertionLevel.warning);

  connect(deadZone1.y, limiter3.u) annotation(
    Line(points = {{-298, -180}, {-282, -180}}, color = {0, 0, 127}, thickness = 0.75));
  connect(limiter3.y, gain2.u) annotation(
    Line(points = {{-258, -180}, {-200, -180}, {-200, -220}, {-182, -220}}, color = {0, 0, 127}, thickness = 0.75));
  connect(limiter3.y, gain1.u) annotation(
    Line(points = {{-258, -180}, {-200, -180}, {-200, -140}, {-182, -140}}, color = {0, 0, 127}, thickness = 0.75));
  connect(PRefPu, rampLimiter.u) annotation(
    Line(points = {{-610, -40}, {-522, -40}}, color = {0, 0, 127}, thickness = 0.75));
  connect(add4.y, PRefLim.u) annotation(
    Line(points = {{101, -100}, {120, -100}, {120, -60}, {138, -60}}, color = {0, 0, 127}, thickness = 0.75));
  connect(add3.y, add4.u1) annotation(
    Line(points = {{2, -60}, {60, -60}, {60, -94}, {78, -94}}, color = {0, 0, 127}, thickness = 0.75));
  connect(switch3.y, add4.u2) annotation(
    Line(points = {{-199, -100}, {60, -100}, {60, -106}, {78, -106}}, color = {0, 0, 127}, thickness = 0.75));
  connect(PefdFlag0.y, switch3.u2) annotation(
    Line(points = {{-259, -100}, {-222, -100}}, color = {255, 0, 255}, thickness = 0.75));
  connect(or1.y, limPID.freeze) annotation(
    Line(points = {{241, 280}, {320, 280}, {320, -80}, {194, -80}, {194, -72}}, color = {255, 0, 255}, thickness = 0.75));
  connect(or1.y, firstOrder.freeze) annotation(
    Line(points = {{241, 280}, {320, 280}, {320, -80}, {420, -80}, {420, -60}, {504, -60}, {504, -52}}, color = {255, 0, 255}, thickness = 0.75));
  connect(PrMax0.y, firstOrder.dyMax) annotation(
    Line(points = {{461, 0}, {480, 0}, {480, -34}, {498, -34}}, color = {0, 0, 127}, thickness = 0.75));
  connect(PrMin0.y, firstOrder.dyMin) annotation(
    Line(points = {{461, -80}, {480, -80}, {480, -46}, {498, -46}}, color = {0, 0, 127}, thickness = 0.75));
  connect(limPID.y, add5.u1) annotation(
    Line(points = {{212, -60}, {340, -60}, {340, -34}, {398, -34}}, color = {0, 0, 127}, thickness = 0.75));
  connect(limiter5.y, firstOrder.u) annotation(
    Line(points = {{462, -40}, {498, -40}}, color = {0, 0, 127}, thickness = 0.75));
  connect(add5.y, limiter5.u) annotation(
    Line(points = {{421, -40}, {438, -40}}, color = {0, 0, 127}, thickness = 0.75));
  connect(add3.y, switch4.u1) annotation(
    Line(points = {{2, -60}, {20, -60}, {20, -192}, {38, -192}}, color = {0, 0, 127}, thickness = 0.75));
  connect(Zero4.y, switch4.u3) annotation(
    Line(points = {{1, -240}, {20, -240}, {20, -208}, {37, -208}}, color = {0, 0, 127}, thickness = 0.75));
  connect(FfwrdFlag0.y, switch4.u2) annotation(
    Line(points = {{1, -200}, {38, -200}}, color = {255, 0, 255}, thickness = 0.75));
  connect(switch4.y, add5.u2) annotation(
    Line(points = {{61, -200}, {380, -200}, {380, -46}, {398, -46}}, color = {0, 0, 127}, thickness = 0.75));
  connect(switch2.y, UCtrlErr.u2) annotation(
    Line(points = {{-198, 140}, {-62, 140}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(UAuxPu, UCtrlErr.u3) annotation(
    Line(points = {{-110, 120}, {-80, 120}, {-80, 132}, {-62, 132}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(URefPu, limiter6.u) annotation(
    Line(points = {{-610, 260}, {-362, 260}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(limiter6.y, UCtrlErr.u1) annotation(
    Line(points = {{-339, 260}, {-80, 260}, {-80, 148}, {-62, 148}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(lineDropCompensation1.U1Pu, firstOrder4.u) annotation(
    Line(points = {{-538, 106}, {-520, 106}, {-520, 220}, {-362, 220}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(firstOrder4.y, switch2.u1) annotation(
    Line(points = {{-339, 220}, {-240, 220}, {-240, 148}, {-222, 148}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(lineDropCompensation1.U2Pu, firstOrder5.u) annotation(
    Line(points = {{-538, 94}, {-500, 94}, {-500, 120}, {-482, 120}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(firstOrder5.y, QVCtrlErr.u1) annotation(
    Line(points = {{-459, 120}, {-300, 120}, {-300, 106}, {-282, 106}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(gain.y, firstOrder6.u) annotation(
    Line(points = {{-380, 80}, {-362, 80}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(firstOrder6.y, QVCtrlErr.u2) annotation(
    Line(points = {{-339, 80}, {-300, 80}, {-300, 94}, {-282, 94}}, color = {0, 0, 127}, pattern = LinePattern.Dot, thickness = 0.75));
  connect(QRefPu, limiter7.u) annotation(
    Line(points = {{-608, 0}, {-582, 0}}, color = {0, 0, 127}, pattern = LinePattern.Dash, thickness = 0.75));
  connect(limiter7.y, rampLimiter1.u) annotation(
    Line(points = {{-559, 0}, {-522, 0}}, color = {0, 0, 127}, pattern = LinePattern.Dash, thickness = 0.75));
  connect(rampLimiter1.y, QCtrlErr.u2) annotation(
    Line(points = {{-498, 0}, {-320, 0}, {-320, -6}, {-282, -6}}, color = {0, 0, 127}, pattern = LinePattern.Dash, thickness = 0.75));
  connect(limiter4.y, acos.u) annotation(
    Line(points = {{-159, 0}, {-142, 0}}, color = {0, 0, 127}, thickness = 0.75));
  connect(acos.y, tan.u) annotation(
    Line(points = {{-119, 0}, {-102, 0}}, color = {0, 0, 127}, thickness = 0.75));
  connect(tan.y, product.u1) annotation(
    Line(points = {{-79, 0}, {-60, 0}, {-60, -14}, {-42, -14}}, color = {0, 0, 127}, thickness = 0.75));
  connect(product.y, add6.u2) annotation(
    Line(points = {{-19, -20}, {0, -20}, {0, 54}, {18, 54}}, color = {0, 0, 127}, thickness = 0.75));
  connect(firstOrder2.y, add6.u1) annotation(
    Line(points = {{-338, 40}, {-240, 40}, {-240, 80}, {0, 80}, {0, 66}, {18, 66}}, color = {0, 0, 127}, thickness = 0.75));
  connect(add6.y, multiSwitch.u[3]) annotation(
    Line(points = {{41, 60}, {190, 60}}, color = {0, 0, 127}, thickness = 0.75));
  connect(rampLimiter2.y, switch5.u1) annotation(
    Line(points = {{521, 100}, {540, 100}, {540, 68}, {558, 68}}, color = {0, 0, 127}, thickness = 0.75));
  connect(Zero2.y, switch5.u3) annotation(
    Line(points = {{522, 20}, {540, 20}, {540, 52}, {558, 52}}, color = {0, 0, 127}, thickness = 0.75));
  connect(QVFlag0.y, switch5.u2) annotation(
    Line(points = {{521, 60}, {558, 60}}, color = {255, 0, 255}, thickness = 0.75));
  connect(switch5.y, QConvRefPu) annotation(
    Line(points = {{581, 60}, {610, 60}}, color = {0, 0, 127}, thickness = 0.75));
  connect(rampLimiter.y, add3.u1) annotation(
    Line(points = {{-498, -40}, {-40, -40}, {-40, -52}, {-22, -52}}, color = {0, 0, 127}, thickness = 0.75));
  connect(PAuxPu, add3.u2) annotation(
    Line(points = {{-70, -60}, {-22, -60}}, color = {0, 0, 127}, thickness = 0.75));
  connect(firstOrder1.y, product.u2) annotation(
    Line(points = {{-398, -80}, {-240, -80}, {-240, -26}, {-42, -26}}, color = {0, 0, 127}, thickness = 0.75));
  connect(firstOrder1.y, switch3.u1) annotation(
    Line(points = {{-398, -80}, {-240, -80}, {-240, -92}, {-222, -92}}, color = {0, 0, 127}, thickness = 0.75));
  connect(pf, limiter4.u) annotation(
    Line(points = {{-210, 0}, {-182, 0}}, color = {0, 0, 127}, thickness = 0.75));
  connect(voltageCheck.freeze, or1.u1) annotation(
    Line(points = {{122, 280}, {218, 280}}, color = {255, 0, 255}, thickness = 0.75));
  connect(voltageCheck.freeze, offDelay.u) annotation(
    Line(points = {{122, 280}, {140, 280}, {140, 240}, {158, 240}}, color = {255, 0, 255}, thickness = 0.75));
  connect(offDelay.y, or1.u2) annotation(
    Line(points = {{182, 240}, {200, 240}, {200, 272}, {218, 272}}, color = {255, 0, 255}, thickness = 0.75));
  connect(or1.y, freeze) annotation(
    Line(points = {{241, 280}, {610, 280}}, color = {255, 0, 255}, thickness = 0.75));
  connect(or1.y, limPIDFreeze.freeze) annotation(
    Line(points = {{241, 280}, {320, 280}, {320, 80}, {334, 80}, {334, 72}}, color = {255, 0, 255}, thickness = 0.75));
  connect(Zero3.y, switch3.u3) annotation(
    Line(points = {{-259, -140}, {-240, -140}, {-240, -108}, {-222, -108}}, color = {0, 0, 127}, thickness = 0.75));
  connect(firstOrder5.y, voltageCheck.UPu) annotation(
    Line(points = {{-459, 120}, {-440, 120}, {-440, 280}, {100, 280}}, color = {0, 0, 127}, thickness = 0.75));
  connect(omegaPu, firstOrder3.u) annotation(
    Line(points = {{-610, -220}, {-522, -220}}, color = {0, 0, 127}, thickness = 0.75));
  connect(lineDropCompensation1.U2Pu, voltageCheck1.UPu) annotation(
    Line(points = {{-538, 94}, {-500, 94}, {-500, 80}, {-481, 80}}, color = {0, 0, 127}, thickness = 0.75));
  connect(firstOrder3.y, wCtrlErr.u2) annotation(
    Line(points = {{-499, -220}, {-480, -220}, {-480, -186}, {-462, -186}}, color = {0, 0, 127}, thickness = 0.75));
  connect(leadLag.y, rampLimiter2.u) annotation(
    Line(points = {{402, 60}, {480, 60}, {480, 100}, {498, 100}}, color = {0, 0, 127}, thickness = 0.75));
  connect(or1.y, leadLag.freeze) annotation(
    Line(points = {{241, 280}, {320, 280}, {320, 80}, {382, 80}, {382, 72}}, color = {255, 0, 255}, thickness = 0.75));
  connect(voltageCheck1.freeze, switch6.u2) annotation(
    Line(points = {{-458, 80}, {-440, 80}, {-440, -140}, {-382, -140}}, color = {255, 0, 255}, thickness = 0.75));
  connect(wCtrlErr.y, switch6.u3) annotation(
    Line(points = {{-438, -180}, {-400, -180}, {-400, -148}, {-382, -148}}, color = {0, 0, 127}, thickness = 0.75));
  connect(switch6.y, deadZone1.u) annotation(
    Line(points = {{-358, -140}, {-340, -140}, {-340, -180}, {-322, -180}}, color = {0, 0, 127}, thickness = 0.75));
  connect(Zero3.y, switch6.u1) annotation(
    Line(points = {{-258, -140}, {-240, -140}, {-240, -120}, {-400, -120}, {-400, -132}, {-382, -132}}, color = {0, 0, 127}, thickness = 0.75));
  connect(limPIDFreeze.y, leadLag.u) annotation(
    Line(points = {{351, 60}, {378, 60}}, color = {0, 0, 127}, thickness = 0.75));

  annotation(
    preferredView = "diagram",
    Icon(graphics = {Text(origin = {-45, -130}, extent = {{-23, 10}, {21, -10}}, textString = "PAuxPu"), Text(origin = {-93, -130}, extent = {{-23, 10}, {21, -10}}, textString = "UAuxPu"), Text(origin = {-29, 11}, extent = {{-41, 19}, {97, -41}}, textString = "REPC C"), Text(origin = {81, -132}, extent = {{-21, 8}, {19, -8}}, textString = "Pf")}),
    Diagram(coordinateSystem(extent = {{-600, -300}, {600, 300}}), graphics),
    Documentation(info = "<html><head></head><body>
    <p>This block contains the generic WECC plant level control model type C (REPC_C), without the mechanically switched shunt (MSS) logic. It is based on the EPRI <i>Model User Guide for Generic Renewable Energy System Models</i> (3002027129, 2023), section 4.3, figures 4-14, 4-16 and 4-18, and table 4-5.</p>

    <p><b>Reactive power path</b></p>
    <ul>
      <li>RefFlag = 0: reactive power control. The error is the difference between the reference QRefPu (limited by QRefMinPu/QRefMaxPu, rate limited by DQRefMinPu/DQRefMaxPu) and the measured reactive power QRegPu filtered by tFilterPC.</li>
      <li>RefFlag = 1: voltage control. The error is the difference between the reference URefPu (limited by URefMinPu/URefMaxPu) plus UAuxPu and the regulated voltage, filtered by tFilterPC. With VCompFlag = true, the regulated voltage is the line drop compensated voltage |U + (Rc + jXc) I| (I injected by the plant, generator convention). With VCompFlag = false, it is the measured voltage plus a reactive droop Kc * QRegPu, the reactive power being filtered by tC.</li>
      <li>RefFlag = 2: power factor control. The error is the difference between the reactive power reference P * tan(acos(pf)) and the measured reactive power QRegPu filtered by tFilterPC, where P is the measured active power filtered by tpREPC and pf the power factor reference limited by PfMin/PfMax.</li>
    </ul>
    <p>The error goes through a deadband DbdPu and is limited by EMinPu/EMaxPu. It then goes into a PI controller (Kp, Ki) limited by QMinREPCPu/QMaxREPCPu, a lead-lag (tFt, tFv) and a rate limiter (QvrMinPu/QvrMaxPu). The output QConvRefPu is the reactive power (or voltage) setpoint sent to the electrical control model. With QVFlag = false, the whole reactive path is disabled and QConvRefPu is kept at its initial value.</p>

    <p><b>Active power path</b></p>
    <p>The frequency measured at the regulated bus is filtered by tFrq. The frequency error (1 - omega, the reference being fixed at 1 pu) goes through a deadband (FDbd1Pu, FDbd2Pu) and is limited by DfMinPu/DfMaxPu. When the regulated voltage is below UFreqPu, the frequency error is set to zero. The error is then multiplied by the down regulation droop DDn (over-frequency) or the up regulation droop DUp (under-frequency). The resulting power variation is added to the plant reference PRefPu (rate limited by DPrMinPu/DPrMaxPu) and to PAuxPu. With PefdFlag = true, the measured active power filtered by tpREPC is subtracted. The error is limited by FEMinPu/FEMaxPu and goes into a PI controller (Kpg, Kig). With FfwrdFlag = true, the sum of the plant reference, PAuxPu and the frequency response is added to the PI output as a feedforward. The power command is limited by PMinREPCPu/PMaxREPCPu, and then goes through a lag tLag with rate limits PrMinPu/PrMaxPu. With FreqFlag = false, the active power path is disabled and PConvRefPu is kept at its initial value.</p>

    <p><b>Freeze logic</b></p>
    <p>When the regulated voltage filtered by tFilterPC (state s7) drops below VFrzPu, the states of the reactive power PI controller (s2), the lead-lag (s3), the active power PI controller (s5) and the active power lag (s6) are frozen. They stay frozen for the whole voltage dip plus tFrz seconds after the voltage recovers above VFrzPu.</p>

    <p><b>Modelling choices and assumptions</b></p>
    <ul>
      <li><b>Bases.</b> All powers and the plant parameters are given on the SNom base. Voltages are given on the UNom base. The compensation impedance RcPu + jXcPu and the measured current iPu are given on the SnRef base. The conversion of the compensation impedance from SNom to SnRef is done in the model that instantiates this block.</li>
      <li><b>Line drop compensation sign.</b> The guide gives |Vreg - (Rc + jXc) Ibranch| without defining the direction of Ibranch. Here, the compensated voltage is |U + (Rc + jXc) I| with I the current injected by the plant (generator convention), i.e. |U - (Rc + jXc) I| with I in receptor convention. The initialization (URef0Pu and the voltage filter initial state) uses the same convention.</li>
      <li><b>Power factor sign.</b> The power factor is signed: positive if P and Q have the same sign (generator convention), negative otherwise, so that P tan(acos(pf)) = Q. PfMin/PfMax apply to this signed value; unity power factor requires PfMax = 1. The initial value PF0 is computed from the initial active and reactive powers at the regulated point.</li>
      <li><b>RefFlag 2 at low active power.</b> If RefFlag = 2 and the initial active power is below 1% of SNom (|PControl0Pu| &lt; 0.01), RefFlag is forced to 0 (constant Q control) and a warning is issued, as stated in the guide.</li>
      <li><b>Low voltage frequency handling.</b> When the voltage is below UFreqPu, the frequency error is set to zero after the frequency filter. The guide sets the measured frequency to 1 pu before the filter.</li>
      <li><b>Feedforward.</b> FfwrdFlag = true is only taken into account if PefdFlag = true and Kig &gt; 0; otherwise the feedforward is disabled and a warning is issued. With feedforward, the PI output is limited by PiMinPu/PiMaxPu; without it, by PMinREPCPu/PMaxREPCPu.</li>
      <li><b>Electrical power feedback disabled.</b> With PefdFlag = false, the PI input is not zero at t = 0, so the initial state is steady only if Kig = 0. Kig = 0 is however not supported (Ti = Kpg/Kig).</li>
      <li><b>Lead-lag.</b> The lead-lag state is frozen with the other states. tFv must be strictly positive (no bypass for tFv = 0).</li>
      <li><b>Rate limiters.</b> The rate limiters on the references (DPrMinPu/DPrMaxPu, DQRefMinPu/DQRefMaxPu) and on the reactive output (QvrMinPu/QvrMaxPu) are implemented as a first-order lag with a small time constant (tS = 0.01 s) whose rate of change is limited to the given bounds. This slightly delays the signal compared to an ideal rate limiter. The rate limits PrMinPu/PrMaxPu are applied directly on the state of the tLag block.</li>
      <li><b>Non-windup limits.</b> The PI controllers use the Dynawo LimPIDFreeze block, with an anti-windup back-calculation (tracking gain with Ni = 0.9). The guide leaves the non-windup implementation to the software vendors, so slight differences can be observed with other tools when the limits are reached.</li>
      <li><b>Not modelled.</b> The mechanically switched shunt logic (MSSflag) and the baseload flag are not modelled.</li>
      <li><b>Initialization.</b> The block is initialized in steady state from the initial operating point at the regulated bus and at the converter terminal (PControl0Pu, QControl0Pu, uControl0Pu, iControl0Pu, PConv0Pu, QConv0Pu), provided URef0Pu, QControl0Pu, PF0 and the initial power commands lie within their respective limits. The PI integrators, filters, lead-lag and rate limiters start at their steady-state values, and the frequency filter starts at 1 pu.</li>
    </ul>
    </body></html>"));
end REPCc;
