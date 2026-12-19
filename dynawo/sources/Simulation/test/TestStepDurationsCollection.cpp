//
// Copyright (c) 2026, RTE (http://www.rte-france.com)
// See AUTHORS.txt
// All rights reserved.
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, you can obtain one at http://mozilla.org/MPL/2.0/.
// SPDX-License-Identifier: MPL-2.0
//
// This file is part of Dynawo, an hybrid C++/Modelica open source time domain
// simulation tool for power systems.
//

/**
 * @file Simulation/test/TestStepDurationsCollection.cpp
 * @brief Unit tests for StepDurationsCollection
 *
 */

#include <chrono>
#include <sstream>
#include <thread>

#include "gtest_dynawo.h"
#include "DYNCommon.h"
#include "DYNStepDurationsCollection.h"

namespace DYN {

TEST(SimulationCommonTest, testStepDurationsEmpty) {
  StepDurationsCollection collection;
  ASSERT_TRUE(collection.empty());
  ASSERT_EQ(collection.size(), 0u);

  std::stringstream stream;
  collection.exportToStream(stream);
  ASSERT_EQ(stream.str(), "simulation_time,computation_time_ms,accumulated_computation_time_s\n");
}

TEST(SimulationCommonTest, testStepDurationsExport) {
  StepDurationsCollection collection;
  collection.addStep(0.01, 12.3456, 0.0123456);
  collection.addStep(0.02, 1000., 1.0126);
  ASSERT_FALSE(collection.empty());
  ASSERT_EQ(collection.size(), 2u);
  ASSERT_DOUBLE_EQUALS_DYNAWO(collection.getSteps()[1].simulationTime, 0.02);
  ASSERT_DOUBLE_EQUALS_DYNAWO(collection.getSteps()[1].durationMs, 1000.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(collection.getSteps()[1].elapsedS, 1.0126);

  std::stringstream stream;
  stream << 1.5 << ";";
  collection.exportToStream(stream);
  stream << 1.5;
  ASSERT_EQ(stream.str(),
            "1.5;simulation_time,computation_time_ms,accumulated_computation_time_s\n"
            "0.010000,12.346,0.012\n"
            "0.020000,1000.000,1.013\n"
            "1.5");
}

TEST(SimulationCommonTest, testStepDurationsClock) {
  StepDurationsCollection collection;
  collection.start();
  for (int i = 1; i <= 3; ++i) {
    collection.beginStep();
    std::this_thread::sleep_for(std::chrono::microseconds(200));
    collection.endStep(0.01 * i);
  }
  ASSERT_EQ(collection.size(), 3u);

  double previousElapsedS = 0.;
  double sumDurationsMs = 0.;
  for (const StepDurationsCollection::StepDuration& step : collection.getSteps()) {
    ASSERT_GE(step.durationMs, 0.);
    ASSERT_GE(step.elapsedS, previousElapsedS);
    previousElapsedS = step.elapsedS;
    sumDurationsMs += step.durationMs;
  }
  ASSERT_DOUBLE_EQUALS_DYNAWO(collection.getSteps()[2].simulationTime, 0.03);
  // The sum of the step durations does not exceed the elapsed time, up to the truncation of each value to the microsecond
  ASSERT_GE(previousElapsedS * 1000. + 0.003, sumDurationsMs);
}

}  // namespace DYN
