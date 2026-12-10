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
 * @file methodsEvalFAdept.cpp
 * @brief stubs prepended to the extracted evalF code before symbolic jacobian generation
 */

#include <utility>
#include <math.h>
#include <string>

using namespace std;  // NOLINT(build/namespaces)

class Delay {
 public:
  pair<double, double> getLastRegisteredPoint() const {
    pair<double, double> pair(1, 2);
    return pair;
  }

  bool isTriggered() const {
    return true;
  }
};

class DelayManager {
 public:
  const Delay& getDelayById(int id) const {
    static Delay delay = Delay();
    return delay;
  }
  double getDelay(int id, double delayValue) const {
    return 1.;
  }
};

class ModelManager {
 public:
  const DelayManager& getDelayManager() const {
    static DelayManager delayManager = DelayManager();
    return delayManager;
  }
};

ModelManager* getModelManager() {
  static ModelManager* modelManager = new ModelManager();
  return modelManager;
}

bool doubleEquals(double a, double b) {
  return false;
}

bool doubleIsZero(double a) {
  return true;
}

void incorrectDelay(double a, double b, double c) {
}

bool toNativeBool(const double& dynawoBool) {
    return dynawoBool >  0.0;
}

double pow(double base, double exponent) {
  return base;
}

double sqrt(double base) {
  return base;
}

typedef int m_integer;
typedef double adouble;
typedef m_integer modelica_integer;
typedef signed char modelica_boolean;
typedef double* real_array;
typedef double modelica_real;

template<typename T>
modelica_boolean Less(T a, T b) {
  return a < b;
}

template<typename T>
modelica_boolean Greater(T a, T b) {
  return a > b;
}

template<typename T>
modelica_boolean LessEq(T a, T b) {
  return a <= b;
}

template<typename T>
modelica_boolean GreaterEq(T a, T b) {
  return a >= b;
}

template<>
modelica_boolean Less<double>(double a, double b) {
  return a < b;
}

template<>
modelica_boolean Greater<double>(double a, double b) {
  return a > b;
}

template<>
modelica_boolean LessEq<double>(double a, double b) {
  return a < b;
}

template<>
modelica_boolean GreaterEq<double>(double a, double b) {
  return a > b;
}

#define relationhysteresis(res, exp1, exp2, exp1_nominal, exp2_nominal, index, op_w) (exp1)

double derDelayImpl(int exprNumber, double exprValue, double time, double delayTime, double delayMax) {
  return exprValue;
}

double omc_Modelica_Blocks_Tables_Internal_getTable1DValue(double a, int b , double c) {
  return a;
}

double ModelicaStandardTables_CombiTable1D_getDerValue_adept(double _tableID, int iCol, double der_u) {
  return der_u;
}

double omc_Modelica_Blocks_Tables_Internal_getTable1DValueNoDer(double _tableID, int _icol, double _u) {
  return _u;
}

double omc_Modelica_Blocks_Tables_Internal_getTable2DValue(double a, int b , double c, double d) {
  return a;
}

double omc_Modelica_Blocks_Tables_Internal_getTable2DValue(double _tableID, double _u1, double _u2) {
  return _u1;
}

double ModelicaStandardTables_CombiTable2D_getDerValue_adept(double _tableID, double der_u1, double der_u2) {
  return der_u1;
}

double omc_Modelica_Blocks_Tables_Internal_getTimeTableValue(double a, int b, double c) {
  return a;
}

double ModelicaStandardTables_CombiTimeTable_getDerValue_adept(double tableID, int icol, double der_t, double nextTimeEvent, double preNextTimeEvent) {
  return der_t;
}

double omc_Modelica_Blocks_Tables_Internal_getTimeTableValueNoDer(double _tableID, int _icol, double _timeIn, double _nextTimeEvent,
    double _pre_nextTimeEvent) {
  return _timeIn;
}

void throwStreamPrintWithEquationIndexes(std::string str, double a) {
}

void array_alloc_scalar_real_array(double* dest, int n, modelica_real first, ...) {
}

modelica_real min_real_array(const double* a) {
  return 1;
}

modelica_real max_real_array(const double* a) {
  return 1;
}

// adept arrays (only defined with _ADEPT_ in Dynawo): converted to the arrays above in the generated code
typedef real_array real_array_adept;

void array_alloc_scalar_real_array_adept(real_array_adept* dest, int n, adouble first, ...) {
}

adouble min_real_array_adept(const real_array_adept a) {
  return 1;
}

adouble max_real_array_adept(const real_array_adept a) {
  return 1;
}

typedef struct Complex_s_adept {
  double _im;
  double _re;
} Complex_adept;

typedef Complex_adept ComplexInput_adept;

Complex_adept omc_Complex_adept(double omc_re, double omc_im) {
  Complex_adept complex;
  complex._re = omc_re;
  complex._im = omc_im;
  return complex;
}
ComplexInput_adept omc_ComplexInput_adept(double omc_re, double omc_im) {
  return omc_Complex_adept(omc_re, omc_im);
}
