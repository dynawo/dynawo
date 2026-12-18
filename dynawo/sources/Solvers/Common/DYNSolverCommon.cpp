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
#include <algorithm>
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

bool
SolverCommon::copySparseToKINSOL(SparseMatrix& smj, SUNMatrix& sundialsMatrix, const MatrixStructure& lastStructure) {
  bool matrixStructChange = false;
  if (SM_NNZ_S(sundialsMatrix) < smj.nbElem()) {
    freeSUNMatrix(sundialsMatrix);
    allocateSUNMatrix(smj, sundialsMatrix);
    matrixStructChange = true;
  }

  copySparseMatrixToSUNMatrix(smj, sundialsMatrix);

  if (!hasSameStructure(smj, lastStructure)) {
    matrixStructChange = true;
  }

  return matrixStructChange;
}

bool
SolverCommon::hasSameStructure(const SparseMatrix& smj, const MatrixStructure& structure) {
  // Ap_ and Ai_ are allocated by blocks: only the first nbCol + 1 (resp. nbElem) values are meaningful
  const std::size_t nbColPtrs = static_cast<std::size_t>(smj.nbCol() + 1);
  const std::size_t nbNonZeros = static_cast<std::size_t>(smj.nbElem());
  if (structure.colPtrs.size() != nbColPtrs || structure.rowVals.size() != nbNonZeros)
    return false;

  const auto& ap = smj.getAp();
  const auto& ai = smj.getAi();
  return std::equal(structure.colPtrs.begin(), structure.colPtrs.end(), ap.begin())
      && std::equal(structure.rowVals.begin(), structure.rowVals.end(), ai.begin());
}

void
SolverCommon::saveStructure(const SparseMatrix& smj, MatrixStructure& structure) {
  const int nbColPtrs = smj.nbCol() + 1;
  const int nbNonZeros = smj.nbElem();
  const auto& ap = smj.getAp();
  const auto& ai = smj.getAi();
  structure.colPtrs.assign(ap.begin(), ap.begin() + nbColPtrs);  //!!! implicit conversion from unsigned to sunindextype
  structure.rowVals.assign(ai.begin(), ai.begin() + nbNonZeros);  //!!! implicit conversion from unsigned to sunindextype
}

void
SolverCommon::copySparseMatrixToSUNMatrix(SparseMatrix& smj, SUNMatrix& sundialsMatrix) {
  SM_NNZ_S(sundialsMatrix) = smj.nbElem();
  auto size = smj.nbCol();
  const auto& ap = smj.getAp();
  const auto& ai = smj.getAi();
  const auto& ax = smj.getAx();
  for (unsigned i = 0, iEnd = size + 1; i < iEnd; ++i) {
    SM_INDEXPTRS_S(sundialsMatrix)[i] = ap[i];  //!!! implicit conversion from unsigned to sunindextype
  }
  for (unsigned i = 0, iEnd = smj.nbElem(); i < iEnd; ++i) {
    SM_INDEXVALS_S(sundialsMatrix)[i] = ai[i];  //!!! implicit conversion from int to sunindextype
    SM_DATA_S(sundialsMatrix)[i] = ax[i];  //!!! implicit conversion from double to realtype
  }
}

void SolverCommon::allocateSUNMatrix(SparseMatrix& smj, SUNMatrix& sundialsMatrix) {
  auto size = smj.nbCol();
  SM_NNZ_S(sundialsMatrix) = smj.nbElem();
  SM_INDEXPTRS_S(sundialsMatrix) = reinterpret_cast<sunindextype*> (malloc((size + 1) * sizeof (sunindextype)));
  SM_INDEXVALS_S(sundialsMatrix) = reinterpret_cast<sunindextype*> (malloc(SM_NNZ_S(sundialsMatrix) * sizeof (sunindextype)));
  SM_DATA_S(sundialsMatrix) = reinterpret_cast<realtype*> (malloc(SM_NNZ_S(sundialsMatrix) * sizeof (realtype)));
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

void SolverCommon::propagateMatrixStructureChangeToKINSOL(SparseMatrix& smj, SUNMatrix& sundialsMatrix, MatrixStructure& lastStructure,
                                                          SUNLinearSolver& LS, bool log) {
  bool matrixStructChange = copySparseToKINSOL(smj, sundialsMatrix, lastStructure);

  if (matrixStructChange) {
    SUNLinSol_KLUReInit(LS, sundialsMatrix, SM_NNZ_S(sundialsMatrix), 2);  // reinit symbolic factorisation
    saveStructure(smj, lastStructure);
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
