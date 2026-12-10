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
 * @file  DYNSolverCommon.cpp
 *
 * @brief Common utility method shared between all solvers
 *
 */
#include <string>
#include <cmath>
#include <sunmatrix/sunmatrix_sparse.h>
#include <sunlinsol/sunlinsol_klu.h>

#include "DYNMacrosMessage.h"
#include "DYNModel.h"
#include "DYNSolverCommon.h"
#include "DYNSparseMatrix.h"
#include "DYNTrace.h"

namespace DYN {

/**
 * @brief check whether a matrix has the structure saved by saveMatrixStructure
 *
 * The saved structure is the number of terms, the column pointers and the row indexes of the terms:
 * comparing only the row indexes would miss a term moving from one column to the next one or a decrease of the number of terms.
 *
 * @param smj matrix to check
 * @param lastStructure saved structure
 * @return @b true if the structure is the same
 */
static bool
hasSameMatrixStructure(const SparseMatrix& smj, const std::vector<sunindextype>& lastStructure) {
  const std::size_t nbColumnPointers = static_cast<std::size_t>(smj.nbCol()) + 1;
  const std::size_t nbTerms = static_cast<std::size_t>(smj.nbElem());
  if (lastStructure.size() != 1 + nbColumnPointers + nbTerms || lastStructure[0] != static_cast<sunindextype>(nbTerms))
    return false;
  const std::vector<int64_t>& Ap = smj.getAp();
  const std::vector<int64_t>& Ai = smj.getAi();
  return std::equal(Ap.begin(), Ap.begin() + nbColumnPointers, lastStructure.begin() + 1) &&
      std::equal(Ai.begin(), Ai.begin() + nbTerms, lastStructure.begin() + 1 + nbColumnPointers);
}

/**
 * @brief save the structure of a matrix: number of terms, column pointers and row indexes of the terms
 *
 * @param smj matrix
 * @param lastStructure saved structure
 */
static void
saveMatrixStructure(const SparseMatrix& smj, std::vector<sunindextype>& lastStructure) {
  const std::size_t nbColumnPointers = static_cast<std::size_t>(smj.nbCol()) + 1;
  const std::size_t nbTerms = static_cast<std::size_t>(smj.nbElem());
  lastStructure.clear();
  lastStructure.reserve(1 + nbColumnPointers + nbTerms);
  lastStructure.push_back(static_cast<sunindextype>(nbTerms));
  lastStructure.insert(lastStructure.end(), smj.getAp().begin(), smj.getAp().begin() + nbColumnPointers);
  lastStructure.insert(lastStructure.end(), smj.getAi().begin(), smj.getAi().begin() + nbTerms);
}

bool
SolverCommon::copySparseToKINSOL(SparseMatrix& smj, SUNMatrix& sundialsMatrix, const std::vector<sunindextype>& lastRowVals) {
  copySparseMatrixToSUNMatrix(smj, sundialsMatrix);
  return !hasSameMatrixStructure(smj, lastRowVals);
}

void
SolverCommon::copySparseMatrixToSUNMatrix(SparseMatrix& smj, SUNMatrix& sundialsMatrix) {
  SM_NNZ_S(sundialsMatrix) = smj.nbElem();
  SM_INDEXPTRS_S(sundialsMatrix) = &(smj.getNonCstAp())[0];
  SM_INDEXVALS_S(sundialsMatrix) = &(smj.getNonCstAi())[0];
  SM_DATA_S(sundialsMatrix) = &(smj.getNonCstAx())[0];
}

void
SolverCommon::cleanSUNMatrix(SUNMatrix& sundialsMatrix) {
  if (SM_INDEXPTRS_S(sundialsMatrix) != NULL) {
    SM_INDEXPTRS_S(sundialsMatrix) = NULL;
    SM_CONTENT_S(sundialsMatrix)->colptrs = NULL;
    SM_CONTENT_S(sundialsMatrix)->rowptrs = NULL;
  }
  if (SM_INDEXVALS_S(sundialsMatrix) != NULL) {
    SM_INDEXVALS_S(sundialsMatrix) = NULL;
    SM_CONTENT_S(sundialsMatrix)->rowvals = NULL;
    SM_CONTENT_S(sundialsMatrix)->colvals = NULL;
  }
  if (SM_DATA_S(sundialsMatrix) != NULL) {
    SM_DATA_S(sundialsMatrix) = NULL;
  }
}

void
SolverCommon::freeSUNMatrix(SUNMatrix& sundialsMatrix) {
  if (SM_INDEXPTRS_S(sundialsMatrix) != NULL) {
    free(SM_INDEXPTRS_S(sundialsMatrix));
    SM_INDEXPTRS_S(sundialsMatrix) = NULL;
  }
  if (SM_INDEXVALS_S(sundialsMatrix) != NULL) {
    free(SM_INDEXVALS_S(sundialsMatrix));
    SM_INDEXVALS_S(sundialsMatrix) = NULL;
  }
  if (SM_DATA_S(sundialsMatrix) != NULL) {
    free(SM_DATA_S(sundialsMatrix));
    SM_DATA_S(sundialsMatrix) = NULL;
  }
}

void SolverCommon::propagateMatrixStructureChangeToKINSOL(SparseMatrix& smj, SUNMatrix& sundialsMatrix, std::vector<sunindextype>& lastRowVals,
                                                          SUNLinearSolver& LS, bool log) {
  bool matrixStructChange = copySparseToKINSOL(smj, sundialsMatrix, lastRowVals);

  if (matrixStructChange) {
    SUNLinSol_KLUReInit(LS, sundialsMatrix, SM_NNZ_S(sundialsMatrix), 2);  // reinit symbolic factorisation
    saveMatrixStructure(smj, lastRowVals);
    if (log)
      Trace::debug() << DYNLog(MatrixStructureChange) << Trace::endline;
  }
}

void
SolverCommon::printLargestErrors(std::vector<std::pair<double, size_t> >& fErr, const Model& model,
                   int nbErr) {
  std::sort(fErr.begin(), fErr.end(), mapcompabs());

  size_t size = nbErr;
  if (fErr.size() < size)
    size = fErr.size();
  for (size_t i = 0; i < size; ++i) {
    std::string subModelName("");
    int subModelIndexF = 0;
    std::string fEquation("");
    std::pair<double, size_t> currentErr = fErr[i];
    model.getFInfos(static_cast<int>(currentErr.second), subModelName, subModelIndexF, fEquation);

    Trace::debug() << DYNLog(KinErrorValue, currentErr.second, currentErr.first,
                             subModelName, subModelIndexF, fEquation) << Trace::endline;
  }
}

double SolverCommon::weightedInfinityNorm(const std::vector<double>& vec, const std::vector<double>& weights) {
  assert(vec.size() == weights.size() && "Vectors must have same length.");
  double norm = 0.;
  double product = 0.;
  for (unsigned int i = 0; i < vec.size(); ++i) {
    product = std::fabs(vec[i] * weights[i]);
    if (product > norm) {
      norm = product;
    }
  }
  return norm;
}

double SolverCommon::weightedL2Norm(const std::vector<double>& vec, const std::vector<double>& weights) {
  assert(vec.size() == weights.size() && "Vectors must have same length.");
  double squared_norm = 0.;
  for (unsigned int i = 0; i < vec.size(); ++i) {
    squared_norm += (vec[i] * weights[i]) * (vec[i] * weights[i]);
  }
  return std::sqrt(squared_norm);
}

double SolverCommon::weightedInfinityNorm(const std::vector<double>& vec, const std::vector<int>& vec_index, const std::vector<double>& weights) {
  assert(vec_index.size() == weights.size() && "Weights and indices must have same length.");
  double norm = 0.;
  double product = 0.;
  for (unsigned int i = 0; i < vec_index.size(); ++i) {
    product = std::fabs(vec[vec_index[i]] * weights[i]);
    if (product > norm) {
      norm = product;
    }
  }
  return norm;
}

double SolverCommon::weightedL2Norm(const std::vector<double>& vec, const std::vector<int>& vec_index, const std::vector<double>& weights) {
  assert(vec_index.size() == weights.size() && "Weights and indices must have same length.");
  double squared_norm = 0.;
  for (unsigned int i = 0; i < vec_index.size(); ++i) {
    squared_norm += (vec[vec_index[i]] * weights[i]) * (vec[vec_index[i]] * weights[i]);
  }
  return std::sqrt(squared_norm);
}

}  // namespace DYN
