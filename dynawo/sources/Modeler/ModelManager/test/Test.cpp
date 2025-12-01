//
// Copyright (c) 2015-2020, RTE (http://www.rte-france.com)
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


#include "gtest_dynawo.h"
#include "PARParametersSet.h"
#include "PARParametersSetFactory.h"
#include "DYNModelModelica.h"
#include "DYNModelManager.h"
#include "DYNSparseMatrix.h"
#include "DYNVariableAliasFactory.h"
#include "DYNVariableAlias.h"
#include "DYNVariableNativeFactory.h"
#include "DYNVariableNative.h"
#include "DYNVariable.h"
#include "DYNExecUtils.h"

namespace DYN {

class MyModelica: public ModelModelica {
 public:
  explicit MyModelica(ModelManager* parent):
    parent_(parent),
    nbCallF_(0),
    nbCallG_(0),
    nbCallZ_(0),
    nbCallCalcVars_(0),
    nbCallY0_(0),

    nbCallStaticFType_(0),
    nbCallDynamicFType_(0),
    nbCallStaticYType_(0),
    nbCallDynamicYType_(0),
    nbCallCheckDataCoherence_(0)  { }

 public:
  /**
   * @brief initialise the dyn data structure
   *
   * @param data dyn data to initialize
   */
  void initData(DYNDATA* data) override {
    data->nbF = 2;
    data->nbCalculatedVars = 1;
    data->nbDelays = 0;
    data->nbModes = 1;
    data->nbVars = 2;
    data->nbZ = 1;
    data->modelData = reinterpret_cast<MODEL_DATA *>(calloc(1, sizeof(MODEL_DATA)));
    data->simulationInfo = reinterpret_cast<SIMULATION_INFO *>(calloc(1, sizeof(SIMULATION_INFO)));
    data->simulationInfo->daeModeData = reinterpret_cast<DAEMODE_DATA *>(calloc(1, sizeof(DAEMODE_DATA)));
    data->localData = reinterpret_cast<SIMULATION_DATA **>(calloc(1, sizeof(SIMULATION_DATA*)));
    data->localData[0] = reinterpret_cast<SIMULATION_DATA *>(calloc(1, sizeof(SIMULATION_DATA)));
    data->modelData->nParametersReal = 1;
    data->modelData->nParametersInteger = 1;
    data->modelData->nParametersBoolean = 0;
    data->modelData->nParametersString = 0;
    data->modelData->nDiscreteReal = 0;
    data->modelData->nVariablesReal = 2;
    data->modelData->nVariablesInteger = 0;
    data->modelData->nVariablesBoolean = 0;
    data->modelData->nVariablesString = 0;
    data->modelData->nAliasReal = 1;
    data->modelData->nAliasInteger = 0;
    data->modelData->nAliasBoolean = 0;
    data->modelData->nAliasString = 0;
    // buffer for all parameters values
    long nb = (data->modelData->nParametersReal > 0) ? data->modelData->nParametersReal : 0;
    data->simulationInfo->realParameter = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nParametersBoolean > 0) ? data->modelData->nParametersBoolean : 0;
    data->simulationInfo->booleanParameter = reinterpret_cast<modelica_boolean *>(calloc(nb, sizeof(modelica_boolean)));

    nb = (data->modelData->nParametersInteger > 0) ? data->modelData->nParametersInteger : 0;
    data->simulationInfo->integerParameter = reinterpret_cast<modelica_integer *>(calloc(nb, sizeof(modelica_integer)));

    nb = (data->modelData->nParametersString > 0) ? data->modelData->nParametersString : 0;
    data->simulationInfo->stringParameter = reinterpret_cast<modelica_string *>(calloc(nb, sizeof(modelica_string)));

    nb = (data->modelData->nVariablesReal > 0) ? data->modelData->nVariablesReal : 0;
    data->simulationInfo->realVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nStates > 0) ? data->modelData->nStates  : 0;
    data->simulationInfo->derivativesVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nDiscreteReal >0) ? data->modelData->nDiscreteReal : 0;
    data->simulationInfo->discreteVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nVariablesBoolean > 0) ? data->modelData->nVariablesBoolean : 0;
    data->localData[0]->booleanVars = reinterpret_cast<modelica_boolean *>(calloc(nb, sizeof(modelica_boolean)));
    data->simulationInfo->booleanVarsPre = reinterpret_cast<modelica_boolean *>(calloc(nb, sizeof(modelica_boolean)));

    nb = (data->modelData->nVariablesInteger > 0) ? data->modelData->nVariablesInteger : 0;
    data->simulationInfo->integerDoubleVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nExtObjs > 0) ? data->modelData->nExtObjs : 0;
    data->simulationInfo->extObjs = reinterpret_cast<void**>(calloc(nb, sizeof(void*)));
  }

  /**
   * @brief initialize the parameters of the model
   *
   */
  void initRpar() override {}

  void setFomc(double* /*f*/, propertyF_t /*type*/) override {
    ++nbCallF_;
  }

  unsigned getNbCallF() const {
    return nbCallF_;
  }

  void setGomc(state_g* /*g*/) override {
    ++nbCallG_;
  }

  unsigned getNbCallG() const {
    return nbCallG_;
  }

  modeChangeType_t evalMode(const double /*t*/) const override {
    return DIFFERENTIAL_MODE;
  }

  /**
   * @brief calculates the discrete values of the model
   *
   */
  void setZomc() override {
    ++nbCallZ_;
  }

  unsigned getNbCallZ() const {
    return nbCallZ_;
  }

  void collectSilentZ(BitMask* /*silentZTable*/) override { }

  /**
   * @brief calculates the initial values (discrete and continuous) of the model
   *
   */
  void setY0omc() override {
    ++nbCallY0_;
  }

  /**
   * @brief call the constructors of objects that need a custom build based on parameters values
   *
   */
  void callCustomParametersConstructors() override { }

  unsigned getNbCallY0() const {
    return nbCallY0_;
  }

  void setParameters(std::shared_ptr<parameters::ParametersSet> /*params*/) override {}

  /**
   * @brief defines the variables of the model
   *
   * @param variables vector to fill
   */
  void defineVariables(std::vector<boost::shared_ptr<Variable> >& variables) override;

  /**
   * @brief defines the parameters of the model
   *
   * @param parameters vector to fill
   */
  void defineParameters(std::vector<ParameterModeler>& parameters) override {
    parameters.push_back(ParameterModeler("MyParam2", VAR_TYPE_DOUBLE, INTERNAL_PARAMETER));
    parameters.push_back(ParameterModeler("MyParam", VAR_TYPE_INT, INTERNAL_PARAMETER));
  }


  void checkSum(std::string & /*checkSum*/) override {}

#ifdef _ADEPT_
  /**
   * @brief compute the F function based on the ADEPT library
   *
   * @param y values of the continuous variable
   * @param yp values of the derivatives of the continuous variable
   * @param F computes values of the residual functions
   */
  void evalFAdept(const std::vector<adept::adouble>& y, const std::vector<adept::adouble>& yp, std::vector<adept::adouble>& F) override {
    ASSERT_EQ(y.size(), 2);
    ASSERT_EQ(yp.size(), 2);
    ASSERT_EQ(F.size(), 2);
    F[0] = 2*y[0]+yp[1];
    F[1] = 0.5*y[1]-yp[0];
  }
#endif

  /**
   * @brief ensure data coherence (asserts, min/max, sanity checks...)
   *
   */
  void checkDataCoherence() override {
    ++nbCallCheckDataCoherence_;
  }

  void checkParametersCoherence() const override {
    // Dummy class used for testing
  }

  unsigned getNbCallCheckDataCoherence() const {
    return nbCallCheckDataCoherence_;
  }

  /**
   * @brief set formula for modelica model's equation
   * @param fEquationIndex map of equation's formula by idnex as it key
   */
  void setFequations(std::map<int, std::string>& fEquationIndex) override {
    fEquationIndex[0] = "MyFEq";
  }

  /**
   * @brief set formula for modelica model's root equation
   * @param gEquationIndex map of root equation's formula by idnex as it key
   */
  void setGequations(std::map<int, std::string>& gEquationIndex) override {
    gEquationIndex[0] = "MyGEq";
  }

  void setModelType(std::string /*modelType*/) override {}

  /**
   * @brief get the current model manager used
   *
   * @return the current model manager used
   */
  ModelManager* getModelManager() const override {
    return parent_;
  }

  void setModelManager(ModelManager* /*model*/) override {}

  void evalStaticYType_omc(propertyContinuousVar_t* /*yType*/) override {
    ++nbCallStaticYType_;
  }

  void evalDynamicYType_omc(propertyContinuousVar_t* /*yType*/) override {
    ++nbCallDynamicYType_;
  }

  unsigned getNbCallStaticYType() const {
    return nbCallStaticYType_;
  }

  unsigned getNbCallDynamicYType() const {
    return nbCallDynamicYType_;
  }

  void evalStaticFType_omc(propertyF_t* /*fType*/) override {
    ++nbCallStaticFType_;
  }

  void evalDynamicFType_omc(propertyF_t* /*fType*/) override {
    ++nbCallDynamicFType_;
  }

  unsigned getNbCallStaticFType() const {
    return nbCallStaticFType_;
  }

  unsigned getNbCallDynamicFType() const {
    return nbCallDynamicFType_;
  }

  void defineElements(std::vector<Element> &/*elements*/, std::map<std::string, int>& /*mapElement*/) override {}

  void evalJt(double /*cj*/, int /*rowOffset*/, SparseMatrix& /*jt*/) {}
  void evalJtPrim(double /*cj*/, int /*rowOffset*/, SparseMatrix& /*jtPrim*/) {}
  void evalJCalculatedVarI(unsigned /*iCalculatedVar*/, std::vector<double>& /*res*/) const {}
  void evalF(double* /*f*/, DYN::propertyF_t /*type*/) {}

  /**
   * @brief set shared parameters default values
   *
   * @return a parameters set filled with default values
   */
  std::shared_ptr<parameters::ParametersSet> setSharedParametersDefaultValues() override {
    std::shared_ptr<parameters::ParametersSet> parametersSet = parameters::ParametersSetFactory::newParametersSet("SharedModelicaParameters");
    parametersSet->createParameter("MyParam", 2);
    parametersSet->createParameter("MyParam2", 1.);
    return parametersSet;
  }

  void evalCalculatedVars(std::vector<double>& /*calculatedVars*/) override {
    ++nbCallCalcVars_;
  }

  unsigned getNbCallCalcVars() const {
    return nbCallCalcVars_;
  }

  double evalCalculatedVarI(unsigned /*iCalculatedVar*/) const override {
    return 10.;
  }

#ifdef _ADEPT_
  adept::adouble evalCalculatedVarIAdept(unsigned /*iCalculatedVar*/, unsigned /*indexOffset*/,
      const std::vector<adept::adouble> &y, const std::vector<adept::adouble> &/*yp*/) const override {
    return 2*y[0];
  }
#endif

  void getIndexesOfVariablesUsedForCalculatedVarI(unsigned /*iCalculatedVar*/, std::vector<int>& indexes) const override {
    indexes.push_back(0);
    indexes.push_back(1);
  }

  bool isDataStructInitialized() const override {
    return false;
  }

 private:
  ModelManager* parent_;
  unsigned nbCallF_;
  unsigned nbCallG_;
  unsigned nbCallZ_;
  unsigned nbCallCalcVars_;
  unsigned nbCallY0_;
  unsigned nbCallStaticFType_;
  unsigned nbCallDynamicFType_;
  unsigned nbCallStaticYType_;
  unsigned nbCallDynamicYType_;
  unsigned nbCallCheckDataCoherence_;
};

void MyModelica::defineVariables(std::vector<boost::shared_ptr<Variable> >& variables) {
  variables.push_back(DYN::VariableNativeFactory::createState("MyVariable", DISCRETE, false));
  variables.push_back(DYN::VariableNativeFactory::createState("MyVariable2", CONTINUOUS, false));
  variables.push_back(DYN::VariableNativeFactory::createState("MyVariable3", CONTINUOUS, false));
  variables.push_back(DYN::VariableNativeFactory::createCalculated("MyVariable4", CONTINUOUS, false));
  variables.push_back(DYN::VariableAliasFactory::create("MyAliasVariable", "MyVariable2", FLOW, false));
}

class MyModelicaInit: public MyModelica {
 public:
  explicit MyModelicaInit(ModelManager* parent):
    MyModelica(parent),
    data_(NULL) { }

  void defineVariables(std::vector<boost::shared_ptr<Variable> >& variables) override;

  void defineParameters(std::vector<ParameterModeler>& /*parameters*/) override {
  }

  void setFomc(double* f, propertyF_t /*type*/) override {
    f[0] = data_->localData[0]->realVars[0] - 8;
  }

#ifdef _ADEPT_
  /**
   * @brief compute the F function based on the ADEPT library
   *
   * @param y values of the continuous variable
   * @param yp values of the derivatives of the continuous variable
   * @param F computes values of the residual functions
   */
  void evalFAdept(const std::vector<adept::adouble>& y, const std::vector<adept::adouble>& yp, std::vector<adept::adouble>& F) override {
    ASSERT_EQ(y.size(), 1);
    ASSERT_EQ(yp.size(), 1);
    ASSERT_EQ(F.size(), 1);
    F[0] = y[0] - 8;
  }
#endif

  void setZomc() override {
    data_->localData[0]->integerDoubleVars[0] = 4;
  }

  void initData(DYNDATA* data) override {
    data->nbF = 1;
    data->nbCalculatedVars = 0;
    data->nbDelays = 0;
    data->nbModes = 0;
    data->nbVars = 1;
    data->nbZ = 0;
    data->modelData = reinterpret_cast<MODEL_DATA *>(calloc(1, sizeof(MODEL_DATA)));
    data->simulationInfo = reinterpret_cast<SIMULATION_INFO *>(calloc(1, sizeof(SIMULATION_INFO)));
    data->simulationInfo->daeModeData = reinterpret_cast<DAEMODE_DATA *>(calloc(1, sizeof(DAEMODE_DATA)));
    data->localData = reinterpret_cast<SIMULATION_DATA **>(calloc(1, sizeof(SIMULATION_DATA*)));
    data->localData[0] = reinterpret_cast<SIMULATION_DATA *>(calloc(1, sizeof(SIMULATION_DATA)));
    data_ = data;
    data->modelData->nParametersReal = 0;
    data->modelData->nParametersInteger = 0;
    data->modelData->nParametersBoolean = 0;
    data->modelData->nParametersString = 0;
    data->modelData->nDiscreteReal = 0;
    data->modelData->nVariablesReal = 1;
    data->modelData->nVariablesInteger = 1;
    data->modelData->nVariablesBoolean = 0;
    data->modelData->nVariablesString = 0;
    data->modelData->nAliasReal = 0;
    data->modelData->nAliasInteger = 0;
    data->modelData->nAliasBoolean = 0;
    data->modelData->nAliasString = 0;

    // buffer for all parameters values
    long nb = (data->modelData->nParametersReal > 0) ? data->modelData->nParametersReal : 0;
    data->simulationInfo->realParameter = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nParametersBoolean > 0) ? data->modelData->nParametersBoolean : 0;
    data->simulationInfo->booleanParameter = reinterpret_cast<modelica_boolean *>(calloc(nb, sizeof(modelica_boolean)));

    nb = (data->modelData->nParametersInteger > 0) ? data->modelData->nParametersInteger : 0;
    data->simulationInfo->integerParameter = reinterpret_cast<modelica_integer *>(calloc(nb, sizeof(modelica_integer)));

    nb = (data->modelData->nParametersString > 0) ? data->modelData->nParametersString : 0;
    data->simulationInfo->stringParameter = reinterpret_cast<modelica_string *>(calloc(nb, sizeof(modelica_string)));

    nb = (data->modelData->nVariablesReal > 0) ? data->modelData->nVariablesReal : 0;
    data->simulationInfo->realVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nStates > 0) ? data->modelData->nStates  : 0;
    data->simulationInfo->derivativesVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nDiscreteReal >0) ? data->modelData->nDiscreteReal : 0;
    data->simulationInfo->discreteVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nVariablesBoolean > 0) ? data->modelData->nVariablesBoolean : 0;
    data->localData[0]->booleanVars = reinterpret_cast<modelica_boolean *>(calloc(nb, sizeof(modelica_boolean)));
    data->simulationInfo->booleanVarsPre = reinterpret_cast<modelica_boolean *>(calloc(nb, sizeof(modelica_boolean)));

    nb = (data->modelData->nVariablesInteger > 0) ? data->modelData->nVariablesInteger : 0;
    data->simulationInfo->integerDoubleVarsPre = reinterpret_cast<modelica_real *>(calloc(nb, sizeof(modelica_real)));

    nb = (data->modelData->nExtObjs > 0) ? data->modelData->nExtObjs : 0;
    data->simulationInfo->extObjs = reinterpret_cast<void**>(calloc(nb, sizeof(void*)));
  }

  void evalJt(double /*cj*/, SparseMatrix& /*jt*/, int /*rowOffset*/) {}
  void evalJtPrim(double /*cj*/, SparseMatrix& /*jt*/, int /*rowOffset*/) {}
  void evalJCalculatedVarI(unsigned /*iCalculatedVar*/, std::vector<double>& /*res*/) const {}

 private:
  DYNDATA* data_;
};

void MyModelicaInit::defineVariables(std::vector<boost::shared_ptr<Variable> >& variables) {
  variables.push_back(DYN::VariableNativeFactory::createState("MyParam2", CONTINUOUS, false));
  variables.push_back(DYN::VariableNativeFactory::createState("MyParam", INTEGER, false));
}


class MyModelManager : public ModelManager {
 public:
  MyModelManager() :
    ModelManager() {
    modelInit_ = new MyModelicaInit(this);
    modelDyn_ = new MyModelica(this);
    modelType_ = "MyModelica";
    name("MyModelManager");
  }

  ~MyModelManager() override;

  void testSize() {
    ASSERT_EQ(dataInit_->nbF, 1);
    ASSERT_EQ(dataInit_->nbCalculatedVars, 0);
    ASSERT_EQ(dataInit_->nbModes, 0);
    ASSERT_EQ(dataInit_->nbVars, 1);
    ASSERT_EQ(dataInit_->nbZ , 0);
    ASSERT_EQ(dataDyn_->nbF, 2);
    ASSERT_EQ(dataDyn_->nbCalculatedVars, 1);
    ASSERT_EQ(dataDyn_->nbDelays, 0);
    ASSERT_EQ(dataDyn_->nbModes, 1);
    ASSERT_EQ(dataDyn_->nbVars, 2);
    ASSERT_EQ(dataDyn_->nbZ , 1);
  }

  void testNbCallF(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallF(), ref);
  }

  void testNbCallG(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallG(), ref);
  }

  void testNbCallZ(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallZ(), ref);
  }

  void testNbCallCalcVars(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallCalcVars(), ref);
  }

  void testNbCallY0(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallY0(), ref);
  }

  void testNbCallStaticFType(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallStaticFType(), ref);
  }

  void testNbCallDynamicFType(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallDynamicFType(), ref);
  }

  void testNbCallStaticYType(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallStaticYType(), ref);
  }

  void testNbCallDynamicYType(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallDynamicYType(), ref);
  }

  void testNbCallCheckDataCoherence(unsigned ref) {
    ASSERT_EQ(dynamic_cast<MyModelica*>(modelDyn_)->getNbCallCheckDataCoherence(), ref);
  }

 protected:
  bool hasInit() const override {
    return true;
  }
};

MyModelManager::~MyModelManager() {}


TEST(TestModelManager, TestModelManagerBasics) {
  boost::shared_ptr<MyModelManager> mm = boost::shared_ptr<MyModelManager>(new MyModelManager());
  mm->initializeStaticData();
  mm->testSize();
  boost::dynamic_pointer_cast<SubModel>(mm)->defineParameters();
  boost::dynamic_pointer_cast<SubModel>(mm)->defineParametersInit();
  boost::dynamic_pointer_cast<SubModel>(mm)->defineVariables();
  boost::dynamic_pointer_cast<SubModel>(mm)->defineVariablesInit();

  ASSERT_EQ(mm->getParametersDynamic().size(), 2);
  mm->init(0.);

  ASSERT_EQ(mm->sizeF(), 2);
  ASSERT_EQ(mm->sizeCalculatedVar(), 1);
  ASSERT_EQ(mm->sizeMode(), 1);
  ASSERT_EQ(mm->sizeY(), 2);
  ASSERT_EQ(mm->sizeZ(), 1);

  std::vector<double> y(mm->sizeY(), 0.);
  y[0] = 2;
  y[1] = 4;
  std::vector<double> yp(mm->sizeY(), 0.);
  yp[0] = 1;
  yp[1] = 2;
  std::vector<double> f(mm->sizeF(), 0.);
  std::vector<double> z(mm->sizeZ(), 0.);
  bool* zConnected = new bool[mm->sizeZ()];
  for (size_t i = 0; i < mm->sizeZ(); ++i)
    zConnected[i] = true;
  std::vector<state_g> g(mm->sizeG(), NO_ROOT);
  std::vector<propertyContinuousVar_t> yTypes(mm->sizeY(), UNDEFINED_PROPERTY);
  std::vector<propertyF_t> fTypes(mm->sizeF(), UNDEFINED_EQ);
  mm->setBufferG(g.data(), 0);
  mm->setBufferZ(z.data(), zConnected, 0);
  mm->setBufferY(y.data(), yp.data(), 0);
  mm->setBufferF(f.data(), 0);
  mm->setBufferYType(yTypes.data(), 0);
  mm->setBufferFType(fTypes.data(), 0);
  mm->initSubBuffers();

  mm->checkDataCoherence(0.);
  mm->testNbCallCheckDataCoherence(1);

  mm->evalF(0, UNDEFINED_EQ);
  mm->testNbCallF(1);
  mm->evalG(0);
  mm->testNbCallG(1);
  mm->evalZ(0);
  mm->testNbCallZ(1);
  mm->evalStaticYType();
  mm->testNbCallStaticYType(1);
  mm->evalDynamicYType();
  mm->testNbCallDynamicYType(1);
  mm->evalStaticFType();
  mm->testNbCallStaticFType(1);
  mm->evalDynamicFType();
  mm->testNbCallDynamicFType(1);
  mm->getY0();
  mm->testNbCallY0(1);
  ASSERT_EQ(mm->evalMode(0.), DIFFERENTIAL_MODE);
  mm->evalCalculatedVars();
  mm->testNbCallCalcVars(1);
  ASSERT_DOUBLE_EQUALS_DYNAWO(mm->evalCalculatedVarI(0), 10.);
  std::vector<int> res;
  mm->getIndexesOfVariablesUsedForCalculatedVarI(0, res);
  ASSERT_EQ(res.size(), 2);
  ASSERT_EQ(res[0], 0);
  ASSERT_EQ(res[1], 1);

  mm->setFequations();
  ASSERT_EQ(mm->getFequationByLocalIndex(0), "MyFEq");
  mm->setFequationsInit();

  mm->setGequations();
  ASSERT_EQ(mm->getGequationByLocalIndex(0), "MyGEq");
  mm->setGequationsInit();

  SparseMatrix smj;
  int size = mm->sizeF();
  smj.init(size, size);
  mm->evalJt(0., 1., 0, smj);
  ASSERT_EQ(smj.nbElem(), 4);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.getAx()[0], 2.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.getAx()[1], 1);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.getAx()[2], -1);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.getAx()[3], .5);
  ASSERT_EQ(smj.getAp()[0], 0);
  ASSERT_EQ(smj.getAp()[1], 2);
  ASSERT_EQ(smj.getAp()[2], 4);

  SparseMatrix smj2;
  smj2.init(size, size);
  mm->evalJtPrim(0., 1., 0, smj2);
  ASSERT_EQ(smj2.nbElem(), 2);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj2.getAx()[0], 1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj2.getAx()[1], -1.);
  ASSERT_EQ(smj2.getAp()[0], 0);
  ASSERT_EQ(smj2.getAp()[1], 1);
  ASSERT_EQ(smj2.getAp()[2], 2);

  mm->setSharedParametersDefaultValues();
  mm->setSharedParametersDefaultValuesInit();
  for (std::unordered_map<std::string, ParameterModeler>::const_iterator it = mm->getParametersDynamic().begin(), itEnd = mm->getParametersDynamic().end();
      it != itEnd; ++it) {
    if (it->first == "MyParam")
      ASSERT_EQ(it->second.getValue<int>(), 2);
    else if (it->first == "MyParam2")
      ASSERT_EQ(it->second.getValue<double>(), 1);
    else
      assert(0);
  }
  std::map< std::string, std::string > mapParameters;
  mm->dumpParameters(mapParameters);
  ASSERT_EQ(mapParameters.size(), 1);
  std::map< std::string, std::string > mapVariables;
  mm->dumpVariables(mapVariables);
  ASSERT_EQ(mapVariables.size(), 1);

  mm->defineNames();
  mm->defineNamesInit();

  mm->loadParameters(mapParameters["MyModelica-MyModelManager-parameters.bin"]);
  for (std::unordered_map<std::string, ParameterModeler>::const_iterator it = mm->getParametersDynamic().begin(), itEnd = mm->getParametersDynamic().end();
      it != itEnd; ++it) {
    if (it->first == "MyParam")
      ASSERT_EQ(it->second.getValue<int>(), 0);
    else if (it->first == "MyParam2")
      ASSERT_EQ(it->second.getValue<double>(), 0);
    else
      assert(0);
  }

  mm->initParams();

  for (std::unordered_map<std::string, ParameterModeler>::const_iterator it = mm->getParametersDynamic().begin(), itEnd = mm->getParametersDynamic().end();
      it != itEnd; ++it) {
    if (it->first == "MyParam")
      ASSERT_EQ(it->second.getValue<int>(), 4);
    else if (it->first == "MyParam2")
      ASSERT_EQ(it->second.getValue<double>(), 8);
    else
      assert(0);
  }

  mm->printModelValues("res", "dumpInitValues");
  std::stringstream ssDiff;
  executeCommand("diff res/dumpInitValues-MyModelManager_ref.txt res/dumpInitValues-MyModelManager.txt", ssDiff);
  std::cout << ssDiff.str() << std::endl;
  ASSERT_EQ(ssDiff.str(), "Executing command : diff res/dumpInitValues-MyModelManager_ref.txt res/dumpInitValues-MyModelManager.txt\n");
  y[0] = -10;
  mm->loadVariables(mapVariables["MyModelica-MyModelManager-variables.bin"]);
  ASSERT_EQ(y[0], 2);

  std::vector<double> calcVarJRes(2, 0.);
  mm->evalJCalculatedVarI(0, calcVarJRes);
  ASSERT_EQ(calcVarJRes[0], 2);
  ASSERT_EQ(calcVarJRes[1], 0);

  mm->setSubModelParameters();
  delete[] zConnected;
}


}  // namespace DYN
