"""ctypes view of include/io_shm.h.

C creates /dev/shm/wago_io. This module opens that file and overlays
the same struct. If you change io_shm.h, change this class to match
and bump WAGO_SHM_VERSION on both sides.

out[0] is 0x7000:01. out[7] is 0x7000:08. On this module that is not
letter order:

    01=A  02=E  03=B  04=F  05=C  06=G  07=D  08=H

di_raw[0] is 0x6010:01. di_raw[7] is 0x6010:08. This file does not know
the letters. funct.INPUTS does.

The 750-631 fields at the end are written by wago_io (status, raw count)
and by Python (control, preset). encoder_ticks() unwraps the 16-bit
counter into a continuous signed value.
"""

from __future__ import annotations

import ctypes
import mmap
import os

SHM_PATH = "/dev/shm/wago_io"
MAGIC = 0x5741474F
VERSION = 3
DO_COUNT = 8
DI_COUNT = 8

CMD_NONE = 0
CMD_RUN = 1
CMD_STOP = 2

ENC_CTRL_SET_COUNTER = 0x04


class WagoShm(ctypes.Structure):
    """Same bytes as struct wago_shm in io_shm.h. Field order matters."""

    _fields_ = [
        ("magic", ctypes.c_uint32),
        ("version", ctypes.c_uint32),
        ("cycle_seq", ctypes.c_uint32),
        ("command", ctypes.c_uint32),
        ("running", ctypes.c_uint32),
        ("error", ctypes.c_uint32),
        ("out", ctypes.c_uint8 * DO_COUNT),
        ("applied", ctypes.c_uint8 * DO_COUNT),
        ("ai_raw", ctypes.c_uint16 * 8),
        ("di_raw", ctypes.c_uint8 * 8),
        ("enc_status", ctypes.c_uint8),
        ("enc_pad", ctypes.c_uint8),
        ("enc_raw_count", ctypes.c_uint16),
        ("enc_ctrl", ctypes.c_uint8),
        ("enc_ctrl_pad", ctypes.c_uint8),
        ("enc_set_val", ctypes.c_uint16),
        ("heartbeat_py", ctypes.c_uint32),
    ]


class SharedIO:
    """Open the I/O engine whiteboard.

    wago_io has to already be running. A missing file, a bad magic, or
    a version mismatch raises before a bit is written.
    """

    def __init__(self, path: str = SHM_PATH):
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"{path} not found. Start the C engine first:\n"
                "  sudo /etc/init.d/ethercat start\n"
                "  sudo ./wago_io"
            )
        self._fd = os.open(path, os.O_RDWR)
        self._mm = mmap.mmap(self._fd, ctypes.sizeof(WagoShm))
        self.data = WagoShm.from_buffer(self._mm)
        if self.data.magic != MAGIC:
            raise RuntimeError(
                f"bad magic 0x{self.data.magic:08x} (expected 0x{MAGIC:08x})"
            )
        if self.data.version != VERSION:
            raise RuntimeError(
                f"shm version {self.data.version} != Python {VERSION}"
            )
        self._enc_last_raw = int(self.data.enc_raw_count)
        self._enc_total_ticks = 0

    def close(self) -> None:
        """Drop the structure view before closing the mmap."""
        self.data = None
        self._mm.close()
        os.close(self._fd)

    def request(self, image) -> None:
        """Write an eight-value image into out[].

        image[0] is subindex 01. A short image leaves the remaining
        terminals unchanged. engine._apply writes the fields itself.
        This method is the same write for a caller that has a list.
        """
        for index, value in enumerate(image):
            if index >= DO_COUNT:
                break
            self.data.out[index] = 1 if value else 0

    def run(self) -> None:
        """Allow the requested outputs. wago_io applies out[] on CMD_RUN."""
        self.data.command = CMD_RUN

    def stop(self) -> None:
        """Force every terminal off and clear the request image."""
        self.data.command = CMD_STOP
        for index in range(DO_COUNT):
            self.data.out[index] = 0

    def inputs(self) -> dict[str, int]:
        """Map di_raw to the names in funct.INPUTS.

        Index 0 is 0x6010:01. The names must be in that same order, or a
        phase will wait on the wrong sensor.
        """
        from funct import INPUTS
        count = min(len(INPUTS), DI_COUNT)
        return {INPUTS[i]: int(self.data.di_raw[i]) for i in range(count)}

    def encoder_ticks(self) -> int:
        """Unwrap the 16-bit 750-631 counter into continuous signed ticks."""
        raw = int(self.data.enc_raw_count)
        delta = (raw - self._enc_last_raw + 32768) % 65536 - 32768
        self._enc_last_raw = raw
        self._enc_total_ticks += delta
        return self._enc_total_ticks

    def encoder_zero(self) -> None:
        """Reset software accumulator and request hardware counter zero."""
        self.data.enc_set_val = 0
        self.data.enc_ctrl = ENC_CTRL_SET_COUNTER
        self._enc_last_raw = 0
        self._enc_total_ticks = 0

    def encoder_clear_ctrl(self) -> None:
        """Release the hardware set-counter bit after reset completes."""
        if self.data.enc_ctrl and int(self.data.enc_raw_count) == int(self.data.enc_set_val):
            self.data.enc_ctrl = 0

    def encoder_debug(self) -> dict:
        """Read raw and unwrapped 750-631 diagnostics."""
        ticks = self.encoder_ticks()
        return {
            "raw_count": int(self.data.enc_raw_count),
            "status_byte": int(self.data.enc_status),
            "ctrl_byte": int(self.data.enc_ctrl),
            "total_ticks": ticks,
        }

    def snapshot(self) -> dict:
        """Read the fields Python is allowed to observe."""
        d = self.data
        return {
            "cycle_seq": d.cycle_seq,
            "command": d.command,
            "running": d.running,
            "error": d.error,
            "out": [d.out[i] for i in range(DO_COUNT)],
            "applied": [d.applied[i] for i in range(DO_COUNT)],
            "inputs": self.inputs(),
            "encoder": self.encoder_debug(),
        }