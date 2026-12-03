within Dynawo.Examples.SMIB;

model SMIBGovHydro4Dc1c
  Modelica.Blocks.Sources.Constant const(k = 0) annotation(
    Placement(transformation(origin = {186, 96}, extent = {{4, -4}, {-4, 4}})));
  Modelica.Blocks.Sources.Constant const1(k = dc1c.UOel0Pu) annotation(
    Placement(transformation(origin = {100, 82}, extent = {{-4, -4}, {4, 4}})));
  Electrical.Controls.Machines.Governors.Standard.Hydraulic.GovHydro4 governor(ATurb = 1.01, DTurb = 1.1, DeltaOmegaDbPu = 0, DeltaOmegaEpsPu = 0, DeltaPDbPu = 0, GMax = 1, GMin = 0, HDam = 1, ModelInt = 1, Pm0Pu = -generatorSynchronous.P0Pu*100/generatorSynchronous.PNomTurb, QNl = 0, RPerm = 0.05, RTemp = 0.3, UC = -0.2, UO = 0.2, tG = 0.5, tP = 0.1, tR = 5, tW = 1) annotation(
    Placement(transformation(origin = {116, -24}, extent = {{-20, -20}, {20, 20}})));
  Modelica.Blocks.Sources.Constant omegaRef0(k = Electrical.SystemBase.omegaRef0Pu) annotation(
    Placement(transformation(origin = {-75, -86}, extent = {{-5, -5}, {5, 5}})));
  Modelica.Blocks.Sources.Constant UPssPu(k = 0) annotation(
    Placement(transformation(origin = {92, 16}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant UsRefPu(k = generatorSynchronous.U0Pu) annotation(
    Placement(transformation(origin = {64, 64}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Controls.Machines.VoltageRegulators.Standard.Dc1c dc1c(AEx = 0.0001, BEx = 1.5, Ka = 10, Ke = 0.05, Kf = 0.05, PositionUel = 0, tA = 0.05, tB = 0.5, tC = 0.1, tE = 0.5, tF = 1, tR = 0.02, VrMaxPu = 5, VrMinPu = -5, EfdMinPu = 0, PositionOel = 0, PositionScl = 0, Efd0Pu = generatorSynchronous.Efd0Pu, Us0Pu = generatorSynchronous.U0Pu, UOel0Pu = 0, UUel0Pu = 0, USclOel0Pu = 0, USclUel0Pu = 0) annotation(
    Placement(transformation(origin = {140, 64}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Lines.Line line1(BPu = 0, GPu = 0, RPu = 0.00072, XPu = 0.04) annotation(
    Placement(transformation(origin = {-118, 22}, extent = {{-20, -20}, {20, 20}})));
  Modelica.Blocks.Sources.Step PRefPu(offset = 0.02667, startTime = 250, height = 0.00417) annotation(
    Placement(transformation(origin = {-48, -144}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant Omega0Pu(k = 1) annotation(
    Placement(transformation(origin = {-62, 72}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Buses.InfiniteBus infiniteBus(UPu = 0.991327815, UPhase = 0) annotation(
    Placement(transformation(origin = {-168, 22}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Examples.BaseClasses.InitializedGeneratorSynchronous generatorSynchronous(DPu = 0, ExcitationPu = Electrical.Machines.OmegaRef.BaseClasses.GeneratorSynchronousParameters.ExcitationPuType.NoLoad, H = 4, LDPPu = 0.19063, LQ1PPu = 0.165, LQ2PPu = 0.1, LdPPu = 0.15, LfPPu = 0.237322, LqPPu = 0.15, MdPPu = 1.85, MdPPuEfd = 1, MqPPu = 1.65, MrcPPu = 0, MsalPu = 0.2, P0Pu = -2.85, PNomAlt = 475, PNomTurb = 475, Q0Pu = 0.329235796, RDPPu = 0.0293282, RQ1PPu = 0.0696063, RQ2PPu = 0, RTfPu = 0, RaPPu = 0, RfPPu = 0.0013386, SNom = 500, SnTfo = 500, U0Pu = 1, UBaseHV = 21, UBaseLV = 21, UNom = 21, UNomHV = 21, UNomLV = 21, UPhase0 = 0.114854462, XTfPu = 0, md = 0, mq = 0, nd = 0, nq = 0) annotation(
    Placement(transformation(origin = {-14, 22}, extent = {{-20, -20}, {20, 20}})));
  //initial algorithm
  Modelica.Blocks.Sources.Step PmPu(height = 0.1, offset = 0.6, startTime = 50) annotation(
    Placement(transformation(origin = {-74, -56}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Sources.Constant EfdPu(k = 3) annotation(
    Placement(transformation(origin = {-74, -22}, extent = {{-10, -10}, {10, 10}})));
initial equation
  der(generatorSynchronous.lambdafPu) = 0;
  der(generatorSynchronous.lambdaDPu) = 0;
  der(generatorSynchronous.lambdaQ1Pu) = 0;
  der(generatorSynchronous.lambdaQ2Pu) = 0;
  der(generatorSynchronous.theta) = 0;
  der(generatorSynchronous.omegaPu) = 0;
equation
  generatorSynchronous.switchOffSignal1 = false;
  generatorSynchronous.switchOffSignal2 = false;
  generatorSynchronous.switchOffSignal3 = false;
  line1.switchOffSignal1 = false;
  line1.switchOffSignal2 = false;
//transformer.switchOffSignal1 = false;
//transformer.switchOffSignal2 = false;
//connect(dc1c.running, generatorSynchronous.running);
//connect(generatorSynchronous.omegaPu, generatorSynchronous.omegaRefPu);
//connect(Omega0Pu.y, generatorSynchronous.omegaRefPu);
//connect(omegaRef0.y, generatorSynchronous.omegaRefPu);
  connect(const1.y, dc1c.UOelPu) annotation(
    Line(points = {{104.4, 82}, {114.8, 82}, {114.8, 72}, {128, 72}}, color = {0, 0, 127}));
  connect(const.y, dc1c.UUelPu) annotation(
    Line(points = {{181.6, 96}, {117.6, 96}, {117.6, 68}, {128, 68}}, color = {0, 0, 127}));
  connect(UsRefPu.y, dc1c.UsRefPu) annotation(
    Line(points = {{75, 64}, {128, 64}}, color = {0, 0, 127}));
  connect(UPssPu.y, dc1c.UPssPu) annotation(
    Line(points = {{103, 16}, {115, 16}, {115, 56}, {128, 56}}, color = {0, 0, 127}));
  connect(dc1c.USclOelPu, const.y) annotation(
    Line(points = {{152, 72}, {168, 72}, {168, 96}, {182, 96}}, color = {0, 0, 127}));
  connect(dc1c.USclUelPu, const.y) annotation(
    Line(points = {{152, 68}, {168, 68}, {168, 96}, {182, 96}}, color = {0, 0, 127}));
  connect(PRefPu.y, governor.PRefPu) annotation(
    Line(points = {{-37, -144}, {75, -144}, {75, -12}, {91, -12}}, color = {0, 0, 127}));
  connect(line1.terminal1, infiniteBus.terminal) annotation(
    Line(points = {{-138, 22}, {-168, 22}}, color = {0, 0, 255}));
  connect(generatorSynchronous.terminal, line1.terminal2) annotation(
    Line(points = {{-14, 22}, {-98, 22}}, color = {0, 0, 255}));
  connect(generatorSynchronous.omegaPu, governor.omegaPu) annotation(
    Line(points = {{4, 16}, {24, 16}, {24, -36}, {92, -36}}, color = {0, 0, 127}));
  connect(generatorSynchronous.UStatorPu, dc1c.UsPu) annotation(
    Line(points = {{4, 40}, {90, 40}, {90, 60}, {128, 60}}, color = {0, 0, 127}));
  connect(Omega0Pu.y, generatorSynchronous.omegaRefPu) annotation(
    Line(points = {{-51, 72}, {-47, 72}, {-47, 30}, {-37, 30}}, color = {0, 0, 127}));
  connect(Omega0Pu.y, governor.omegaRefPu) annotation(
    Line(points = {{-50, 72}, {22, 72}, {22, 28}, {72, 28}, {72, -24}, {92, -24}}, color = {0, 0, 127}));
  connect(governor.PmPu, generatorSynchronous.PmPu) annotation(
    Line(points = {{140, -24}, {152, -24}, {152, -60}, {-2, -60}, {-2, 0}}, color = {0, 0, 127}));
  connect(dc1c.EfdPu, generatorSynchronous.efdPu) annotation(
    Line(points = {{151, 64}, {173, 64}, {173, -82}, {-26, -82}, {-26, 0}}, color = {0, 0, 127}));
  annotation(
    Diagram(coordinateSystem(extent = {{-300, -200}, {300, 200}})),
    Icon(coordinateSystem(extent = {{-300, -200}, {300, 200}})),
    version = "",
    uses(Dynawo(version = "2.0.0"), Modelica(version = "3.2.3")),
    experiment(StartTime = 0, StopTime = 500, Tolerance = 1e-06, Interval = 0.1),
    __OpenModelica_commandLineOptions = "--matchingAlgorithm=PFPlusExt --indexReductionMethod=dynamicStateSelection -d=initialization,NLSanalyticJacobian --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext --allowNonStandardModelica=implicitParameterStartAttribute,illegalConditionalContext,--daeMode",
    __OpenModelica_simulationFlags(lv = "LOG_STDOUT,LOG_ASSERT,LOG_STATS", s = "ida", variableFilter = ".*"));
end SMIBGovHydro4Dc1c;
