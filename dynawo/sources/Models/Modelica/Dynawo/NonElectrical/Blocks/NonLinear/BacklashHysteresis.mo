within Dynawo.NonElectrical.Blocks.NonLinear;

/*
* Copyright (c) 2022, RTE (http://www.rte-france.com)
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

block BacklashHysteresis "Provides a region of offset with a hysteresis logic (backlash)"
  extends Modelica.Blocks.Interfaces.SISO;


  parameter Boolean H0 = false "Value of h at initial time";
  parameter Real Tolerance = 1e-5 "Tolerance on derivative of input used to detect a reversal of u";
  parameter Real U0 "Start value of input";
  parameter Real UHigh "Upper limit of the hysteresis";
  parameter Real ULow = -UHigh "Lower limit of the hysteresis";

  final parameter Real Aux0 = min(max(0, U0 - UHigh), U0 - ULow) "Initial value of the output, inside the band [U0 - UHigh, U0 - ULow]";

  Real aux(start = Aux0) "Value of y at the last reversal of u";
  Boolean h(start = H0) "True if the last reversal of u was from increasing to decreasing";

equation
  when der(u) < -Tolerance and u - UHigh > pre(aux) then
    h = true;
    aux = u - UHigh;
  elsewhen der(u) > Tolerance and u - ULow < pre(aux) then
    h = false;
    aux = u - ULow;
  end when;

  if u - UHigh > pre(aux) then
    y = u - UHigh;
  elseif u - ULow < pre(aux) then
    y = u - ULow;
  else
    y = pre(aux);
  end if;

  annotation(
    preferredView = "text",
    Icon(coordinateSystem(
    preserveAspectRatio=true,
    extent={{-100,-100},{100,100}}), graphics={
    Line(origin = {-0.29661, 0.29661},points={{0,-90},{0,68}}, color={192,192,192}),
    Polygon(lineColor = {192, 192, 192}, fillColor = {192, 192, 192}, fillPattern = FillPattern.Solid, points = {{0, 90}, {-8, 68}, {8, 68}, {0, 90}}),
    Line(points={{-90,0},{68,0}}, color={192,192,192}),
    Polygon(lineColor = {192, 192, 192}, fillColor = {192, 192, 192}, fillPattern = FillPattern.Solid, points = {{90, 0}, {68, -8}, {68, 8}, {90, 0}}),
    Text(lineColor = {160, 160, 164}, extent = {{-150, -150}, {150, -110}}, textString = "UHigh=%UHigh"), Line(origin = {-1.27112, -12.2458}, points = {{-48, -72}, {28, 98}}), Line(origin = {-40.3301, -78.4152}, points = {{15, -6}, {-9, -6}}), Line(origin = {21.7797, -12.3305}, points = {{-48, -72}, {28, 98}}), Line(origin = {35.5174, 91.4577}, points = {{15, -6}, {-9, -6}})}),
    Diagram(coordinateSystem(
    preserveAspectRatio=true,
    extent={{-100,-100},{100,100}}), graphics={
    Line(points={{0,-60},{0,50}}, color={192,192,192}),
    Polygon(lineColor = {192, 192, 192}, fillColor = {192, 192, 192}, fillPattern = FillPattern.Solid, points = {{0, 60}, {-5, 50}, {5, 50}, {0, 60}}),
    Line(points={{-76,0},{74,0}}, color={192,192,192}),
    Polygon(lineColor = {192, 192, 192}, fillColor = {192, 192, 192}, fillPattern = FillPattern.Solid, points = {{84, 0}, {74, -5}, {74, 5}, {84, 0}}),
    Text(lineColor = {128, 128, 128}, extent = {{62, -7}, {88, -25}}, textString = "u"),
    Text(lineColor = {128, 128, 128}, extent = {{-36, 72}, {-5, 50}}, textString = "y"), Line(origin = {21.7797, -12.3305}, points = {{-48, -72}, {28, 98}}), Line(origin = {-1.27112, -12.2458}, points = {{-48, -72}, {28, 98}}), Line(origin = {-40.3301, -78.4152}, points = {{15, -6}, {-9, -6}}), Line(origin = {35.5174, 91.4577}, points = {{15, -6}, {-9, -6}})}));
end BacklashHysteresis;
