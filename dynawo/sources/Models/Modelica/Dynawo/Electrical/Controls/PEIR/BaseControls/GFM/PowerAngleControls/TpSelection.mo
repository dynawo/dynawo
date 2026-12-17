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

model TpSelection "TP selection box of the tailored inertia: dimensionless integral of the internal TP over the rate of change of frequency (Schittek et al.)"

  // TP curve given by the user
  parameter String TpFile "Text file that contains the table TP(fdot): column 1 = fdot in Hz/s (strictly increasing), column 2 = internal TP in s (>= 0)";
  parameter String TpTableName = "TP" "Name of the table TP(fdot) in the file";
  parameter Modelica.Blocks.Types.Smoothness TpSmoothness = Modelica.Blocks.Types.Smoothness.LinearSegments "Interpolation of TP between the points of the file (ConstantSegments: the value of a point holds up to the next point on its right)";

  // Integration grid (structural parameters: changing them requires a new compilation)
  parameter Real DeltaFdotHz(unit = "Hz/s") = 0.01 "Step of the integration grid in Hz/s";
  parameter Real FdotMaxHz(unit = "Hz/s") = 10 "Half-width of the integration grid in Hz/s: TP = 0 for |fdot| > FdotMaxHz";

  // Input
  Modelica.Blocks.Interfaces.RealInput fdotPu(start = 0) "Rate of change of the converter frequency in pu/s (base fNom)" annotation(
    Placement(transformation(origin = {-120, 0}, extent = {{-20, -20}, {20, 20}}), iconTransformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}})));

  // Output
  Modelica.Blocks.Interfaces.RealOutput PAccelIntPu(start = 0) "Dimensionless integral factor (1/fNom)*integral of TP from 0 to fdot (fdot in Hz/s), positive when the frequency rises" annotation(
    Placement(transformation(origin = {110, 0}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {110, 0}, extent = {{-10, -10}, {10, 10}})));

  // Table of the integral factor on the integration grid
  Modelica.Blocks.Tables.CombiTable1Ds tablePAccelInt(table = PAccelIntTable, tableOnFile = false, columns = {2}, smoothness = Modelica.Blocks.Types.Smoothness.LinearSegments, extrapolation = Modelica.Blocks.Types.Extrapolation.HoldLastPoint, verboseRead = false) "Integral factor PAccelInt(fdot) on the integration grid (fdot in Hz/s)" annotation(
    Placement(transformation(origin = {0, 0}, extent = {{-10, -10}, {10, 10}})));

  final parameter Integer NCells = integer(ceil(FdotMaxHz/DeltaFdotHz - 1e-9)) "Number of cells of the integration grid on each side of fdot = 0";

  // Post-processing
  Types.Time TpInternal "Internal TP read from the file at the current fdot in s (TP = 0 outside the abscissa range of the file, beyond the integration grid and for |fdot| < DeltaFdotHz/2)";

protected
  function integrateTp "Cumulative midpoint-rectangle integral of TP from fdot = 0, on both sides"
    input Modelica.Blocks.Types.ExternalCombiTable1D tpTableID "External object of the TP table";
    input Real FdotFileMinHz(unit = "Hz/s") "Lowest fdot of the TP file in Hz/s";
    input Real FdotFileMaxHz(unit = "Hz/s") "Highest fdot of the TP file in Hz/s";
    input Real DeltaFdotHz(unit = "Hz/s") "Step of the integration grid in Hz/s";
    input Integer NCells "Number of cells of the integration grid on each side of fdot = 0";
    input Types.Frequency fNom "Nominal frequency in Hz";
    output Real PAccelIntTable[2*NCells + 1, 2] "Table [fdot in Hz/s, PAccelInt]";
  protected
    Real fdotMidHz(unit = "Hz/s") "fdot at the middle of the current cell in Hz/s";
    Types.Time Tp "TP at the middle of the current cell in s";
  algorithm
    PAccelIntTable[NCells + 1, :] := {0, 0};
    for k in 1:NCells loop
      // Cell k on the rising side: [(k-1)*DeltaFdotHz, k*DeltaFdotHz]
      fdotMidHz := (k - 0.5)*DeltaFdotHz;
      Tp := if fdotMidHz < FdotFileMinHz or fdotMidHz > FdotFileMaxHz then 0 else Modelica.Blocks.Tables.Internal.getTable1DValueNoDer(tpTableID, 1, fdotMidHz);
      assert(Tp >= 0, "TpSelection: TP must be positive or zero (TP = " + String(Tp) + " s at fdot = " + String(fdotMidHz) + " Hz/s)");
      PAccelIntTable[NCells + 1 + k, 1] := k*DeltaFdotHz;
      PAccelIntTable[NCells + 1 + k, 2] := PAccelIntTable[NCells + k, 2] + Tp*DeltaFdotHz/fNom;
      // Cell k on the falling side: [-k*DeltaFdotHz, -(k-1)*DeltaFdotHz]
      fdotMidHz := -(k - 0.5)*DeltaFdotHz;
      Tp := if fdotMidHz < FdotFileMinHz or fdotMidHz > FdotFileMaxHz then 0 else Modelica.Blocks.Tables.Internal.getTable1DValueNoDer(tpTableID, 1, fdotMidHz);
      assert(Tp >= 0, "TpSelection: TP must be positive or zero (TP = " + String(Tp) + " s at fdot = " + String(fdotMidHz) + " Hz/s)");
      PAccelIntTable[NCells + 1 - k, 1] := -k*DeltaFdotHz;
      PAccelIntTable[NCells + 1 - k, 2] := PAccelIntTable[NCells + 2 - k, 2] - Tp*DeltaFdotHz/fNom;
    end for;
  end integrateTp;

  final parameter Modelica.Blocks.Types.ExternalCombiTable1D tpTableID = Modelica.Blocks.Types.ExternalCombiTable1D(TpTableName, TpFile, fill(0.0, 0, 2), {2}, TpSmoothness, Modelica.Blocks.Types.Extrapolation.HoldLastPoint, false) "External object of the TP table read from TpFile";
  final parameter Real FdotFileMinHz(unit = "Hz/s") = Modelica.Blocks.Tables.Internal.getTable1DAbscissaUmin(tpTableID) "Lowest fdot of the TP file in Hz/s";
  final parameter Real FdotFileMaxHz(unit = "Hz/s") = Modelica.Blocks.Tables.Internal.getTable1DAbscissaUmax(tpTableID) "Highest fdot of the TP file in Hz/s";
  final parameter Real PAccelIntTable[2*NCells + 1, 2] = integrateTp(tpTableID, FdotFileMinHz, FdotFileMaxHz, DeltaFdotHz, NCells, SystemBase.fNom) "Table [fdot in Hz/s, PAccelInt] on the integration grid";

equation
  assert(DeltaFdotHz > 0 and FdotMaxHz >= DeltaFdotHz, "TpSelection: 0 < DeltaFdotHz <= FdotMaxHz is required");
  assert(FdotFileMinHz >= -NCells*DeltaFdotHz and FdotFileMaxHz <= NCells*DeltaFdotHz, "TpSelection: the TP file goes beyond the integration grid, TP is set to 0 for |fdot| > " + String(NCells*DeltaFdotHz) + " Hz/s", AssertionLevel.warning);
  assert(abs(PAccelIntTable[1, 2]) <= 1 and abs(PAccelIntTable[2*NCells + 1, 2]) <= 1, "TpSelection: the integral factor exceeds 1, the inertia will exceed the available active power range", AssertionLevel.warning);

  tablePAccelInt.u = fdotPu*SystemBase.fNom;
  PAccelIntPu = tablePAccelInt.y[1];
  // Post-processing: same rule as the integration (TP = 0 outside the file and beyond the grid), and TP = 0 below the grid resolution (|fdot| < DeltaFdotHz/2)
  TpInternal = noEvent(if abs(fdotPu*SystemBase.fNom) < DeltaFdotHz/2 or fdotPu*SystemBase.fNom < max(FdotFileMinHz, -NCells*DeltaFdotHz) or fdotPu*SystemBase.fNom > min(FdotFileMaxHz, NCells*DeltaFdotHz) then 0 else Modelica.Blocks.Tables.Internal.getTable1DValueNoDer(tpTableID, 1, fdotPu*SystemBase.fNom));

  annotation(
    preferredView = "text",
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}}), Text(extent = {{-80, 40}, {80, -40}}, textString = "TP selection")}),
    Documentation(info = "<html><head></head><body>
<p>TP selection box of the Virtual Synchronous Machine with tailored inertia of <i>Schittek et al., How to Tailor Power-Electronic Inertia to the Constraints of its Resource</i>.</p>
<p>The user gives the internal TP as a function of the rate of change of frequency in a text file (Modelica table format: <code>#1</code>, <code>double TP(n,2)</code>, column 1 = fdot in Hz/s, strictly increasing, column 2 = TP in s). At initialization, the block integrates TP from fdot = 0 with the midpoint rectangle rule on a grid of step DeltaFdotHz on [-FdotMaxHz, FdotMaxHz]:</p>
<pre>PAccelInt(k*DeltaFdotHz) = (1/fNom) * sum over the cells between 0 and k*DeltaFdotHz of TP(middle of the cell) * DeltaFdotHz</pre>
<p>TP is taken equal to 0 outside the abscissa range of the file and beyond FdotMaxHz. The rule is exact for linear segments of TP, and for steps of TP located on the nodes of the grid.</p>
<p>During the simulation, PAccelInt(fdot) is linearly interpolated on the grid. The output is the dimensionless factor PAccelInt, which the tailored inertia multiplies by the available active power range of each direction (eq. 7 of Schittek et al.).</p>
</body></html>"));
end TpSelection;
