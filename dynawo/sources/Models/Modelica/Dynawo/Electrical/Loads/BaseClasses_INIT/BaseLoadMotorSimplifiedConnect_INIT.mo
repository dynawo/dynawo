within Dynawo.Electrical.Loads.BaseClasses_INIT;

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

model BaseLoadMotorSimplifiedConnect_INIT "Base initialization model for loads in parallel to simplified motor model(s)"
  extends AdditionalIcons.Init;
  extends LoadConnect_INIT;

  parameter Integer NbMotors "Number of motors modelled in the load";
  parameter Real ActiveMotorShare[NbMotors](each min = 0, each max = 1) "Share of active power consumed by motors (between 0 and 1)";
  parameter Types.PerUnit RsPu[NbMotors] "Stator resistance in pu (base UNom, SNom)";
  parameter Types.PerUnit RrPu[NbMotors] "Rotor resistance in pu (base UNom, SNom)";
  parameter Types.PerUnit XsPu[NbMotors] "Stator leakage reactance in pu (base UNom, SNom)";
  parameter Types.PerUnit XrPu[NbMotors] "Rotor leakage reactance in pu (base UNom, SNom)";
  parameter Types.PerUnit XmPu[NbMotors] "Magnetizing reactance in pu (base UNom, SNom)";

  Types.ActivePowerPu P0Pu "Start value of active power in pu (base SnRef) (receptor convention)";
  Types.ReactivePowerPu Q0Pu "Start value of reactive power in pu (base SnRef) (receptor convention)";
  Types.VoltageModulePu U0Pu "Start value of voltage amplitude at load terminal in pu (base UNom)";
  Types.Angle UPhase0 "Start value of voltage angle at load terminal (in rad)";
  Types.ApparentPowerModule SNom[NbMotors] = ActiveMotorShare*P0Pu*SystemBase.SnRef "Nominal apparent power of a single motor in MVA";
  Types.ActivePowerPu PLoad0Pu "Start value of the active power consumed by the load in pu (base SnRef)";
  Types.ReactivePowerPu QLoad0Pu "Start value of the reactive power consumed by the load in pu (base SnRef)";
  Types.ComplexCurrentPu is0Pu[NbMotors] "Start value of the stator current in pu (base SNom, UNom)";
  Types.ComplexCurrentPu im0Pu[NbMotors] "Start value of the magnetising current in pu (base SNom, UNom)";
  Types.ComplexCurrentPu ir0Pu[NbMotors] "Start value of the rotor current in pu (base SNom, UNom)";
  Types.PerUnit ce0Pu[NbMotors] "Start value of the electrical torque in pu (base SNom, omegaNom)";
  Real s0[NbMotors] "Start value of the slip of the motor";
  Types.AngularVelocityPu omegaR0Pu[NbMotors] "Start value of the angular velocity of the motor in pu (base omegaNom)";
  Types.ComplexApparentPowerPu motors0Pu[NbMotors] "Start value of complex apparent power in pu (base SnRef) (receptor convention)";
  Types.ComplexCurrentPu motori0Pu[NbMotors] "Start value of complex current at load terminal in pu (base UNom, SnRef) (receptor convention)";

  Dynawo.Electrical.Machines.Motors.SimplifiedMotorConnect_INIT motors_INIT[NbMotors](SNom = SNom, RsPu = RsPu, RrPu = RrPu, XsPu = XsPu, XrPu = XrPu, XmPu = XmPu, P0Pu = ActiveMotorShare*P0Pu, each U0Pu = U0Pu, each UPhase0 = UPhase0);

equation
  s0Pu = Complex(P0Pu, Q0Pu);
  U0Pu = Modelica.ComplexMath.'abs'(u0Pu);
  UPhase0 = Modelica.ComplexMath.arg(u0Pu);

  PLoad0Pu = (1 - sum(ActiveMotorShare))*P0Pu;
  QLoad0Pu = Q0Pu - sum(motors_INIT.s0Pu.im);

  is0Pu = motors_INIT.is0Pu;
  im0Pu = motors_INIT.im0Pu;
  ir0Pu = motors_INIT.ir0Pu;
  ce0Pu = motors_INIT.ce0Pu;
  s0 = motors_INIT.s0;
  omegaR0Pu = motors_INIT.omegaR0Pu;
  motori0Pu = motors_INIT.i0Pu;
  motors0Pu = motors_INIT.s0Pu;

  annotation(
    preferredView = "text");
end BaseLoadMotorSimplifiedConnect_INIT;
