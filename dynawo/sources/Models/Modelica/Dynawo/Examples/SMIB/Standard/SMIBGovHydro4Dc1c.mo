within Dynawo.Examples.SMIB.Standard;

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

model SMIBGovHydro4Dc1c "Active power reference variation on the governor GovHydro4 with AVR Dc1c, on a single machine infinite bus system"
  extends Icons.Example;

  // Generator and regulations
  Dynawo.Examples.BaseClasses.InitializedGeneratorSynchronousThreeWindings initializedGeneratorSynchronousThreeWindings(
    DPu = 0,
    ExcitationPu = Dynawo.Electrical.Machines.OmegaRef.BaseClasses.GeneratorSynchronousParameters.ExcitationPuType.NoLoad,
    H = 1,
    MdPuEfd = 0.74046,
    P0Pu = -0.32,
    PNomAlt = 40,
    PNomTurb = 40,
    Q0Pu = 0.0883005,
    RTfPu = 0,
    RaPu = 0,
    SNom = 50,
    SnTfo = 50,
    Tpd0 = 5.143,
    Tppd0 = 0.04,
    Tppq0 = 0.083,
    Tpq0 = 2.16,
    U0Pu = 1,
    UBaseHV = 15,
    UBaseLV = 15,
    UNom = 15,
    UNomHV = 15,
    UNomLV = 15,
    UPhase0 = 0.105023,
    UseApproximation = true,
    XTfPu = 0,
    XdPu = 2,
    XlPu = 0.15,
    XpdPu = 0.35,
    XppdPu = 0.25,
    XppqPu = 0.3,
    XpqPu = 0.5,
    XqPu = 1.8,
    md = 0,
    mq = 0,
    nd = 0,
    nq = 0) annotation(
    Placement(visible = true, transformation(origin = {-15, 21}, extent = {{-25, -25}, {25, 25}}, rotation = 0)));
  Dynawo.Electrical.Controls.Machines.VoltageRegulators.Standard.Dc1c dc1c(
    AEx = 0.0001,
    BEx = 1.5,
    Efd0Pu = initializedGeneratorSynchronousThreeWindings.Efd0Pu,
    EfdMinPu = 0,
    Ka = 10,
    Ke = 0.05,
    Kf = 0.05,
    PositionOel = 0,
    PositionScl = 0,
    PositionUel = 0,
    tA = 0.05,
    tB = 0.5,
    tC = 0.1,
    tE = 0.5,
    tF = 1,
    tR = 0.02,
    UOel0Pu = 0,
    Us0Pu = initializedGeneratorSynchronousThreeWindings.U0Pu,
    USclOel0Pu = 0,
    USclUel0Pu = 0,
    UUel0Pu = 0,
    VrMaxPu = 5,
    VrMinPu = -5) annotation(
    Placement(transformation(origin = {132, 60}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant const(k = 0) annotation(
    Placement(transformation(origin = {184, 80}, extent = {{4, -4}, {-4, 4}})));
  Dynawo.Electrical.Controls.Machines.Governors.Standard.Hydraulic.GovHydro4 governor(
    ATurb = 1.2,
    DTurb = 1.1,
    DeltaOmegaDbPu = 0,
    DeltaOmegaEpsPu = 0,
    DeltaPDbPu = 0,
    GMax = 1,
    GMin = 0,
    HDam = 1,
    ModelInt = 1,
    Pm0Pu = -initializedGeneratorSynchronousThreeWindings.P0Pu * 100 / initializedGeneratorSynchronousThreeWindings.PNomTurb,
    QNl = 0,
    RPerm = 0.05,
    RTemp = 0.3,
    UC = -0.2,
    UO = 0.2,
    tG = 0.5,
    tP = 0.1,
    tR = 5,
    tW = 0.01) annotation(
    Placement(transformation(origin = {120, -20}, extent = {{-20, -20}, {20, 20}})));

  Modelica.Blocks.Sources.Constant Omega0Pu(k = 1) annotation(
    Placement(transformation(origin = {-90, 60}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant UPssPu(k = 0) annotation(
    Placement(transformation(origin = {90, 20}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant UsRefPu(k = dc1c.UsRef0Pu) annotation(
    Placement(transformation(origin = {70, 60}, extent = {{-10, -10}, {10, 10}})));

  // Governor active power reference
  Modelica.Blocks.Sources.Step Pstep1(height = 0.0035, offset = governor.PRef0Pu, startTime = 200) annotation(
    Placement(visible = true, transformation(origin = {-18, -108}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Step Pstep2(height = -0.0035, offset = 0, startTime = 600) annotation(
    Placement(visible = true, transformation(origin = {-18, -142}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Math.Add PRef_Pu annotation(
    Placement(visible = true, transformation(origin = {36, -120}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));

  // Network
  Dynawo.Electrical.Lines.Line line1(BPu = 0, GPu = 0, RPu = 0.1, XPu = 0.3) annotation(
    Placement(visible = true, transformation(origin = {-118, 22}, extent = {{-20, -20}, {20, 20}}, rotation = 0)));
  Dynawo.Electrical.Buses.InfiniteBus infiniteBus(UPu = 1, UPhase = 0) annotation(
    Placement(visible = true, transformation(origin = {-168, 22}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));

equation
  initializedGeneratorSynchronousThreeWindings.switchOffSignal1 = false;
  initializedGeneratorSynchronousThreeWindings.switchOffSignal2 = false;
  initializedGeneratorSynchronousThreeWindings.switchOffSignal3 = false;
  line1.switchOffSignal1 = false;
  line1.switchOffSignal2 = false;

  connect(const.y, dc1c.UUelPu) annotation(
    Line(points = {{180, 80}, {107.6, 80}, {107.6, 64}, {120, 64}}, color = {0, 0, 127}));
  connect(dc1c.USclOelPu, const.y) annotation(
    Line(points = {{144, 68}, {168, 68}, {168, 80}, {180, 80}}, color = {0, 0, 127}));
  connect(dc1c.USclUelPu, const.y) annotation(
    Line(points = {{144, 64}, {168, 64}, {168, 80}, {180, 80}}, color = {0, 0, 127}));
  connect(UPssPu.y, dc1c.UPssPu) annotation(
    Line(points = {{101, 20}, {115, 20}, {115, 52}, {120, 52}}, color = {0, 0, 127}));
  connect(UsRefPu.y, dc1c.UsRefPu) annotation(
    Line(points = {{81, 60}, {120, 60}}, color = {0, 0, 127}));
  connect(line1.terminal1, infiniteBus.terminal) annotation(
    Line(points = {{-138, 22}, {-168, 22}}, color = {0, 0, 255}));
  connect(line1.terminal2, initializedGeneratorSynchronousThreeWindings.terminal) annotation(
    Line(points = {{-98, 22}, {-14, 22}}, color = {0, 0, 255}));
  connect(Omega0Pu.y, initializedGeneratorSynchronousThreeWindings.omegaRefPu) annotation(
    Line(points = {{-79, 60}, {-60, 60}, {-60, 32}, {-42, 32}}, color = {0, 0, 127}));
  connect(Omega0Pu.y, governor.omegaRefPu) annotation(
    Line(points = {{-79, 60}, {22, 60}, {22, 28}, {52, 28}, {52, -20}, {97, -20}}, color = {0, 0, 127}));
  connect(Pstep1.y, PRef_Pu.u1) annotation(
    Line(points = {{-7, -108}, {12, -108}, {12, -114}, {24, -114}}, color = {0, 0, 127}));
  connect(Pstep2.y, PRef_Pu.u2) annotation(
    Line(points = {{-6, -142}, {8, -142}, {8, -126}, {24, -126}}, color = {0, 0, 127}));
  connect(PRef_Pu.y, governor.PRefPu) annotation(
    Line(points = {{48, -120}, {72, -120}, {72, -7}, {97, -7}}, color = {0, 0, 127}));
  connect(governor.PmPu, initializedGeneratorSynchronousThreeWindings.PmPu) annotation(
    Line(points = {{144, -20}, {156, -20}, {156, -62}, {0, -62}, {0, -6}}, color = {0, 0, 127}));
  connect(dc1c.EfdPu, initializedGeneratorSynchronousThreeWindings.efdPu) annotation(
    Line(points = {{143, 60}, {165, 60}, {165, -88}, {-30, -88}, {-30, -6}}, color = {0, 0, 127}));
  connect(initializedGeneratorSynchronousThreeWindings.UStatorPu, dc1c.UsPu) annotation(
    Line(points = {{8, 44}, {100, 44}, {100, 56}, {120, 56}}, color = {0, 0, 127}));
  connect(initializedGeneratorSynchronousThreeWindings.omegaPu, governor.omegaPu) annotation(
    Line(points = {{8, 14}, {28, 14}, {28, -33}, {97, -33}}, color = {0, 0, 127}));
  connect(const.y, dc1c.UOelPu) annotation(
    Line(points = {{180, 80}, {112, 80}, {112, 68}, {120, 68}}, color = {0, 0, 127}));

  annotation(
    preferredView = "diagram",
    experiment(StartTime = 0, StopTime = 1000, Tolerance = 1e-06, Interval = 0.1),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --daeMode",
    __OpenModelica_simulationFlags(lv = "LOG_STDOUT,LOG_ASSERT,LOG_STATS", s = "ida", variableFilter = ".*"),
    Diagram(coordinateSystem(extent = {{-180, -160}, {200, 100}})),
    Documentation(info = "<html><head></head><body><span style=\"font-size: 12px;\">
    This test case tests the governor GovHydro4 in combination with a synchronous generator three windings and the AVR Dc1c, connected to an infinite bus through a line.&nbsp;</span><div><span style=\"font-size: 12px;\">A step of 0.0035 pu is applied on the governor active power reference at t=200s, and removed at t=600s.
    </figure><figure><img width=\"450\" src=\"modelica://Dynawo/Examples/SMIB/Resources/Images/SMIBGovHydro4Dc1c_PGen.png\">
    </figure>
    <figure></figure><figure><img width=\"450\" src=\"modelica://Dynawo/Examples/SMIB/Resources/Images/SMIBGovHydro4Dc1c_QGen.png\">
    </figure>
    <figure>
    &nbsp;</span></div></body></html>"));
end SMIBGovHydro4Dc1c;
