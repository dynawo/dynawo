# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source time domain
# simulation tool for power systems.
"""Minimal DynaStream client with bounded waits.

The control channel is a ZMQ REQ/REP socket: each request is a multipart
message whose first frame is the request type (step, action, dump, stop) and
whose next frames, for an action, are action strings
"<model>,<parameter>,<value>[,<parameter>,<value>...]". All the action strings
of one message are applied at the same coupling step.

The output channel is a ZMQ PUB socket; this client only subscribes to the
"curves" topic, published as JSON {"curves": {"time": t, "values": {...}}}.
PUB/SUB has no delivery guarantee, so every wait is bounded by a timeout.
"""

import json
import time

import zmq

REPLIES = {
    "step": "step trigger received",
    "action": "action received",
    "dump": "dump trigger received",
    "stop": "stop received",
}


class DynaStreamClient:
    """Send control requests and read streamed curves.

    Every wait is bounded by `timeout` seconds; a missing reply or curve
    raises TimeoutError, an unexpected reply raises RuntimeError.
    """

    def __init__(self, control="tcp://localhost:5555", output="tcp://localhost:5556", timeout=30, verbose=True):
        self.timeout = timeout
        self.verbose = verbose
        self.last_time = None
        self.context = zmq.Context()
        self.control = self.context.socket(zmq.REQ)
        self.output = self.context.socket(zmq.SUB)
        for socket in (self.control, self.output):
            socket.setsockopt(zmq.LINGER, 0)
        self.output.setsockopt_string(zmq.SUBSCRIBE, "curves")
        self.control.connect(control)
        self.output.connect(output)

    def close(self):
        self.control.close()
        self.output.close()
        self.context.term()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _log(self, message):
        if self.verbose:
            print(message, flush=True)

    def _wait(self, socket, timeout):
        if not socket.poll(max(1, int(timeout * 1000)), zmq.POLLIN):
            raise TimeoutError("no DynaStream message within %gs" % timeout)

    def request(self, kind, *frames):
        """Send a control request and check its acknowledgement."""
        self._log("%s %s" % (kind, " ".join(frames)))
        self.control.send_multipart([part.encode() for part in (kind,) + frames])
        self._wait(self.control, self.timeout)
        reply = self.control.recv_string()
        if reply != REPLIES[kind]:
            raise RuntimeError("unexpected reply to %s: %r" % (kind, reply))

    def action(self, *actions):
        """Apply all the action strings at the same coupling step."""
        self.request("action", *actions)

    def stop(self):
        self.request("stop")

    def dump(self):
        self.request("dump")

    def receive_curves(self, timeout=None, after=None):
        """Return the first curves sample whose time is strictly after `after` (default: last received time)."""
        if after is None:
            after = self.last_time
        deadline = time.monotonic() + (self.timeout if timeout is None else timeout)
        while True:
            self._wait(self.output, max(0, deadline - time.monotonic()))
            frames = self.output.recv_multipart()
            if len(frames) != 2 or frames[0] != b"curves":
                continue
            sample = json.loads(frames[1])["curves"]
            if after is None or sample["time"] > after:
                self.last_time = sample["time"]
                self._log("curves at t=%g" % sample["time"])
                return sample

    def step(self):
        """External clock: advance one coupling step and return its curves sample."""
        self.request("step")
        sample = self.receive_curves()
        # A late initial publication may have shifted the samples by one step: keep the newest queued one.
        while self.output.poll(0, zmq.POLLIN):
            try:
                sample = self.receive_curves(timeout=0)
            except TimeoutError:
                break
        return sample

    def first_sample(self, startup_wait=1.0):
        """Return the first available sample.

        The initial publication may be missed while the subscription connects;
        in that case trigger one step (external clock) and use its sample.
        """
        try:
            return self.receive_curves(timeout=startup_wait)
        except TimeoutError:
            return self.step()


def set_points(model_ids, values):
    """Build action strings setting the updatable `model_ids` to `values`."""
    return ["%s,input_value,%r" % (model_id, value) for model_id, value in zip(model_ids, values)]
