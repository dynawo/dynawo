// Copyright (c) 2015-2026, RTE (http://www.rte-france.com)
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
 * @file DYNModelManager.cpp
 *
 */

#include <algorithm>
#include <cmath>
#include <limits>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <vector>

// BUBU TEMP(#3874): values of watched variables (DYN_BUBU_WATCH=<substring1>,<substring2>,... matched on y and calculated
// variable names, '.' and '_' equivalent), for the model selected by DYN_CHECK_REL, in the DYN_CHECK_REL_TMIN/TMAX window
#define bubuWatch(where, t) { \
  static const char* bubuWatchVars = std::getenv("DYN_BUBU_WATCH"); \
  static const char* bubuWatchModel = std::getenv("DYN_CHECK_REL"); \
  if (bubuWatchVars != nullptr && bubuWatchModel != nullptr && name().find(bubuWatchModel) != std::string::npos && bubuInWindow(t) \
      && !modelInitUsed_) { \
    std::vector<std::string> bubuKeys; \
    std::string bubuList(bubuWatchVars); \
    std::replace(bubuList.begin(), bubuList.end(), '.', '_'); \
    for (std::size_t bubuPos = 0; bubuPos <= bubuList.size();) { \
      const std::size_t bubuComma = std::min(bubuList.find(',', bubuPos), bubuList.size()); \
      if (bubuComma > bubuPos) bubuKeys.push_back(bubuList.substr(bubuPos, bubuComma - bubuPos)); \
      bubuPos = bubuComma + 1; \
    } \
    for (unsigned bubuI = 0; bubuI < sizeY() && bubuI < xNames().size(); ++bubuI) { \
      std::string bubuName(xNames()[bubuI]); \
      std::replace(bubuName.begin(), bubuName.end(), '.', '_'); \
      for (const auto& bubuKey : bubuKeys) \
        if (bubuName.find(bubuKey) != std::string::npos) \
          std::cerr << "BUBUWATCH " << (where) << " t=" << std::setprecision(15) << (t) << " y[" << bubuI << "] " << xNames()[bubuI] \
                    << " = " << yLocal_[bubuI] << " yp = " << ypLocal_[bubuI] << std::endl; \
    } \
    for (unsigned bubuI = 0; bubuI < getCalculatedVarNames().size(); ++bubuI) { \
      std::string bubuName(getCalculatedVarNames()[bubuI]); \
      std::replace(bubuName.begin(), bubuName.end(), '.', '_'); \
      for (const auto& bubuKey : bubuKeys) \
        if (bubuName.find(bubuKey) != std::string::npos) \
          std::cerr << "BUBUWATCH " << (where) << " t=" << std::setprecision(15) << (t) << " calc[" << bubuI << "] " \
                    << getCalculatedVarNames()[bubuI] << " = " << modelModelica()->evalCalculatedVarI(bubuI) << std::endl; \
    } \
  } \
}

#include <boost/archive/binary_iarchive.hpp>
#include <boost/archive/binary_oarchive.hpp>
#include <boost/serialization/vector.hpp>

#include "PARParameter.h"
#include "PARParametersSetFactory.h"

#include "DYNCommon.h"
#include "DYNMacrosMessage.h"
#include "DYNElement.h"
#include "DYNFileSystemUtils.h"
#include "DYNModelManager.h"

#include "DYNParameterModeler.h"
#include "DYNModelManagerCommon.h"
#include "DYNModelModelica.h"
#include "DYNSolverKINSubModel.h"
#include "DYNSparseMatrix.h"
#include "DYNTimer.h"
#include "DYNTrace.h"

using std::ifstream;
using std::map;
using std::ofstream;
using std::string;
using std::stringstream;
using std::vector;

using boost::dynamic_pointer_cast;
using boost::shared_ptr;

using parameters::ParametersSet;
using parameters::ParametersSetFactory;

// BUBU TEMP(#3874): dump y and calculated variables of small models (DYN_CHECK_REL=<substring of the model id>, t in [DYN_CHECK_REL_TMIN, DYN_CHECK_REL_TMAX])
#define bubuDumpValues(where, t) { \
  static const char* bubuDumpRel = std::getenv("DYN_CHECK_REL"); \
  if (bubuDumpRel != nullptr && name().find(bubuDumpRel) != std::string::npos && bubuInWindow(t) && !modelInitUsed_ \
      && sizeY() + calculatedVars_.size() <= 10) { \
    for (unsigned bubuI = 0; bubuI < sizeY(); ++bubuI) \
      std::cerr << "BUBUVAL " << (where) << " " << name() << " t=" << std::setprecision(12) << (t) << " y[" << bubuI << "] " \
                << (bubuI < xNames().size() ? xNames()[bubuI] : std::string("?")) << " = " << yLocal_[bubuI] << std::endl; \
    for (unsigned bubuI = 0; bubuI < calculatedVars_.size(); ++bubuI) \
      std::cerr << "BUBUVAL " << (where) << " " << name() << " t=" << std::setprecision(12) << (t) << " calc[" << bubuI << "] " \
                << (bubuI < getCalculatedVarNames().size() ? getCalculatedVarNames()[bubuI] : std::string("?")) \
                << " cache=" << calculatedVars_[bubuI] << " fresh=" << modelModelica()->evalCalculatedVarI(bubuI) << std::endl; \
  } \
}

namespace DYN {

// BUBU TEMP(#3874): time window of the debug traces, DYN_CHECK_REL_TMIN / DYN_CHECK_REL_TMAX (default [0.99, 1.01])
static bool bubuInWindow(const double t) {
  static const double bubuTMin = std::getenv("DYN_CHECK_REL_TMIN") ? std::atof(std::getenv("DYN_CHECK_REL_TMIN")) : 0.99;
  static const double bubuTMax = std::getenv("DYN_CHECK_REL_TMAX") ? std::atof(std::getenv("DYN_CHECK_REL_TMAX")) : 1.01;
  return t >= bubuTMin && t <= bubuTMax;
}

ModelManager::ModelManager() :
SubModel(),
modelInit_(NULL),
modelDyn_(NULL),
dataInit_(new DYNDATA),
dataDyn_(new DYNDATA),
modelInitUsed_(false) { }

ModelManager::~ModelManager() {
  delete dataInit_;
  delete dataDyn_;
}

DYNDATA*
ModelManager::data() const {
  if (modelInitUsed_)
    return dataInit_;
  else
    return dataDyn_;
}

MODEL_DATA*
ModelManager::modelData() const {
  return data()->modelData;
}

SIMULATION_INFO*
ModelManager::simulationInfo() const {
  return data()->simulationInfo;
}

ModelModelica*
ModelManager::modelModelicaInit() const {
  if (hasInit())
    return modelInit_;
  else
    throw DYNError(Error::MODELER, NoInitModel, modelType(), name());
}

ModelModelica*
ModelManager::modelModelicaDynamic() const {
  return modelDyn_;
}

ModelModelica*
ModelManager::modelModelica() const {
  if (hasInit() && modelInitUsed_)
    return modelModelicaInit();
  else
    return modelModelicaDynamic();
}

void
ModelManager::initializeStaticData() {
  if (hasInit())
    modelInit_->initData(dataInit_);

  modelDyn_->initData(dataDyn_);
}

void
ModelManager::createParametersValueSet(const std::unordered_map<string, ParameterModeler>& parameters,
                                       const std::shared_ptr<ParametersSet>& parametersSet) const {
  for (const auto& parameterPair : parameters) {
    const ParameterModeler& parameter = parameterPair.second;
    const string& parameterName = parameter.getName();

    if (parameter.hasValue()) {
      switch (parameter.getValueType()) {
        case VAR_TYPE_DOUBLE: {
          parametersSet->createParameter(parameterName, parameter.getValue<double>());
          break;
        }
        case VAR_TYPE_INT: {
          parametersSet->createParameter(parameterName, parameter.getValue<int>());
          break;
        }
        case VAR_TYPE_BOOL: {
          parametersSet->createParameter(parameterName, parameter.getValue<bool>());
          break;
        }
        case VAR_TYPE_STRING: {
          parametersSet->createParameter(parameterName, parameter.getValue<string>());
          break;
        }
        default:
        {
          throw DYNError(Error::MODELER, ParameterBadType, name());
        }
      }
    }
  }
}

void
ModelManager::initSubBuffers() {
  associateBuffers();
}

void
ModelManager::init(const double t0) {
  // initialization of the dynamic model
  setSubModelParameters();  // required as before that memory was not allocated

  modelModelica()->callCustomParametersConstructors();

  getSize();

  setManagerTime(t0);
}

void ModelManager::setSubModelParameters() {
  if (modelModelica()->isDataStructInitialized()) {
    const std::shared_ptr<ParametersSet> mergedParametersSet = ParametersSetFactory::newParametersSet("merged_" + name());

    const std::unordered_map<string, ParameterModeler>& parameters = getParametersDynamic();

    createParametersValueSet(parameters, mergedParametersSet);

    modelModelica()->setParameters(mergedParametersSet);

    // parameters (number and order = those of the .mo file)
    // --------------------------------------------------
    // apparently problem of scheduling of inits in WTO
    for (int i = 0; i < 2; ++i) {
      modelModelica()->initRpar();
    }
  }
}

void
ModelManager::associateBuffers() {
  if (modelInitUsed_) {
    yLocalInit_.resize(dataInit_->nbVars);
    ypLocalInit_.resize(dataInit_->nbVars);
    zLocalInit_.resize(dataInit_->nbZ + dataInit_->modelData->nVariablesInteger);
    fLocalInit_.resize(dataInit_->nbF);

    dataInit_->localData[0]->realVars = static_cast<modelica_real*>(0);
    dataInit_->localData[0]->derivativesVars = static_cast<modelica_real*>(0);
    dataInit_->localData[0]->discreteVars = static_cast<modelica_real*>(0);

    if (!yLocalInit_.empty())
      dataInit_->localData[0]->realVars = yLocalInit_.data();
    if (!ypLocalInit_.empty())
      dataInit_->localData[0]->derivativesVars = ypLocalInit_.data();
    if (!zLocalInit_.empty())
      dataInit_->localData[0]->discreteVars = zLocalInit_.data();

    if (dataInit_->modelData->nVariablesInteger > 0) {
      const int offset = dataInit_->nbZ;
      dataInit_->localData[0]->integerDoubleVars = &(zLocalInit_[offset]);
    }
  } else {
    dataDyn_->localData[0]->realVars = &(yLocal_[0]);

    dataDyn_->localData[0]->derivativesVars = &(ypLocal_[0]);
    dataDyn_->localData[0]->discreteVars = &(zLocal_[0]);

    if (dataDyn_->modelData->nVariablesInteger > 0) {
      const int offset = dataDyn_->nbZ;
      dataDyn_->localData[0]->integerDoubleVars = &(zLocal_[offset]);
    }

    if (calculatedVars_.empty())
      calculatedVars_.assign(dataDyn_->nbCalculatedVars, 0);
  }
}

void
ModelManager::getSize() {
  sizeF_ = data()->nbF;
  sizeZ_ = static_cast<unsigned int>(data()->nbZ + modelData()->nVariablesInteger);  ///< Z in dynawo = Z in Modelica + I in Modelica
  sizeG_ = static_cast<unsigned int>(modelData()->nZeroCrossings + data()->nbDelays);
  sizeMode_ = data()->nbModes;
  sizeY_ = data()->nbVars;
  sizeCalculatedVar_ = data()->nbCalculatedVars;
  if (calculatedVars_.empty() && !modelInitUsed_)
    calculatedVars_.assign(sizeCalculatedVar_, 0);
}

void
ModelManager::evalF(double t, propertyF_t type) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::evalF");
#endif
  setManagerTime(t);

  modelModelica()->setFomc(fLocal_, type);
}

bool
ModelManager::hasDataCheckCoherence() const {
  return modelModelica()->hasCheckDataCoherence();
}

void
ModelManager::checkDataCoherence(const double t) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::checkDataCoherence");
#endif

  setManagerTime(t);

  modelModelica()->checkDataCoherence();
}

void
ModelManager::checkParametersCoherence() const {
  modelModelica()->checkParametersCoherence();
}

void
ModelManager::setFequations() {
  modelModelicaDynamic()->setFequations(fEquationIndex_);
}

void
ModelManager::setGequations() {
  modelModelicaDynamic()->setGequations(gEquationIndex_);
  for (long i = 0; i < static_cast<long>(data()->nbDelays); ++i) {
    gEquationIndex_[static_cast<int>(modelData()->nZeroCrossings + i)] = "Root equation for delay " + std::to_string(i);
  }
}

void
ModelManager::setFequationsInit() {
  if (hasInit())
    modelModelicaInit()->setFequations(fEquationInitIndex_);
}

void
ModelManager::setGequationsInit() {
  if (hasInit())
    modelModelicaInit()->setGequations(gEquationInitIndex_);
}


#ifdef _ADEPT_

void
ModelManager::evalF(const double t, const vector<adept::adouble>& y,
        const vector<adept::adouble>& yp, vector<adept::adouble>& f) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::evalF adept");
#endif
  setManagerTime(t);

  modelModelica()->evalFAdept(y, yp, f);
#ifdef _DEBUG_
  for (unsigned int i = 0; i < sizeF(); i++) {
    const double term = f[i].value();
    if (isnan(term) || isinf(term)) {
       throw DYNError(Error::MODELER, ResidualWithNanInf, name(), modelType(), staticId(), i, getFequationByLocalIndex(i));  // i is local index
    }
  }
#endif
}

void
ModelManager::evalJtAdept(const double t, double* y, double* yp, const double cj, SparseMatrix& Jt, const int rowOffset, const bool complete) {
  if (sizeY() == 0)
    return;

  try {
    const int nbInput = sizeY() + sizeY();  // Y and Y '
    const int nbOutput = sizeY();
    const int coeff = complete ? 1: 0;  // complete => jacobian @F/@y + cj.@F/@Y' else @F/@Y'
    vector<double> jac(nbInput * nbOutput);

    adept::Stack stack;
    stack.activate();
    vector<adept::adouble> x(sizeY());
    adept::set_values(&x[0], sizeY(), y);

    vector<adept::adouble> xp(sizeY());
    adept::set_values(&xp[0], sizeY(), yp);

    stack.new_recording();
    vector<adept::adouble> output(nbOutput);
    evalF(t, x, xp, output);
    stack.independent(&x[0], static_cast<adept::uIndex>(x.size()));
    stack.independent(&xp[0], static_cast<adept::uIndex>(xp.size()));
    stack.dependent(&output[0], nbOutput);
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
    Timer* timer1 = new Timer("ModelManager::evalJtAdept reading");
#endif
    stack.jacobian(&jac[0]);
    stack.pause_recording();
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
    delete timer1;
#endif

    const int offsetJPrim = sizeY() * sizeY();

    // BUBU TEMP(#3874) BUBUJAC: compare the Adept Jacobian with finite differences of evalF, in the BUBU time window.
    // Enabled with DYN_CHECK_JT=all or DYN_CHECK_JT=<substring of the model name>.
    static const char* bubuCheckJt = std::getenv("DYN_CHECK_JT");
    if (bubuCheckJt != nullptr && complete && bubuInWindow(t)
        && (std::string(bubuCheckJt) == "all" || name().find(bubuCheckJt) != std::string::npos)) {
      const unsigned nF = sizeF();
      const unsigned nY = sizeY();
      std::vector<double> fSave(fLocal_, fLocal_ + nF);
      invalidateCalculatedVarsBuffer();
      evalF(t, UNDEFINED_EQ);
      const std::vector<double> f0(fLocal_, fLocal_ + nF);
      std::vector<double> dFdy(nF);
      std::vector<double> dFdyp(nF);
      unsigned bubuNbMismatches = 0;
      for (unsigned j = 0; j < nY; ++j) {
        for (int pass = 0; pass < 2; ++pass) {
          double* v = (pass == 0) ? &yLocal_[j] : &ypLocal_[j];
          std::vector<double>& d = (pass == 0) ? dFdy : dFdyp;
          const double save = *v;
          const double h = 1e-7 * std::max(1., std::fabs(save));
          *v = save + h;
          invalidateCalculatedVarsBuffer();
          evalF(t, UNDEFINED_EQ);
          for (unsigned i = 0; i < nF; ++i)
            d[i] = (fLocal_[i] - f0[i]) / h;
          *v = save;
        }
        for (unsigned i = 0; i < nF; ++i) {
          const double ad = jac[i + j * sizeY()] + cj * jac[i + j * sizeY() + offsetJPrim];
          const double fd = dFdy[i] + cj * dFdyp[i];
          if (std::fabs(ad - fd) > 1e-3 * std::max(1., std::max(std::fabs(ad), std::fabs(fd)))) {
            ++bubuNbMismatches;
            std::string eqName = "?";
            try { eqName = getFequationByLocalIndex(static_cast<int>(i)); } catch (...) {}
            std::cerr << "BUBUJAC " << name() << " t=" << std::setprecision(12) << t << " cj=" << cj << " F[" << i << "] " << eqName
                      << " | y[" << j << "] " << (j < xNames().size() ? xNames()[j] : std::string("?"))
                      << " adept=" << ad << " fd=" << fd << std::endl;
          }
        }
      }
      invalidateCalculatedVarsBuffer();
      std::copy(fSave.begin(), fSave.end(), fLocal_);
      std::cerr << "BUBUJAC checked " << name() << " t=" << std::setprecision(12) << t << " cj=" << cj << " sizeY=" << nY
                << " mismatches=" << bubuNbMismatches << std::endl;
    }

#if defined(_DEBUG_) || defined(PRINT_TIMERS)
    Timer* timer3 = new Timer("ModelManager::evalJtAdept filling");
#endif

    // comparison of the symbolic Jacobian generated by OpenModelica with the Adept one (Adept stays the reference used by the
    // solver). Enabled with the environment variable DYN_CHECK_SYMBOLIC_JT (all models, or only the models whose name contains
    // its value). Each mismatching (equation, variable) pair is reported once per model.
    static const char* checkSymbolicJt = std::getenv("DYN_CHECK_SYMBOLIC_JT");
    const bool compareWithSymbolicJt = checkSymbolicJt != nullptr
        && (std::string(checkSymbolicJt).empty() || std::string(checkSymbolicJt) == "all" || name().find(checkSymbolicJt) != std::string::npos);
    // symbolic Jacobian, column by column: symbolicJt[i + j * sizeF()] = dF[i]/dY[j]
    std::vector<double> symbolicJt;
    if (compareWithSymbolicJt) {
      // the generated evalJacobianColumn reads the calculated variables through the cache (getCalculatedVar)
      if (!calculatedVarsUpToDate_) {
        evalCalculatedVars();
        calculatedVarsUpToDate_ = true;
      }
      if (symbolicJacobianEntriesByVariable_.empty())
        initSymbolicJacobian();
      const std::size_t nbF = sizeF();
      symbolicJt.assign(nbF * sizeY(), 0.);
      std::vector<double> column(nbF);
      std::vector<double> columnWithoutCj(nbF);
      for (unsigned int j = 0; j < sizeY(); ++j) {
        modelModelica()->evalJacobianColumn(static_cast<int>(j), cj, column);
        if (!complete) {
          // only the part of the derivative with respect to y'
          modelModelica()->evalJacobianColumn(static_cast<int>(j), 0., columnWithoutCj);
          for (std::size_t i = 0; i < nbF; ++i)
            column[i] -= columnWithoutCj[i];
        }
        std::copy(column.begin(), column.end(), symbolicJt.begin() + j * nbF);
      }
    }

    for (unsigned int i = 0; i < sizeF(); ++i) {
      Jt.changeCol();
      for (unsigned int j = 0; j < sizeY(); ++j) {
        const int indice = i + j * sizeY();
        const double term = coeff * jac[indice] + cj * jac[indice + offsetJPrim];

        if (compareWithSymbolicJt) {
          const double termSymbolic = symbolicJt[i + j * sizeF()];
          if (!doubleEquals(term, termSymbolic) && symbolicJtMismatchesReported_.insert(std::make_pair(i, j)).second)
            Trace::warn() << DYNLog(JacobianSymbolicMismatch, name(), t, i, j, termSymbolic, term, jac[indice], jac[indice + offsetJPrim])
                          << Trace::endline;
          // a term that Adept finds non zero must be in the structure of the symbolic Jacobian
          const bool inStructure = i < symbolicJacobianStructure_.size()
              && std::binary_search(symbolicJacobianStructure_[i].begin(), symbolicJacobianStructure_[i].end(), static_cast<int>(j));
          if (term != 0. && !inStructure && symbolicJtStructureMissesReported_.insert(std::make_pair(i, j)).second)
            Trace::warn() << DYNLog(JacobianTermNotInSymbolicStructure, name(), t, i, j, term) << Trace::endline;
        }
#ifdef _DEBUG_
        if (isnan(term) || isinf(term)) {
          throw DYNError(Error::MODELER, JacobianWithNanInf, name(), modelType(), staticId(), i, getFequationByLocalIndex(i), j);   // i is local index
        }
#endif
        // Only exact zeros are skipped: a small derivative may be a genuine term of the problem,
        // dropping it below the simulation precision may make the Jacobian singular
        if (term != 0.)
          Jt.addStructuralTerm(j + rowOffset, term);
      }
    }

#if defined(_DEBUG_) || defined(PRINT_TIMERS)
    delete timer3;
#endif
  } catch (adept::stack_already_active & e) {
    std::cerr << "Error :" << e.what() << std::endl;
    throw DYNError(DYN::Error::MODELER, AdeptFailure);
  } catch (adept::autodiff_exception & e) {
    std::cerr << "Error :" << e.what() << std::endl;
    throw DYNError(DYN::Error::MODELER, AdeptFailure);
  }
}
#endif

void
ModelManager::initSymbolicJacobian() {
  symbolicJacobianStructure_.clear();
  modelModelica()->getJacobianStructure(symbolicJacobianStructure_);
  symbolicJacobianStructure_.resize(sizeF());
  symbolicJacobianEntriesByVariable_.assign(sizeY(), std::vector<std::pair<unsigned int, unsigned int> >());
  symbolicJacobianValues_.assign(sizeF(), std::vector<double>());
  for (unsigned int i = 0; i < sizeF(); ++i) {
    // increasing variables in each column of Jt, as with Adept
    std::vector<int>& variables = symbolicJacobianStructure_[i];
    std::sort(variables.begin(), variables.end());
    symbolicJacobianValues_[i].assign(variables.size(), 0.);
    for (unsigned int k = 0; k < variables.size(); ++k)
      symbolicJacobianEntriesByVariable_[variables[k]].push_back(std::make_pair(i, k));
  }
  symbolicJacobianColumn_.assign(sizeF(), 0.);
  symbolicJacobianColumnWithoutCj_.assign(sizeF(), 0.);
}

void
ModelManager::evalJtSymbolic(const double cj, SparseMatrix& Jt, const int rowOffset, const bool complete) {
  if (sizeY() == 0)
    return;
  if (symbolicJacobianEntriesByVariable_.empty())
    initSymbolicJacobian();
  // the generated evalJacobianColumn reads the calculated variables through the cache (getCalculatedVar)
  if (!calculatedVarsUpToDate_) {
    evalCalculatedVars();
    calculatedVarsUpToDate_ = true;
  }

  for (unsigned int j = 0; j < sizeY(); ++j) {
    const std::vector<std::pair<unsigned int, unsigned int> >& entries = symbolicJacobianEntriesByVariable_[j];
    if (entries.empty())
      continue;  // no equation depends on this variable
    modelModelica()->evalJacobianColumn(static_cast<int>(j), cj, symbolicJacobianColumn_);
    if (!complete)  // only cj * dF/dY': the part without cj is removed
      modelModelica()->evalJacobianColumn(static_cast<int>(j), 0., symbolicJacobianColumnWithoutCj_);
    for (const auto& entry : entries) {
      double value = symbolicJacobianColumn_[entry.first];
      if (!complete) {
        const double withCj = symbolicJacobianColumn_[entry.first];
        const double withoutCj = symbolicJacobianColumnWithoutCj_[entry.first];
        value = withCj - withoutCj;
        // rounding residue of (A + cj.B) - A when B == 0: not a dependency on y' (a term smaller than that is not
        // representable in the column of the complete jacobian either)
        if (std::fabs(value) <= 8. * std::numeric_limits<double>::epsilon() * std::max(std::fabs(withCj), std::fabs(withoutCj)))
          value = 0.;
      }
      symbolicJacobianValues_[entry.first][entry.second] = value;
    }
  }

  for (unsigned int i = 0; i < sizeF(); ++i) {
    Jt.changeCol();
    const std::vector<int>& variables = symbolicJacobianStructure_[i];
    for (unsigned int k = 0; k < variables.size(); ++k) {
      const double term = symbolicJacobianValues_[i][k];
#ifdef _DEBUG_
      if (isnan(term) || isinf(term)) {
        throw DYNError(Error::MODELER, JacobianWithNanInf, name(), modelType(), staticId(), i, getFequationByLocalIndex(i), variables[k]);  // i is local index
      }
#endif
      // the structure is the one of the complete jacobian: in the jacobian prim, only the dependencies on y' are written
      if (complete || term != 0.)
        Jt.addStructuralTerm(variables[k] + rowOffset, term);
    }
  }
}

void
ModelManager::evalG(const double t) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::evalG");
#endif
  setManagerTime(t);

  // BUBU TEMP(#3874): check that the cached calculated variables are fresh
  static const char* bubuCheckRel = std::getenv("DYN_CHECK_REL");
  const bool bubuActive = bubuCheckRel != nullptr && name().find(bubuCheckRel) != std::string::npos && bubuInWindow(t);
  if (bubuActive && calculatedVarsUpToDate_ && !modelInitUsed_) {
    const std::vector<double> cached(calculatedVars_);
    for (unsigned i = 0; i < cached.size(); ++i) {
      const double fresh = modelModelica()->evalCalculatedVarI(i);
      if (std::fabs(fresh - cached[i]) > 1e-12 * std::max(1., std::fabs(fresh)))
        std::cerr << "BUBUCACHE(evalG) " << name() << " t=" << std::setprecision(10) << t << " calcVar[" << i << "] "
                  << (i < getCalculatedVarNames().size() ? getCalculatedVarNames()[i] : std::string("?"))
                  << " cached=" << cached[i] << " fresh=" << fresh << std::endl;
    }
    calculatedVars_ = cached;
  }

  if (!calculatedVarsUpToDate_) {
    evalCalculatedVars();
    calculatedVarsUpToDate_ = true;
  }
  modelModelica()->setGomc(gLocal_);
  delayManager_.setGomc(gLocal_, modelData()->nZeroCrossings, t);

  bubuDumpValues("evalG", t);
  bubuWatch("evalG", t);
  // BUBU TEMP(#3874): root functions whose sign changed since the previous evalG of this model
  if (bubuActive && !modelInitUsed_) {
    static std::map<std::string, std::vector<int> > bubuPreviousG;
    std::vector<int>& previous = bubuPreviousG[name()];
    if (previous.size() != sizeG())
      previous.assign(sizeG(), 0);
    for (unsigned i = 0; i < sizeG(); ++i) {
      const int current = static_cast<int>(gLocal_[i]);
      if (previous[i] != 0 && previous[i] != current) {
        std::string gName = "?";
        try { gName = getGequationByLocalIndex(static_cast<int>(i)); } catch (...) {}
        std::cerr << "BUBUG " << name() << " t=" << std::setprecision(10) << t << " g[" << i << "] " << previous[i] << " -> " << current
                  << " : " << gName << std::endl;
      }
      previous[i] = current;
    }
  }

  for (auto it : cstrMins_) {
    double currValue = data()->localData[0]->realVars[it.first];
    cstrMins_[it.first] = std::min(cstrMins_[it.first], currValue);
    cstrMaxs_[it.first] = std::max(cstrMaxs_[it.first], currValue);
  }
}

void
ModelManager::evalJt(const double t, const double cj, const int rowOffset, SparseMatrix& jt) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::evalJ");
#endif

  if (getJacobianType() == JACOBIAN_SYMBOLIC) {
    evalJtSymbolic(cj, jt, rowOffset, true);
    return;
  }

#ifdef _ADEPT_
  evalJtAdept(t, yLocal_, ypLocal_, cj, jt, rowOffset, true);
#endif
}

void
ModelManager::evalJtPrim(const double t, const double cj, const int rowOffset, SparseMatrix& jtPrim) {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::evalJPrim");
#endif

  if (getJacobianType() == JACOBIAN_SYMBOLIC) {
    evalJtSymbolic(cj, jtPrim, rowOffset, false);
    return;
  }

#ifdef _ADEPT_
  evalJtAdept(t, yLocal_, ypLocal_, cj, jtPrim, rowOffset, false);
#else
  // Assert when Adept wasn't used
  assert(0 && "evalJt : Adept not used");
#endif
}

void
ModelManager::evalZ(const double t) {
  if (sizeZ() > 0) {
    setManagerTime(t);

    // setZomc reads the calculated variables through the cache (getCalculatedVar).
    // The cache is not invalidated after setZomc: like algebraic variables, calculated variables keep
    // their values during the discrete iterations at a given time and are only recomputed once y changes
    if (!calculatedVarsUpToDate_) {
      evalCalculatedVars();
      calculatedVarsUpToDate_ = true;
    }
    modelModelica()->setZomc();
  }
}

modeChangeType_t
ModelManager::evalMode(const double t) {
  modeChangeType_t delay_mode = delayManager_.evalMode(t, name());

  // the generated evalMode reads the calculated variables through the cache (getCalculatedVar)
  if (!calculatedVarsUpToDate_) {
    evalCalculatedVars();
    calculatedVarsUpToDate_ = true;
  }

  // BUBU TEMP(#3874): relations and discrete variables that changed, with the returned mode
  const modeChangeType_t bubuMode = modelModelica()->evalMode(t);
  static const char* bubuCheckRel = std::getenv("DYN_CHECK_REL");
  if (bubuCheckRel != nullptr && name().find(bubuCheckRel) != std::string::npos && bubuInWindow(t) && !modelInitUsed_) {
    std::cerr << "BUBUMODE " << name() << " t=" << std::setprecision(10) << t << " mode=" << static_cast<int>(bubuMode)
              << " delayMode=" << static_cast<int>(delay_mode) << std::endl;
    for (long i = 0; i < static_cast<long>(modelData()->nRelations); ++i)
      if (simulationInfo()->relations[i] != simulationInfo()->relationsPre[i])
        std::cerr << "BUBUREL " << name() << " t=" << t << " relation " << i << " : " << static_cast<int>(simulationInfo()->relationsPre[i])
                  << " -> " << static_cast<int>(simulationInfo()->relations[i]) << std::endl;
    for (int i = 0; i < data()->nbZ; ++i)
      if (doubleNotEquals(data()->localData[0]->discreteVars[i], simulationInfo()->discreteVarsPre[i]))
        std::cerr << "BUBUZ " << name() << " t=" << t << " z[" << i << "] "
                  << (static_cast<unsigned>(i) < zNames().size() ? zNames()[i] : std::string("?"))
                  << " : " << simulationInfo()->discreteVarsPre[i] << " -> " << data()->localData[0]->discreteVars[i] << std::endl;
  }
  bubuDumpValues("evalMode", t);
  bubuWatch("evalMode", t);
  return std::max(delay_mode, bubuMode);
}

void
ModelManager::getY0() {
  simulationInfo()->initial = true;

  setManagerTime(getCurrentTime());

  if (!withLoadedVariables_) {
    modelModelica()->setY0omc();
  }

  evalCalculatedVars();

  simulationInfo()->initial = false;
}

void
ModelManager::evalStaticYType() {
  modelModelica()->evalStaticYType_omc(yType_);
}

void
ModelManager::evalStaticFType() {
  modelModelica()->evalStaticFType_omc(fType_);
}

void
ModelManager::evalDynamicYType() {
  modelModelica()->evalDynamicYType_omc(yType_);
}

void
ModelManager::evalDynamicFType() {
  modelModelica()->evalDynamicFType_omc(fType_);
}


void
ModelManager::collectSilentZ(BitMask* silentZTable) {
  modelModelica()->collectSilentZ(silentZTable);
}

void
ModelManager::setSharedParametersDefaultValues(const bool isInit, const parameterOrigin_t& origin) {
  ModelModelica * model = isInit ? modelModelicaInit() : modelModelicaDynamic();
  const std::shared_ptr<parameters::ParametersSet> sharedParametersInitialValues = model->setSharedParametersDefaultValues();
  const std::unordered_map<string, ParameterModeler>& parameters = isInit ? getParametersInit() : getParametersDynamic();

  for (const auto& parameterPair : parameters) {
    const ParameterModeler& currentParameter = parameterPair.second;
    const string& paramName = currentParameter.getName();

    if (currentParameter.isUnitary() && sharedParametersInitialValues->hasParameter(paramName)) {
      switch (currentParameter.getValueType()) {
      case VAR_TYPE_BOOL:
      {
        const bool value = sharedParametersInitialValues->getParameter(paramName)->getBool();
        setParameterValue(paramName, origin, value, isInit);
        break;
      }
      case VAR_TYPE_INT:
      {
        const int value = sharedParametersInitialValues->getParameter(paramName)->getInt();
        setParameterValue(paramName, origin, value, isInit);
        break;
      }
      case VAR_TYPE_DOUBLE:
      {
        const double& value = sharedParametersInitialValues->getParameter(paramName)->getDouble();
        setParameterValue(paramName, origin, value, isInit);
        break;
      }
      case VAR_TYPE_STRING:
      {
        const string& value = sharedParametersInitialValues->getParameter(paramName)->getString();
        setParameterValue(paramName, origin, value, isInit);
        break;
      }
      }
    }
  }
}

void
ModelManager::initParams() {
  // calculatedVarsUpToDate_ is shared by calculatedVarsInit_ and calculatedVars_: reset it whenever the active buffer changes
  invalidateCalculatedVarsBuffer();
  if (!hasInit()) {
    modelInitUsed_ = false;
    return;  // no init model => nothing to do
  } else {
    modelInitUsed_ = true;
  }

  std::shared_ptr<ParametersSet> mergedParametersSet = ParametersSetFactory::newParametersSet("merged_" + name());
  const std::unordered_map<string, ParameterModeler>& parametersInit = getParametersInit();
  createParametersValueSet(parametersInit, mergedParametersSet);

  modelModelica()->setParameters(mergedParametersSet);

  // apparently problem of scheduling of inits in OMC
  for (int i = 0; i < 2; ++i) {
    modelModelica()->initRpar();
  }
  modelModelica()->callCustomParametersConstructors();

  // init local sizes for init values
  getSize();

  // block init for calculation
  setManagerTime(getCurrentTime());

  associateBuffers();
  // call the parameter calculation method
  solveParameters();
  try {
    checkDataCoherence(getCurrentTime());
    checkParametersCoherence();
  } catch (const MessageError& Msg) {
    Trace::error() << Msg.what() << Trace::endline;
    throw DYNError(Error::MODELER, ErrorInit, modelType(), name());
  } catch (const Terminate& Msg) {
    Trace::error() << Msg.what() << Trace::endline;
    throw DYNError(Error::MODELER, ErrorInit, modelType(), name());
  } catch (const Error& Msg) {
    Trace::error() << Msg.what() << Trace::endline;
    throw DYNError(Error::MODELER, ErrorInit, modelType(), name());
  }

  modelInitUsed_ = false;
  invalidateCalculatedVarsBuffer();
#ifdef _ADEPT_
  // the (equation, variable) pairs of the init model have nothing to do with those of the dynamic model
  symbolicJtMismatchesReported_.clear();
  symbolicJtStructureMissesReported_.clear();
#endif
  // the structure of the init model is not the one of the dynamic model: it is read again at the next evaluation
  symbolicJacobianStructure_.clear();
  symbolicJacobianEntriesByVariable_.clear();
  symbolicJacobianValues_.clear();
}

void
ModelManager::dumpParameters(map< string, string >& mapParameters) {
  stringstream parameters;
  boost::archive::binary_oarchive os(parameters);

  string cSum = "";
  string cSumInit = "";
  if (hasInit()) {
    modelModelicaInit()->checkSum(cSumInit);
  }

  modelModelicaDynamic()->checkSum(cSum);

  unsigned int nb = static_cast<unsigned int>(modelData()->nParametersReal);
  vector<double> params(nb, 0.);
  std::copy(simulationInfo()->realParameter, simulationInfo()->realParameter + nb, params.begin());

  nb = static_cast<unsigned int>(modelData()->nParametersBoolean);
  vector<bool> paramsBool(nb, false);
  std::copy(simulationInfo()->booleanParameter, simulationInfo()->booleanParameter + nb, paramsBool.begin());

  nb = static_cast<unsigned int>(modelData()->nParametersInteger);
  vector<int> paramsInt(nb, 0);
  std::copy(simulationInfo()->integerParameter, simulationInfo()->integerParameter + nb, paramsInt.begin());

  // same method can't be applied to string due to the implicit cast from
  // modelica_string to string
  vector<string> paramsString;
  for (unsigned int i = 0; i < modelData()->nParametersString; ++i) {
    paramsString.push_back(simulationInfo()->stringParameter[i]);
  }
  std::vector<std::string> delays = delayManager_.dumpDelays();
  for (const auto& delay : delays) {
    paramsString.push_back(delay);
  }

  os << cSum;
  os << cSumInit;
  os << params;
  os << paramsBool;
  os << paramsInt;
  os << paramsString;

  mapParameters[ parametersFileName() ] = parameters.str();
}

void ModelManager::writeParametersFinalValues() {
  const std::unordered_map<string, ParameterModeler>& parameters = getParametersDynamic();
  // in the OpenModelica-generated code
  // parameters are ordered as real first, then boolean, then integer
  const unsigned int nbParamsReal = static_cast<unsigned int>(modelData()->nParametersReal);
  const unsigned int nbParamsBool = static_cast<unsigned int>(modelData()->nParametersBoolean);
  const unsigned int nbParamsInt = static_cast<unsigned int>(modelData()->nParametersInteger);
  for (const auto& parameterPair : parameters) {
    const ParameterModeler& currentParameter = parameterPair.second;
    const unsigned int i = currentParameter.getIndex();
    const string& currentParameterName = currentParameter.getName();
    if (i < nbParamsReal) {
      const unsigned int localRealIndex = i;
      switch (currentParameter.getValueType()) {
        case VAR_TYPE_DOUBLE:
        {
          setFinalParameter(currentParameterName, simulationInfo()->realParameter[localRealIndex]);
          break;
        }
        case VAR_TYPE_INT:
        {
          setFinalParameter(currentParameterName, static_cast<int> (simulationInfo()->realParameter[localRealIndex]));
          break;
        }
        case VAR_TYPE_BOOL:
        {
          setFinalParameter(currentParameterName, toNativeBool(simulationInfo()->realParameter[localRealIndex]));
          break;
        }
        case VAR_TYPE_STRING:
        {
          throw DYNError(Error::MODELER, ParameterInvalidTypeRequested, currentParameter.getName(), typeVarC2Str(currentParameter.getValueType()), "DOUBLE");
        }
      }
    } else if (i < nbParamsReal + nbParamsBool) {
      const unsigned int localBooleanIndex = i - nbParamsReal;
      assert(localBooleanIndex < nbParamsBool);
      if (currentParameter.getValueType() != VAR_TYPE_BOOL)
        throw DYNError(Error::MODELER, ParameterInvalidTypeRequested, currentParameter.getName(), typeVarC2Str(currentParameter.getValueType()), "BOOL");

      setFinalParameter(currentParameterName, simulationInfo()->booleanParameter[localBooleanIndex]);
    } else if (i < nbParamsReal + nbParamsBool + nbParamsInt) {
      const unsigned int localIntegerIndex = i - nbParamsReal - nbParamsBool;
      assert(localIntegerIndex < nbParamsInt);
      if (currentParameter.getValueType() != VAR_TYPE_INT)
        throw DYNError(Error::MODELER, ParameterInvalidTypeRequested, currentParameter.getName(), typeVarC2Str(currentParameter.getValueType()), "INT");

      setFinalParameter(currentParameterName, simulationInfo()->integerParameter[localIntegerIndex]);
    }
  }
}

void ModelManager::getSubModelParameterValue(const string& nameParameter, std::string& value, bool& found) {
  found = hasParameterDynamic(nameParameter);
  if (found) {
    const ParameterModeler& parameter = findParameterDynamic(nameParameter);
    // check that the final parameters values have been filled : if not, fill them
    if (!parameter.hasOrigin(FINAL)) {
      writeParametersFinalValues();
    }

    if (parameter.getValueType() == VAR_TYPE_STRING)
      value = parameter.getValue<std::string>();
    else
      value = DYN::double2String(parameter.getDoubleValue());
  }
}

void
ModelManager::dumpVariables(map< string, string >& mapVariables) {
  stringstream values;
  boost::archive::binary_oarchive os(values);

  string cSum = "";
  string cSumInit = "";
  if (hasInit()) {
    modelModelicaInit()->checkSum(cSumInit);
  }
  modelModelicaDynamic()->checkSum(cSum);

  unsigned int nb = static_cast<unsigned int>(modelData()->nVariablesReal);
  vector<double> valuesReal(nb, 0.);
  std::copy(data()->localData[0]->realVars, data()->localData[0]->realVars + nb, valuesReal.begin());

  vector<double> valuesDerivatives(nb, 0.);
  std::copy(data()->localData[0]->derivativesVars, data()->localData[0]->derivativesVars + nb, valuesDerivatives.begin());

  nb = static_cast<unsigned int>(modelData()->nVariablesBoolean);
  vector<bool> valuesBool(nb, false);
  std::copy(data()->localData[0]->booleanVars, data()->localData[0]->booleanVars + nb, valuesBool.begin());

  nb = static_cast<unsigned int>(modelData()->nVariablesInteger);
  vector<double> valuesInt(nb, 0);
  std::copy(data()->localData[0]->integerDoubleVars, data()->localData[0]->integerDoubleVars + nb, valuesInt.begin());

  nb = data()->nbZ;
  vector<double> valuesDiscreteReal(nb, 0.);
  std::copy(data()->localData[0]->discreteVars, data()->localData[0]->discreteVars + nb, valuesDiscreteReal.begin());

  vector<double> constCalcVars(data()->constCalcVars.size(), 0.);
  std::copy(data()->constCalcVars.begin(), data()->constCalcVars.end(), constCalcVars.begin());

  vector<double> valuesRoots(sizeG_, 0.);
  std::copy(gLocal_, gLocal_ + sizeG_, valuesRoots.begin());

  nb = static_cast<unsigned int>(modelData()->nRelations);
  vector<bool> valuesRelations(modelData()->nRelations, false);
  std::copy(simulationInfo()->relations, simulationInfo()->relations + nb, valuesRelations.begin());

  os << cSum;
  os << cSumInit;
  os << valuesReal;
  os << valuesBool;
  os << valuesInt;
  os << valuesDiscreteReal;
  os << valuesDerivatives;
  os << constCalcVars;
  os << valuesRoots;
  os << valuesRelations;

  mapVariables[ variablesFileName() ] = values.str();
}

void
ModelManager::loadVariables(const string& variables) {
  setManagerTime(getCurrentTime());
  stringstream vars(variables);

  boost::archive::binary_iarchive is(vars);
  string cSumRead;
  string cSumInitRead;
  string cSumInit;
  string cSum;
  vector<double> valuesReal;
  vector<bool> valuesBool;
  vector<double> valuesInt;
  vector<double> valuesDiscreteReal;
  vector<double> valuesDerivatives;
  vector<double> constCalcVars;
  vector<double> valuesRoots;
  vector<bool> valuesRelations;

  is >> cSumRead;
  is >> cSumInitRead;

  is >> valuesReal;
  is >> valuesBool;
  is >> valuesInt;
  is >> valuesDiscreteReal;
  is >> valuesDerivatives;
  is >> constCalcVars;
  is >> valuesRoots;
  is >> valuesRelations;

  if (hasInit()) {
    modelModelicaInit()->checkSum(cSumInit);
  }
  modelModelicaDynamic()->checkSum(cSum);

  if (cSumRead != cSum || cSumInitRead != cSumInit)
    throw DYNError(Error::MODELER, WrongCheckSum, variablesFileName().c_str());

  if (static_cast<unsigned>(modelData()->nVariablesReal) != valuesReal.size())
    throw DYNError(Error::MODELER, WrongDataNum, variablesFileName().c_str());

  if (static_cast<unsigned>(modelData()->nVariablesInteger) != valuesInt.size())
    throw DYNError(Error::MODELER, WrongDataNum, variablesFileName().c_str());

  if (static_cast<unsigned>(modelData()->nVariablesBoolean) != valuesBool.size())
    throw DYNError(Error::MODELER, WrongDataNum, variablesFileName().c_str());

  if (static_cast<unsigned>(data()->nbZ) != valuesDiscreteReal.size())
    throw DYNError(Error::MODELER, WrongDataNum, variablesFileName().c_str());

  if (data()->constCalcVars.size() != constCalcVars.size())
    throw DYNError(Error::MODELER, WrongDataNum, variablesFileName().c_str());

  if (sizeG_ != valuesRoots.size())
    throw DYNError(Error::MODELER, WrongDataNum, variablesFileName().c_str());

  std::copy(valuesReal.begin(), valuesReal.end(), data()->localData[0]->realVars);
  std::copy(valuesDerivatives.begin(), valuesDerivatives.end(), data()->localData[0]->derivativesVars);
  std::copy(valuesInt.begin(), valuesInt.end(), data()->localData[0]->integerDoubleVars);
  std::copy(valuesBool.begin(), valuesBool.end(), data()->localData[0]->booleanVars);
  std::copy(valuesDiscreteReal.begin(), valuesDiscreteReal.end(), data()->localData[0]->discreteVars);
  std::copy(constCalcVars.begin(), constCalcVars.end(), data()->constCalcVars.begin());
  std::copy(valuesRoots.begin(), valuesRoots.end(), gLocal_);
  std::copy(valuesRelations.begin(), valuesRelations.end(), simulationInfo()->relations);
}

void
ModelManager::loadParameters(const string& parameters) {
  stringstream params(parameters);

  boost::archive::binary_iarchive is(params);

  string cSumRead;
  string cSumInitRead;
  vector<double> parameterDoubleValues;
  vector<bool> parameterBoolValues;
  vector<int> parameterIntValues;
  vector<string> parameterStringValues;
  is >> cSumRead;
  is >> cSumInitRead;

  is >> parameterDoubleValues;
  is >> parameterBoolValues;
  is >> parameterIntValues;
  is >> parameterStringValues;

  string cSum = "";
  string cSumInit = "";
  if (hasInit()) {
    modelModelicaInit()->checkSum(cSumInit);
  }

  modelModelicaDynamic()->checkSum(cSum);

  if (cSumRead != cSum || cSumInitRead != cSumInit)
    throw DYNError(Error::MODELER, WrongCheckSum, parametersFileName().c_str());

  if (parameterDoubleValues.size() != static_cast<unsigned>(modelData()->nParametersReal))
    throw DYNError(Error::MODELER, WrongDataNum, parametersFileName().c_str());

  if (parameterBoolValues.size() != static_cast<unsigned>(modelData()->nParametersBoolean))
    throw DYNError(Error::MODELER, WrongDataNum, parametersFileName().c_str());

  if (parameterIntValues.size() != static_cast<unsigned>(modelData()->nParametersInteger))
    throw DYNError(Error::MODELER, WrongDataNum, parametersFileName().c_str());

  if (parameterStringValues.size() < static_cast<unsigned>(modelData()->nParametersString))
    throw DYNError(Error::MODELER, WrongDataNum, parametersFileName().c_str());

  // loading of read parameters
  for (unsigned int i = 0; i < static_cast<unsigned>(modelData()->nParametersString); ++i)
    simulationInfo()->stringParameter[i] = parameterStringValues[i].c_str();

  std::vector<std::string> delay_def(parameterStringValues.begin() + static_cast<unsigned>(modelData()->nParametersString), parameterStringValues.end());

  if (!delayManager_.loadDelays(delay_def, getCurrentTime())) {
    throw DYNError(Error::MODELER, WrongDataNum, parametersFileName().c_str());
  }

  // To activate all delays
  delayManager_.evalMode(getCurrentTime(), name());

  // copy of loaded parameters in the map
  const std::unordered_map<string, ParameterModeler>& parametersMap = (this)->getParametersDynamic();
  // We need ordered parameters as Modelica structures are ordered in a certain way and we want to stick to this order to recover the param
  vector<string> parametersList(parametersMap.size(), "TMP");
  for (const auto& parameterPair : parametersMap) {
    const ParameterModeler& currentParameter = parameterPair.second;
    parametersList[currentParameter.getIndex()] = parameterPair.first;
  }
  for (unsigned int i = 0; i < modelData()->nParametersReal; ++i) {
    const ParameterModeler& currentParameter = parametersMap.at(parametersList[i]);
    switch (currentParameter.getValueType()) {
      case VAR_TYPE_DOUBLE:
      {
        setLoadedParameter(currentParameter.getName(), parameterDoubleValues[i]);
        break;
      }
      case VAR_TYPE_INT:
      {
        setLoadedParameter(currentParameter.getName(), static_cast<int> (parameterDoubleValues[i]));
        break;
      }
      case VAR_TYPE_BOOL:
      {
        setLoadedParameter(currentParameter.getName(), toNativeBool(parameterDoubleValues[i]));
        break;
      }
      case VAR_TYPE_STRING:
      {
        throw DYNError(Error::MODELER, ParameterInvalidTypeRequested, currentParameter.getName(), typeVarC2Str(currentParameter.getValueType()), "DOUBLE");
      }
    }
  }
  unsigned int offset = static_cast<unsigned int>(modelData()->nParametersReal);
  for (unsigned int i = 0; i < modelData()->nParametersBoolean; ++i) {
    setLoadedParameter(parametersList[i + offset], parameterBoolValues[i]);
  }
  offset += modelData()->nParametersBoolean;
  for (unsigned int i = 0; i < modelData()->nParametersInteger; ++i) {
    setLoadedParameter(parametersList[i + offset], parameterIntValues[i]);
  }
  offset += modelData()->nParametersInteger;
  for (unsigned int i = 0; i < modelData()->nParametersString; ++i) {
    setLoadedParameter(parametersList[i + offset], parameterStringValues[i]);
  }
}

void
ModelManager::solveParameters() {
#if defined(_DEBUG_) || defined(PRINT_TIMERS)
  Timer timer("ModelManager::solveParameters");
#endif
  Trace::debug() << "------------------------------" << Trace::endline;
  Trace::debug() << DYNLog(SolveParameters, name()) << Trace::endline;

  // values recovery and modes initialization
  double t0 = getCurrentTime();
  vector<double> zSave(sizeZ(), 0.);
  double* y = static_cast<double*>(0);
  double* yp = static_cast<double*>(0);
  double* z = static_cast<double*>(0);
  bool* zConnected = static_cast<bool*>(0);
  double* f = static_cast<double*>(0);
  if (!yLocalInit_.empty())
    y = &yLocalInit_[0];
  if (!ypLocalInit_.empty())
    yp = &ypLocalInit_[0];
  if (!zLocalInit_.empty())
    z = &zLocalInit_[0];
  if (!fLocalInit_.empty())
    f = &fLocalInit_[0];
  setBufferY(y, yp, 0);
  setBufferZ(z, zConnected, 0);
  setBufferF(f, 0);
  getY0();

  // computation of initial jroot, allow to find the correct value initial value of Z
  vector<state_g> g0(sizeG(), NO_ROOT);
  vector<state_g> g1(sizeG(), NO_ROOT);
  state_g* g0Safe = static_cast<state_g*>(0);
  state_g* g1Safe = static_cast<state_g*>(0);
  if (!g0.empty())
    g0Safe = &g0[0];
  if (!g1.empty())
    g1Safe = &g1[0];
  setBufferG(g0Safe, 0);

  // the init model is solved here without going through ModelMulti::copyContinuousVariables (the only other place
  // that invalidates the calculated-variable cache), so invalidate it each time y changes before evalG
  invalidateCalculatedVarsBuffer();
  evalG(t0);

  // computation of Z values
  evalZ(t0);

  // we loop until we find stable initial values (handle of dependencies Z->Y, Y->Z)
  bool stableRoot = true;
  bool zChange = false;
  int counter = 0;

  // test init model size
  if (sizeY() != sizeF())
    throw DYNError(Error::MODELER, SolverSubModelYvsF, name(), sizeY(), sizeF());

  SolverKINSubModel solver;
  solver.init(this, t0, y, f, localInitParameters_);
  int flag = KIN_SUCCESS;
  do {
    zSave = zLocalInit_;
    if (sizeMode() > 0)
      evalMode(t0);

    setBufferG(g0Safe, 0);
    invalidateCalculatedVarsBuffer();
    evalG(t0);
    rotateBuffers();

    try {
      flag = solver.solve();
    } catch (const MessageError& Msg) {
      Trace::error() << Msg.what() << Trace::endline;
      throw DYNError(Error::MODELER, ErrorInit, modelType(), name());
    } catch (const Terminate& Msg) {
      Trace::error() << Msg.what() << Trace::endline;
      throw DYNError(Error::MODELER, ErrorInit, modelType(), name());
    } catch (const Error& Msg) {
      Trace::error() << Msg.what() << Trace::endline;
      throw DYNError(Error::MODELER, ErrorInit, modelType(), name());
    }

    // Detection of potential root crossing
    setBufferG(g1Safe, 0);
    // Root evaluation after reinitialization
    // ---------------------------------------------
    invalidateCalculatedVarsBuffer();
    evalG(t0);

    // Detection of potential root crossing
    // ----------------------------------------------
    stableRoot = std::equal(g0.begin(), g0.end(), g1.begin());
#ifdef _DEBUG_
    if (!stableRoot) {
      vector<state_g>::const_iterator iG0(g0.begin());
      vector<state_g>::const_iterator iG1(g1.begin());
      int i = 0;
      for (; iG0 < g0.end(); ++iG0, ++iG1) {
        ++i;
        if ((*iG0) != (*iG1)) {
          Trace::debug() << DYNLog(UnstableRoot, i) << Trace::endline;
        }
      }
    }
#endif

    // if a root crossing is detected, update z and modes
    // -------------------------------------------------
    if (!stableRoot) {
      Trace::debug() << DYNLog(UnstableRootFound) << Trace::endline;
      evalZ(t0);

      if (sizeMode() > 0) {
        evalMode(t0);
      }
      rotateBuffers();
    } else {
      // case of function to compute discrete variables (used to transform for example)
      evalZ(t0);
    }

    zChange = (zSave != zLocalInit_);

    ++counter;
    if ( counter >= 10)
      throw  DYNError(Error::MODELER, UnstableRoots);
  } while (!stableRoot || zChange);
  if (flag < 0)
    Trace::warn() << DYNLog(SolveParametersError, name()) << Trace::endline;

#ifdef _DEBUG_
  setFequationsInit();
  double tolerance = 1e-4;
  const unsigned nbErr = 10;

  map<double, int> fErr;
  for (unsigned int i = 0; i < fLocalInit_.size(); ++i) {
    if (fabs(f[i]) > tolerance) {
      fErr.insert(std::make_pair(f[i], i));
    }
  }

  if (fErr.size() > 0) {
    unsigned i = 0;
    for (map<double, int>::const_iterator it = fErr.begin(); it != fErr.end() && i < nbErr; ++it, ++i) {
      Trace::debug() << DYNLog(SolveParametersFError, tolerance, it->second, it->first,
                                 getFequationByLocalIndex(it->second)) << Trace::endline;
    }
  }
#endif

  // copy of computed values in the parameters
  calculatedVarsInit_.resize(sizeCalculatedVar_, 0);
  modelModelica()->evalCalculatedVars(calculatedVarsInit_);
  setCalculatedParameters(yLocalInit_, zLocalInit_, calculatedVarsInit_);
  solver.clean();

  Trace::debug() << DYNLog(SolveParametersOK, name()) << Trace::endline;
}

void
ModelManager::setCalculatedParameters(vector<double>& y, vector<double>& z, const vector<double>& calculatedVars) {
  // Creates reversed alias map
  map<string, vector<shared_ptr<VariableAlias> > > reversedAlias;
  for (const auto& variableByNameInitPair : variablesByNameInit_) {
    // map of nativeVarName -> aliasNames
    if (variableByNameInitPair.second->isAlias()) {
      const shared_ptr<VariableAlias> variable = boost::dynamic_pointer_cast<VariableAlias>(variableByNameInitPair.second);
      const string& referenceVariableName = variable->getReferenceVariableName();
      if (reversedAlias.find(referenceVariableName) == reversedAlias.end()) {
        // First time the alias name is seen
        reversedAlias[referenceVariableName] = vector<shared_ptr<VariableAlias> >(1, variable);
      } else {
        // Alias value already exists
        reversedAlias[referenceVariableName].push_back(variable);
      }
    }
  }
  // Set calculated parameters
  setYCalculatedParameters(y, reversedAlias);
  setZCalculatedParameters(z, reversedAlias);
  createCalculatedParametersFromInitialCalculatedVariables(calculatedVars, reversedAlias);
  setInitialCalculatedParameters();
}

void
ModelManager::setYCalculatedParameters(vector<double>& y,
    const map<string, vector<shared_ptr<VariableAlias> > >& reversedAlias) {
  const vector<string>& xNamesInitial = xNamesInit();

  assert(xNamesInitial.size() == y.size());
  for (unsigned int i = 0; i < xNamesInitial.size(); ++i) {
    setCalculatedParameter(xNamesInitial[i], y[i]);
    // Export alias
    if (reversedAlias.find(xNamesInitial[i]) != reversedAlias.end()) {
      vector<shared_ptr<VariableAlias> > variables = reversedAlias.find(xNamesInitial[i])->second;
      for (const auto& variable : variables) {
        if (!variable->getNegated()) {  // Usual alias
          setCalculatedParameter(variable->getName(), y[i]);
        } else {  // Negated alias
          setCalculatedParameter(variable->getName(), -y[i]);
        }
      }
    }
  }
}

void
ModelManager::setZCalculatedParameters(vector<double>& z,
    const map<string, vector<shared_ptr<VariableAlias> > >& reversedAlias) {
  const vector<string>& zNamesInitial = zNamesInit();

  const auto& initVariables = variablesByNameInit();

  assert(zNamesInitial.size() == z.size());
  for (unsigned int i = 0; i < zNamesInitial.size(); ++i) {
    bool toConvertToBool = false;  // whether the variable is a Modelica boolean (described through discrete Real) and should be converted back to C++ boolean
    bool toConvertToInt = false;  // whether the variable is a Modelica integer
    const string& varName = zNamesInitial[i];

    // check whether the variable is an alias (in order to determine whether it is a boolean variable)
    string varNameForCheck = varName;
    if ((initVariables.find(varName) == initVariables.end()) && (reversedAlias.find(varName) != reversedAlias.end())) {
      vector<shared_ptr<VariableAlias> > variables = reversedAlias.find(varName)->second;
      for (const auto& variable : variables) {
        const string& tmpVarName = variable->getName();
        if (initVariables.find(tmpVarName) != initVariables.end()) {
          varNameForCheck = tmpVarName;
          break;
        }
      }
    }

    // Check whether there is a need to convert the variable to native boolean or to an integer
    if (initVariables.find(varNameForCheck) != initVariables.end()) {
      const shared_ptr<Variable> var = initVariables.find(varNameForCheck)->second;
      toConvertToBool = (var->getType() == BOOLEAN);
      toConvertToInt = (var->getType() == INTEGER);
    }

    // a ternary operator does not work here, because the types of toNativeBool(z[i]) and z[i] are different
    // as a result, toNativeBool(z[i]) would be cast as a double, leading to a downstream error ("expected bool, got double")
    if (toConvertToBool) {
      setCalculatedParameter(varName, toNativeBool(z[i]));
    } else if (toConvertToInt) {
      setCalculatedParameter(varName, static_cast<int> (z[i]));
    } else {
      setCalculatedParameter(varName, z[i]);
    }


    // Export alias
    if (reversedAlias.find(varName) != reversedAlias.end()) {
      vector<shared_ptr<VariableAlias> > variables = reversedAlias.find(varName)->second;
      for (const auto& variable : variables) {
        const double zVal = variable->getNegated() ? - z[i] : z[i];
        if (toConvertToBool) {
          setCalculatedParameter(variable->getName(), toNativeBool(zVal));
        } else if (toConvertToInt) {
          setCalculatedParameter(variable->getName(), static_cast<int> (zVal));
        } else {
          setCalculatedParameter(variable->getName(), zVal);
        }
      }
    }
  }
}

void
ModelManager::setInitialCalculatedParameters() {
  const std::unordered_map<string, ParameterModeler>& parametersMap = getParametersInit();
  // We need ordered parameters as Modelica structures are ordered in a certain way and we want to stick to this order to recover the param
  vector<string> parametersInitial(parametersMap.size(), "TMP");
  for (const auto& parameterPair : parametersMap) {
    const ParameterModeler& currentParameter = parameterPair.second;
    parametersInitial[currentParameter.getIndex()] = parameterPair.first;
  }
  // Copy init parameters
  assert(parametersInitial.size() == static_cast<size_t>(modelData()->nParametersReal + modelData()->nParametersBoolean
                                                       + modelData()->nParametersInteger + modelData()->nParametersString));
  for (unsigned int i = 0; i < modelData()->nParametersReal; ++i) {
    const string& parName = parametersInitial[i];

    if (hasParameterDynamic(parName)) {
      const ParameterModeler& parameter = findParameterDynamic(parName);
      if (!parameter.isFullyInternal()) {
        // ternary operator does not work here (because the boolean would be implicitly converted to double, leading to a downstream parameter type error)
        switch (parameter.getValueType()) {
        case VAR_TYPE_DOUBLE:
        {
          setCalculatedParameter(parName, simulationInfo()->realParameter[i]);
          break;
        }
        case VAR_TYPE_INT:
        {
          setCalculatedParameter(parName, static_cast<int> (simulationInfo()->realParameter[i]));
          break;
        }
        case VAR_TYPE_BOOL:
        {
          setCalculatedParameter(parName, toNativeBool(simulationInfo()->realParameter[i]));
          break;
        }
        case VAR_TYPE_STRING:
        {
          throw DYNError(Error::MODELER, ParameterInvalidTypeRequested, parName, typeVarC2Str(parameter.getValueType()), "DOUBLE");
        }
        }
      }
    }
  }
  int offset = static_cast<int>(modelData()->nParametersReal);
  for (unsigned int i = 0; i < modelData()->nParametersBoolean; ++i) {
    const string& parName = parametersInitial[i + offset];
    if (hasParameterDynamic(parName)) {
      const ParameterModeler& parameter = findParameterDynamic(parName);
      if (!parameter.isFullyInternal()) {
        setCalculatedParameter(parName, simulationInfo()->booleanParameter[i] > 0);
      }
    }
  }

  offset += modelData()->nParametersBoolean;
  for (unsigned int i = 0; i < modelData()->nParametersInteger; ++i) {
    const string& parName = parametersInitial[i + offset];
    if (hasParameterDynamic(parName)) {
      const ParameterModeler& parameter = findParameterDynamic(parName);
      if (!parameter.isFullyInternal()) {
        setCalculatedParameter(parName, static_cast<int> (simulationInfo()->integerParameter[i]));
      }
    }
  }

  offset += modelData()->nParametersInteger;
  for (unsigned int i = 0; i < modelData()->nParametersString; ++i) {
    const string& parName = parametersInitial[i + offset];
    if (hasParameterDynamic(parName)) {
      const ParameterModeler& parameter = findParameterDynamic(parName);
      if (!parameter.isFullyInternal()) {
        setCalculatedParameter(parName, std::string(simulationInfo()->stringParameter[i]));
      }
    }
  }
}

void
ModelManager::createCalculatedParametersFromInitialCalculatedVariables(const vector<double>& calculatedVars,
    const map<string, vector<shared_ptr<VariableAlias> > >& reversedAlias) {
  const vector<string>& calcVarInitial = getCalculatedVarNamesInit();

  assert(calcVarInitial.size() == calculatedVars.size());
  for (unsigned int i = 0; i < calcVarInitial.size(); ++i) {
    setCalculatedParameter(calcVarInitial[i], calculatedVars[i]);
    // Export alias
    if (reversedAlias.find(calcVarInitial[i]) != reversedAlias.end()) {
      vector<shared_ptr<VariableAlias> > variables = reversedAlias.find(calcVarInitial[i])->second;
      for (const auto& variable : variables) {
        if (!variable->getNegated()) {  // Usual alias
          setCalculatedParameter(variable->getName(), calculatedVars[i]);
        } else {  // Negated alias
          setCalculatedParameter(variable->getName(), -calculatedVars[i]);
        }
      }
    }
  }
}

void
ModelManager::printValuesParameters(std::ofstream& fstream) {
  fstream << " ====== PARAMETERS VALUES ======\n";
  const std::unordered_map<string, ParameterModeler>& parametersMap = (*this).getParametersDynamic();
  // We need ordered parameters as Modelica structures are ordered in a certain way and we want to stick to this order to recover the param
  vector<string> parameters(parametersMap.size(), "TMP");
  for (const auto& parameterPair : parametersMap) {
    const ParameterModeler& currentParameter = parameterPair.second;
    parameters[currentParameter.getIndex()] = parameterPair.first;
  }

  // In Modelica models, parameters are ordered as follows : real, then boolean, integer and string
  for (unsigned int i = 0; i < modelData()->nParametersReal; ++i)
    fstream << std::setw(50) << std::left << parameters[i] << std::right << " =" << std::setw(15)
      << DYN::double2String(simulationInfo()->realParameter[i]) << "\n";

  int offset = static_cast<int>(modelData()->nParametersReal);

  for (unsigned int i = 0; i < modelData()->nParametersBoolean; ++i)
    fstream << std::setw(50) << std::left << parameters[i + offset] << std::right << " =" << std::setw(15)
    << std::boolalpha << static_cast<bool> (simulationInfo()->booleanParameter[i]) << "\n";

  offset += modelData()->nParametersBoolean;
  for (unsigned int i = 0; i < modelData()->nParametersInteger; ++i)
    fstream << std::setw(50) << std::left << parameters[i + offset] << std::right << " =" << std::setw(15)
    << (simulationInfo()->integerParameter[i]) << "\n";

  offset += modelData()->nParametersInteger;
  for (unsigned int i = 0; i < modelData()->nParametersString; ++i)
    fstream << std::setw(50) << std::left << parameters[i + offset] << std::right << " =" << std::setw(15)
    << (simulationInfo()->stringParameter[i]) << "\n";
}

void
ModelManager::printInitValuesParameters(std::ofstream& fstream) const {
  if (!hasInit())
    return;
  fstream << " ====== INIT PARAMETERS VALUES ======\n";
  const std::unordered_map<string, ParameterModeler>& parametersMap = getParametersInit();
  // We need ordered parameters as Modelica structures are ordered in a certain way and we want to stick to this order to recover the param
  vector<string> parameters(parametersMap.size(), "TMP");
  for (const auto& parameterPair : parametersMap) {
    const ParameterModeler& currentParameter = parameterPair.second;
    parameters[currentParameter.getIndex()] = parameterPair.first;
  }

  // In Modelica models, parameters are ordered as follows : real, then boolean, integer and string
  for (unsigned int i = 0; i < dataInit_->modelData->nParametersReal; ++i)
    fstream << std::setw(50) << std::left << parameters[i] << std::right << " =" << std::setw(15)
      << DYN::double2String(dataInit_->simulationInfo->realParameter[i]) << "\n";

  int offset = static_cast<int>(dataInit_->modelData->nParametersReal);

  for (unsigned int i = 0; i < dataInit_->modelData->nParametersBoolean; ++i)
    fstream << std::setw(50) << std::left << parameters[i + offset] << std::right << " =" << std::setw(15)
    << std::boolalpha << static_cast<bool> (dataInit_->simulationInfo->booleanParameter[i]) << "\n";

  offset += dataInit_->modelData->nParametersBoolean;
  for (unsigned int i = 0; i < dataInit_->modelData->nParametersInteger; ++i)
    fstream << std::setw(50) << std::left << parameters[i + offset] << std::right << " =" << std::setw(15)
    << (dataInit_->simulationInfo->integerParameter[i]) << "\n";

  offset += dataInit_->modelData->nParametersInteger;
  for (unsigned int i = 0; i < dataInit_->modelData->nParametersString; ++i)
    fstream << std::setw(50) << std::left << parameters[i + offset] << std::right << " =" << std::setw(15)
    << (dataInit_->simulationInfo->stringParameter[i]) << "\n";
}

const string& ModelManager::modelType() const {
  return modelType_;
}

void
ModelManager::rotateBuffers() {
  // copy data()->localData[0]->realVars -> simulationInfo()->realVarsPre
  if (modelData()->nVariablesReal > 0)
    memcpy(simulationInfo()->realVarsPre, data()->localData[0]->realVars, sizeof (data()->localData[0]->realVars[0]) * modelData()->nVariablesReal);

  // copy data()->localData[0]->booleanVars -> simulationInfo()->booleanVarsPre
  if ( modelData()->nVariablesBoolean > 0)
    memcpy(simulationInfo()->booleanVarsPre, data()->localData[0]->booleanVars, sizeof (data()->localData[0]->booleanVars[0]) * modelData()->nVariablesBoolean);

  // copy  data()->localData[0]->discreteVars -> simulationInfo()->discreteVarsPre
  if ( data()->nbZ > 0)
    memcpy(simulationInfo()->discreteVarsPre, data()->localData[0]->discreteVars, sizeof (data()->localData[0]->discreteVars[0]) * data()->nbZ);

  if ( modelData()->nVariablesInteger > 0)
    memcpy(simulationInfo()->integerDoubleVarsPre, data()->localData[0]->integerDoubleVars,
           sizeof (data()->localData[0]->integerDoubleVars[0]) * modelData()->nVariablesInteger);

  if (modelData()->nRelations > 0)
    memcpy(simulationInfo()->relationsPre, simulationInfo()->relations, sizeof (simulationInfo()->relations[0]) * modelData()->nRelations);
  if (!modelInitUsed_)
    relationsPreInitialized_ = true;

  // calculated variables also depend on relationsPre and on the discrete variables (limiters, dead zones...):
  // their cached values are no longer valid once the pre values change
  invalidateCalculatedVarsBuffer();
}

void
ModelManager::defineVariablesInit(vector<shared_ptr<Variable> >& variables) {
  if (!hasInit())
    return;
  modelInit_->defineVariables(variables);
}

void
ModelManager::defineParametersInit(vector<ParameterModeler>& parameters) {
  if (!hasInit())
    return;

  modelInit_->defineParameters(parameters);
}

void
ModelManager::defineVariables(vector<shared_ptr<Variable> >& variables) {
  modelDyn_->defineVariables(variables);
}

void
ModelManager::defineParameters(vector<ParameterModeler>& parameters) {
  modelDyn_->defineParameters(parameters);
}

void
ModelManager::defineElements(vector<Element> &elements, map<string, int>& mapElement) {
  modelDyn_->defineElements(elements, mapElement);
}

void
ModelManager::setManagerTime(const double st) {
  data()->localData[0]->timeValue = st;
}

void ModelManager::notifyTimeStep() {
  delayManager_.saveTimepoint();
}

void
ModelManager::evalCalculatedVars() {
  if (modelInitUsed_ && calculatedVarsInit_.empty())
    calculatedVarsInit_.assign(dataInit_->nbCalculatedVars, 0);
  std::vector<double>& buffer = modelInitUsed_ ? calculatedVarsInit_ : calculatedVars_;

  // relationsPre is not set before the first rotateBuffers: evaluate the relations as at initialization, as for
  // the initial value of an algebraic variable
  const bool initialSemantics = !modelInitUsed_ && !relationsPreInitialized_;
  const bool initialSave = simulationInfo()->initial;
  if (initialSemantics)
    simulationInfo()->initial = true;

  modelModelica()->evalCalculatedVars(buffer);
  if (calculatedVarsCycleThroughDelayAtT0()) {
    // at t0 delay(x) returns the current value of x: calculated variables in a cycle through a delay (y = f(delay(y)))
    // read their own previous value in the cache. Iterate up to the fixed point.
    std::vector<double> previous;
    for (int iter = 0; iter < maxIterationsCalculatedVarsFixedPoint; ++iter) {
      previous = buffer;
      modelModelica()->evalCalculatedVars(buffer);
      if (calculatedVarsConverged(previous, buffer))
        break;
    }
  }

  if (initialSemantics)
    simulationInfo()->initial = initialSave;
}

bool
ModelManager::calculatedVarsCycleThroughDelayAtT0() const {
  return data()->nbDelays > 0 && doubleIsZero(data()->localData[0]->timeValue);
}

bool
ModelManager::calculatedVarsConverged(const std::vector<double>& previous, const std::vector<double>& current) {
  for (std::size_t i = 0, iEnd = current.size(); i < iEnd; ++i) {
    if (std::fabs(current[i] - previous[i]) > 1e-12 * std::max(1., std::fabs(current[i])))
      return false;
  }
  return true;
}

double
ModelManager::getCalculatedVar(const int indexCalculatedVar) const {
  return modelInitUsed_ ? calculatedVarsInit_[indexCalculatedVar] : calculatedVars_[indexCalculatedVar];
}

void
ModelManager::setCalculatedVar(const int indexCalculatedVar, const double value) {
  if (modelInitUsed_)
    calculatedVarsInit_[indexCalculatedVar] = value;
  else
    calculatedVars_[indexCalculatedVar] = value;
}

double
ModelManager::evalCalculatedVarI(unsigned iCalculatedVar) {
  setManagerTime(getCurrentTime());
  double value = modelModelica()->evalCalculatedVarI(iCalculatedVar);
  if (calculatedVarsCycleThroughDelayAtT0()) {
    // see evalCalculatedVars: iterate up to the fixed point of the cycles through a delay at t0
    for (int iter = 0; iter < maxIterationsCalculatedVarsFixedPoint; ++iter) {
      const double previous = value;
      value = modelModelica()->evalCalculatedVarI(iCalculatedVar);
      if (std::fabs(value - previous) <= 1e-12 * std::max(1., std::fabs(value)))
        break;
    }
  }
  return value;
}

void
ModelManager::evalJCalculatedVarI(unsigned iCalculatedVar, std::vector<double>& res) {
#ifdef _ADEPT_
  setManagerTime(getCurrentTime());
  try {
    std::vector<int> indexes;
    getIndexesOfVariablesUsedForCalculatedVarI(iCalculatedVar, indexes);
    size_t size = indexes.size();
    assert(res.size() == size);
    size_t nbInput = size;

    adept::Stack stack;
    stack.activate();
    vector<adept::adouble> x(nbInput);
    vector<adept::adouble> xp(nbInput);
    for (size_t i = 0; i < size; ++i) {
      x[i] = yLocal_[indexes[i]];
      xp[i] = ypLocal_[indexes[i]];
    }

    stack.new_recording();
    adept::adouble output = modelModelica()->evalCalculatedVarIAdept(iCalculatedVar, 0, x, xp);
    output.set_gradient(1.0);
    stack.compute_adjoint();
    for (size_t i = 0; i < size; ++i) {
      res[i] = x[i].get_gradient();
    }
    stack.pause_recording();
  } catch (adept::stack_already_active & e) {
    std::cerr << "Error :" << e.what() << std::endl;
    throw DYNError(DYN::Error::MODELER, AdeptFailure);
  } catch (adept::autodiff_exception & e) {
    std::cerr << "Error :" << e.what() << std::endl;
    throw DYNError(DYN::Error::MODELER, AdeptFailure);
  }
#else
  // Assert when Adept wasn't used
  assert(0 && "evalJCalculatedVarI : Adept not used");
#endif
}

void
ModelManager::getIndexesOfVariablesUsedForCalculatedVarI(unsigned iCalculatedVar, std::vector<int>& indexes) const {
  return  modelModelica()->getIndexesOfVariablesUsedForCalculatedVarI(iCalculatedVar, indexes);
}

void
ModelManager::initializeFromData(const boost::shared_ptr<DataInterface>& /*data*/) {
  // not needed
}

void
ModelManager::addDelay(int exprNumber, const double* time, const double* exprValue, double delayMax) {
  delayManager_.addDelay(exprNumber, time, exprValue, delayMax);
}

const double*
ModelManager::getCalculatedVarAddress(const int indexCalculatedVar) const {
  return modelInitUsed_ ? &calculatedVarsInit_[indexCalculatedVar] : &calculatedVars_[indexCalculatedVar];
}

double
ModelManager::computeDelay(const int exprNumber, const double exprValue, const double time, const double delayTime, const double delayMax) {
  if (delayTime > delayMax || delayTime < 0.0) {
    throw DYNError(DYN::Error::SIMULATION, IncorrectDelay, delayTime, time, delayMax);
  }

#if _DEBUG_
  // this shouldn't happen by construction of the model files generated by scripts
  assert(delayManager_.isIdAcceptable(exprNumber));
#endif

  if (doubleIsZero(time)) {
    return exprValue;
  }

  const Delay& delay = delayManager_.getDelayById(exprNumber);
  delayManager_.setDelayTime(exprNumber, delayTime);

  if (!delay.isTriggered()) {
    const boost::optional<double> &initialValue = delayManager_.getInitialValue(exprNumber);
    return *initialValue;
  }

  const auto values = delay.getLastRegisteredPoint();
  const auto lastRegisteredTime = values.first;
  const auto lastRegisteredValue = values.second;

  if (time - delayTime < lastRegisteredTime || doubleEquals(time - delayTime, lastRegisteredTime)) {
    return delayManager_.getDelay(exprNumber, delayTime);
  } else {
    return lastRegisteredValue + (exprValue - lastRegisteredValue) * (time - delayTime - lastRegisteredTime) / (time - lastRegisteredTime);
  }
}


#ifdef _ADEPT_
adept::adouble
ModelManager::computeDelayDerivative(const int exprNumber, adept::adouble exprValue, const double time, adept::adouble delayTime, const double delayMax) {
  if (delayTime > delayMax || delayTime < 0.0) {
    throw DYNError(DYN::Error::SIMULATION, IncorrectDelay, delayTime, time, delayMax);
  }

  if (doubleIsZero(time)) {
    return 0;
  }

  const Delay& delay = delayManager_.getDelayById(exprNumber);

  if (!delay.isTriggered()) {
    return 0;
  }

  const auto values = delay.getLastRegisteredPoint();
  const auto lastRegisteredTime = values.first;
  const auto lastRegisteredValue = values.second;

  if (time - delayTime.value() < lastRegisteredTime || doubleEquals(time - delayTime.value(), lastRegisteredTime)) {
    return delayManager_.getDelay(exprNumber, delayTime.value());
  } else {
    return lastRegisteredValue + (exprValue - lastRegisteredValue) * (time - delayTime - lastRegisteredTime) / (time - lastRegisteredTime);
  }
}
#endif

void
ModelManager::addConstraintWithSource(const Message & message, bool begin, const std::string & kind, double limit, int varIndex) {
  using constraints::ConstraintData;

  if (!hasConstraints())
    return;

  if ((varIndex < 0) || (varIndex >= data()->nbVars))
    throw DYNError(Error::API, InvalidVarIndex, varIndex, name());

  double value = data()->localData[0]->realVars[varIndex];

  if (cstrMins_.find(varIndex) == cstrMins_.end()) {
    cstrMins_[varIndex] = value;
    cstrMaxs_[varIndex] = value;
  }

  ConstraintData data(ConstraintData::str2Kind(kind), limit, value);
  data.source = this;
  data.varIndex = varIndex;
  addConstraint(name(), begin,  message, kind, data);
}

void
ModelManager::getFinalValues(ConstraintData::kind_t kind,
                             int varIndex,
                             double & valueFinal,
                             boost::optional<double> & valueMin,
                             boost::optional<double> & valueMax) const {
  switch (kind) {
    case ConstraintData::OverloadOpen:
    case ConstraintData::OverloadUp:
    case ConstraintData::FictLim:
    case ConstraintData::PATL:
    case ConstraintData::USupUmax: {
      valueMax = cstrMaxs_.at(varIndex);
      break;
    }
    case ConstraintData::UInfUmin: {
      valueMin = cstrMins_.at(varIndex);
      break;
    }
    case ConstraintData::Undefined:
    default:
      throw DYNError(Error::API, UnhandledConstraintKind, kind, name());
  }

  valueFinal = data()->localData[0]->realVars[varIndex];
}

}  // namespace DYN
