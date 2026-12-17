within Dynawo.Electrical.Controls.PEIR.BaseControls.GFM.VoltageControls;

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

model AvoidCurrent "Correction of the QSEM current references realizing the active power P_avoid of the tailored inertia (Schittek et al., Section III-E)"

  parameter Types.PerUnit RFilterPu "Resistance of the QSEM in pu (base UNom, SNom) (transformer resistance in the GFM controls using this block)";
  parameter Types.PerUnit LFilterPu "Inductance of the QSEM in pu (base UNom, SNom) (transformer inductance in the GFM controls using this block)";
  parameter Types.PerUnit XVIPu "Virtual reactance of the QSEM in pu (base UNom, SNom)";

  // Inputs
  Modelica.Blocks.Interfaces.RealInput PavoidPu(start = 0) "Active power to be subtracted from the converter active power in pu (base SNom) (generator convention)" annotation(
    Placement(transformation(origin = {-120, 60}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, 60}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput udFilterPu(start = UdFilter0Pu) "d-axis voltage at the converter's capacitor in pu (base UNom)" annotation(
    Placement(transformation(origin = {-120, 20}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, 20}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput uqFilterPu(start = UqFilter0Pu) "q-axis voltage at the converter's capacitor in pu (base UNom)" annotation(
    Placement(transformation(origin = {-120, -20}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, -20}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealInput omegaPu(start = Omega0Pu) "Converter's frequency in pu (base omegaNom)" annotation(
    Placement(transformation(origin = {-120, -60}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, -60}, extent = {{-10, -10}, {10, 10}})));

  // Outputs
  Modelica.Blocks.Interfaces.RealOutput DeltaIdConvRefPu(start = 0) "Correction to subtract from the d-axis current reference of the QSEM in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(transformation(origin = {110, 40}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {110, 40}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealOutput DeltaIqConvRefPu(start = 0) "Correction to subtract from the q-axis current reference of the QSEM in pu (base UNom, SNom) (generator convention)" annotation(
    Placement(transformation(origin = {110, -40}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {110, -40}, extent = {{-10, -10}, {10, 10}})));

  Types.PerUnit idAvoidPu(start = 0) "d-axis active current corresponding to PavoidPu, in phase with the capacitor voltage, in pu (base UNom, SNom) (generator convention)";
  Types.PerUnit iqAvoidPu(start = 0) "q-axis active current corresponding to PavoidPu, in phase with the capacitor voltage, in pu (base UNom, SNom) (generator convention)";
  Types.PerUnit XPu(start = LFilterPu*Omega0Pu + XVIPu) "Reactance of the QSEM in pu (base UNom, SNom)";

  // Initial parameters
  parameter Types.PerUnit UdFilter0Pu "Start value of d-axis voltage at the converter's capacitor in pu (base UNom)";
  parameter Types.PerUnit UqFilter0Pu "Start value of q-axis voltage at the converter's capacitor in pu (base UNom)";
  parameter Types.AngularVelocityPu Omega0Pu = SystemBase.omega0Pu "Start value of converter's frequency in pu (base omegaNom)";

equation
  // Active current carrying PavoidPu at the capacitor voltage (no reactive power)
  idAvoidPu = PavoidPu*udFilterPu/(udFilterPu^2 + uqFilterPu^2);
  iqAvoidPu = PavoidPu*uqFilterPu/(udFilterPu^2 + uqFilterPu^2);

  // Dual of the voltage drop j*X*iAvoid of the AGISTIN virtual circuit through the QSEM: DeltaIConvRef = j*X/(R + j*X)*iAvoid
  XPu = LFilterPu*omegaPu + XVIPu;
  DeltaIdConvRefPu = (XPu^2*idAvoidPu - RFilterPu*XPu*iqAvoidPu)/(RFilterPu^2 + XPu^2);
  DeltaIqConvRefPu = (XPu^2*iqAvoidPu + RFilterPu*XPu*idAvoidPu)/(RFilterPu^2 + XPu^2);

  annotation(
    preferredView = "text",
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}}), Text(extent = {{-80, 40}, {80, -40}}, textString = "IAvoid")}),
    Documentation(info = "<html><head></head><body>
<p>This block realizes the dynamic feedforward active power control of the tailored inertia (Schittek et al., <i>How to Tailor Power-Electronic Inertia to the Constraints of its Resource</i>, Section III-E, Fig. 8): the active power P<sub>Avoid</sub> has to be subtracted from the converter active power within a few milliseconds.</p>
<p>A purely active current, in phase with the capacitor voltage u<sub>Filter</sub> (no reactive power), is computed:</p>
<p>i<sub>Avoid</sub> = P<sub>Avoid</sub> &middot; u<sub>Filter</sub> / |u<sub>Filter</sub>|<sup>2</sup></p>
<p>In the AGISTIN model (voltage-controlled), this current is added to the measured current in the reactive branch of the virtual circuit: the voltage reference is lowered by j&middot;X&middot;i<sub>Avoid</sub>. In the current-controlled GFM of Dynawo, the QSEM computes i<sub>ConvRef</sub> = (E &minus; u<sub>PCC</sub>) / Z with Z = R + jX, X = L&middot;&omega; + X<sub>VI</sub>. The same voltage drop corresponds to the current correction:</p>
<p>&Delta;i<sub>ConvRef</sub> = j&middot;X / (R + j&middot;X) &middot; i<sub>Avoid</sub>, to be subtracted from the QSEM current references.</p>
<p>R, L and X<sub>VI</sub> must be the parameters of the QSEM of the same control. With a grid impedance Z<sub>Grid</sub> seen from the PCC, the part of the correction realized immediately is Z / (Z + Z<sub>Grid</sub>), the remainder being corrected by the feedback loop of the tailored inertia.</p>
</body></html>"));
end AvoidCurrent;
