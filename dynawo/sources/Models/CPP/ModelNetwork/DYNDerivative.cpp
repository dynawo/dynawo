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
 * @file  DYNDerivative.cpp
 *
 * @brief
 *
 */
#include "DYNMacrosMessage.h"

#include "DYNDerivative.h"

using std::map;

namespace DYN {

Derivatives::Derivatives() {
  values_.reserve(50);
  indices_.reserve(50);
  structural_.reserve(50);
}

void
Derivatives::reset() {
  for (unsigned int i = 0; i < values_.size(); ++i) {
    values_[i] = 0.;
    structural_[i] = 0;
  }
}

void
Derivatives::addValue(const int numVar, const double value, const bool structural) {
  auto it = std::find(indices_.begin(), indices_.end(), numVar);
  if (it == indices_.end()) {
    indices_.push_back(numVar);
    values_.push_back(value);
    structural_.push_back(structural);
  } else {
    auto index = it - indices_.begin();
    values_[index] += value;
    structural_[index] = structural_[index] || structural;
  }
}

void
BusDerivatives::reset() {
  irDerivatives_.reset();
  iiDerivatives_.reset();
}

void
BusDerivatives::addDerivative(typeDerivative_t type, const int numVar, const double value, const bool structural) {
  switch (type) {
    case IR_DERIVATIVE:
      irDerivatives_.addValue(numVar, value, structural);
      break;
    case II_DERIVATIVE:
      iiDerivatives_.addValue(numVar, value, structural);
      break;
    default:
      throw DYNError(Error::MODELER, InvalidDerivativeType, type);
  }
}

const std::vector<double>&
BusDerivatives::getValues(typeDerivative_t type) const {
  if (type == IR_DERIVATIVE)
    return irDerivatives_.getValues();
  else if (type == II_DERIVATIVE)
    return iiDerivatives_.getValues();
  throw DYNError(Error::MODELER, InvalidDerivativeType, type);
}

const std::vector<int>&
BusDerivatives::getIndices(typeDerivative_t type) const {
  if (type == IR_DERIVATIVE)
    return irDerivatives_.getIndices();
  else if (type == II_DERIVATIVE)
    return iiDerivatives_.getIndices();
  throw DYNError(Error::MODELER, InvalidDerivativeType, type);
}

const std::vector<char>&
BusDerivatives::getStructural(typeDerivative_t type) const {
  if (type == IR_DERIVATIVE)
    return irDerivatives_.getStructural();
  else if (type == II_DERIVATIVE)
    return iiDerivatives_.getStructural();
  throw DYNError(Error::MODELER, InvalidDerivativeType, type);
}

Derivatives& BusDerivatives::getDerivatives(typeDerivative_t type) {
  switch (type) {
    case IR_DERIVATIVE:
      return irDerivatives_;
    case II_DERIVATIVE:
      return iiDerivatives_;
    default:
      throw DYNError(Error::MODELER, InvalidDerivativeType, type);
  }
}

}  // namespace DYN
