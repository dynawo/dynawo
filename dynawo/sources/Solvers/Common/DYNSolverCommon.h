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
 * @file  DYNSolverCommon.h
 *
 * @brief Common utility function header
 *
 */
#ifndef SOLVERS_COMMON_DYNSOLVERCOMMON_H_
#define SOLVERS_COMMON_DYNSOLVERCOMMON_H_

#include <sundials/sundials_linearsolver.h>
#include <sunmatrix/sunmatrix_band.h>
#include <sunmatrix/sunmatrix_sparse.h>
#include <cmath>
#include <vector>

namespace DYN {
class SparseMatrix;
class Model;

/**
 * @brief Saved structure of a sparse matrix, used to detect a structure change and force a new symbolic factorization
 */
struct MatrixStructure {
  std::vector<sunindextype> colPtrs;  ///< for each column, first non-null element index (Ap)
  std::vector<sunindextype> rowVals;  ///< row index for each non-null element (Ai)
};

/**
 * @brief SolverCommon static class
 */
class SolverCommon {
 public:
  /**
  * @brief Copy one sparse matrix to the KINSOL structure
  *
  * @param smj Sparse matrix to copy to the KINSOL structure
  * @param sundialsMatrix KINSOL structure where to copy the matrix
  * @param lastStructure structure of the previous matrix
  *
  * @return @b true if the matrix structure has changed, @b false else
  */
  static bool copySparseToKINSOL(SparseMatrix& smj, SUNMatrix& sundialsMatrix, const MatrixStructure& lastStructure);

  /**
  * @brief Check if a sparse matrix has the same structure (number of non-null elements, Ap and Ai) as a saved one
  *
  * @param smj Sparse matrix to check
  * @param structure saved structure to compare with
  *
  * @return @b true if the structures are identical, @b false else
  */
  static bool hasSameStructure(const SparseMatrix& smj, const MatrixStructure& structure);

  /**
  * @brief Save the structure (Ap and Ai) of a sparse matrix
  *
  * @param smj Sparse matrix whose structure is saved
  * @param structure where to save the structure
  */
  static void saveStructure(const SparseMatrix& smj, MatrixStructure& structure);

  /**
  * @brief Copy underlying vectors of SparseMatrix to SUNMatrix
  *
  * @param smj Sparse matrix to copy to the KINSOL structure
  * @param sundialsMatrix KINSOL structure where to copy the matrix
  *
  */
  static void copySparseMatrixToSUNMatrix(SparseMatrix& smj, SUNMatrix& sundialsMatrix);

  /**
  * @brief Allocate SUNMatrix underlying structure
  *
  * @param smj Sparse matrix giving the number of columns and of non-null elements to allocate
  * @param sundialsMatrix KINSOL matrix
  *
  */
  static void allocateSUNMatrix(SparseMatrix& smj, SUNMatrix& sundialsMatrix);

  /**
  * @brief Free SUNMatrix underlying structure
  *
  * @param sundialsMatrix KINSOL matrix
  *
  */
  static void freeSUNMatrix(SUNMatrix& sundialsMatrix);

  /**
   *
   * @brief propagate the matrix structure change to KINSOL structure
   *
   * @param smj Sparse matrix to copy to the KINSOL structure
   * @param sundialsMatrix KINSOL structure where to copy the matrix
   * @param lastStructure structure of the previous matrix, updated if the structure changed
   * @param LS linear solver pointer
   * @param log @b true if a log should be added if a complete re-initialization is done
   */
  static void propagateMatrixStructureChangeToKINSOL(SparseMatrix& smj, SUNMatrix& sundialsMatrix,
      MatrixStructure& lastStructure, SUNLinearSolver& LS, bool log);

  /**
   * @brief Print the largest residuals errors
   *
   * @param fErr vector containing a pair with the residual function value and the global index of the residual function
   * @param model model currently simulated
   * @param nbErrors maximum number of errors to be displayed
   */
  static void printLargestErrors(std::vector<std::pair<double, size_t> >& fErr, const Model& model, int nbErrors);

  /**
   * @brief Compute the weighted infinity norm of a vector
   *
   * @param vec vector which norm is to be computed
   * @param weights vector of weights to compute the norm
   *
   * @return value of the weighted infinity-norm of the vector
   *
   */
  static double weightedInfinityNorm(const std::vector<double>& vec, const std::vector<double>& weights);

  /**
   * @brief Compute the weighted l2 norm of a vector
   *
   * @param vec vector which norm is to be computed
   * @param weights vector of weights to compute the norm
   *
   * @return value of the weighted l2 norm of the vector
   *
   */
  static double weightedL2Norm(const std::vector<double>& vec, const std::vector<double>& weights);

  /**
   * @brief Compute the weighted infinity norm of a sub vector
   *
   * @param vec vector which norm is to be computed
   * @param vec_index indices of sub vector to compute norm
   * @param weights vector of weights to compute the norm, must have the same size as vec_index
   *
   * @return value of the weighted infinity-norm of the sub vector
   *
   */
  static double weightedInfinityNorm(const std::vector<double>& vec, const std::vector<int>& vec_index, const std::vector<double>& weights);

  /**
   * @brief Compute the weighted l2 norm of a sub vector
   *
   * @param vec vector which norm is to be computed
   * @param vec_index indices of sub vector to compute norm
   * @param weights vector of weights to compute the norm, must have the same size as vec_index
   *
   * @return value of the weighted l2 norm of the sub vector
   *
   */
  static double weightedL2Norm(const std::vector<double>& vec, const std::vector<int>& vec_index, const std::vector<double>& weights);
};

}  // end of namespace DYN

#endif  // SOLVERS_COMMON_DYNSOLVERCOMMON_H_
