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
 * @file  DYNSolverIDA.cpp
 *
 * @brief Solver implementation based on sundials/IDA solver
 */

#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <vector>
#include <cstring>
#include <cstdlib>
#include <algorithm>

#include <ida/ida.h>
#include <nvector/nvector_serial.h>
#include <sundials/sundials_types.h>
#include <sunmatrix/sunmatrix_sparse.h>
#include <sunlinsol/sunlinsol_klu.h>

#include "PARParametersSet.h"
#include "PARParameter.h"

#include "DYNModel.h"
#include "DYNMacrosMessage.h"
#include "DYNSparseMatrix.h"
#include "DYNSolverIDA.h"
#include "DYNSolverKINAlgRestoration.h"
#include "DYNTrace.h"
#include "DYNTimer.h"
#include "DYNSolverCommon.h"

using std::make_pair;
using std::setw;
using std::string;
using std::stringstream;
using std::vector;

using parameters::ParametersSet;

/**
 * @brief SolverIDAFactory getter
 * @return A pointer to a new instance of SolverIDAFactory
 */
extern "C" DYN::SolverFactory * getFactory() {
  return (new DYN::SolverIDAFactory());
}

/**
 * @brief SolverIDAFactory destroy method
 */
extern "C" void deleteFactory(DYN::SolverFactory* factory) {
  delete factory;
}

/**
 * @brief SolverIDA getter
 * @return A pointer to a new instance of SolverIDA
 */
extern "C" DYN::Solver* DYN::SolverIDAFactory::create() const {
  DYN::Solver* solver(new DYN::SolverIDA());
  return solver;
}

/**
 * @brief SolverIDA destroy method
 */
extern "C" void DYN::SolverIDAFactory::destroy(DYN::Solver* solver) const {
  delete solver;
}

namespace DYN {

// BUBU TEMP(#3874): time window of the debug traces, DYN_CHECK_REL_TMIN / DYN_CHECK_REL_TMAX (default [0.99, 1.01])
static bool bubuInWindow(const double t) {
  static const double bubuTMin = std::getenv("DYN_CHECK_REL_TMIN") ? std::atof(std::getenv("DYN_CHECK_REL_TMIN")) : 0.99;
  static const double bubuTMax = std::getenv("DYN_CHECK_REL_TMAX") ? std::atof(std::getenv("DYN_CHECK_REL_TMAX")) : 1.01;
  return t >= bubuTMin && t <= bubuTMax;
}

SolverIDA::SolverIDA() :
IDAMem_(NULL),
linearSolver_(NULL),
sundialsMatrix_(NULL),
sundialsVectorYType_(NULL),
order_(0),
initStep_(0.),
minStep_(0.),
maxStep_(0.),
absAccuracy_(0.),
relAccuracy_(0.),
algebraicRestorationReinitMode_(ALWAYS),
activateTimeScaledURound_(false),
timeScaledURoundPrecision_(std::numeric_limits<double>::min()),
alternativeStrategiesOnDivergenceStage_(0),
activateAlternativeStrategiesOnDivergence_(false),
minStepSave_(0.),
timeScaledURoundPrecisionSave_(0.),
precisionSave_(0.),
minimalAcceptableStepSave_(0.),
minStepInit_(0.),
timeScaledURoundPrecisionInit_(0.),
precisionInit_(0.),
minimalAcceptableStepInit_(0.),
flagInit_(false),
nbLastTimeSimulated_(0),
lastRowVals_(NULL) {
}

void
SolverIDA::cleanIDA() {
  if (sundialsMatrix_ != NULL) {
    SUNMatDestroy(sundialsMatrix_);
    sundialsMatrix_ = NULL;
  }
  if (linearSolver_ != NULL) {
    SUNLinSolFree(linearSolver_);
    linearSolver_ = NULL;
  }
  if (IDAMem_ != NULL) {
    IDAFree(&IDAMem_);
    IDAMem_ = NULL;
  }
  if (lastRowVals_ != NULL) {
    free(lastRowVals_);
    lastRowVals_ = NULL;
  }
  if (sundialsVectorYType_ != NULL) {
    N_VDestroy_Serial(sundialsVectorYType_);
    sundialsVectorYType_ = NULL;
  }
}

SolverIDA::~SolverIDA() {
  cleanIDA();
}

void
SolverIDA::defineSpecificParameters() {
  constexpr bool mandatory = true;  // name of the parameter indicates its purpose not its value
  constexpr bool optional = false;  // name of the parameter indicates its purpose not its value
  // Time-domain part parameters
  parameters_.insert(make_pair("order", ParameterSolver("order", VAR_TYPE_INT, mandatory)));
  parameters_.insert(make_pair("initStep", ParameterSolver("initStep", VAR_TYPE_DOUBLE, mandatory)));
  parameters_.insert(make_pair("minStep", ParameterSolver("minStep", VAR_TYPE_DOUBLE, mandatory)));
  parameters_.insert(make_pair("maxStep", ParameterSolver("maxStep", VAR_TYPE_DOUBLE, mandatory)));
  parameters_.insert(make_pair("absAccuracy", ParameterSolver("absAccuracy", VAR_TYPE_DOUBLE, mandatory)));
  parameters_.insert(make_pair("relAccuracy", ParameterSolver("relAccuracy", VAR_TYPE_DOUBLE, mandatory)));
  parameters_.insert(make_pair("AlgebraicRestorationReinitMode",
      ParameterSolver("AlgebraicRestorationReinitMode", VAR_TYPE_STRING, optional)));
  parameters_.insert(make_pair("activateAlternativeStrategiesOnDivergence",
    ParameterSolver("activateAlternativeStrategiesOnDivergence", VAR_TYPE_BOOL, optional)));
  parameters_.insert(make_pair("activateTimeScaledURound", ParameterSolver("activateTimeScaledURound", VAR_TYPE_BOOL, optional)));
  parameters_.insert(make_pair("timeScaledURoundPrecision", ParameterSolver("timeScaledURoundPrecision", VAR_TYPE_DOUBLE, optional)));
}

void
SolverIDA::setSolverSpecificParameters() {
  order_ = findParameter("order").getValue<int>();
  initStep_ = findParameter("initStep").getValue<double>();
  minStep_ = findParameter("minStep").getValue<double>();
  maxStep_ = findParameter("maxStep").getValue<double>();
  absAccuracy_ = findParameter("absAccuracy").getValue<double>();
  relAccuracy_ = findParameter("relAccuracy").getValue<double>();
  const ParameterSolver& algebraicRestorationReinitMode = findParameter("AlgebraicRestorationReinitMode");
  if (algebraicRestorationReinitMode.hasValue()) {
    const std::string& value = algebraicRestorationReinitMode.getValue<std::string>();
    if (value == "ALWAYS")
      algebraicRestorationReinitMode_ = ALWAYS;
    else if (value == "ONLY_ON_ALGEBRAIC_RESTORATION")
      algebraicRestorationReinitMode_ = ONLY_ON_ALGEBRAIC_RESTORATION;
    else
      Trace::warn() << DYNLog(IncoherentParamAlgebraicRestorationReinitMode, value) << Trace::endline;
  }
  const ParameterSolver& activateTimeScaledURound = findParameter("activateTimeScaledURound");
  if (activateTimeScaledURound.hasValue())
    activateTimeScaledURound_ = activateTimeScaledURound.getValue<bool>();
  const ParameterSolver& timeScaledURoundPrecision = findParameter("timeScaledURoundPrecision");
  if (timeScaledURoundPrecision.hasValue()) {
    if (!activateTimeScaledURound_)
      Trace::warn() << DYNLog(SolverIDATimeScaledURoundPrecisionNotUsed) << Trace::endline;
    timeScaledURoundPrecision_ = timeScaledURoundPrecision.getValue<double>();
  } else {
    timeScaledURoundPrecision_ = getCurrentPrecision();
  }
  if (getCurrentPrecision() < timeScaledURoundPrecision_)
    timeScaledURoundPrecision_ = getCurrentPrecision();
  const ParameterSolver& activateAlternativeStrategiesOnDivergence = findParameter("activateAlternativeStrategiesOnDivergence");
  if (activateAlternativeStrategiesOnDivergence.hasValue())
    activateAlternativeStrategiesOnDivergence_ = activateAlternativeStrategiesOnDivergence.getValue<bool>();
}

const std::string&
SolverIDA::solverType() const {
  static std::string solverType = "IDASolver";
  return solverType;
}

void
SolverIDA::init(const std::shared_ptr<Model>& model, const double t0, const double tEnd) {
  // test if there is continuous variable in the simulated problem.
  if (model->sizeY() == 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverIDANoContinuousVars);

  // (1) Arguments
  // -------------
  tSolve_ = t0;

  // (2) Problem sizing
  // -------------------------------
  Solver::Impl::init(t0, model);

  // (4) IDACreate
  // -------------
  // Creation of IDA solver's intern memory space
  IDAMem_ = IDACreate(sundialsContext_);
  if (IDAMem_ == NULL)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDACreate");

  // (5) IDAInit
  // -----------
  int flag = IDAInit(IDAMem_, evalF, t0, sundialsVectorY_, sundialsVectorYp_);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAInit");

  // (6) IDASVtolerances
  // -------------------
  std::vector<double> vYAcc;
  vYAcc.assign(model->sizeY(), absAccuracy_);

  N_Vector yAcc = N_VMake_Serial(model->sizeY(), &(vYAcc[0]), sundialsContext_);
  if (yAcc == NULL)
    throw DYNError(Error::SUNDIALS_ERROR, SolverCreateAcc);

  flag = IDASVtolerances(IDAMem_, relAccuracy_, yAcc);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASVtolerances");

  if (yAcc != NULL) N_VDestroy_Serial(yAcc);

  // (7) IDASet
  // ----------

  // initialization of the user's data pointer for IDAResFn
  flag = IDASetUserData(IDAMem_, this);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetUserdata");

  // the solver is given the simulation end time, or the linearization time first if it is inside the simulation
  // (IDA then ends a step exactly on it; the stop time is then updated at each step in solveStep)
  const bool stopAtLinearization = withLinearization_ && tLinearization_ > t0 && tLinearization_ < tEnd;
  flag = IDASetStopTime(IDAMem_, stopAtLinearization ? tLinearization_ : tEnd);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetStopTime");

  // minimum time step
  if (!doubleIsZero(minStep_)) {
    flag = IDASetMinStep(IDAMem_, minStep_);
    if (flag < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetMinStep");
  }

  // maximum time step
  if (!doubleIsZero(maxStep_)) {
    flag = IDASetMaxStep(IDAMem_, maxStep_);
    if (flag < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetMaxStep");
  }

  // sdebug
  flag = IDASetMaxOrd(IDAMem_, order_);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetMaxOrd");

  // no initial time
  if (!doubleIsZero(initStep_)) {
    flag = IDASetInitStep(IDAMem_, initStep_);
    if (flag < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetInitStep");
  }

  // Algebraic or differential variable indicator (vector<int>)
  sundialsVectorYType_ = N_VNew_Serial(model->sizeY(), sundialsContext_);
  if (sundialsVectorYType_ == NULL)
    throw DYNError(Error::SUNDIALS_ERROR, SolverCreateID);

  setDifferentialVariablesIndices();

  flag = IDASetId(IDAMem_, sundialsVectorYType_);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetId");

  // algebraic variables are ignored in the error computation (prefered for an order>=2 algorithm)
  flag = IDASetSuppressAlg(IDAMem_, SUNTRUE);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetSuppressAlg");

  // (8) Solver choice
  // -------------------
  sundialsMatrix_ = SUNSparseMatrix(model->sizeY(), model->sizeY(), 10., CSR_MAT, sundialsContext_);
  if (sundialsMatrix_ == NULL)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "SUNSparseMatrix");

  /* Create KLU SUNLinearSolver object */
  linearSolver_ = SUNLinSol_KLU(sundialsVectorY_, sundialsMatrix_, sundialsContext_);
  if (linearSolver_ == NULL)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "SUNLinSol_KLU");

  /* Attach the matrix and linear solver */
  flag = IDASetLinearSolver(IDAMem_, linearSolver_, sundialsMatrix_);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAKLU");

  // (9) Solver options
  // ---------------------
  flag = IDASetJacFn(IDAMem_, evalJ);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASlsSetSparseJacFn");

  // the solver is given which functions to use to throw error messages
  flag = IDASetErrHandlerFn(IDAMem_, errHandlerFn, NULL);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetErrHandlerFn");

  // (11) IDARootInit
  // ----------------

  // the solver is given which are the discontinuity functions
  flag = IDARootInit(IDAMem_, model_->sizeG(), evalG);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDARootInit");

  // the solver is made not to throw warnings coming from the rootfinding
  flag = IDASetNoInactiveRootWarn(IDAMem_);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetNoInactiveRootWarn");

  if (activateTimeScaledURound_) {
    flag = IDASetURound(IDAMem_, timeScaledURoundPrecision_ / (100. * minStep_));
    if (flag < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetURound");
  }

  Solver::Impl::resetStats();
  g0_.assign(model_->sizeG(), ROOT_DOWN);
  g1_.assign(model_->sizeG(), ROOT_DOWN);

  Trace::debug() << DYNLog(SolverIDAInitOk) << Trace::endline;

  flag = IDASetStepToleranceIC(IDAMem_, 0.01);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetStepToleranceIC");

  flag = IDASetNonlinConvCoefIC(IDAMem_, 0.0033);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetNonlinConvCoefIC");

  flag = IDASetLineSearchOffIC(IDAMem_, false);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetLineSearchOffIC");

  flag = IDASetMaxNumStepsIC(IDAMem_, 10);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetMaxNumStepIC");

  flag = IDASetMaxNumItersIC(IDAMem_, 20);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetMaxNumItersIC");

  flag = IDASetMaxNumJacsIC(IDAMem_, 100);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetMaxNumJacsIC");

  // KINSOL solver Init
  //-----------------------
  solverKINNormal_.reset(new SolverKINAlgRestoration(printReinitResiduals_));
  solverKINNormal_->init(model_, SolverKINAlgRestoration::KIN_ALGEBRAIC);
  solverKINYPrim_.reset(new SolverKINAlgRestoration(printReinitResiduals_));
  solverKINYPrim_->init(model_, SolverKINAlgRestoration::KIN_DERIVATIVES);

  timeScaledURoundPrecisionInit_ = timeScaledURoundPrecision_;
  timeScaledURoundPrecisionSave_ = timeScaledURoundPrecision_;
  precisionInit_ = getCurrentPrecision();
  minStepInit_ = minStep_;
  minimalAcceptableStepInit_ = minimalAcceptableStep_;
}

void
SolverIDA::calculateIC(const double /*tEnd*/) {
#ifdef _DEBUG_
  vector<double> y0;
  y0.assign(vectorY_.begin(), vectorY_.end());

  const std::vector<propertyContinuousVar_t>& modelYType = model_->getYType();
  Trace::debug(Trace::solver()) << DYNLog(SolverIDAStartCalculateIC) << Trace::endline;
  for (int i = 0; i < model_->sizeY(); ++i) {
    Trace::debug(Trace::solver()) << "Y[" << std::setw(3) << i << "] = "
                   << std::setw(15) << vectorY_[i]
                   << " Yp[" << std::setw(2) << i << "] = "
                   << std::setw(15) << vectorYp_[i]
                   << " ID[" << std::setw(2) << i << "] = "
                   << std::setw(15) << propertyVar2Str(modelYType[i]) << Trace::endline;
  }

  // root assessing before init
  // --------------------------------
  vector<double> ySave;
  ySave.assign(vectorY_.begin(), vectorY_.end());
#endif

  // Updating discrete variable values and mode
  model_->copyContinuousVariables(&vectorY_[0], &vectorYp_[0]);
  model_->evalG(tSolve_, g0_);
  ++stats_.ngeInternal_;
  // evalZMode copies G1 into G0: G1 must hold the current root values
  g1_.assign(g0_.begin(), g0_.end());
  evalZMode(g0_, g1_, tSolve_);

  model_->rotateBuffers();
  state_.reset();
  model_->reinitMode();

  // loops until a stable state is found
  bool change(true);
  int counter = 0;

  solverKINNormal_->setupNewAlgebraicRestoration(fnormtolAlgInit_, initialaddtolAlgInit_, scsteptolAlgInit_, mxnewtstepAlgInit_,
                                                  msbsetAlgInit_, mxiterAlgInit_, printflAlgInit_);

  setDifferentialVariablesIndices();
  solverKINYPrim_->setupNewAlgebraicRestoration(fnormtolAlgInit_, initialaddtolAlgInit_, scsteptolAlgInit_, mxnewtstepAlgInit_,
                                                msbsetAlgInit_, mxiterAlgInit_, printflAlgInit_);

#if _DEBUG_
  solverKINNormal_->setCheckJacobian(true);
#endif
  do {
    // call to solver KIN in order to find the new (adequate) algebraic variables' values
    solverKINNormal_->setInitialValues(tSolve_, vectorY_, vectorYp_);
    solverKINNormal_->solve();
    solverKINNormal_->getValues(vectorY_, vectorYp_);

    solverKINYPrim_->setInitialValues(tSolve_, vectorY_, vectorYp_);
    solverKINYPrim_->solve();
    solverKINYPrim_->getValues(vectorY_, vectorYp_);

    updateAlgebraicRestorationStatistics();
    updateStatistics();

    // Reinitialization (forced to start over with a small time step)
    // -------------------------------------------------------
    int flag0 = IDAReInit(IDAMem_, tSolve_, sundialsVectorY_, sundialsVectorYp_);
    if (flag0 < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAReinit");
#ifdef _DEBUG_
    Trace::debug(Trace::solver()) << DYNLog(SolverIDABeforeCalcIC) << Trace::endline;
    for (int i = 0; i < model_->sizeY(); ++i) {
      Trace::debug(Trace::solver()) << "Y[" << std::setw(3) << i << "] = " << std::setw(15) << vectorY_[i] << " Yp[" << std::setw(3) << i << "] = "
      << std::setw(15) << vectorYp_[i] << " diffY[" << std::setw(3) << i << "] = " << vectorY_[i] - ySave[i] << Trace::endline;
    }
#endif
    flagInit_ = true;
    int flag = IDACalcIC(IDAMem_, IDA_YA_YDP_INIT, initStep_);
    analyseFlag(flag);

    // gathering of values computed by IDACalcIC
    flag = IDAGetConsistentIC(IDAMem_, sundialsVectorY_, sundialsVectorYp_);
    if (flag < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetConsistentIC");
#ifdef _DEBUG_
    Trace::debug(Trace::solver()) << DYNLog(SolverIDAAfterInit) << Trace::endline;
    double maxDiff = 0;
    int indice = -1;
    for (int i = 0; i < model_->sizeY(); ++i) {
      Trace::debug(Trace::solver()) << "Y[" << std::setw(3) << i << "] = " << std::setw(15) << vectorY_[i] << " Yp[" << std::setw(3) << i << "] = "
      << std::setw(15) << vectorYp_[i] << " diff =" << std::setw(15) << y0[i] - vectorY_[i] << Trace::endline;
      if (std::abs(y0[i] - vectorY_[i]) > maxDiff) {
        maxDiff = std::abs(y0[i] - vectorY_[i]);
        indice = i;
      }
    }
    Trace::debug(Trace::solver()) << DYNLog(SolverIDAMaxDiff, maxDiff, indice) << Trace::endline;
#endif
    // Root stabilization
    change = false;
    model_->copyContinuousVariables(&vectorY_[0], &vectorYp_[0]);
    model_->evalG(tSolve_, g1_);
    ++stats_.ngeInternal_;
    if (!(std::equal(g0_.begin(), g0_.end(), g1_.begin()))) {
      if (printUnstableRoot_)
        printUnstableRoot(tSolve_, g0_, g1_);
      g0_.assign(g1_.begin(), g1_.end());
      change = evalZMode(g0_, g1_, tSolve_);
    }

    model_->rotateBuffers();
    state_.reset();
    model_->reinitMode();

    ++counter;
    if (counter >= maxNumberUnstableRoots)
      throw DYNError(Error::SOLVER_ALGO, SolverIDAUnstableRoots);
  } while (change);

  updateStatistics();

  printEnd();

  int flag0 = IDAReInit(IDAMem_, tSolve_, sundialsVectorY_, sundialsVectorYp_);  // required to relaunch the simulation
  if (flag0 < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAReinit");

  Solver::Impl::resetStats();

  // reinit output
  flagInit_ = false;
#if _DEBUG_
  solverKINNormal_->setCheckJacobian(false);
#endif
}

void
SolverIDA::analyseFlag(const int & flag) {
  stringstream msg;
  switch (flag) {
    case IDA_SUCCESS:
      msg << DYNLog(IdaSuccess);
      break;
    case IDA_MEM_NULL:
      msg << DYNLog(IdaMemNull);
      break;
    case IDA_NO_MALLOC:
      msg << DYNLog(IdaNoMalloc);
      break;
    case IDA_ILL_INPUT:
      msg << DYNLog(IdaIllInput);
      break;
    case IDA_LSETUP_FAIL:
      msg << DYNLog(IdalsetupFail);
      break;
    case IDA_LINIT_FAIL:
      msg << DYNLog(IdaLinitFail);
      break;
    case IDA_LSOLVE_FAIL:
      msg << DYNLog(IdaLsolveFail);
      break;
    case IDA_BAD_EWT:
      msg << DYNLog(IdaBadEwt);
      break;
    case IDA_FIRST_RES_FAIL:
      msg << DYNLog(IdaFirstResFail);
      break;
    case IDA_RES_FAIL:
      msg << DYNLog(IdaResFail);
      break;
    case IDA_NO_RECOVERY:
      msg << DYNLog(IdaNoRecovery);
      break;
    case IDA_CONSTR_FAIL:
      msg << DYNLog(IdaConstrFail);
      break;
    case IDA_LINESEARCH_FAIL:
      msg << DYNLog(IdaLinesearchFail);
      break;
    case IDA_CONV_FAIL:
      msg << DYNLog(IdaConvFail);
      break;
    default:
#ifdef _DEBUG_
      Trace::error() << DYNLog(SolverIDAUnknownError) << Trace::endline;
#endif
      throw DYNError(Error::SUNDIALS_ERROR, SolverIDAError);
  }

  if (flag < 0) {
#ifdef _DEBUG_
    Trace::error() << msg.str() << Trace::endline;
#endif
    throw DYNError(Error::SUNDIALS_ERROR, SolverIDAError);
  }
}

int
SolverIDA::evalF(realtype tres, N_Vector yy, N_Vector yp,
        N_Vector rr, void* data) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("SolverIDA::evalF");
#endif
  SolverIDA* solver = reinterpret_cast<SolverIDA*> (data);
  Model& model = solver->getModel();

  realtype* iyy = NV_DATA_S(yy);
  realtype* iyp = NV_DATA_S(yp);
  realtype* irr = NV_DATA_S(rr);
  model.evalF(tres, iyy, iyp, irr);
#ifdef _DEBUG_
  if (solver->flagInit()) {
    Trace::debug(Trace::solver()) << "===== " << DYNLog(SolverIDADebugResidual) << " =====" << Trace::endline;
    for (int i = 0; i < model.sizeF(); ++i) {
      if (std::abs(irr[i]) > 1e-04) {
        Trace::debug(Trace::solver()) << "  f[" << i << "]=" << irr[i] << Trace::endline;
      }
    }
  }
#endif
  if (solver->printResiduals()) {
    std::vector<double> vectorF(model.sizeY());
    std::vector<double> vectorFScale(model.sizeY(), 1.);
    memcpy(&vectorF[0], irr, vectorF.size() * sizeof(vectorF[0]));
    double weightedInfNorm = SolverCommon::weightedInfinityNorm(vectorF, vectorFScale);
    double wL2Norm = SolverCommon::weightedL2Norm(vectorF, vectorFScale);
    long int current_nres = 0;
    IDAGetNumResEvals(solver->IDAMem_, &current_nres);
    Trace::debug() << DYNLog(SolverKINResidualNorm, current_nres, weightedInfNorm, wL2Norm) << Trace::endline;

    int nbErr = 10;
    Trace::debug() << DYNLog(KinLargestErrors, nbErr) << Trace::endline;
    vector<std::pair<double, size_t> > fErr;
    fErr.reserve(nbErr);
    for (size_t i = 0; i < static_cast<size_t>(model.sizeF()); ++i)
      fErr.push_back(std::pair<double, size_t>(vectorF[i], i));
    SolverCommon::printLargestErrors(fErr, model, nbErr);
  }

#ifdef _DEBUG_
  if (!solver->flagInit()) {
    solver->printWeightedErrors();
  }
#endif
  // BUBU TEMP(#3874): largest weighted local errors around t=1 (DYN_CHECK_REL defined)
  static const char* bubuCheckRel = std::getenv("DYN_CHECK_REL");
  if (bubuCheckRel != nullptr && !solver->flagInit() && bubuInWindow(tres)) {
    const int nbY = model.sizeY();
    N_Vector nvWeights = N_VNew_Serial(nbY, solver->sundialsContext_);
    N_Vector nvErrors = N_VNew_Serial(nbY, solver->sundialsContext_);
    if (IDAGetErrWeights(solver->IDAMem_, nvWeights) >= 0 && IDAGetEstLocalErrors(solver->IDAMem_, nvErrors) >= 0) {
      const double* weights = NV_DATA_S(nvWeights);
      const double* errors = NV_DATA_S(nvErrors);
      const propertyContinuousVar_t* yTypes = &model.getYType()[0];
      std::vector<std::pair<double, int> > bubuErr;
      for (int i = 0; i < nbY; ++i) {
        const double we = std::fabs(weights[i] * errors[i]);
        if (std::isnan(we)) {
          std::cerr << "BUBUERR NaN t=" << std::setprecision(12) << tres << " y[" << i << "] " << model.getVariableName(i) << std::endl;
          continue;
        }
        if (yTypes[i] == DIFFERENTIAL)
          bubuErr.push_back(std::make_pair(we, i));
      }
      std::sort(bubuErr.begin(), bubuErr.end(), [](const std::pair<double, int>& a, const std::pair<double, int>& b) { return a.first > b.first; });
      for (int k = 0; k < 5 && k < static_cast<int>(bubuErr.size()); ++k)
        std::cerr << "BUBUERR t=" << std::setprecision(12) << tres << " y[" << bubuErr[k].second << "] " << model.getVariableName(bubuErr[k].second)
                  << " type=" << propertyVar2Str(yTypes[bubuErr[k].second]) << " weightedErr=" << bubuErr[k].first
                  << " y=" << iyy[bubuErr[k].second] << " yp=" << iyp[bubuErr[k].second] << std::endl;
    }
    N_VDestroy_Serial(nvWeights);
    N_VDestroy_Serial(nvErrors);
  }
return 0;
}

void
SolverIDA::printWeightedErrors() const {
  /* The convergence criterion in IDA is associated to the weighted RMS norm of the delta between two Newton iterations.
   * Indeed, the correction step is successful if sqrt(Sum(w*(y(k+1)-y(k))^2)/n) < tolerance where k is the kth Newton iteration and n the number of variables
   * The weights (w) used are inversely proportional to the relative accuracy multiplied by the value variable and the absolute accuracy.
   * The local errors are the sum of the differences between y before and after the Newton iteration (errors += y(k+1) - y(k)).
   * => Therefore the errors multiplied by the weights are a good indicator of the variables that evolve the more during the Newton iterations.
   */
  int nbErr = 10;
  int nbY = getModel().sizeY();
  double thresholdErr = 1;

  if (nbErr > nbY)
    nbErr = nbY;

  // Defining necessary data structure and retrieving information from IDA
  N_Vector nvWeights = N_VNew_Serial(nbY, sundialsContext_);
  N_Vector nvErrors = N_VNew_Serial(nbY, sundialsContext_);
  if (IDAGetErrWeights(IDAMem_, nvWeights) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetErrWeights");

  if (IDAGetEstLocalErrors(IDAMem_, nvErrors) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetEstLocalErrors");

  double *weights = NV_DATA_S(nvWeights);
  double *errors = NV_DATA_S(nvErrors);
  std::vector<double> weightedErrors(nbY);

  for (int i = 0; i < nbY; ++i)
    weightedErrors[i] = fabs(weights[i] * errors[i]);

  // Filling and sorting the vector
  vector<std::pair<double, int> > yErr;
  for (int i = 0; i < nbY; ++i) {
    // Tolerances (RTOL and ATOL) are 1e-04 by default so weights are around 1e4 therefore 1 is a relatively small value
    if (weightedErrors[i] > thresholdErr) {
      yErr.push_back(std::pair<double, int>(weightedErrors[i], i));
    }
  }
  std::sort(yErr.begin(), yErr.end(), mapcompabs());

  if (!yErr.empty()) {
    Trace::debug() << DYNLog(SolverIDALargestErrors, nbErr) << Trace::endline;
    int i = 0;
    for (vector<std::pair<double, int> >::iterator it = yErr.begin(); it != yErr.end() && i < nbErr; ++it, ++i) {
      Trace::debug() << DYNLog(SolverIDAErrorValue, thresholdErr, it->second, getModel().getVariableName(it->second), it->first) << Trace::endline;
    }
  }

  // Destroying the specific data structures
  N_VDestroy_Serial(nvWeights);
  N_VDestroy_Serial(nvErrors);
}

int
SolverIDA::evalG(realtype tres, N_Vector yy, N_Vector yp, realtype* gout,
        void* data) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("SolverIDA::evalG");
#endif
  SolverIDA* solver = reinterpret_cast<SolverIDA*> (data);
  Model& model = solver->getModel();
  realtype* iyy = NV_DATA_S(yy);
  realtype* iyp = NV_DATA_S(yp);

  std::vector<state_g>& g1 = solver->getG1();

  model.copyContinuousVariables(iyy, iyp);
  model.evalG(tres, g1);

  for (unsigned int i = 0 ; i < g1.size(); ++i) {
    gout[i] = g1[i];
  }

  return 0;
}

int
SolverIDA::evalJ(realtype tt, realtype cj,
        N_Vector yy, N_Vector yp, N_Vector /*rr*/,
        SUNMatrix JJ, void* data,
        N_Vector /*tmp1*/, N_Vector /*tmp2*/, N_Vector /*tmp3*/) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("SolverIDA::evalJ");
#endif
  SolverIDA* solver = reinterpret_cast<SolverIDA*> (data);
  Model& model = solver->getModel();

  realtype* iyy = NV_DATA_S(yy);
  realtype* iyp = NV_DATA_S(yp);

  SparseMatrix smj;
  const int size = model.sizeY();
  smj.init(size, size);
  model.copyContinuousVariables(iyy, iyp);
  model.evalJt(tt, cj, smj);
  SolverCommon::propagateMatrixStructureChangeToKINSOL(smj, JJ, size, &solver->lastRowVals_, solver->lastZeroPattern_,
                                                       solver->linearSolver_, true);

  return 0;
}

void
SolverIDA::forceReinitOnDivergence(const modeChangeType_t modeChangeType) {
  int& msbset = (modeChangeType == ALGEBRAIC_MODE) ? msbsetAlg_ : msbsetAlgJ_;
  const int msbsetSave = msbset;
  const modeChangeType_t minimumModeChangeTypeForAlgebraicRestorationSave = minimumModeChangeTypeForAlgebraicRestoration_;
  msbset = 1;
  minimumModeChangeTypeForAlgebraicRestoration_ = modeChangeType;
  model_->setModeChangeType(minimumModeChangeTypeForAlgebraicRestoration_);
  reinit();
  msbset = msbsetSave;
  minimumModeChangeTypeForAlgebraicRestoration_ = minimumModeChangeTypeForAlgebraicRestorationSave;
  model_->setModeChangeType(minimumModeChangeTypeForAlgebraicRestoration_);
}

void
SolverIDA::reduceStepAndPrecisionOnDivergence(const double tNxt) {
  timeScaledURoundPrecisionSave_ = timeScaledURoundPrecision_;
  precisionSave_ = getCurrentPrecision();
  minStepSave_ = minStep_;
  minimalAcceptableStepSave_ = minimalAcceptableStep_;
  const double factor = 100.;
  minStep_ /= factor;
  timeScaledURoundPrecision_ /= factor;
  setCurrentPrecision(precisionSave_ / factor);
  minimalAcceptableStep_ /= factor;
  IDASetMinStep(IDAMem_, minStep_);
  if (activateTimeScaledURound_) {
    if (doubleIsZero(tNxt) || doubleIsZero(getTimeStep())) {
      IDASetURound(IDAMem_, timeScaledURoundPrecision_);
    } else {
      IDASetURound(IDAMem_, timeScaledURoundPrecision_ / (100. * (getTimeStep() + tNxt)));
    }
  }
}

void
SolverIDA::restoreNominalStrategyIfStable(const double tNxt) {
  if (alternativeStrategiesOnDivergenceStage_ >= 1) {
    alternativeStrategiesOnDivergenceStage_ = 0;
  }
  if (timeScaledURoundPrecisionSave_ < timeScaledURoundPrecisionInit_) {
    if (getTimeStep() / timeScaledURoundPrecisionInit_ > 100) {
      timeScaledURoundPrecisionSave_ = timeScaledURoundPrecisionInit_;
      minStepSave_ = minStepInit_;
      minimalAcceptableStepSave_ = minimalAcceptableStepInit_;
      precisionSave_ = precisionInit_;
    }
  }
  if (doubleNotEquals(timeScaledURoundPrecision_, timeScaledURoundPrecisionSave_)) {
    if (getTimeStep() / timeScaledURoundPrecisionSave_ > 100) {
      timeScaledURoundPrecision_ = timeScaledURoundPrecisionSave_;
      minStep_ = minStepSave_;
      setCurrentPrecision(precisionSave_);
      minimalAcceptableStep_ = minimalAcceptableStepSave_;
      IDASetMinStep(IDAMem_, minStep_);
      IDASetURound(IDAMem_, timeScaledURoundPrecision_ / (100. * (getTimeStep() + tNxt)));
    }
  }
}

void
SolverIDA::solveStep(double tAim, double& tNxt) {
  // Do not go past tAim (e.g. the next coupling time in interactive mode), nor past the linearization time if not reached yet
  double tStop = tAim;
  if (withLinearization_ && tLinearization_ > tSolve_ && !doubleEquals(tLinearization_, tSolve_))
    tStop = std::min(tStop, tLinearization_);
  if (tStop > tSolve_) {
    const int stopFlag = IDASetStopTime(IDAMem_, tStop);
    if (stopFlag < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetStopTime");
  }
  int flag = IDASolve(IDAMem_, tAim, &tNxt, sundialsVectorY_, sundialsVectorYp_, IDA_ONE_STEP);
  // BUBU TEMP(#3874): what IDA did on this call (DYN_CHECK_REL defined, t in [DYN_CHECK_REL_TMIN, DYN_CHECK_REL_TMAX])
  {
    static const char* bubuCheckRel = std::getenv("DYN_CHECK_REL");
    double tcur = 0.;
    IDAGetCurrentTime(IDAMem_, &tcur);
    if (bubuCheckRel != nullptr && bubuInWindow(tcur)) {
      long int nst = 0, netf = 0, ncfn = 0, nni = 0, nre = 0;
      double hlast = 0., hcur = 0.;
      int klast = 0;
      IDAGetNumSteps(IDAMem_, &nst);
      IDAGetNumErrTestFails(IDAMem_, &netf);
      IDAGetNumNonlinSolvConvFails(IDAMem_, &ncfn);
      IDAGetNumNonlinSolvIters(IDAMem_, &nni);
      IDAGetNumResEvals(IDAMem_, &nre);
      IDAGetLastStep(IDAMem_, &hlast);
      IDAGetCurrentStep(IDAMem_, &hcur);
      IDAGetLastOrder(IDAMem_, &klast);
      std::cerr << "BUBUSOLVE flag=" << flag << " tNxt=" << std::setprecision(12) << tNxt << " tcur=" << tcur
                << " hlast=" << hlast << " hcur=" << hcur << " klast=" << klast << " nst=" << nst << " netf=" << netf
                << " ncfn=" << ncfn << " nni=" << nni << " nre=" << nre << std::endl;
      if (flag == IDA_ROOT_RETURN) {
        std::vector<int> rootsFound(model_->sizeG());
        if (!rootsFound.empty() && IDAGetRootInfo(IDAMem_, &rootsFound[0]) >= 0) {
          for (std::size_t i = 0; i < rootsFound.size(); ++i) {
            if (rootsFound[i] != 0) {
              std::cerr << "BUBUSOLVE root g[" << i << "] dir=" << rootsFound[i] << std::endl;
            }
          }
        }
      }
    }
  }
  if (activateTimeScaledURound_) {
    // formula from https://sundials.readthedocs.io/en/latest/ida/Mathematics_link.html#rootfinding
    double currentTimeScaledURoundPrecision = timeScaledURoundPrecision_ / (100. * (getTimeStep() + tNxt));
    int flag1 = IDASetURound(IDAMem_, currentTimeScaledURoundPrecision);
    if (flag1 < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASetURound");
  }

  string msg;
  switch (flag) {
    case IDA_SUCCESS:
      msg = "IDA_SUCCESS";
      if (activateAlternativeStrategiesOnDivergence_) {
        restoreNominalStrategyIfStable(tNxt);
      }
      break;
    case IDA_ROOT_RETURN:
      msg = "IDA_ROOT_RETURN";
      model_->copyContinuousVariables(&vectorY_[0], &vectorYp_[0]);
      model_->evalG(tNxt, g1_);
      ++stats_.ngeInternal_;
      evalZMode(g0_, g1_, tNxt);
      break;
    case IDA_TSTOP_RETURN:
      msg = "IDA_TSTOP_RETURN";
      break;
    case IDA_CONV_FAIL:
      if (activateAlternativeStrategiesOnDivergence_) {
        if (stats_.nst_ == 0) {
          ++alternativeStrategiesOnDivergenceStage_;  // If we fail at first time step we need to force reinit with divided time step and not with simple reinit
        }
        if (alternativeStrategiesOnDivergenceStage_ == 0) {
          Trace::info() << DYNLog(SolverIDAForceReinitConvFail) << Trace::endline;
          forceReinitOnDivergence(ALGEBRAIC_MODE);
          ++alternativeStrategiesOnDivergenceStage_;
          break;
        } else if (alternativeStrategiesOnDivergenceStage_ == 1) {
          Trace::info() << DYNLog(SolverIDAForceReinitTimeStepConvFail) << Trace::endline;
          reduceStepAndPrecisionOnDivergence(tNxt);
          ++alternativeStrategiesOnDivergenceStage_;
          break;
        } else {
          analyseFlag(flag);
        }
      } else {
        analyseFlag(flag);
      }
      break;
    case IDA_ERR_FAIL:
      if (activateAlternativeStrategiesOnDivergence_) {
        if (stats_.nst_ == 0) {
          ++alternativeStrategiesOnDivergenceStage_;  // If we fail at first time step we need to force reinit with divided time step and not with simple reinit
        }
        if (alternativeStrategiesOnDivergenceStage_ == 0) {
          Trace::info() << DYNLog(SolverIDAForceReinitErrFail) << Trace::endline;
          forceReinitOnDivergence(ALGEBRAIC_J_UPDATE_MODE);
          ++alternativeStrategiesOnDivergenceStage_;
          break;
        } else if (alternativeStrategiesOnDivergenceStage_ == 1) {
          Trace::info() << DYNLog(SolverIDAForceReinitTimeStepErrFail) << Trace::endline;
          reduceStepAndPrecisionOnDivergence(tNxt);
          ++alternativeStrategiesOnDivergenceStage_;
          break;
        } else {
          analyseFlag(flag);
        }
      } else {
        analyseFlag(flag);
      }
      break;
    default:
      analyseFlag(flag);
  }

  if (std::abs(tSolve_ - tNxt) < minimalAcceptableStep_) {
    ++nbLastTimeSimulated_;
    if (nbLastTimeSimulated_ > maximumNumberSlowStepIncrease_)
      throw DYNError(Error::SOLVER_ALGO, SlowStepIncrease, maximumNumberSlowStepIncrease_, minimalAcceptableStep_);
  } else {
    nbLastTimeSimulated_ = 0;
  }

  if (printUnstableRoot_) {
      // A root has been found at tNxt
    if (flag == IDA_ROOT_RETURN) {
      vector<state_g> rootsFound = getRootsFound();
      int numRoots = 0;
      for (const auto root : rootsFound) {
        if (std::fabs(root) > 0) {
          ++numRoots;
        }
      }
      Trace::debug() << DYNLog(SolverIDANumRootsFound, numRoots) << Trace::endline;
      for (unsigned int i = 0; i < rootsFound.size(); i++) {
        if (rootsFound[i] != NO_ROOT) {
          Trace::debug() << "SolverIDA: rootsfound ->  g[" << i << "]=" << rootsFound[i] << Trace::endline;
          std::string subModelName("");
          int localGIndex(0);
          std::string gEquation("");
          model_->getGInfos(i, subModelName, localGIndex, gEquation);
          Trace::debug() << DYNLog(RootGeq, i, subModelName, gEquation, localGIndex, tNxt) << Trace::endline;
        }
      }
    }
  }
  if (printResiduals_) {
    printWeightedErrors();
  }
}

bool SolverIDA::setupNewAlgRestoration(modeChangeType_t modeChangeType) {
  if (modeChangeType == ALGEBRAIC_MODE) {
    solverKINNormal_->setupNewAlgebraicRestoration(fnormtolAlg_, initialaddtolAlg_, scsteptolAlg_, mxnewtstepAlg_, msbsetAlg_, mxiterAlg_, printflAlg_);
    setDifferentialVariablesIndices();
    solverKINYPrim_->setupNewAlgebraicRestoration(fnormtolAlg_, initialaddtolAlg_, scsteptolAlg_, mxnewtstepAlg_, msbsetAlg_, mxiterAlg_, printflAlg_);
    return false;  // no J factorization
  } else if (modeChangeType == ALGEBRAIC_J_UPDATE_MODE) {
    solverKINNormal_->setupNewAlgebraicRestoration(fnormtolAlgJ_, initialaddtolAlgJ_, scsteptolAlgJ_, mxnewtstepAlgJ_, msbsetAlgJ_, mxiterAlgJ_,
                                                   printflAlgJ_);
    setDifferentialVariablesIndices();
    solverKINYPrim_->setupNewAlgebraicRestoration(fnormtolAlgJ_, initialaddtolAlgJ_, scsteptolAlgJ_, mxnewtstepAlgJ_, msbsetAlgJ_, mxiterAlgJ_, printflAlgJ_);
    return true;  // new J factorization
  }
  return false;  // no J factorization
}

void SolverIDA::updateAlgebraicRestorationStatistics() {
  long int nNewt = 0;
  long int nre = 0;
  long int nje = 0;
  solverKINNormal_->updateStatistics(nNewt, nre, nje);
  stats_.nreAlgebraic_ += nre;
  stats_.njeAlgebraic_ += nje;
  stats_.nreTotal_ += nre;
  stats_.nniTotal_ += nNewt;
  stats_.njeTotal_ += nje;

  solverKINYPrim_->updateStatistics(nNewt, nre, nje);
  stats_.nreAlgebraicPrim_ += nre;
  stats_.njeAlgebraicPrim_ += nje;
  stats_.nreTotal_ += nre;
  stats_.nniTotal_ += nNewt;
  stats_.njeTotal_ += nje;
}

/*
 * This routine deals with the possible actions due to a mode change.
 * In IDA, in case of a mode change, depending on the types of mode, either there is an algebraic equation restoration or just
 * a simple reinitialization of the solver.
 */
void
SolverIDA::reinit() {
  int counter = 0;
  modeChangeType_t modeChangeType = model_->getModeChangeType();
  if (modeChangeType == NO_MODE) return;

  const bool evaluateOnlyMode = optimizeReinitAlgebraicResidualsEvaluations_;
  if (modeChangeType >= minimumModeChangeTypeForAlgebraicRestoration_) {
    do {
      model_->rotateBuffers();
      state_.reset();

      // During the algebraic equation restoration, the system could have moved a lot from its previous state.
      // J updates and preconditioner calls must be done on a regular basis.
      bool noInitSetup = !setupNewAlgRestoration(modeChangeType);

      // Call to solver KIN to find new algebraic variables' values
      const std::vector<propertyContinuousVar_t>& modelYType = model_->getYType();
      for (unsigned int i = 0; i < modelYType.size(); i++)
        if (modelYType[i] != DYN::DIFFERENTIAL)
          vectorYp_[i] = 0;

      solverKINNormal_->setInitialValues(tSolve_, vectorY_, vectorYp_);
      solverKINNormal_->solve(noInitSetup, evaluateOnlyMode, multipleStrategiesForAlgebraicRestoration_);
      solverKINNormal_->getValues(vectorY_, vectorYp_);

      // Recomputation of differential variables' values
      for (unsigned int i = 0; i < modelYType.size(); i++)
        if (modelYType[i] != DYN::DIFFERENTIAL)
          vectorYp_[i] = 0;

      solverKINYPrim_->setInitialValues(tSolve_, vectorY_, vectorYp_);
      solverKINYPrim_->solve(noInitSetup, evaluateOnlyMode, multipleStrategiesForAlgebraicRestoration_);
      solverKINYPrim_->getValues(vectorY_, vectorYp_);

      model_->reinitMode();

      // Update statistics
      updateAlgebraicRestorationStatistics();

      // Root stabilization
      model_->evalG(tSolve_, g1_);
      ++stats_.ngeInternal_;
      if (std::equal(g0_.begin(), g0_.end(), g1_.begin())) {
        break;
      } else {
        if (printUnstableRoot_)
          printUnstableRoot(tSolve_, g0_, g1_);
        g0_.assign(g1_.begin(), g1_.end());
        evalZMode(g0_, g1_, tSolve_);
        modeChangeType = model_->getModeChangeType();
      }

      counter++;
      if (counter >= maxNumberUnstableRoots)
        throw DYNError(Error::SOLVER_ALGO, SolverIDAUnstableRoots);
    } while (modeChangeType >= minimumModeChangeTypeForAlgebraicRestoration_);

    if (algebraicRestorationReinitMode_ == ONLY_ON_ALGEBRAIC_RESTORATION) {
      updateStatistics();

      // BUBU TEMP(#3874): y, y' and type of the limited integrators at restart
      {
        static const char* bubuCheckRel = std::getenv("DYN_CHECK_REL");
        if (bubuCheckRel != nullptr && bubuInWindow(tSolve_)) {
          const std::vector<propertyContinuousVar_t>& bubuYType = model_->getYType();
          const double* bubuId = NV_DATA_S(sundialsVectorYType_);
          for (int i = 0; i < model_->sizeY(); ++i) {
            const std::string bubuName = model_->getVariableName(i);
            if (bubuName.find("limitedIntegrator") != std::string::npos)
              std::cerr << "BUBUREINIT t=" << std::setprecision(12) << tSolve_ << " y[" << i << "] " << bubuName << " type=" << propertyVar2Str(bubuYType[i])
                        << " idaId=" << bubuId[i] << " y=" << vectorY_[i] << " yp=" << vectorYp_[i] << std::endl;
          }
        }
      }
      int flag0 = IDAReInit(IDAMem_, tSolve_, sundialsVectorY_, sundialsVectorYp_);  // required to relaunch the simulation
      if (flag0 < 0)
        throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAReinit");
    }
  }

  if (algebraicRestorationReinitMode_ == ALWAYS) {
    updateStatistics();

    // BUBU TEMP(#3874): y, y' and type of the limited integrators at restart
      {
        static const char* bubuCheckRel = std::getenv("DYN_CHECK_REL");
        if (bubuCheckRel != nullptr && bubuInWindow(tSolve_)) {
          const std::vector<propertyContinuousVar_t>& bubuYType = model_->getYType();
          const double* bubuId = NV_DATA_S(sundialsVectorYType_);
          for (int i = 0; i < model_->sizeY(); ++i) {
            const std::string bubuName = model_->getVariableName(i);
            if (bubuName.find("limitedIntegrator") != std::string::npos)
              std::cerr << "BUBUREINIT t=" << std::setprecision(12) << tSolve_ << " y[" << i << "] " << bubuName << " type=" << propertyVar2Str(bubuYType[i])
                        << " idaId=" << bubuId[i] << " y=" << vectorY_[i] << " yp=" << vectorYp_[i] << std::endl;
          }
        }
      }
      int flag0 = IDAReInit(IDAMem_, tSolve_, sundialsVectorY_, sundialsVectorYp_);  // required to relaunch the simulation
    if (flag0 < 0)
      throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAReinit");
  }
}

vector<state_g>
SolverIDA::getRootsFound() const {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("SolverIDA::getRootsFound()");
#endif
  vector<state_g> rootsFound(model_->sizeG(), NO_ROOT);

  if (IDAGetRootInfo(IDAMem_, &rootsFound[0]) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetRootInfo");

  return rootsFound;
}

double SolverIDA::getTimeStep() const {
  double hused = 0.;
  int flag = IDAGetLastStep(IDAMem_, &hused);
  if (flag < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetLastStep");
  return hused;
}

void
SolverIDA::printHeaderSpecific(std::stringstream& ss) const {
  ss << "¦ iter num   order (k)      time step (h)";
}

void
SolverIDA::getLastConf(long int& nst, int& kused, double& hused) const {
  // number of used intern iterations
  if (IDAGetNumSteps(IDAMem_, &nst) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumSteps");

  if (IDAGetLastOrder(IDAMem_, &kused) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetLastOrder");

  // value of last used intern time step
  hused = getTimeStep();
}

void
SolverIDA::printSolveSpecific(std::stringstream& msg) const {
  long int nst = 0;
  int kused = 0;
  double hused = 0.;
  getLastConf(nst, kused, hused);
  msg << "¦ " << setw(8) << nst << " "
          << setw(11) << kused << " "
          << setw(18) << hused << " ";
}

void
SolverIDA::updateStatistics() {
  if (IDAMem_ == NULL)
    return;
  // statistics gathering
  long int nst = 0;
  if (IDAGetNumSteps(IDAMem_, &nst) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumSteps");

  long int nre = 0;
  if (IDAGetNumResEvals(IDAMem_, &nre) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumResEvals");

  long int nje = 0;
  if (IDAGetNumJacEvals(IDAMem_, &nje) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDASlsGetNumJacEvals");

  long int nni = 0;
  if (IDAGetNumNonlinSolvIters(IDAMem_, &nni) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumNonlinSolvIters");

  long int netf = 0;
  if (IDAGetNumErrTestFails(IDAMem_, &netf) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumErrTestFails");

  long int ncfn = 0;
  if (IDAGetNumNonlinSolvConvFails(IDAMem_, &ncfn) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumNonlinSolvConvFails");

  long int nge = 0;
  if (IDAGetNumGEvals(IDAMem_, &nge) < 0)
    throw DYNError(Error::SUNDIALS_ERROR, SolverFuncErrorIDA, "IDAGetNumGEvals");

  // update solver's counters
  stats_.nst_ += nst;
  stats_.nre_ += nre;
  stats_.nje_ += nje;
  stats_.nni_ += nni;
  stats_.netf_ += netf;
  stats_.ncfn_ += ncfn;
  stats_.ngeSolver_ += nge;
}

void
SolverIDA::errHandlerFn(int error_code, const char* module, const char* function,
        char* msg, void* /*eh_data*/) {
  if (error_code == IDA_WARNING) {
    Trace::warn() << module << " " << function << " :" << msg << Trace::endline;
  } else {
    Trace::error() << module << " " << function << " :" << msg << Trace::endline;
  }
}

void
SolverIDA::setDifferentialVariablesIndices() {
  const std::vector<propertyContinuousVar_t>& modelYType = model_->getYType();

  double* idx = NV_DATA_S(sundialsVectorYType_);
  for (int ieq = 0; ieq < model_->sizeY(); ++ieq) {
    idx[ieq] = RCONST(1.);
    if (modelYType[ieq] != DYN::DIFFERENTIAL)  // Algebraic or external variable
      idx[ieq] = RCONST(0.);
  }
}

}  // end namespace DYN
