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
 * @file  DYNStepDurationsCollection.cpp
 *
 * @brief Step durations collection implementation
 */

#include "DYNStepDurationsCollection.h"

#include <iomanip>

namespace DYN {

void
StepDurationsCollection::start() {
  loopStart_ = std::chrono::steady_clock::now();
}

void
StepDurationsCollection::beginStep() {
  stepStart_ = std::chrono::steady_clock::now();
}

void
StepDurationsCollection::endStep(const double simulationTime) {
  const std::chrono::steady_clock::time_point stepEnd = std::chrono::steady_clock::now();
  const auto stepDuration = std::chrono::duration_cast<std::chrono::microseconds>(stepEnd - stepStart_);
  const auto elapsed = std::chrono::duration_cast<std::chrono::microseconds>(stepEnd - loopStart_);
  addStep(simulationTime, stepDuration.count() / 1000., elapsed.count() / 1000000.);
}

void
StepDurationsCollection::addStep(const double simulationTime, const double durationMs, const double elapsedS) {
  steps_.push_back(StepDuration{simulationTime, durationMs, elapsedS});
}

void
StepDurationsCollection::exportToStream(std::ostream& stream) const {
  stream << "simulation_time,computation_time_ms,accumulated_computation_time_s" << std::endl;
  const std::ios_base::fmtflags flags = stream.flags();
  const std::streamsize precision = stream.precision();
  stream << std::fixed;
  for (const StepDuration& step : steps_) {
    stream << std::setprecision(6) << step.simulationTime << ","
           << std::setprecision(3) << step.durationMs << ","
           << step.elapsedS << std::endl;
  }
  stream.flags(flags);
  stream.precision(precision);
}

}  // namespace DYN
