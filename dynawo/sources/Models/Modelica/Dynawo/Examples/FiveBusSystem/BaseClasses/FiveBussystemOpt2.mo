within Dynawo.Examples.FiveBusSystem.BaseClasses;

/*
* Copyright (c) 2026, RTE (http://www.rte-france.com)
* See AUTHORS.txt
* All rights reserved.
* This Source Code Form is subject to the terms of the Mozilla Public
* License, v. 2.0. If a copy of the MPL was not distributed with this
* file, you can obtain one at http://mozilla.org/MPL/2.0/.
* SPDX-License-Identifier: MPL-2.0
*
* This file is part of Dynawo, an hybrid C++/Modelica open source suite of simulation tools for power systems.
*/

partial model FiveBussystemOpt2
extends Dynawo.Examples.FiveBusSystem.BaseClasses.FiveBusSystemBase(gen.P0Pu = P0Gen2Pu, gen.Q0Pu = Q0Gen2Pu, gen.U0Pu = U0Gen2Pu, gen.UPhase0 = UPhase0Gen2, infiniteBusWithVariations.UPhase = UPhaseGrid2, infiniteBusWithVariations.UPu = UGrid2Pu);

  // Operating point 2 : TO DO
  parameter Types.PerUnit P0Gen2Pu = -4.5;
  parameter Types.PerUnit Q0Gen2Pu = -0.68;
  parameter Types.PerUnit U0Gen2Pu = 1;
  parameter Types.PerUnit UPhase0Gen2 = 0.2844;
  parameter Types.ActivePowerPu P0Load2Pu = 1.5;
  parameter Types.ReactivePowerPu Q0Load2Pu = 0.3;
  parameter Types.VoltageModulePu U0Load2Pu = 1.038;
  parameter Types.Angle UPhase0Load2 = 0.0314;
  parameter Types.ActivePowerPu P10TapTfo2Pu = 1.52;
  parameter Types.ReactivePowerPu Q10TapTfo2Pu = 0.5;
  parameter Types.VoltageModulePu U10TapTfo2Pu = 1.0154;
  parameter Types.Angle U1Phase0TapTfo2 = 0.1204;
  parameter Types.VoltageModulePu UGrid2Pu = 1.02;
  parameter Types.Angle UPhaseGrid2 = 0;

  // Load
  //Dynawo.Electrical.Loads.LoadAlphaBetaMotorSimplifiedConnect_INIT load_INIT(ActiveMotorShare = ActiveMotorShare, RsPu = RsPu, RrPu = RrPu, XsPu = XsPu, XrPu = XrPu, XmPu = XmPu, P0Pu = P0Load2Pu, Q0Pu = Q0Load2Pu, U0Pu = U0Load2Pu, UPhase0 = UPhase0Load2);
  Dynawo.Electrical.Loads.LoadAlphaBetaMotorSimplifiedConnect_INIT load_INIT(ActiveMotorShare = ActiveMotorShare, RsPu = RsPu, RrPu = RrPu, XsPu = XsPu, XrPu = XrPu, XmPu = XmPu);
  // Tap changer transformer initialization model
  //Dynawo.Electrical.Transformers.TransformersVariableTap.TransformerVariableTapPQ_INIT tfo_INIT(R = 0, X = 0.15 * 100, G = 0, B = 0, P10Pu = P10TapTfo2Pu, Q10Pu = Q10TapTfo2Pu, U10Pu = U10TapTfo2Pu, U1Phase0 = U1Phase0TapTfo2, NbTap = 33, SNom = 250, Uc20Pu = 1.0038, rTfoMaxPu = 1.2, rTfoMinPu = 0.88);
  Dynawo.Electrical.Transformers.TransformersVariableTapControlled.TransformerVariableTapPQControlled_INIT tfo_INIT(R = 0, X = 0.15 * 100, G = 0, B = 0, P10Pu = P10TapTfo2Pu, Q10Pu = Q10TapTfo2Pu, U10Pu = U10TapTfo2Pu, U1Phase0 = U1Phase0TapTfo2, NbTap = 33, SNom = 250, Uc20Pu = 1.0038, rTfoMaxPu = 1.2, rTfoMinPu = 0.88, UDeadBand = 0.01, UTarget = 1.0038, regulating0 = true);

initial algorithm
  load.ir0Pu[1].re := load_INIT.ir0Pu[1].re;
  load.ir0Pu[2].re := load_INIT.ir0Pu[2].re;
  load.ir0Pu[1].im := load_INIT.ir0Pu[1].im;
  load.ir0Pu[2].im := load_INIT.ir0Pu[2].im;
  load.is0Pu[1].re := load_INIT.is0Pu[1].re;
  load.is0Pu[2].re := load_INIT.is0Pu[2].re;
  load.is0Pu[1].im := load_INIT.is0Pu[1].im;
  load.is0Pu[2].im := load_INIT.is0Pu[2].im;
  load.im0Pu[1].re := load_INIT.im0Pu[1].re;
  load.im0Pu[2].re := load_INIT.im0Pu[2].re;
  load.im0Pu[1].im := load_INIT.im0Pu[1].im;
  load.im0Pu[2].im := load_INIT.im0Pu[2].im;
  load.s0 := load_INIT.s0;
  load.ce0Pu := load_INIT.ce0Pu;
  load.QLoad0Pu := load_INIT.QLoad0Pu;
  load.PLoad0Pu := load_INIT.PLoad0Pu;
  load.omegaR0Pu := load_INIT.omegaR0Pu;
  load.motori0Pu[1].re := load_INIT.motori0Pu[1].re;
  load.motori0Pu[1].im := load_INIT.motori0Pu[1].im;
  load.motori0Pu[2].re := load_INIT.motori0Pu[2].re;
  load.motori0Pu[2].im := load_INIT.motori0Pu[2].im;
  load.motors0Pu[1].re := load_INIT.motors0Pu[1].re;
  load.motors0Pu[1].im := load_INIT.motors0Pu[1].im;
  load.motors0Pu[2].re := load_INIT.motors0Pu[2].re;
  load.motors0Pu[2].im := load_INIT.motors0Pu[2].im;
  load.i0Pu.re := load_INIT.i0Pu.re;
  load.i0Pu.im := load_INIT.i0Pu.im;
  load.u0Pu.re := load_INIT.u0Pu.re;
  load.u0Pu.im := load_INIT.u0Pu.im;
  load.s0Pu.re := load_INIT.s0Pu.re;
  load.s0Pu.im := load_INIT.s0Pu.im;
  tfo.i10Pu.re := tfo_INIT.i10Pu.re;
  tfo.i10Pu.im := tfo_INIT.i10Pu.im;
  //tfo.i20Pu.re := tfo_INIT.i20Pu.re;
  //tfo.i20Pu.im := tfo_INIT.i20Pu.im;
  tfo.u10Pu.re := tfo_INIT.u10Pu.re;
  tfo.u10Pu.im := tfo_INIT.u10Pu.im;
  //tfo.u20Pu.re := tfo_INIT.u20Pu.re;
  //tfo.u20Pu.im := tfo_INIT.u20Pu.im;
  tfo.P10Pu := tfo_INIT.P10Pu;
  tfo.P10Pu := tfo_INIT.Q10Pu;
  tfo.U10Pu := tfo_INIT.U10Pu;
  tfo.U20Pu := tfo_INIT.U20Pu;
//tfo.rTfo0Pu := tfo_INIT.rTfo0Pu;

equation
connect(tfo_INIT.terminal20, load_INIT.terminal0);
  // Lines
  line1_3.switchOffSignal1 = false;
  line1_3.switchOffSignal2 = false;
  line1_3b.switchOffSignal1 = false;
  line1_3b.switchOffSignal2 = false;
  line3_4.switchOffSignal1 = false;
  line3_4.switchOffSignal2 = false;
  line3_4b.switchOffSignal1 = false;
  line3_4b.switchOffSignal2 = false;

  // Tap Changer Automaton
  //tap_changer.switchOffSignal1 = false;
  //tap_changer.switchOffSignal2 = false;

  // Tap Changer Transformer
  tfo.switchOffSignal1 = false;
  tfo.switchOffSignal2 = false;
  tfo.locked = if time < 1e-6 then true else false;

  // Load
  load.switchOffSignal1 = false;
  load.switchOffSignal2 = false;
  load.PRefPu = 1.5;
  load.QRefPu = 0.3;
  load.deltaP = 0;
  load.deltaQ = 0;
  //load.omegaRefPu = Omega0Pu.setPoint;

  // Generator and regulations
  gen.switchOffSignal1 = false;
  gen.switchOffSignal2 = false;
  gen.switchOffSignal3 = false;
  //gen.omegaRefPu = Omega0Pu.setPoint;

  // Generator Transformer
  generatorTransformer.switchOffSignal1 = false;
  generatorTransformer.switchOffSignal2 = false;

end FiveBussystemOpt2;
