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
 * @file  DYNStepDurationsCollection.h
 *
 * @brief Step durations collection header: wall-clock duration of each time step of the simulation loop
 */

#ifndef SIMULATION_DYNSTEPDURATIONSCOLLECTION_H_
#define SIMULATION_DYNSTEPDURATIONSCOLLECTION_H_

#include <chrono>
#include <ostream>
#include <vector>

namespace DYN {

/**
 * @brief StepDurationsCollection class
 *
 * Records, for each step delimited by beginStep and endStep, the simulation time reached, the wall-clock
 * duration of the step and the wall-clock time since the start of the loop, and writes them as CSV.
 */
class StepDurationsCollection {
 public:
  /**
   * @brief one recorded time step
   */
  struct StepDuration {
    double simulationTime;  ///< simulation time reached at the end of the step (s)
    double durationMs;  ///< wall-clock duration of the step (ms)
    double elapsedS;  ///< wall-clock time from the start of the loop to the end of the step (s)
  };

  /**
   * @brief set the start of the simulation loop, origin of the elapsed time
   */
  void start();

  /**
   * @brief set the start of the current time step
   */
  void beginStep();

  /**
   * @brief record the current time step, from the last call to beginStep to now
   * @param simulationTime simulation time reached at the end of the step (s)
   */
  void endStep(double simulationTime);

  /**
   * @brief record a time step with given values
   * @param simulationTime simulation time reached at the end of the step (s)
   * @param durationMs wall-clock duration of the step (ms)
   * @param elapsedS wall-clock time from the start of the loop to the end of the step (s)
   */
  void addStep(double simulationTime, double durationMs, double elapsedS);

  /**
   * @brief get the recorded time steps, in the order of recording
   * @return the recorded time steps
   */
  const std::vector<StepDuration>& getSteps() const {
    return steps_;
  }

  /**
   * @brief get the number of recorded time steps
   * @return the number of recorded time steps
   */
  size_t size() const {
    return steps_.size();
  }

  /**
   * @brief whether no time step is recorded
   * @return @b true if no time step is recorded
   */
  bool empty() const {
    return steps_.empty();
  }

  /**
   * @brief write the recorded time steps as CSV
   *
   * Header line simulation_time,computation_time_ms,accumulated_computation_time_s, then one line per
   * time step: simulation time with 6 decimals, step duration and elapsed time with 3 decimals.
   *
   * @param stream stream to write to
   */
  void exportToStream(std::ostream& stream) const;

 private:
  std::chrono::steady_clock::time_point loopStart_;  ///< start of the simulation loop
  std::chrono::steady_clock::time_point stepStart_;  ///< start of the current time step
  std::vector<StepDuration> steps_;  ///< recorded time steps
};

}  // namespace DYN

#endif  // SIMULATION_DYNSTEPDURATIONSCOLLECTION_H_
