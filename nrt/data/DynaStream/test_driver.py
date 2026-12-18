# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source suite of simulation tools
# for power systems.
"""Unit tests of the DynaStream NRT driver against a fake DynaStream server (no Dynawo needed)."""
import json
import os
import sys
import threading
import time
import unittest

try:
    import zmq
except ImportError:
    zmq = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if zmq:
    import driver

REPLIES = {b"step": "step trigger received", b"action": "action received", b"stop": "stop received"}


class FakeDynaStream:
    """Minimal DynaStream: actions set NETWORK_<var>_value -> NETWORK_<var>, the load P follows PRefPu,
    the line flow is zero when both breakers are open. One curves sample is published per step."""

    def __init__(self, apply_actions=True, bad_reply=False, publish_initial=True):
        self.apply_actions = apply_actions
        self.bad_reply = bad_reply
        self.publish_initial = publish_initial
        self.requests = []
        self.ready = threading.Event()
        self.done = threading.Event()
        self.thread = threading.Thread(target=self.serve)
        self.values = {driver.LINE_P: 600.}
        for load, p, q in zip(driver.LOADS, (5., 3., 5.9), (1.2, .8, 2.6)):
            self.values.update({"NETWORK_%s_PRefPu" % load: p, "NETWORK_%s_QRefPu" % load: q, "NETWORK_%s_P" % load: p})
        for breaker in driver.BREAKERS:
            self.values["NETWORK_%s_state" % breaker] = 2

    def apply(self, actions):
        for action in actions:
            model, _, value = action.decode().split(",")
            self.values[model[:-len("_value")]] = float(value)
        for load in driver.LOADS:
            self.values["NETWORK_%s_P" % load] = self.values["NETWORK_%s_PRefPu" % load]
        if all(self.values["NETWORK_%s_state" % breaker] == driver.OPEN for breaker in driver.BREAKERS):
            self.values[driver.LINE_P] = 0.

    def serve(self):
        context = zmq.Context()
        rep = context.socket(zmq.REP)
        pub = context.socket(zmq.PUB)
        rep.linger = pub.linger = 0
        self.control = "tcp://127.0.0.1:%d" % rep.bind_to_random_port("tcp://127.0.0.1")
        self.output = "tcp://127.0.0.1:%d" % pub.bind_to_random_port("tcp://127.0.0.1")
        self.ready.set()
        t = 0

        def publish():
            pub.send_multipart([b"curves", json.dumps({"curves": {"time": t, "values": self.values}}).encode()])

        if self.publish_initial:
            time.sleep(0.2)
            publish()
        while not self.done.is_set():
            if not rep.poll(50):
                continue
            request = rep.recv_multipart()
            self.requests.append(request)
            rep.send_string("wrong" if self.bad_reply else REPLIES[request[0]])
            if request[0] == b"action" and self.apply_actions:
                self.apply(request[1:])
            elif request[0] == b"step":
                t += 1
                publish()
            elif request[0] == b"stop":
                break
        rep.close()
        pub.close()
        context.term()

    def __enter__(self):
        self.thread.start()
        self.ready.wait(2)
        return self

    def __exit__(self, *args):
        self.done.set()
        self.thread.join(2)


@unittest.skipIf(zmq is None, "pyzmq not available")
class DriverTests(unittest.TestCase):
    def run_driver(self, server, stop_time=10):
        driver.run(server.control, server.output, stop_time, timeout=5)

    def test_scenario(self):
        # the sample published at start time is skipped, whether received or not
        for publish_initial in (True, False):
            with FakeDynaStream(publish_initial=publish_initial) as server:
                self.run_driver(server)
            kinds = [request[0] for request in server.requests]
            self.assertEqual(kinds, [b"step", b"action", b"step", b"action", b"step", b"stop"])
            self.assertEqual(server.requests[1][1:], [b"NETWORK_61_1_PRefPu_value,input_value,5.5",
                                                      b"NETWORK_61_1_QRefPu_value,input_value,1.32",
                                                      b"NETWORK_62_1_PRefPu_value,input_value,3.3",
                                                      b"NETWORK_62_1_QRefPu_value,input_value,0.88",
                                                      b"NETWORK_63_1_PRefPu_value,input_value,6.49",
                                                      b"NETWORK_63_1_QRefPu_value,input_value,2.86"])
            self.assertEqual(server.requests[3][1:], [b"NETWORK_L4032-4042_breaker1_state_value,input_value,1",
                                                      b"NETWORK_L4032-4042_breaker2_state_value,input_value,1"])

    def test_acknowledgement_without_effect_fails(self):
        with FakeDynaStream(apply_actions=False) as server:
            with self.assertRaisesRegex(RuntimeError, "load step not observed"):
                self.run_driver(server)
        self.assertNotIn([b"stop"], server.requests)

    def test_bad_reply_fails(self):
        with FakeDynaStream(bad_reply=True) as server:
            with self.assertRaisesRegex(RuntimeError, "unexpected reply"):
                self.run_driver(server)

    def test_effect_after_stop_time_fails(self):
        with FakeDynaStream() as server:
            with self.assertRaisesRegex(RuntimeError, "too late"):
                self.run_driver(server, stop_time=3)
        self.assertNotIn([b"stop"], server.requests)

    def test_no_server_times_out(self):
        with self.assertRaises(TimeoutError):
            driver.run("tcp://127.0.0.1:1", "tcp://127.0.0.1:2", 10, timeout=0.2)

    def test_read_jobs(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        jobs_file = os.path.join(root, "examples", "DynaStream", "Nordic", "Nordic_external_clock_nrt.jobs")
        self.assertEqual(driver.read_jobs(jobs_file), ("tcp://127.0.0.1:15555", "tcp://127.0.0.1:15556", 10.))


if __name__ == "__main__":
    unittest.main()
