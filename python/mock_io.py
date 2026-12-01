"""In-memory stand-in for SharedIO.

Used when SEATSLAYER_MOCK is set or --mock is passed. No EtherCAT, no
shared memory. Inputs, outputs, and the encoder counter are ordinary
Python variables that a test or the CLI can poke.

The methods match the ones engine.py and cli.py call on SharedIO:
request/run/stop, inputs, and the four encoder methods.

The fake encoder counts up while the drop extend terminal is on and down
while the drop retract terminal is on, at ENC_RATE ticks per second. That is
enough for until_ticks / until_distance phases to finish under the mock.
"""

from __future__ import annotations

import time

from funct import ACTUATORS, INPUTS, OUTPUTS, resolve_input

ENC_RATE = 500  # ticks per second while drop is moving

_DROP_EXTEND = OUTPUTS.index(ACTUATORS["drop"]["extend"])
_DROP_RETRACT = OUTPUTS.index(ACTUATORS["drop"]["retract"])


class _MockData:
    """Stand-in for the ctypes structure so engine._apply can write out[]."""

    def __init__(self) -> None:
        self.out = [0] * len(OUTPUTS)


class MockIO:
    """Fake the I/O whiteboard so sequences can run without hardware."""

    def __init__(self) -> None:
        self.data = _MockData()
        self.applied = [0] * len(OUTPUTS)
        self.command = 0
        self.running = 0
        self.cycle_seq = 0
        self.inputs_dict = {name: 0 for name in INPUTS}
        self._enc_exact = 0.0
        self._enc_last_time = time.monotonic()

    # -- outputs ---------------------------------------------------------
    def request(self, image) -> None:
        for i, v in enumerate(image):
            if i < len(self.data.out):
                self.data.out[i] = 1 if v else 0
        self.applied = list(self.data.out)

    def run(self) -> None:
        self.command = 1
        self.running = 1
        self.applied = list(self.data.out)

    def stop(self) -> None:
        self.command = 2
        self.running = 0
        for i in range(len(self.data.out)):
            self.data.out[i] = 0
        self.applied = [0] * len(self.data.out)

    # -- inputs ----------------------------------------------------------
    def inputs(self) -> dict[str, int]:
        return dict(self.inputs_dict)

    def set_input(self, name: str, value: int) -> None:
        """Test helper: force one input high or low. Aliases are accepted."""
        terminal = resolve_input(name)
        if terminal not in self.inputs_dict:
            raise ValueError(f"unknown input {name!r}")
        self.inputs_dict[terminal] = 1 if value else 0

    # -- encoder ---------------------------------------------------------
    def encoder_ticks(self) -> int:
        """Advance the fake counter by the time since the last call."""
        now = time.monotonic()
        dt = now - self._enc_last_time
        self._enc_last_time = now
        if self.running:
            if self.data.out[_DROP_EXTEND]:
                self._enc_exact += ENC_RATE * dt
            elif self.data.out[_DROP_RETRACT]:
                self._enc_exact -= ENC_RATE * dt
        return int(self._enc_exact)

    def encoder_zero(self) -> None:
        self._enc_exact = 0.0

    def encoder_clear_ctrl(self) -> None:
        pass

    def encoder_debug(self) -> dict:
        ticks = self.encoder_ticks()
        return {
            "raw_count": ticks & 0xFFFF,
            "status_byte": 0,
            "ctrl_byte": 0,
            "total_ticks": ticks,
        }

    def snapshot(self) -> dict:
        return {
            "cycle_seq": self.cycle_seq,
            "command": self.command,
            "running": self.running,
            "error": 0,
            "out": list(self.data.out),
            "applied": list(self.applied),
            "inputs": self.inputs(),
            "encoder": self.encoder_debug(),
        }
