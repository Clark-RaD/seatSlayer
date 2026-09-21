"""ctypes view of include/io_shm.h.

C creates /dev/shm/wago_io. This module opens that file and overlays
the same struct. If you change io_shm.h, change this class to match
and bump WAGO_SHM_VERSION on both sides.
"""

from __future__ import annotations

import ctypes
import mmap
import os

SHM_PATH = "/dev/shm/wago_io"
MAGIC = 0x5741474F
VERSION = 1

CMD_NONE = 0
CMD_RUN = 1
CMD_STOP = 2


class WagoShm(ctypes.Structure):
    _fields_ = [
        ("magic", ctypes.c_uint32),
        ("version", ctypes.c_uint32),
        ("cycle_seq", ctypes.c_uint32),
        ("command", ctypes.c_uint32),
        ("running", ctypes.c_uint32),
        ("error", ctypes.c_uint32),
        ("out_a", ctypes.c_uint8),
        ("out_b", ctypes.c_uint8),
        ("applied_a", ctypes.c_uint8),
        ("applied_b", ctypes.c_uint8),
        ("_pad0", ctypes.c_uint8 * 4),
        ("ai_raw", ctypes.c_uint16 * 8),
        ("di_raw", ctypes.c_uint8 * 8),
        ("heartbeat_py", ctypes.c_uint32),
    ]


class SharedIO:
    """Open the I/O engine whiteboard."""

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

    def close(self) -> None:
        # Drop the structure view before closing the mmap.
        self.data = None
        self._mm.close()
        os.close(self._fd)

    def request(self, a: int, b: int) -> None:
        self.data.out_a = 1 if a else 0
        self.data.out_b = 1 if b else 0

    def run(self) -> None:
        self.data.command = CMD_RUN

    def stop(self) -> None:
        self.data.command = CMD_STOP
        self.data.out_a = 0
        self.data.out_b = 0

    def snapshot(self) -> dict:
        d = self.data
        return {
            "cycle_seq": d.cycle_seq,
            "command": d.command,
            "running": d.running,
            "error": d.error,
            "out_a": d.out_a,
            "out_b": d.out_b,
            "applied_a": d.applied_a,
            "applied_b": d.applied_b,
        }
