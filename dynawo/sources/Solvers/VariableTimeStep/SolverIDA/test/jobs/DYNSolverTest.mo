/*
* Copyright (c) 2015-2019, RTE (http://www.rte-france.com)
* See AUTHORS.txt
* All rights reserved.
* This Source Code Form is subject to the terms of the Mozilla Public
* License, v. 2.0. If a copy of the MPL was not distributed with this
* file, you can obtain one at http://mozilla.org/MPL/2.0/.
* SPDX-License-Identifier: MPL-2.0
*
* This file is part of Dynawo, an hybrid C++/Modelica open source time domain simulation tool for power systems.
*/

//DYNSolverTestAlpha
//Test for simple "IF"
model DYNSolverTestAlpha
  Real x (start = -2);
  Real y;
equation
  der(x) = 1;
  if ( x <=  0 ) then
    y = -1;
  else
    y = 1;
  end if;
end DYNSolverTestAlpha;

//DYNSolverTestBeta
//Test for simple "when"
model DYNSolverTestBeta
//  Real x (start = -2.5);
  Real x (start = -2);
  discrete Real y;
equation
  der(x) = 1 ;
  when ( x <=  0 ) then
    y = -1;
  elsewhen ( x > 0 ) then
    y = 1;
  end when;
end DYNSolverTestBeta;

model DYNSolverTestSilentZ
  Real u (start = 1);
  Real x (start = 0);
  Real y;
  Integer z1(start = 1), z2(start = 1), z3;
equation
  der(u) = 5;
  if (time > 4) then
    z2 = 3;
  elseif (time > 3) then
    z2 = 4;
  else
    z2 = 1;
  end if;
  if (time > 4) then
    z1 = 3;
  elseif (time > 1) then
    z1 = 2;
  else
    z1 = 1;
  end if;
  if (z2 == 2) then
    x = u;
    z3 = 0;
  else
    x = z1*u;
    z3 = 1;
  end if;
  y = x;
end DYNSolverTestSilentZ;

model DYNSolverTestSilentZNotUsedInContinuous
  Real x(start = 0);
  discrete Real zNotUsedInContinuous(start = 0);
  discrete Real zNotUsedInDiscrete(start = 0.5);
equation
  der(x) = 1 + zNotUsedInDiscrete;
  when x - time >= 2 then
    zNotUsedInContinuous = time;
  end when;
  when zNotUsedInContinuous >= 1 then
    zNotUsedInDiscrete = 1;
  end when;
end DYNSolverTestSilentZNotUsedInContinuous;

model DYNSolverTestSilentZNotUsedInContinuous2
  Real x(start = 0);
  discrete Real zNotUsedInContinuous(start = 0);
  discrete Real zNotUsedInDiscrete(start = 1);
equation
  der(x) = 1 + zNotUsedInDiscrete;
  when x - time >= 2 then
    zNotUsedInContinuous = time;
  end when;
  when x - time >= 3 and zNotUsedInContinuous >= 0 then
    zNotUsedInDiscrete = 2;
  end when;
end DYNSolverTestSilentZNotUsedInContinuous2;

model DYNDisconnection
  Integer switchOff(start = 2);
equation
  when (time > 1) then
    switchOff = 1;
  end when;
end DYNDisconnection;

connector ACPower "connector for AC power (described using complex V and i variables)"
  public
    Complex V "Complex AC voltage";
    flow Complex i "Complex AC current (positive when entering the device)";
  annotation(Icon(graphics = {Rectangle(extent = {{-100, 98}, {100, -102}}, lineColor = {0, 0, 255}, fillColor = {0, 0, 255}, fillPattern = FillPattern.Solid)}));
end ACPower;

model DYNInfiniteBus "Infinite bus"

  import Complex "Complex numbers foundation class";
  import Modelica.ComplexMath "Complex numbers operators (+, - , *, exp, abs...)";
  import Modelica.Units.SI "Modelica SI units";

  ACPower terminal;
  parameter Real U = 1;
  parameter Real Theta = 0;

equation
  terminal.V = U * ComplexMath.exp(ComplexMath.j * Theta);
end DYNInfiniteBus;

model DYNDerivative
  Real y(start = 0);
  Real x;
equation
  der(y) = x;
end DYNDerivative;

// Variable whose type changes during the simulation: w is differential, then algebraic once frozen
model DYNVariableType
  Real w(start = 0);
  Real y(start = 0);
  Boolean frozen(start = false);
equation
  when time > 1 then
    frozen = true;
  end when;
  if frozen then
    w = 1 + sin(time - 1);
  else
    der(w) = 1;
  end if;
  der(y) = w - y;
end DYNVariableType;
