//
// Copyright (c) 2026, RTE (http://www.rte-france.com)
// See AUTHORS.txt
// All rights reserved.
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, you can obtain one at http://mozilla.org/MPL/2.0/.
// SPDX-License-Identifier: MPL-2.0
//
// This file is part of Dynawo, an hybrid C++/Modelica open source suite
// of simulation tools for power systems.
//

/**
 * @file  MATSparseMatrixConversion.cpp
 *
 * @brief Conversion of the dynawo sparse matrices into matrices to export : implementation file
 *
 */

#include "MATSparseMatrixConversion.h"

#include <vector>

#include "DYNSparseMatrix.h"

namespace matrix {

Matrix
fromSparseMatrix(const DYN::SparseMatrix& sparseMatrix) {
  const unsigned int nbColumns = sparseMatrix.nbCol();
  if (nbColumns == 0)  // the arrays of a sparse matrix without column may not be allocated
    return Matrix(sparseMatrix.nbRow(), 0, Matrix::Storage::BY_COLUMNS, {0}, {}, {});

  // the structural terms of the solver matrices may be zero (symbolic jacobian): they are not exported, so that the
  // exported matrix does not depend on the way the jacobian is computed
  // (the arrays of the sparse matrix are allocated by blocks, only the first values are meaningful)
  std::vector<unsigned int> columnStarts(1, 0);
  std::vector<unsigned int> rows;
  std::vector<double> values;
  for (unsigned int col = 0; col < nbColumns; ++col) {
    for (unsigned int k = sparseMatrix.Ap_[col]; k < sparseMatrix.Ap_[col + 1]; ++k) {
      if (sparseMatrix.Ax_[k] != 0.) {
        rows.push_back(sparseMatrix.Ai_[k]);
        values.push_back(sparseMatrix.Ax_[k]);
      }
    }
    columnStarts.push_back(static_cast<unsigned int>(rows.size()));
  }
  return Matrix(sparseMatrix.nbRow(), nbColumns, Matrix::Storage::BY_COLUMNS, columnStarts, rows, values);
}

}  // namespace matrix
