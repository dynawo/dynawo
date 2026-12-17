within Dynawo.Examples.GridForming.VSM;

model DynGFMTailorInertiaFig13 "Schittek et al. Fig 13 simulation"
  extends Modelica.Icons.Example;
  
  parameter Types.ApparentPowerModule Sbase=40 "Apparent power base in MVA";
  parameter Types.VoltageModule UNom=110 "Voltage nominal value in kV";
  
  final parameter Real r=SystemBase.SnRef / (UNom * UNom) "Ratio of conversion for lines and loads";
  
  //Impedance for lines (from the article, Tab 3, 4th column)
  parameter Real RlinePerLength = 0.033 "from the Tab3";
  parameter Real XlinePerLength = 0.260 "from the Tab3";
  parameter Real RTrafo = 1.89 "from the model TrG";
  parameter Real XTrafo = 92.2 "from the model TrG";
  parameter Real Length = 40;
  final parameter Types.ComplexImpedancePu Zline = Complex(RlinePerLength * Length * r, XlinePerLength * Length * r) "Complex admittance of the line (base SnRef, UNom)" ;
  final parameter Types.ComplexImpedancePu ZTrafo = Complex(RTrafo* r, XTrafo * r) "Complex admittance of the transformer (base SnRef, UNom)" ;
  
  Electrical.Lines.Line line(RPu = Zline.re, XPu = Zline.im, GPu = 0, BPu = 0)  annotation(
    Placement(transformation(origin = {-50, 52}, extent = {{-10, -10}, {10, 10}})));
  Dynawo.Electrical.Lines.Line line1(RPu = Zline.re, XPu = Zline.im, GPu = 0, BPu = 0)  annotation(
    Placement(transformation(origin = {-10, 52}, extent = {{-10, -10}, {10, 10}})));
  Dynawo.Electrical.Lines.Line line11(RPu = 2*ZLine.re, XPu = 2*Zline.im, GPu = 0, BPu = 0)  annotation(
    Placement(transformation(origin = {-50, 0}, extent = {{-10, -10}, {10, 10}})));
  Dynawo.Electrical.Lines.Line line111(RPu = 2*Zline.re, XPu = 2*Zline.im, GPu = 0, BPu = 0)  annotation(
    Placement(transformation(origin = {-50, -52}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Switches.IdealSwitch idealSwitch annotation(
    Placement(transformation(origin = {-84, 0}, extent = {{-10, -10}, {10, 10}})));
  Electrical.Buses.InfiniteBus Grid(UPu = 1, UPhase = 0, UNom = 110)  annotation(
    Placement(transformation(origin = {-142, 0}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Electrical.PEIR.Converters.General.Average.GridForming.DynGFMTailorInertia dynGFMTailorInertia(SNom = Sbase, TpFile = "/home/gottardopie/Documents/Projects/dynawo_4371_GFM_TailorInertia/dynawo/sources/Models/Modelica/Dynawo/Examples/GridForming/VSM/TailorInertiaTpconstant*.txt")  annotation(
    Placement(transformation(origin = {68, 52}, extent = {{12, -12}, {-12, 12}})));
  Electrical.Lines.Line Transfo(RPu = ZTrafo.re, XPu = ZTrafo.im, GPu = 0, BPu = 0)  annotation(
    Placement(transformation(origin = {-116, 0}, extent = {{-10, -10}, {10, 10}})));
  Dynawo.Electrical.PEIR.Converters.General.Average.GridForming.DynGFMTailorInertia dynGFMTailorInertia1(SNom = Sbase) annotation(
    Placement(transformation(origin = {68, 0}, extent = {{12, -12}, {-12, 12}})));
  Dynawo.Electrical.PEIR.Converters.General.Average.GridForming.DynGFMTailorInertia dynGFMTailorInertia11(SNom = Sbase) annotation(
    Placement(transformation(origin = {68, -52}, extent = {{12, -12}, {-12, 12}})));
  Electrical.Loads.LoadAlphaBetaRestorative loadAlphaBetaRestorative(u0Pu = Complex(1, 0), s0Pu = Complex(0.96, 0.058), i0Pu = ComplexMath.conj(Complex(0.96, 0.0508)/u0Pu), tFilter = 0.025, UMinPu = 0.85, UMaxPu = 1.15, Alpha = 2, Beta = 2)  annotation(
    Placement(transformation(origin = {-26, 62}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
  Modelica.Blocks.Sources.Constant deltaP(k = 0)  annotation(
    Placement(transformation(origin = {-8, 80}, extent = {{-4, -4}, {4, 4}}, rotation = -90)));
  Modelica.Blocks.Sources.Constant deltaQ(k = 0)  annotation(
    Placement(transformation(origin = {-44, 80}, extent = {{-4, -4}, {4, 4}}, rotation = -90)));
  Modelica.Blocks.Sources.Constant QRefPu(k = 0.0508)  annotation(
    Placement(transformation(origin = {-32, 80}, extent = {{-4, -4}, {4, 4}}, rotation = -90)));
  Modelica.Blocks.Sources.Constant PrefPu(k = 0.96)  annotation(
    Placement(transformation(origin = {-20, 80}, extent = {{-4, -4}, {4, 4}}, rotation = -90)));  equation
  connect(idealSwitch.terminal2, line11.terminal1) annotation(
    Line(points = {{-74, 0}, {-60, 0}}, color = {0, 0, 255}));
  connect(line.terminal1, line11.terminal1) annotation(
    Line(points = {{-60, 52}, {-60, 0}}, color = {0, 0, 255}));
  connect(line11.terminal1, line111.terminal1) annotation(
    Line(points = {{-60, 0}, {-60, -52}}, color = {0, 0, 255}));
  connect(line.terminal2, line1.terminal1) annotation(
    Line(points = {{-40, 52}, {-20, 52}}, color = {0, 0, 255}));
  connect(Transfo.terminal2, idealSwitch.terminal1) annotation(
    Line(points = {{-106, 0}, {-94, 0}}, color = {0, 0, 255}));
  connect(Grid.terminal, Transfo.terminal1) annotation(
    Line(points = {{-142, 0}, {-126, 0}}, color = {0, 0, 255}));
  connect(dynGFMTailorInertia.terminal, line1.terminal2) annotation(
    Line(points = {{54, 52}, {0, 52}}, color = {0, 0, 255}));
  connect(dynGFMTailorInertia1.terminal, line11.terminal2) annotation(
    Line(points = {{54, 0}, {-40, 0}}, color = {0, 0, 255}));
  connect(dynGFMTailorInertia11.terminal, line111.terminal2) annotation(
    Line(points = {{55, -52}, {-40, -52}}, color = {0, 0, 255}));
  connect(line1.terminal1, loadAlphaBetaRestorative.terminal) annotation(
    Line(points = {{-20, 52}, {-26, 52}, {-26, 62}}, color = {0, 0, 255}));
  connect(loadAlphaBetaRestorative.deltaQ, deltaQ.y) annotation(
    Line(points = {{-34, 70}, {-44, 70}, {-44, 76}}, color = {0, 0, 127}));
  connect(loadAlphaBetaRestorative.QRefPu, QRefPu.y) annotation(
    Line(points = {{-30, 70}, {-32, 70}, {-32, 76}}, color = {0, 0, 127}));
  connect(loadAlphaBetaRestorative.PRefPu, PrefPu.y) annotation(
    Line(points = {{-22, 70}, {-20, 70}, {-20, 76}}, color = {0, 0, 127}));
  connect(loadAlphaBetaRestorative.deltaP, deltaP.y) annotation(
    Line(points = {{-18, 70}, {-8, 70}, {-8, 76}}, color = {0, 0, 127}));
end DynGFMTailorInertiaFig13;