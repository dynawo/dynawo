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

#include <boost/algorithm/string/replace.hpp>

#include <powsybl/iidm/Bus.hpp>
#include <powsybl/iidm/Substation.hpp>
#include <powsybl/iidm/VoltageLevel.hpp>
#include <powsybl/iidm/TopologyKind.hpp>

#include "DYNVoltageLevelInterfaceIIDM.h"
#include "DYNBusInterfaceIIDM.h"
#include "DYNModelVoltageLevel.h"
#include "DYNModelBus.h"
#include "DYNModelNetwork.h"
#include "DYNModelBusContainer.h"
#include "DYNModelSubNetwork.hpp"
#include "TLTimelineFactory.h"
#include "DYNSparseMatrix.h"
#include "DYNVariable.h"
#include "DYNVariableAlias.h"
#include "CSTRConstraintsCollectionFactory.h"
#include "CSTRConstraintsCollection.h"
#include "CSTRConstraint.h"

#include "DYNModelBusInjected.h"
#include "DYNDerivative.h"
#include "gtest_dynawo.h"

using boost::shared_ptr;


namespace DYN {
// need to return the voltage level so that it is not destroyed
static std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> >
createModelBus(bool initModel, bool isNodeBreaker, powsybl::iidm::Network& networkIIDM, bool hasConnection = true,
    ModelNetwork** networkOut = nullptr) {
  powsybl::iidm::Substation& s = networkIIDM.newSubstation()
      .setId("S")
      .add();

  powsybl::iidm::VoltageLevel& vlIIDM = s.newVoltageLevel()
      .setId("MyVoltageLevel")
      .setNominalV(5.)
      .setTopologyKind(powsybl::iidm::TopologyKind::BUS_BREAKER)
      .setHighVoltageLimit(2.)
      .setLowVoltageLimit(.5)
      .add();

  powsybl::iidm::Bus& iidmBus = vlIIDM.getBusBreakerView().newBus()
      .setId("MyBus1")
      .add();
  iidmBus.setV(100);
  iidmBus.setAngle(90.);

  std::shared_ptr<VoltageLevelInterfaceIIDM> vlItfIIDM = std::make_shared<VoltageLevelInterfaceIIDM>(vlIIDM);
  std::shared_ptr<BusInterfaceIIDM> bus1ItfIIDM = std::make_shared<BusInterfaceIIDM>(iidmBus);
  bus1ItfIIDM->hasConnection(hasConnection);
  vlItfIIDM->addBus(bus1ItfIIDM);

  ModelNetwork* network = new ModelNetwork();
  network->setIsInitModel(initModel);
  std::unique_ptr<constraints::ConstraintsCollection> constraints =
      constraints::ConstraintsCollectionFactory::newInstance("MyConstraintsCollection");
  network->setTimeline(timeline::TimelineFactory::newInstance("Test"));
  network->setConstraints(std::move(constraints));
  std::shared_ptr<ModelVoltageLevel> vl = std::make_shared<ModelVoltageLevel>(vlItfIIDM);
  std::shared_ptr<ModelBusInjected> bus1 = std::make_shared<ModelBusInjected>(bus1ItfIIDM, isNodeBreaker);
  bus1->setNetwork(network);
  bus1->setVoltageLevel(vl);
  if (networkOut)
    *networkOut = network;
  return std::make_pair(bus1, vlItfIIDM);
}

static void
fillParameters(const std::shared_ptr<ModelBus>& bus, std::string& startingPoint) {
  std::unordered_map<std::string, ParameterModeler> parametersModels;
  {
    ParameterModeler param = ParameterModeler("startingPointMode", VAR_TYPE_STRING, EXTERNAL_PARAMETER);
    param.setValue<std::string>(startingPoint, PAR);
    parametersModels.insert(std::make_pair(param.getName(), param));
  }
  bus->setSubModelParameters(parametersModels);
}

TEST(ModelsModelNetwork, ModelNetworkSubNetwork) {
  SubNetwork sub;
  ASSERT_EQ(sub.nbBus(), 0);
#ifndef _MSC_VER
  EXPECT_ASSERT_DYNAWO(sub.bus(1));

  EXPECT_ASSERT_DYNAWO(sub.addBus(std::shared_ptr<ModelBus>()));
#endif

  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  sub.addBus(bus);
  bus->initSize();
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected, 0);
  ASSERT_EQ(sub.nbBus(), 1);
  ASSERT_EQ(bus, sub.bus(0));

  ASSERT_FALSE(bus->getSwitchOff());
  sub.shutDownNodes();
  ASSERT_TRUE(bus->getSwitchOff());
  sub.turnOnNodes();
  ASSERT_FALSE(bus->getSwitchOff());
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusInitialization) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected, 0);
  ASSERT_EQ(bus->id(), "MyBus1");
  ASSERT_FALSE(bus->getSwitchOff());
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getAngle0(), M_PI/2);
  ASSERT_EQ(bus->refIslands, 0);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getVNom(), 5.);
  ASSERT_FALSE(bus->hasBBS());
  ASSERT_EQ(bus->getBusIndex(), 0);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusInitializationFlat) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  std::string startingPoint = "flat";
  fillParameters(bus, startingPoint);
  bus->init(offSet);
  bus->initSize();
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected, 0);
  std::vector<double> calculatedVars(ModelBusInjected::nbCalculatedVariables_, 0.);
  bus->setReferenceCalculatedVar(calculatedVars.data(), 0);
  bus->getY0();
  bus->evalCalculatedVars();
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::upuNum_], 1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getAngle0(), M_PI/2);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusCalculatedVariables) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  y[ModelBusInjected::urNum_] = 0.35;
  y[ModelBusInjected::uiNum_] = 0.02;
  ASSERT_EQ(bus->sizeCalculatedVar(), ModelBusInjected::nbCalculatedVariables_);

  std::vector<double> calculatedVars(ModelBusInjected::nbCalculatedVariables_, 0.);
  bus->setReferenceCalculatedVar(calculatedVars.data(), 0);
  bus->evalCalculatedVars();
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::upuNum_], 0.35057096285916206);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::phipuNum_], 0.057080782406264609);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::uNum_], 1.7528548142958102);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::phiNum_], 3.2704879231835657);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::upuNum_), calculatedVars[ModelBusInjected::upuNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::phipuNum_), calculatedVars[ModelBusInjected::phipuNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::uNum_), calculatedVars[ModelBusInjected::uNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::phiNum_), calculatedVars[ModelBusInjected::phiNum_]);
  ASSERT_THROW_DYNAWO(bus->evalCalculatedVarI(42), Error::MODELER, KeyError_t::UndefCalculatedVarI);

  bus->switchOff();
  bus->evalCalculatedVars();
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::upuNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::phipuNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::uNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::phiNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::upuNum_), calculatedVars[ModelBusInjected::upuNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::phipuNum_), calculatedVars[ModelBusInjected::phipuNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::uNum_), calculatedVars[ModelBusInjected::uNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::phiNum_), calculatedVars[ModelBusInjected::phiNum_]);
  bus->switchOn();
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::upuNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::phipuNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::uNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(calculatedVars[ModelBusInjected::phiNum_], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::upuNum_), calculatedVars[ModelBusInjected::upuNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::phipuNum_), calculatedVars[ModelBusInjected::phipuNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::uNum_), calculatedVars[ModelBusInjected::uNum_]);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->evalCalculatedVarI(ModelBusInjected::phiNum_), calculatedVars[ModelBusInjected::phiNum_]);

  std::vector<double> res(2, 0.);
  y[ModelBusInjected::urNum_] = 0.35;
  y[ModelBusInjected::uiNum_] = 0.02;
  ASSERT_THROW_DYNAWO(bus->evalJCalculatedVarI(42, res), Error::MODELER, KeyError_t::UndefJCalculatedVarI);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::upuNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.99837133442397663);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.057049790538512953);
  std::fill(res.begin(), res.end(), 0);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::phipuNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], -0.16273393002441011);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 2.8478437754271764);
  std::fill(res.begin(), res.end(), 0);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::uNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 4.9918566721198836);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.28524895269256478);
  std::fill(res.begin(), res.end(), 0);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::phiNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], -9.3239673739759699);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 163.16942904457943);
  std::fill(res.begin(), res.end(), 0);

  bus->switchOff();
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::upuNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::phipuNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::uNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::phiNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  bus->switchOn();
  // evalJ right after 0 undefined due to ur=ui=0 -> returns 0s
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::upuNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::phipuNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::uNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
  ASSERT_NO_THROW(bus->evalJCalculatedVarI(ModelBusInjected::phiNum_, res));
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(res[1], 0.);
//
  int offset = 2;
  bus->init(offset);
  std::vector<int> numVars;
  ASSERT_THROW_DYNAWO(bus->getIndexesOfVariablesUsedForCalculatedVarI(42, numVars), Error::MODELER, KeyError_t::UndefJCalculatedVarI);
  ASSERT_NO_THROW(bus->getIndexesOfVariablesUsedForCalculatedVarI(ModelBusInjected::upuNum_, numVars));
  ASSERT_EQ(numVars.size(), 2);
  for (size_t i = 0; i < numVars.size(); ++i) {
    ASSERT_EQ(numVars[i], i + 2);
  }
  numVars.clear();
  ASSERT_NO_THROW(bus->getIndexesOfVariablesUsedForCalculatedVarI(ModelBusInjected::phipuNum_, numVars));
  ASSERT_EQ(numVars.size(), 2);
  for (size_t i = 0; i < numVars.size(); ++i) {
    ASSERT_EQ(numVars[i], i + 2);
  }
  numVars.clear();
  ASSERT_NO_THROW(bus->getIndexesOfVariablesUsedForCalculatedVarI(ModelBusInjected::uNum_, numVars));
  ASSERT_EQ(numVars.size(), 2);
  for (size_t i = 0; i < numVars.size(); ++i) {
    ASSERT_EQ(numVars[i], i + 2);
  }
  numVars.clear();
  ASSERT_NO_THROW(bus->getIndexesOfVariablesUsedForCalculatedVarI(ModelBusInjected::phiNum_, numVars));
  ASSERT_EQ(numVars.size(), 2);
  for (size_t i = 0; i < numVars.size(); ++i) {
    ASSERT_EQ(numVars[i], i + 2);
  }
  numVars.clear();
  powsybl::iidm::Network networkIIDM2("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p2 = createModelBus(true, false, networkIIDM2);
  std::shared_ptr<ModelBusInjected> busInit = p2.first;
  busInit->init(offSet);
  busInit->initSize();
  ASSERT_EQ(busInit->sizeCalculatedVar(), 0);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusDiscreteVariables) {
  powsybl::iidm::Network networkIIDM("test", "test");
  bool onlyEvaluateStateChange = false;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  unsigned nbZ = 3;
  unsigned nbG = 2;
  ASSERT_EQ(bus->sizeZ(), nbZ);
  ASSERT_EQ(bus->sizeG(), nbG);
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  std::vector<double> z(nbZ, 0.);
  bool* zConnected = new bool[nbZ];
  for (size_t i = 0; i < nbZ; ++i)
    zConnected[i] = true;
  std::vector<state_g> g(nbG, NO_ROOT);
  bus->setReferenceG(g.data(), 0);
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  ModelNetwork* network = new ModelNetwork();
  std::shared_ptr<constraints::ConstraintsCollection> constraints =
      constraints::ConstraintsCollectionFactory::newInstance("MyConstraintsCollection");
  network->setTimeline(timeline::TimelineFactory::newInstance("Test"));
  network->setConstraints(constraints);
  bus->setNetwork(network);


  bus->setNumSubNetwork(2);
  ASSERT_TRUE(bus->isNumSubNetworkSet());
  bus->getY0();
  ASSERT_EQ(z[0], bus->getNumSubNetwork());
  ASSERT_DOUBLE_EQUALS_DYNAWO(z[1], fromNativeBool(bus->getSwitchOff()));
  ASSERT_DOUBLE_EQUALS_DYNAWO(z[2], CLOSED);

  z[0] = 42;
  z[2] = OPEN;
  ASSERT_EQ(bus->getConnectionState(), CLOSED);
  g[0] = ROOT_UP;
  g[1] = ROOT_UP;
  bus->evalZ(0., onlyEvaluateStateChange);
  ASSERT_EQ(bus->getConnectionState(), OPEN);
  unsigned i = 0;
  for (const auto& constraintPair : constraints->getConstraintsById()) {
    const auto& constraint = constraintPair.second;
    if (i == 0) {
      ASSERT_EQ(constraint->getModelName(), "MyBus1");
      ASSERT_EQ(constraint->getDescription(), "UInfUmin");
      ASSERT_DOUBLE_EQUALS_DYNAWO(constraint->getTime(), 0.);
      ASSERT_EQ(constraint->getType(), constraints::CONSTRAINT_BEGIN);
    } else if (i == 1) {
      ASSERT_EQ(constraint->getModelName(), "MyBus1");
      ASSERT_EQ(constraint->getDescription(), "USupUmax");
      ASSERT_DOUBLE_EQUALS_DYNAWO(constraint->getTime(), 0.);
      ASSERT_EQ(constraint->getType(), constraints::CONSTRAINT_BEGIN);
    } else {
      assert(0);
    }
    ++i;
  }
  ASSERT_EQ(i, 2);
  g[0] = ROOT_DOWN;
  g[1] = ROOT_DOWN;
  bus->evalZ(10., onlyEvaluateStateChange);
  network->setCurrentTime(10);
  i = 0;
  for (const auto& constraintPair : constraints->getConstraintsById()) {
    const auto& constraint = constraintPair.second;
    if (i == 0) {
      ASSERT_EQ(constraint->getModelName(), "MyBus1");
      ASSERT_EQ(constraint->getDescription(), "UInfUmin");
      ASSERT_DOUBLE_EQUALS_DYNAWO(constraint->getTime(), 0.);
      ASSERT_EQ(constraint->getType(), constraints::CONSTRAINT_BEGIN);
    } else if (i == 1) {
      ASSERT_EQ(constraint->getModelName(), "MyBus1");
      ASSERT_EQ(constraint->getDescription(), "USupUmax");
      ASSERT_DOUBLE_EQUALS_DYNAWO(constraint->getTime(), 0.);
      ASSERT_EQ(constraint->getType(), constraints::CONSTRAINT_BEGIN);
    } else if (i == 2) {
      ASSERT_EQ(constraint->getModelName(), "MyBus1");
      ASSERT_EQ(constraint->getDescription(), "UInfUmin");
      ASSERT_DOUBLE_EQUALS_DYNAWO(constraint->getTime(), 0.);
      ASSERT_EQ(constraint->getType(), constraints::CONSTRAINT_END);
    } else if (i == 3) {
      ASSERT_EQ(constraint->getModelName(), "MyBus1");
      ASSERT_EQ(constraint->getDescription(), "USupUmax");
      ASSERT_DOUBLE_EQUALS_DYNAWO(constraint->getTime(), 0.);
      ASSERT_EQ(constraint->getType(), constraints::CONSTRAINT_END);
    } else {
      assert(0);
    }
    ++i;
  }

  ASSERT_EQ(bus->evalState(0.), NetworkComponent::TOPO_CHANGE);
  ASSERT_EQ(bus->getConnectionState(), OPEN);
  z[2] = CLOSED;
  bus->evalZ(0., onlyEvaluateStateChange);
  ASSERT_EQ(bus->evalState(0.), NetworkComponent::TOPO_CHANGE);
  ASSERT_EQ(bus->getConnectionState(), CLOSED);
  ASSERT_EQ(bus->evalState(0.), NetworkComponent::NO_CHANGE);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getConnectionState(), CLOSED);

  y[0] = 2;
  y[1] = 3;
  std::fill(g.begin(), g.end(), ROOT_DOWN);
  bus->evalG(0.);
  ASSERT_EQ(g[0], ROOT_UP);
  ASSERT_EQ(g[1], ROOT_DOWN);
  std::map<int, std::string> gEquationIndex;
  bus->setGequations(gEquationIndex);
  ASSERT_EQ(gEquationIndex.size(), nbG);

  bus->clearNumSubNetwork();
  ASSERT_FALSE(bus->isNumSubNetworkSet());

  powsybl::iidm::Network networkIIDM2("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p2 = createModelBus(true, false, networkIIDM2);
  std::shared_ptr<ModelBusInjected> busInit = p2.first;
  busInit->init(offSet);
  busInit->initSize();
  ASSERT_EQ(busInit->sizeZ(), 0);
  ASSERT_EQ(busInit->sizeG(), 0);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusDiscreteVariablesOnlyEvaluateStateChange) {
  powsybl::iidm::Network networkIIDM("test", "test");
  bool onlyEvaluateStateChange = true;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  unsigned nbZ = 3;
  unsigned nbG = 2;
  ASSERT_EQ(bus->sizeZ(), nbZ);
  ASSERT_EQ(bus->sizeG(), nbG);
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  std::vector<double> z(nbZ, 0.);
  bool* zConnected = new bool[nbZ];
  for (size_t i = 0; i < nbZ; ++i)
    zConnected[i] = true;
  std::vector<state_g> g(nbG, NO_ROOT);
  bus->setReferenceG(g.data(), 0);
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  ModelNetwork* network = new ModelNetwork();
  std::shared_ptr<constraints::ConstraintsCollection> constraints =
      constraints::ConstraintsCollectionFactory::newInstance("MyConstraintsCollection");
  network->setTimeline(timeline::TimelineFactory::newInstance("Test"));
  network->setConstraints(constraints);
  bus->setNetwork(network);


  bus->setNumSubNetwork(2);
  ASSERT_TRUE(bus->isNumSubNetworkSet());
  bus->getY0();
  ASSERT_EQ(z[0], bus->getNumSubNetwork());
  ASSERT_DOUBLE_EQUALS_DYNAWO(z[1], fromNativeBool(bus->getSwitchOff()));
  ASSERT_DOUBLE_EQUALS_DYNAWO(z[2], CLOSED);

  z[0] = 42;
  z[2] = OPEN;
  ASSERT_EQ(bus->getConnectionState(), CLOSED);
  g[0] = ROOT_UP;
  g[1] = ROOT_UP;
  bus->evalZ(0., onlyEvaluateStateChange);
  ASSERT_EQ(bus->getConnectionState(), OPEN);
  ASSERT_TRUE(constraints->getConstraintsById().empty());
  g[0] = ROOT_DOWN;
  g[1] = ROOT_DOWN;
  bus->evalZ(10., onlyEvaluateStateChange);
  network->setCurrentTime(10);
  ASSERT_TRUE(constraints->getConstraintsById().empty());

  ASSERT_EQ(bus->evalState(0.), NetworkComponent::TOPO_CHANGE);
  ASSERT_EQ(bus->getConnectionState(), OPEN);
  z[2] = CLOSED;
  bus->evalZ(0., onlyEvaluateStateChange);
  ASSERT_EQ(bus->evalState(0.), NetworkComponent::TOPO_CHANGE);
  ASSERT_EQ(bus->getConnectionState(), CLOSED);
  ASSERT_EQ(bus->evalState(0.), NetworkComponent::NO_CHANGE);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getConnectionState(), CLOSED);

  y[0] = 2;
  y[1] = 3;
  std::fill(g.begin(), g.end(), ROOT_DOWN);
  bus->evalG(0.);
  ASSERT_EQ(g[0], ROOT_UP);
  ASSERT_EQ(g[1], ROOT_DOWN);
  std::map<int, std::string> gEquationIndex;
  bus->setGequations(gEquationIndex);
  ASSERT_EQ(gEquationIndex.size(), nbG);

  bus->clearNumSubNetwork();
  ASSERT_FALSE(bus->isNumSubNetworkSet());

  powsybl::iidm::Network networkIIDM2("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p2 = createModelBus(true, false, networkIIDM2);
  std::shared_ptr<ModelBusInjected> busInit = p2.first;
  busInit->init(offSet);
  busInit->initSize();
  ASSERT_EQ(busInit->sizeZ(), 0);
  ASSERT_EQ(busInit->sizeG(), 0);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusNodeBreakerDiscreteVariables) {
  powsybl::iidm::Network networkIIDM("test", "test");
  bool onlyEvaluateStateChange = false;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, true, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  unsigned nbZ = 3;
  unsigned nbG = 2;
  ASSERT_EQ(bus->sizeZ(), nbZ);
  ASSERT_EQ(bus->sizeG(), nbG);
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  std::vector<double> z(nbZ, 0.);
  bool* zConnected = new bool[nbZ];
  for (size_t i = 0; i < nbZ; ++i)
    zConnected[i] = true;
  std::vector<state_g> g(nbG, NO_ROOT);
  bus->setReferenceG(g.data(), 0);
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  ModelNetwork* network = new ModelNetwork();
  std::unique_ptr<constraints::ConstraintsCollection> constraints =
      constraints::ConstraintsCollectionFactory::newInstance("MyConstraintsCollection");
  network->setTimeline(timeline::TimelineFactory::newInstance("Test"));
  network->setConstraints(std::move(constraints));
  bus->setNetwork(network);


  bus->setNumSubNetwork(2);
  ASSERT_TRUE(bus->isNumSubNetworkSet());
  bus->getY0();
  ASSERT_EQ(z[0], bus->getNumSubNetwork());
  ASSERT_DOUBLE_EQUALS_DYNAWO(z[1], fromNativeBool(bus->getSwitchOff()));
  ASSERT_DOUBLE_EQUALS_DYNAWO(z[2], CLOSED);

  z[0] = 42;
  z[2] = OPEN;
  ASSERT_EQ(bus->getConnectionState(), CLOSED);
  g[0] = ROOT_UP;
  g[1] = ROOT_UP;
  ASSERT_THROW_DYNAWO(bus->evalZ(0., onlyEvaluateStateChange), Error::MODELER, KeyError_t::CalculatedBusNoSwitchStateChange);
}

TEST(ModelsModelNetwork, ModelNetworkBusContinuousVariables) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  unsigned nbY = 4;
  unsigned nbF = 2;
  bus->initSize();
  std::vector<double> y(nbY, 0.);
  y[ModelBusInjected::urNum_] = 0.35;
  y[ModelBusInjected::uiNum_] = 0.02;
  y[ModelBusInjected::irNum_] = 0.8;
  y[ModelBusInjected::iiNum_] = 0.4;
  std::vector<double> yp(nbY, 0.);
  std::vector<double> f(nbF, 0.);
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  std::vector<state_g> g(bus->sizeG(), NO_ROOT);
  std::vector<propertyContinuousVar_t> yTypes(nbY, UNDEFINED_PROPERTY);
  std::vector<propertyF_t> fTypes(nbF, UNDEFINED_EQ);
  bus->setReferenceG(g.data(), 0);
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  bus->evalYMat();
  bus->setBufferYType(yTypes.data(), 0);
  bus->setBufferFType(fTypes.data(), 0);
  ASSERT_EQ(bus->sizeY(), nbY);
  ASSERT_EQ(bus->sizeF(), nbF);

  // test eval(Static/Dynamic)(Y/F)Type
  bus->evalStaticYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], UNDEFINED_PROPERTY);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], UNDEFINED_PROPERTY);
  ASSERT_EQ(yTypes[ModelBusInjected::irNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::iiNum_], ALGEBRAIC);
  bus->evalStaticFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], UNDEFINED_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], UNDEFINED_EQ);
  bus->evalDynamicYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::irNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::iiNum_], ALGEBRAIC);
  bus->evalDynamicFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], ALGEBRAIC_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], ALGEBRAIC_EQ);

  // test evalF
  bus->irAdd(3.2);
  bus->iiAdd(5.5);
  ASSERT_NO_THROW(bus->evalF(UNDEFINED_EQ));
  ASSERT_DOUBLE_EQUALS_DYNAWO(f[0], 2.4);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f[1], 5.1);

  // test setFequations
  std::map<int, std::string> fEquationIndex;
  ASSERT_NO_THROW(bus->setFequations(fEquationIndex));
  ASSERT_EQ(fEquationIndex.size(), nbF);

  bus->switchOff();

  // test evalF
  y[ModelBusInjected::urNum_] = 0.35;
  y[ModelBusInjected::uiNum_] = 0.02;
  ASSERT_NO_THROW(bus->evalF(UNDEFINED_EQ));
  ASSERT_DOUBLE_EQUALS_DYNAWO(f[0], 0.35);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f[1], 0.02);

  // test setFequations
  fEquationIndex.clear();
  ASSERT_NO_THROW(bus->setFequations(fEquationIndex));
  ASSERT_EQ(fEquationIndex.size(), nbF);

  // evalStaticYType, evalStaticFType, evalDynamicYType, evalDynamicFType
  bus->setHasDifferentialVoltages(true);
  bus->evalStaticYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], ALGEBRAIC);
  bus->evalStaticFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], ALGEBRAIC_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], ALGEBRAIC_EQ);
  bus->evalDynamicYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], ALGEBRAIC);
  bus->evalDynamicFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], ALGEBRAIC_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], ALGEBRAIC_EQ);

  // switch on again
  bus->switchOn();
  bus->evalStaticYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], ALGEBRAIC);
  bus->evalStaticFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], ALGEBRAIC_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], ALGEBRAIC_EQ);
  bus->evalDynamicYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], DIFFERENTIAL);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], DIFFERENTIAL);
  bus->evalDynamicFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], DIFFERENTIAL_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], DIFFERENTIAL_EQ);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusContinuousVariablesInitModel) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(true, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  unsigned nbY = 2;
  unsigned nbF = 2;
  bus->initSize();
  std::vector<double> y(nbY, 0.);
  y[ModelBusInjected::urNum_] = 0.35;
  y[ModelBusInjected::uiNum_] = 0.02;
  std::vector<double> yp(nbY, 0.);
  std::vector<double> f(nbF, 0.);
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  std::vector<state_g> g(bus->sizeG(), NO_ROOT);
  std::vector<propertyContinuousVar_t> yTypes(nbY, UNDEFINED_PROPERTY);
  std::vector<propertyF_t> fTypes(nbF, UNDEFINED_EQ);
  bus->setReferenceG(g.data(), 0);
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  bus->evalYMat();
  bus->setBufferYType(yTypes.data(), 0);
  bus->setBufferFType(fTypes.data(), 0);
  ASSERT_EQ(bus->sizeY(), nbY);
  ASSERT_EQ(bus->sizeF(), nbF);

  // test evalStaticYType
  bus->evalStaticYType();
  bus->evalDynamicYType();
  ASSERT_EQ(yTypes[ModelBusInjected::urNum_], ALGEBRAIC);
  ASSERT_EQ(yTypes[ModelBusInjected::uiNum_], ALGEBRAIC);
  bus->evalStaticFType();
  bus->evalDynamicFType();
  ASSERT_EQ(fTypes[ModelBusInjected::urNum_], ALGEBRAIC_EQ);
  ASSERT_EQ(fTypes[ModelBusInjected::uiNum_], ALGEBRAIC_EQ);

  // test evalF
  bus->irAdd(3.2);
  bus->iiAdd(5.5);
  ASSERT_NO_THROW(bus->evalF(UNDEFINED_EQ));
  ASSERT_DOUBLE_EQUALS_DYNAWO(f[0], 3.2);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f[1], 5.5);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusDefineInstantiate) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  std::vector<shared_ptr<Variable> > definedVariables;
  std::vector<shared_ptr<Variable> > instantiatedVariables;
  bus->defineVariables(definedVariables);
  bus->instantiateVariables(instantiatedVariables);
  ASSERT_EQ(definedVariables.size(), instantiatedVariables.size());

  unsigned nbAlias = 0;
  unsigned nbCalc = 0;
  unsigned nbVar = 0;
  for (size_t i = 0, iEnd = definedVariables.size(); i < iEnd; ++i) {
    std::string var = instantiatedVariables[i]->getName();
    boost::replace_all(var, bus->id(), "@ID@");
    ASSERT_EQ(definedVariables[i]->getName(), var);
    if (instantiatedVariables[i]->isAlias()) {
      std::string alias = boost::dynamic_pointer_cast<VariableAlias>(instantiatedVariables[i])->getReferenceVariableName();
      boost::replace_all(alias, bus->id(), "@ID@");
      ASSERT_EQ(boost::dynamic_pointer_cast<VariableAlias>(definedVariables[i])->getReferenceVariableName(), alias);
      ++nbAlias;
    } else {
      ASSERT_EQ(definedVariables[i]->getType(), instantiatedVariables[i]->getType());
      if (definedVariables[i]->isState())
        ++nbVar;
      else
        ++nbCalc;
    }
  }
  ASSERT_EQ(nbAlias, 0);
  ASSERT_EQ(nbCalc, 4);
  ASSERT_EQ(nbVar, 7);

  std::vector<ParameterModeler> parameters;
  bus->defineNonGenericParameters(parameters);
  ASSERT_EQ(parameters.size(), 1);

  std::unordered_map<std::string, ParameterModeler> parametersModels;
  const std::string paramName = "bus_uMax";
  ParameterModeler param = ParameterModeler(paramName, VAR_TYPE_DOUBLE, EXTERNAL_PARAMETER);
  param.setValue<double>(10., PAR);
  parametersModels.insert(std::make_pair(paramName, param));
  const std::string param2Name = "bus_uMin";
  ParameterModeler param2 = ParameterModeler(param2Name, VAR_TYPE_DOUBLE, EXTERNAL_PARAMETER);
  param2.setValue<double>(1., PAR);
  parametersModels.insert(std::make_pair(param2Name, param2));
  ASSERT_NO_THROW(bus->setSubModelParameters(parametersModels));
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getUMax(), 10.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus->getUMin(), 1.);

  // The tests on the parameter hasShortCircuitCapabilities are done using the model size.
  powsybl::iidm::Network networkIIDM2("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p2 = createModelBus(false, false, networkIIDM2, false);
  std::shared_ptr<ModelBusInjected> bus2 = p2.first;
  bus2->init(offSet);
  bus2->initSize();
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus2->sizeY(), 2.);
  parametersModels.clear();
  const std::string param3Name = "bus_hasShortCircuitCapabilities";
  ParameterModeler param3 = ParameterModeler(param3Name, VAR_TYPE_BOOL, EXTERNAL_PARAMETER);
  param3.setValue<bool>(false, PAR);
  parametersModels.insert(std::make_pair(param3Name, param3));
  ASSERT_NO_THROW(bus2->setSubModelParameters(parametersModels));
  bus2->initSize();
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus2->sizeY(), 2.);
  const std::string param4Name = bus2->id() + "_hasShortCircuitCapabilities";
  ParameterModeler param4 = ParameterModeler(param4Name, VAR_TYPE_BOOL, EXTERNAL_PARAMETER);
  param4.setValue<bool>(true, PAR);
  parametersModels.insert(std::make_pair(param4Name, param4));
  ASSERT_NO_THROW(bus2->setSubModelParameters(parametersModels));
  bus2->initSize();
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus2->sizeY(), 4.);
  parametersModels.clear();
  param3.setValue<bool>(true, PAR);
  parametersModels.insert(std::make_pair(param3Name, param3));
  ASSERT_NO_THROW(bus2->setSubModelParameters(parametersModels));
  bus2->initSize();
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus2->sizeY(), 4.);
  param4.setValue<bool>(false, PAR);
  parametersModels.insert(std::make_pair(param4Name, param4));
  ASSERT_NO_THROW(bus2->setSubModelParameters(parametersModels));
  bus2->initSize();
  ASSERT_DOUBLE_EQUALS_DYNAWO(bus2->sizeY(), 2.);
}

TEST(ModelsModelNetwork, ModelNetworkBusJt) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected, 0);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  bus->evalYMat();
  y[ModelBusInjected::urNum_] = 0.35;
  y[ModelBusInjected::uiNum_] = 0.02;
  SparseMatrix smj;
  int size = bus->sizeY();
  smj.init(size, size);
  bus->evalJt(1., 0, smj);
  ASSERT_EQ(smj.nbElem(), 0);
  ASSERT_EQ(smj.Ap_[0], 0);
  ASSERT_EQ(smj.Ap_[1], 0);

  int yNum = 2;
  bus->init(yNum);
  ASSERT_EQ(yNum, 6);
  yNum = 0;
  bus->init(yNum);
  bus->evalDerivatives(1);
  SparseMatrix smj2;
  size = bus->sizeY();
  smj2.init(size, size);
  bus->evalJt(1., 0, smj2);
  smj2.changeCol();
  smj2.changeCol();
  ASSERT_EQ(smj2.nbElem(), 2);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj2.Ax_[0], -1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj2.Ax_[1], -1.);
  ASSERT_EQ(smj2.Ap_[0], 0);
  ASSERT_EQ(smj2.Ap_[1], 1);
  ASSERT_EQ(smj2.Ap_[2], 2);

  bus->switchOff();
  SparseMatrix smj3;
  size = bus->sizeY();
  smj3.init(size, size);
  bus->evalJt(1., 0, smj3);
  smj3.changeCol();
  smj3.changeCol();
  ASSERT_EQ(smj3.nbElem(), 2);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj3.Ax_[0], 1.0);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj3.Ax_[1], 1.0);
  ASSERT_EQ(smj3.Ap_[0], 0);
  ASSERT_EQ(smj3.Ap_[1], 1);

  SparseMatrix smjPrime;
  smjPrime.init(size, size);
  bus->evalJtPrim(0, smjPrime);
  ASSERT_EQ(smjPrime.nbElem(), 0);
  delete[] zConnected;
}

TEST(ModelsModelNetwork, ModelNetworkBusContainer) {
  powsybl::iidm::Network networkIIDM("test", "test");

  powsybl::iidm::Substation& s = networkIIDM.newSubstation()
      .setId("S")
      .add();

  powsybl::iidm::VoltageLevel& vlIIDM = s.newVoltageLevel()
      .setId("MyVoltageLevel")
      .setNominalV(5.)
      .setTopologyKind(powsybl::iidm::TopologyKind::BUS_BREAKER)
      .setHighVoltageLimit(2.)
      .setLowVoltageLimit(.5)
      .add();

  powsybl::iidm::Bus& iidmBus1 = vlIIDM.getBusBreakerView().newBus()
      .setId("MyBus1")
      .add();
  iidmBus1.setV(90.);
  iidmBus1.setAngle(100);

  powsybl::iidm::Bus& iidmBus2 = vlIIDM.getBusBreakerView().newBus()
      .setId("MyBus2")
      .add();
  iidmBus2.setV(90.);
  iidmBus2.setAngle(100);

  powsybl::iidm::Bus& iidmBus3 = vlIIDM.getBusBreakerView().newBus()
      .setId("MyBus3")
      .add();
  iidmBus3.setV(90.);
  iidmBus3.setAngle(100);

  std::shared_ptr<VoltageLevelInterfaceIIDM> vlItfIIDM = std::make_shared<VoltageLevelInterfaceIIDM>(vlIIDM);
  std::shared_ptr<BusInterfaceIIDM> bus1ItfIIDM = std::make_shared<BusInterfaceIIDM>(iidmBus1);
  std::shared_ptr<BusInterfaceIIDM> bus2ItfIIDM = std::make_shared<BusInterfaceIIDM>(iidmBus2);
  std::shared_ptr<BusInterfaceIIDM> bus3ItfIIDM = std::make_shared<BusInterfaceIIDM>(iidmBus3);
  bus1ItfIIDM->hasConnection(true);
  bus2ItfIIDM->hasConnection(true);
  bus3ItfIIDM->hasConnection(true);

  ModelNetwork* network = new ModelNetwork();
  std::unique_ptr<constraints::ConstraintsCollection> constraints =
      constraints::ConstraintsCollectionFactory::newInstance("MyConstraintsCollection");
  network->setTimeline(timeline::TimelineFactory::newInstance("Test"));
  network->setConstraints(std::move(constraints));
  std::shared_ptr<ModelVoltageLevel> vl = std::make_shared<ModelVoltageLevel>(vlItfIIDM);
  std::shared_ptr<ModelBusInjected> bus1 = std::make_shared<ModelBusInjected>(bus1ItfIIDM, false);
  bus1->setNetwork(network);
  bus1->setVoltageLevel(vl);
  std::shared_ptr<ModelBusInjected> bus2 = std::make_shared<ModelBusInjected>(bus2ItfIIDM, false);
  bus2->setNetwork(network);
  bus2->setVoltageLevel(vl);
  std::shared_ptr<ModelBusInjected> bus3 = std::make_shared<ModelBusInjected>(bus3ItfIIDM, false);
  bus3->setNetwork(network);
  bus3->setVoltageLevel(vl);

  ModelBusContainer container;
  container.add(bus1);
  container.add(bus2);
  container.add(bus3);
  int offSet = 0;
  bus1->init(offSet);
  bus1->evalDerivatives(1);
  bus1->initSize();
  std::vector<double> y1(bus1->sizeY(), 0.);
  std::vector<double> yp1(bus1->sizeY(), 0.);
  std::vector<double> f1(bus1->sizeF(), 0.);
  std::vector<double> z1(bus1->sizeZ(), 0.);
  bool* zConnected1 = new bool[bus1->sizeZ()];
  for (int i = 0; i < bus1->sizeZ(); ++i)
    zConnected1[i] = true;
  bus1->setReferenceZ(z1.data(), zConnected1, 0);
  bus1->setReferenceY(y1.data(), yp1.data(), f1.data(), 0, 0);
  bus1->evalYMat();
  bus1->irAdd(0.1);
  bus1->iiAdd(0.01);

  bus2->init(offSet);
  bus2->evalDerivatives(1);
  bus2->initSize();
  std::vector<double> y2(bus2->sizeY(), 0.);
  std::vector<double> yp2(bus2->sizeY(), 0.);
  std::vector<double> f2(bus2->sizeF(), 0.);
  std::vector<double> z2(bus2->sizeZ(), 0.);
  bool* zConnected2 = new bool[bus2->sizeZ()];
  for (int i = 0; i < bus2->sizeZ(); ++i)
    zConnected2[i] = true;
  bus2->setReferenceZ(z2.data(), zConnected2, 0);
  bus2->setReferenceY(y2.data(), yp2.data(), f2.data(), 0, 0);
  bus2->evalYMat();
  bus2->irAdd(0.2);
  bus2->iiAdd(0.02);

  bus3->init(offSet);
  bus3->evalDerivatives(1);
  bus3->initSize();
  std::vector<double> y3(bus3->sizeY(), 0.);
  std::vector<double> yp3(bus3->sizeY(), 0.);
  std::vector<double> f3(bus3->sizeF(), 0.);
  std::vector<double> z3(bus3->sizeZ(), 0.);
  bool* zConnected3 = new bool[bus3->sizeZ()];
  for (int i = 0; i < bus3->sizeZ(); ++i)
    zConnected3[i] = true;
  bus3->setReferenceZ(z3.data(), zConnected3, 0);
  bus3->setReferenceY(y3.data(), yp3.data(), f3.data(), 0, 0);
  bus3->evalYMat();
  bus3->irAdd(0.3);
  bus3->iiAdd(0.03);

  container.resetSubNetwork();
  bus1->addNeighbor(bus2);
  ASSERT_FALSE(bus1->isNumSubNetworkSet());
  ASSERT_FALSE(bus2->isNumSubNetworkSet());
  ASSERT_FALSE(bus3->isNumSubNetworkSet());
  container.exploreNeighbors(0);
  ASSERT_EQ(bus1->getNumSubNetwork(), 0);
  ASSERT_EQ(bus2->getNumSubNetwork(), 0);
  ASSERT_EQ(bus3->getNumSubNetwork(), 1);
  ASSERT_EQ(container.getSubNetworks().size(), 2);
  container.resetSubNetwork();
  ASSERT_FALSE(bus1->isNumSubNetworkSet());
  ASSERT_FALSE(bus2->isNumSubNetworkSet());
  ASSERT_FALSE(bus3->isNumSubNetworkSet());
  ASSERT_EQ(container.getSubNetworks().size(), 0);

  container.evalF(UNDEFINED_EQ);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f1[0], 0.1);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f1[1], 0.01);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f2[0], 0.2);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f2[1], 0.02);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f3[0], 0.3);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f3[1], 0.03);
  container.resetNodeInjections();
  container.evalF(UNDEFINED_EQ);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f1[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f1[1], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f2[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f2[1], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f3[0], 0.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(f3[1], 0.);


  SparseMatrix smj;
  int size = bus1->sizeY()+ bus2->sizeY() + bus3->sizeY();
  smj.init(size, size);
  container.evalJt(1., 0, smj);
  smj.changeCol();
  smj.changeCol();
  smj.changeCol();
  smj.changeCol();
  smj.changeCol();
  smj.changeCol();
  ASSERT_EQ(smj.nbElem(), 6);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.Ax_[0], -1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.Ax_[1], -1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.Ax_[2], -1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.Ax_[3], -1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.Ax_[4], -1.);
  ASSERT_DOUBLE_EQUALS_DYNAWO(smj.Ax_[5], -1.);
  ASSERT_EQ(smj.Ap_[0], 0);
  ASSERT_EQ(smj.Ap_[1], 1);
  ASSERT_EQ(smj.Ap_[2], 2);
  ASSERT_EQ(smj.Ap_[3], 3);
  ASSERT_EQ(smj.Ap_[4], 4);
  ASSERT_EQ(smj.Ap_[5], 5);
  ASSERT_EQ(smj.Ap_[6], 6);
  container.resetDerivatives();
  SparseMatrix smj2;
  smj2.init(size, size);
  container.evalJt(1., 0, smj2);
  ASSERT_EQ(smj2.nbElem(), 0);

  SparseMatrix smjPrime;
  smjPrime.init(size, size);
  container.evalJtPrim(0, smjPrime);
  ASSERT_EQ(smjPrime.nbElem(), 0);


  container.initRefIslands();
  ASSERT_EQ(bus1->refIslands, 0);
  ASSERT_EQ(bus2->refIslands, 0);
  ASSERT_EQ(bus3->refIslands, 0);
  delete[] zConnected1;
  delete[] zConnected2;
  delete[] zConnected3;
}

TEST(ModelsModelNetwork, ModelNetworkBusCurrentU) {
  powsybl::iidm::Network networkIIDM("test", "test");
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p = createModelBus(false, false, networkIIDM);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  int offSet = 0;
  bus->init(offSet);
  bus->initSize();
  std::vector<double> y(bus->sizeY(), 0.);
  std::vector<double> yp(bus->sizeY(), 0.);
  std::vector<double> f(bus->sizeF(), 0.);
  bus->setReferenceY(y.data(), yp.data(), f.data(), 0, 0);
  y[ModelBusInjected::urNum_] = 1;
  y[ModelBusInjected::uiNum_] = 2.;
  std::vector<double> z(bus->sizeZ(), 0.);
  bool* zConnected = new bool[bus->sizeZ()];
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected, 0);

  bus->resetCurrentUStatus();
  ASSERT_EQ(bus->getCurrentU(ModelBus::U2PuType_), 5);
  ASSERT_EQ(bus->getCurrentU(ModelBus::UPuType_), sqrt(5));
  ASSERT_EQ(bus->getCurrentU(ModelBus::UType_), sqrt(5) * 5);
  bus->resetCurrentUStatus();
  bus->getCurrentU(ModelBus::U2PuType_);
  ASSERT_EQ(bus->getCurrentU(ModelBus::UType_), sqrt(5) * 5);

  bus->resetCurrentUStatus();
  ASSERT_EQ(bus->getCurrentU(ModelBus::UPuType_), sqrt(5));
  ASSERT_EQ(bus->getCurrentU(ModelBus::U2PuType_), 5);
  ASSERT_EQ(bus->getCurrentU(ModelBus::UType_), sqrt(5) * 5);

  bus->resetCurrentUStatus();
  ASSERT_EQ(bus->getCurrentU(ModelBus::UType_), sqrt(5) * 5);
  ASSERT_EQ(bus->getCurrentU(ModelBus::UPuType_), sqrt(5));
  ASSERT_EQ(bus->getCurrentU(ModelBus::U2PuType_), 5);
  ASSERT_EQ(bus->getCurrentU(ModelBus::UType_), sqrt(5) * 5);

  bus->switchOff();
  ASSERT_EQ(bus->getCurrentU(ModelBus::UType_), 0);
}

TEST(ModelsModelNetwork, ModelNetworkBusInjectedJtPatternInvariance) {
  // A branch that opens zeroes its contributions to the bus accumulator.
  // With patternInvariantTopology set, the emitted pattern must not change.
  powsybl::iidm::Network networkIIDM("test", "test");
  ModelNetwork* network = nullptr;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p =
      createModelBus(false, false, networkIIDM, true, &network);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  network->setPatternInvariantTopology(true);
  bus->initSize();

  const int size = 8;

  // Closed branch: non-zero coupling into two neighbouring voltages. These
  // entries are marked structural.
  bus->derivatives()->reset();
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 0, 1.5, true);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 2, -0.75, true);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 1, 1.5, true);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 3, -0.75, true);
  SparseMatrix smjClosed;
  smjClosed.init(size, size);
  bus->evalJt(1., 0, smjClosed);

  // Open branch: same indices, values now zero, still structural.
  bus->derivatives()->reset();
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 0, 0., true);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 2, 0., true);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 1, 0., true);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 3, 0., true);
  SparseMatrix smjOpen;
  smjOpen.init(size, size);
  bus->evalJt(1., 0, smjOpen);

  // The bus writes 2 of the 8 columns, so the patterns are compared on
  // Ap_[0..2] and on the Ai_ entries of those columns.
  ASSERT_EQ(smjClosed.Ap_[2], 4);
  for (int i = 0; i < 3; ++i)
    ASSERT_EQ(smjClosed.Ap_[i], smjOpen.Ap_[i]);
  for (unsigned int i = 0; i < smjClosed.Ap_[2]; ++i)
    ASSERT_EQ(smjClosed.Ai_[i], smjOpen.Ai_[i]);
}

TEST(ModelsModelNetwork, ModelNetworkBusInjectedJtFlagOffDropsZeros) {
  // With the parameter off, zero-valued entries are dropped as usual.
  powsybl::iidm::Network networkIIDM("test", "test");
  ModelNetwork* network = nullptr;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p =
      createModelBus(false, false, networkIIDM, true, &network);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  network->setPatternInvariantTopology(false);
  bus->initSize();

  const int size = 8;
  bus->derivatives()->reset();
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 0, 0.);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 2, 0.);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 1, 0.);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 3, 0.);
  SparseMatrix smj;
  smj.init(size, size);
  bus->evalJt(1., 0, smj);

  ASSERT_EQ(smj.nbElem(), 0);
  ASSERT_EQ(smj.Ap_[1], 0);
  ASSERT_EQ(smj.Ap_[2], 0);
}

TEST(ModelsModelNetwork, ModelNetworkBusInjectedJtFlagOffIgnoresStructuralMarks) {
  // With patternInvariantTopology off, entries marked structural are written
  // with addTerm, so zero-valued ones are dropped.
  powsybl::iidm::Network networkIIDM("test", "test");
  ModelNetwork* network = nullptr;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p =
      createModelBus(false, false, networkIIDM, true, &network);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  network->setPatternInvariantTopology(false);
  bus->initSize();

  const int size = 8;
  bus->derivatives()->reset();
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 0, 0., true);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 2, 0., true);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 1, 0., true);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 3, 0., true);
  SparseMatrix smj;
  smj.init(size, size);
  bus->evalJt(1., 0, smj);

  ASSERT_EQ(smj.nbElem(), 0);
  ASSERT_EQ(smj.Ap_[1], 0);
  ASSERT_EQ(smj.Ap_[2], 0);
}

TEST(ModelsModelNetwork, ModelNetworkBusInjectedJtStructuralWritesAllEntries) {
  // With patternInvariantTopology on, every zero-valued entry of the bus is written, marked structural or not:
  // an unmarked entry (switch current, injection) may become zero when its component is disconnected.
  powsybl::iidm::Network networkIIDM("test", "test");
  ModelNetwork* network = nullptr;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p =
      createModelBus(false, false, networkIIDM, true, &network);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  network->setPatternInvariantTopology(true);
  bus->initSize();

  const int size = 8;
  bus->derivatives()->reset();
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 0, 0., true);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 2, 0., false);
  SparseMatrix smj;
  smj.init(size, size);
  bus->evalJt(1., 0, smj);

  ASSERT_EQ(smj.Ap_[1], 2);
  ASSERT_EQ(smj.Ai_[0], 0);
  ASSERT_EQ(smj.Ai_[1], 2);
}

TEST(ModelsModelNetwork, ModelNetworkBusInjectedJtSwitchOffPatternInvariance) {
  // With patternInvariantTopology on, a bus that is switched off writes the same pattern as when it is switched on:
  // ur = 0 and ui = 0 on its own voltage entries, zero elsewhere.
  powsybl::iidm::Network networkIIDM("test", "test");
  ModelNetwork* network = nullptr;
  std::pair<std::shared_ptr<ModelBusInjected>, std::shared_ptr<VoltageLevelInterfaceIIDM> > p =
      createModelBus(false, false, networkIIDM, true, &network);
  std::shared_ptr<ModelBusInjected> bus = p.first;
  network->setPatternInvariantTopology(true);
  bus->initSize();
  int yNum = 0;
  bus->init(yNum);  // ur = 0, ui = 1, ir = 2, ii = 3
  ASSERT_EQ(bus->urYNum(), 0);
  ASSERT_EQ(bus->uiYNum(), 1);
  // discrete variables buffer, needed by switchOff
  std::vector<double> z(bus->sizeZ(), 0.);
  std::unique_ptr<bool[]> zConnected(new bool[bus->sizeZ()]);
  for (int i = 0; i < bus->sizeZ(); ++i)
    zConnected[i] = true;
  bus->setReferenceZ(z.data(), zConnected.get(), 0);
  ASSERT_FALSE(bus->getSwitchOff());
  const int size = 8;

  // Switched-on bus: own entries, plus the unmarked entries of a neighbouring component (rows 4 and 5)
  bus->derivatives()->reset();
  bus->evalDerivatives(1.);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 0, 2.);
  bus->derivatives()->addDerivative(IR_DERIVATIVE, 4, -1.5);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 1, 2.);
  bus->derivatives()->addDerivative(II_DERIVATIVE, 5, -1.5);
  SparseMatrix smjOn;
  smjOn.init(size, size);
  bus->evalJt(1., 0, smjOn);

  // Switched-off bus: the neighbouring component no longer contributes
  bus->switchOff();
  bus->derivatives()->reset();
  bus->evalDerivatives(1.);
  SparseMatrix smjOff;
  smjOff.init(size, size);
  bus->evalJt(1., 0, smjOff);

  // Same pattern: ir column {2, 0, 4}, ii column {3, 1, 5}
  ASSERT_EQ(smjOn.Ap_[1], 3);
  ASSERT_EQ(smjOn.Ap_[2], 6);
  for (int i = 0; i < 3; ++i)
    ASSERT_EQ(smjOn.Ap_[i], smjOff.Ap_[i]);
  for (unsigned int i = 0; i < smjOn.Ap_[2]; ++i)
    ASSERT_EQ(smjOn.Ai_[i], smjOff.Ai_[i]);

  // Switched-off values: 1 on the own voltage entry of each column, 0 elsewhere
  for (unsigned int i = 0; i < smjOff.Ap_[1]; ++i) {
    const double expected = (static_cast<int>(smjOff.Ai_[i]) == bus->urYNum()) ? 1. : 0.;
    ASSERT_DOUBLE_EQUALS_DYNAWO(smjOff.Ax_[i], expected);
  }
  for (unsigned int i = smjOff.Ap_[1]; i < smjOff.Ap_[2]; ++i) {
    const double expected = (static_cast<int>(smjOff.Ai_[i]) == bus->uiYNum()) ? 1. : 0.;
    ASSERT_DOUBLE_EQUALS_DYNAWO(smjOff.Ax_[i], expected);
  }

  // Switched-on values are unchanged by the structural entries
  ASSERT_DOUBLE_EQUALS_DYNAWO(smjOn.Ax_[0], -1.);  // ir
  ASSERT_DOUBLE_EQUALS_DYNAWO(smjOn.Ax_[1], 2.);   // ur
  ASSERT_DOUBLE_EQUALS_DYNAWO(smjOn.Ax_[2], -1.5);
}
}  // namespace DYN
