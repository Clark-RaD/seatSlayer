"""In-memory stand-in for SharedIO.

Used when SEATSLAYER_MOCK is set or --mock is passed. No EtherCAT, no
shared memory. Inputs, outputs, and the encoder counter are ordinary
Python variables that a test or the CLI can poke.

The methods match the ones engine.py and the CLI actually call.
"""

from __future__ import annotations

import time


class _MockData:
    """Stand-in for the ctypes structure so engine._apply can write out[]."""
    def __init__(self) -> None:
        self.out = [0] * 8


class MockIO:
    """Fake the I/O whiteboard so sequences can run without hardware."""

    def __init__(self) -> None:
        self.data = _MockData()
        self.applied = [0] * 8
        self.command = 0
        self.running = 0
        self.cycle_seq = 0
        self.inputs_dict = {
            "di1_a": 0, "di1_b": 0, "di1_c": 0, "di1_d": 0,
            "di1_e": 0, "di1_f": 0, "di1_g": 0, "di1_h": 0,
        }
        self._enc_total_ticks = 0
        self._enc_last_time = time.monotonic()
        self._enc_rate = 0

    def request(self, image) -> None:
        for i, v in enumerate(image):
            if i < 8:
                self.data.out[i] = 1 if v else 0
        self.applied = list(self.data.out)

    def run(self) -> None:
        self.command = 1
        self.running = 1

    def stop(self) -> None:
        self.command = 2
        self.running = 0
        for i in range(8):
            self.data.out[i] = 0
        self.applied = [0] * 8
        self._enc_rate = 0

    def inputs(self) -> dict[str, int]:
        return dict(self.inputs_dict)

    def set_input(self, name: str, value: int) -> None:
        """Test helper: force one input high or low."""
        if name in self.inputs_dict:
            self.inputs_dict[name] = 1 if value else 0

    def encoder_ticks(self) -> int:
        """Advance the fake counter if any output is on."""
        now = time.monotonic()
        dt = now - self._enc_last_time
        self._enc_last_time = now
        if any(self.data.out) and self.running:
            self._enc_rate = 500
            self._enc_total_ticks += int(self._enc_rate * dt)
        return self._enc_total_ticks

    def encoder_zero(self) -> None:
        self._enc_total_ticks = 0

    def encoder_clear_ctrl(self) -> None:
        pass

    def encoder_debug(self) -> dict:
        return {
            "raw_count": self._enc_total_ticks & 0xFFFF,
            "status_byte": 0,
            "ctrl_byte": 0,
            "total_ticks": self.encoder_ticks(),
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