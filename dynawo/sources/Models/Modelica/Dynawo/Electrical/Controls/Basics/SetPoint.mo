within Dynawo.Electrical.Controls.Basics;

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

model SetPoint "Fixed set-point throughout a simulation"

  Modelica.Blocks.Interfaces.RealOutput setPoint(start = Value0) "Set point value" annotation(
   Placement(transformation(extent = {{100, -10}, {120, 10}})));

  parameter Real Value0 "Start value of the set-point model";

 equation
   setPoint = Value0;

  annotation(
    preferredView = "text",
    defaultComponentName = "const",
    Icon(coordinateSystem(preserveAspectRatio = true, extent = {{-100, -100}, {100, 100}}), graphics = {Line(points = {{-80, 68}, {-80, -80}}, color = {192, 192, 192}), Polygon(lineColor = {192, 192, 192}, fillColor = {192, 192, 192}, fillPattern = FillPattern.Solid, points = {{-80, 90}, {-88, 68}, {-72, 68}, {-80, 90}}), Line(points = {{-90, -70}, {82, -70}}, color = {192, 192, 192}), Polygon(lineColor = {192, 192, 192}, fillColor = {192, 192, 192}, fillPattern = FillPattern.Solid, points = {{90, -70}, {68, -62}, {68, -78}, {90, -70}}), Line(points = {{-80, 0}, {80, 0}}), Text(extent = {{-150, -150}, {150, -110}}, textString = "Value0=%Value0"), Rectangle(extent = {{-100, 100}, {100, -100}})}),
    Diagram(coordinateSystem(preserveAspectRatio = true, extent = {{-100, -100}, {100, 100}}), graphics = {Polygon(lineColor = {95, 95, 95}, fillColor = {95, 95, 95}, fillPattern = FillPattern.Solid, points = {{-80, 90}, {-86, 68}, {-74, 68}, {-80, 90}}), Line(points = {{-80, 68}, {-80, -80}}, color = {95, 95, 95}), Line(points = {{-80, 0}, {80, 0}}, color = {0, 0, 255}, thickness = 0.5), Line(points = {{-90, -70}, {82, -70}}, color = {95, 95, 95}), Polygon(lineColor = {95, 95, 95}, fillColor = {95, 95, 95}, fillPattern = FillPattern.Solid, points = {{90, -70}, {68, -64}, {68, -76}, {90, -70}}), Text(origin = {6, 0}, extent = {{-83, 92}, {-30, 74}}, textString = "setPoint"), Text(extent = {{70, -80}, {94, -100}}, textString = "time"), Text(extent = {{-101, 8}, {-81, -12}}, textString = "Value0")}));

end SetPoint;
