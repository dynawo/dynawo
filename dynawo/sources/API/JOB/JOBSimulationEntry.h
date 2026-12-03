//
// Copyright (c) 2015-2019, RTE (http://www.rte-france.com)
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
 * @file JOBSimulationEntry.h
 * @brief Simulation entries description : interface file
 *
 */

#ifndef API_JOB_JOBSIMULATIONENTRY_H_
#define API_JOB_JOBSIMULATIONENTRY_H_

#include <string>
#include <vector>

#include "DYNEnumUtils.h"

namespace job {

/**
 * @class SimulationEntry
 * @brief Simulation entries container class
 */
class SimulationEntry {
 public:
  /**
   * @brief Default constructor
   */
  SimulationEntry();

  /**
   * @brief Start time setter
   * @param startTime : Start time for the job
   */
  void setStartTime(double startTime);

  /**
   * @brief Start time getter
   * @return Start time for the job
   */
  double getStartTime() const;

  /**
   * @brief Stop time setter
   * @param stopTime : Stop time for the job
   */
  void setStopTime(double stopTime);

  /**
   * @brief Stop time getter
   * @return Stop time for the job
   */
  double getStopTime() const;

  /**
   * @brief add a criteria file path to the job
   * @param criteriaFile criteria file path to add
   */
  void addCriteriaFile(const std::string& criteriaFile);

  /**
   * @brief set a unique criteria file path for the job (other are removed)
   * @param criteriaFile criteria file path to set
   */
  void setCriteriaFile(const std::string& criteriaFile);

  /**
   * @brief list of criteria files
   * @return list of criteria files
   */
  const std::vector<std::string>& getCriteriaFiles() const;

  /**
   * @brief criteria step setter
   * @param criteriaStep : number of iterations between 2 criteria check
   */
  void setCriteriaStep(int criteriaStep);

  /**
   * @brief criteria step getter
   * @return number of iterations between 2 criteria check
   */
  int getCriteriaStep() const;

  /**
   * @brief precision setter
   * @param precision : double precision for the job
   */
  void setPrecision(double precision);

  /**
   * @brief precision getter
   * @return precision for the job
   */
  double getPrecision() const;

  /**
   * @brief Retrieves the simulation timeout, or the default value if not set
   * @returns the simulation timeout
   */
  double getTimeout() const {
    return timeout_;
  }

  /**
   * @brief timeout setter
   * @param timeout the timeout of the simulation
   */
  void setTimeout(double timeout) {
    timeout_ = timeout;
  }

  /**
   * @brief Retrieves the method used to compute the jacobian of the modelica models
   * @returns the jacobian type (adept by default)
   */
  DYN::jacobianType_t getJacobianType() const {
    return jacobianType_;
  }

  /**
   * @brief jacobian type setter
   * @param jacobianType method used to compute the jacobian of the modelica models
   */
  void setJacobianType(const DYN::jacobianType_t jacobianType) {
    jacobianType_ = jacobianType;
  }

 private:
  double startTime_;                        ///< Start time of the simulation
  double stopTime_;                         ///< Stop time of the simulation
  std::vector<std::string> criteriaFiles_;  ///< List of criteria files path
  int criteriaStep_;                        ///< criteria verification time step
  double precision_;                        ///< precision of the simulation
  double timeout_;                          ///< simulation timeout
  DYN::jacobianType_t jacobianType_;        ///< method used to compute the jacobian of the modelica models
};

}  // namespace job

#endif  // API_JOB_JOBSIMULATIONENTRY_H_
