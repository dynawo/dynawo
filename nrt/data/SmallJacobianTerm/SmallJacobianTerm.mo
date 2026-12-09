// Copyright (c) 2026, RTE (http://www.rte-france.com)
// See AUTHORS.txt
// All rights reserved.
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, you can obtain one at http://mozilla.org/MPL/2.0/.
// SPDX-License-Identifier: MPL-2.0

// This file is part of Dynawo, a hybrid C++/Modelica open source time domain
// simulation tool for power systems.

model SmallJacobianTerm "Small unit whose current is converted to the system base with a ratio below the simulation precision"
  // The only Jacobian term of iUnitPu is - SNom / SnRef = - 1e-5, below the zero threshold precision / 5 = 2e-5
  // (precision = 1e-4 in the jobs file). If this term is dropped, the column of iUnitPu is empty and the
  // algebraic restoration after the voltage step fails on a singular matrix.
  parameter Real SNom = 1e-3 "Nominal apparent power of the unit in MVA";
  parameter Real SnRef = 100 "System base apparent power in MVA";
  parameter Real RPu = 1 "Resistance of the unit in pu (base SNom)";
  parameter Real tV = 1 "Time constant of the voltage behind the unit in s";
  parameter Real tStep = 1 "Time of the voltage step in s";
  parameter Real UStepPu = 0.5 "Voltage after the step in pu";

  Real UPu "Terminal voltage in pu";
  Real VPu(start = 1) "Voltage behind the unit in pu";
  Real iUnitPu(start = 0) "Current of the unit in pu (base SNom)";
  Real iSysPu(start = 0) "Current of the unit in pu (base SnRef)";

equation
  UPu = if time < tStep then 1 else UStepPu;
  tV * der(VPu) = UPu - VPu;
  RPu * iSysPu = SNom / SnRef * (VPu - UPu);
  iSysPu = SNom / SnRef * iUnitPu;
end SmallJacobianTerm;
