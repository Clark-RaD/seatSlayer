"""Fault state for the machine.

This file only keeps track of faults. It does not decide when one happens
and it does not move an actuator. The sequencer reports a fault code,
engine.py raises it here, forces every output off, and refuses new motion
until the fault is reset.

Active faults live in memory, so they are lost on a restart (the VM in
Drop Cycle Guarded.pdf). Every raise and every clear is also appended to
fault_log.jsonl, which survives a restart (the NVM record).
"""

from __future__ import annotations

import json
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

LOG_PATH = Path(__file__).with_name("fault_log.jsonl")

# Fault codes. Add new ones here with a message, then raise them by code.
MAGNET_PLATE_TIMEOUT = "magnet_plate_switch_timeout"
DROP_RETRACT_TIMEOUT = "drop_retract_timeout"  # ACT1_retract_timeout in the PDF
PICK_POS_FLAG_FALSE = "pick_pos_flag_false"
ZERO_POS_FLAG_FALSE = "zero_pos_flag_false"
DROP_HOME_TIMEOUT = "drop_home_timeout"
DROP_LIFT_OVERTRAVEL = "drop_lift_overtravel"
ENCODER_DIRECTION = "encoder_direction"
ENGINE_ERROR = "engine_error"

FAULT_TEXT = {
    MAGNET_PLATE_TIMEOUT: (
        "magnet plate switch (SW1) did not close before the extend timeout"
    ),
    DROP_RETRACT_TIMEOUT: (
        "drop actuator did not retract to the release height before the retract timeout"
    ),
    PICK_POS_FLAG_FALSE: (
        "pick position (offset_start) is not set; run pick_pos before the cycle"
    ),
    ZERO_POS_FLAG_FALSE: (
        "drop actuator is not homed (zero_pos_flag is FALSE); run home_drop before the cycle"
    ),
    DROP_LIFT_OVERTRAVEL: (
        "drop actuator reached the home switch during the lift; the encoder "
        "scale is probably wrong (run enc cal verify)"
    ),
    ENCODER_DIRECTION: (
        "encoder counted the wrong way during a retract; the sign of "
        "ticks_per_unit is probably wrong (run enc cal verify)"
    ),
    ENGINE_ERROR: (
        "the engine clock raised an error; every output was forced off (see the terminal)"
    ),
    DROP_HOME_TIMEOUT: (
        "drop actuator did not reach the home switch before the return-home timeout"
    ),
}


@dataclass(frozen=True)
class Fault:
    """One active fault."""

    code: str
    message: str
    raised_at: float  # wall-clock seconds, time.time()

    def as_dict(self) -> dict:
        return {
            "code": self.code,
            "message": self.message,
            "raised_at": _stamp(self.raised_at),
        }


class Faults:
    """The set of active faults, plus the append-only log."""

    def __init__(self, log_path: Path = LOG_PATH) -> None:
        self._log_path = log_path
        self._active: dict[str, Fault] = {}
        self._lock = threading.Lock()
        self._warned = False

    def raise_fault(self, code: str, message: str | None = None) -> Fault:
        """Record a fault. Raising a code that is already active does nothing."""
        text = message or FAULT_TEXT.get(code, code)
        with self._lock:
            existing = self._active.get(code)
            if existing is not None:
                return existing
            fault = Fault(code, text, time.time())
            self._active[code] = fault
        self._log("raised", fault)
        return fault

    def any(self) -> bool:
        """True while at least one fault is active."""
        with self._lock:
            return bool(self._active)

    def active(self) -> list[Fault]:
        """Active faults, oldest first."""
        with self._lock:
            return sorted(self._active.values(), key=lambda f: f.raised_at)

    def clear(self) -> list[Fault]:
        """Clear every active fault. The log keeps the record.

        Returns the faults that were cleared, so the caller can report them.
        """
        with self._lock:
            cleared = sorted(self._active.values(), key=lambda f: f.raised_at)
            self._active.clear()
        for fault in cleared:
            self._log("cleared", fault)
        return cleared

    def history(self, count: int = 20) -> list[dict]:
        """The last count log entries, oldest first. Empty if no log yet."""
        try:
            lines = self._log_path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            return []
        entries = []
        for line in lines[-count:]:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return entries

    def _log(self, event: str, fault: Fault) -> None:
        """Append one line to the log. A write failure must not stop a fault."""
        entry = {
            "event": event,
            "time": _stamp(time.time()),
            "code": fault.code,
            "message": fault.message,
        }
        try:
            with self._log_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry) + "\n")
        except OSError as exc:
            if not self._warned:
                self._warned = True
                print(f"warning: cannot write {self._log_path}: {exc}", file=sys.stderr)


def _stamp(seconds: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(seconds))
