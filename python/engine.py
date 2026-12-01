"""Apply a checked call to shared memory.

funct.py checks actuator names and builds the output image. sequence.py
builds phases. sequencer.py says which phase is due. This file writes
out[index] and sets the run command. It also owns the 20 ms clock.

None in an image means leave that terminal as it is. 0 forces it off.
1 forces it on. wago_io.c clocks the written bits out to the coupler.
"""

from __future__ import annotations

import os
import threading
import time

from faults import PICK_POS_FLAG_FALSE, Faults
from funct import (
    OUTPUTS,
    Actuation,
    LoopRequest,
    load_encoder_cal,
    stop,
    inches_to_ticks,
    ticks_to_distance,
    with_input_aliases,
)
from mock_io import MockIO
from sequence import get_sequence
from sequencer import Sequencer
from wago_shm import SharedIO

TICK_S = 0.02


class Engine:
    """Own the shared-memory handle, the last image written, and the clock.

    The stored image is what None merges with. A pull extend can stay on
    while a later drop extend changes only the drop terminals. mode is
    idle, manual, or sequence. The sequencer is owned here so a loop and
    a manual command cannot both write.

    start() repeats tick(). Tests and a future GUI timer can call tick()
    themselves and leave the thread stopped.
    """

    def __init__(self) -> None:
        # SEATSLAYER_MOCK (set by main.py --mock) swaps in in-memory I/O.
        if os.environ.get("SEATSLAYER_MOCK"):
            self._io = MockIO()
        else:
            self._io = SharedIO()
        self._sequencer = Sequencer()
        self._faults = Faults()
        # Saved encoder positions, in ticks, in memory only (lost on restart).
        # offset_start is the pick position. Zeroing the encoder clears it.
        self._refs: dict[str, int] = {}
        self._image = [0 for _ in OUTPUTS]
        self._mode = "idle"
        self._hold = None
        self._hold_started = None
        self._lock = threading.Lock()
        self._alive = threading.Event()
        self._thread = None

    @property
    def shm(self):
        """Expose SharedIO view for CLI/GUI encoder diagnostics."""
        return self._io

    @property
    def faults(self) -> Faults:
        """Active faults and the fault log, for CLI/GUI display."""
        return self._faults

    def start(self) -> None:
        """Start the clock thread. A second call does nothing."""
        if self._alive.is_set():
            return
        self._alive.set()
        self._thread = threading.Thread(target=self._clock, daemon=True)
        self._thread.start()

    def shutdown(self) -> None:
        """Stop the clock, then force every terminal off.

        The thread is joined before the final stop, so tick() cannot write
        over that image. Mode is cleared first. actuate() rejects a manual
        call while a sequence is running, and quit must still force the
        outputs off.
        """
        self._alive.clear()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=1.0)
            self._thread = None
        self._mode = "idle"
        self.actuate(stop())

    def _clock(self) -> None:
        """Call tick() until shutdown clears the flag."""
        while self._alive.is_set():
            self.tick()
            time.sleep(TICK_S)

    def _apply(self, call: Actuation) -> None:
        """Merge one checked call into the stored image and write it.

        A 0 or 1 replaces that terminal. None leaves the stored value.
        The command is run if any terminal is on, and stop if all are off.
        wago_io forces the outputs off unless the command is run.
        """
        for index, value in enumerate(call.bits):
            if value is None:
                continue
            self._image[index] = 1 if value else 0
        data = self._io.data
        for index, value in enumerate(self._image):
            data.out[index] = value
        if any(self._image):
            self._io.run()
        else:
            self._io.stop()

    def actuate(self, call: Actuation) -> Actuation:
        """Write one checked call. Do not check actuator names here.

        The caller builds the call with funct.extend(), funct.retract(),
        or funct.stop(). This method merges that image and writes it. A
        call during a sequence is rejected, so a jog cannot overwrite a
        running test. A timed call stores its deadline. tick() clears only
        the terminals that call named.
        """
        if not isinstance(call, Actuation):
            raise TypeError("actuate expects an Actuation from funct.py")
        with self._lock:
            if self._faults.any():
                # Only stop is allowed while a fault is active.
                if call.action != "stop":
                    raise RuntimeError(self._fault_message())
                self._apply(call)
                return call
            if self._mode == "sequence":
                raise RuntimeError("stop the sequence before a manual command")
            self._mode = "manual"
            self._hold = call
            self._hold_started = time.monotonic()
            self._apply(call)
            return call

    def start_loop(self, request: LoopRequest) -> None:
        """Start a LoopRequest. Do not build the sequence here.

        funct.run_loop() already checked the count, the gap, and the name.
        get_sequence() builds the phases. The sequencer stores them and
        returns phase 1.a. This method applies that phase and sets the mode
        to sequence. tick() advances it. A start while a loop is already
        running is rejected by the sequencer.
        """
        sequence = get_sequence(request.sequence)
        with self._lock:
            if self._faults.any():
                raise RuntimeError(self._fault_message())
            self._check_refs(sequence)
            ticks = self._io.encoder_ticks()
            self._sequencer.load(sequence, request.cycles, request.gap_s)
            phase = self._sequencer.start(encoder_ticks=ticks)
            self._mode = "sequence"
            self._hold = None
            self._apply(phase.call)

    def tick(
        self,
        now: float | None = None,
        inputs: dict[str, int] | None = None,
        encoder_ticks: int | None = None,
    ) -> None:
        """Call the sequencer clock, then write whatever phase it returned.

        This is the caller of sequencer.tick(), not a second phase index.
        A returned phase is applied. None during the gap writes nothing, so
        the outputs stay as the last phase left them. None after the last
        cycle sets the mode back to idle and also writes nothing.

        inputs comes from the 750-430 via shared memory when the caller does
        not pass a dict. A test can pass its own dict and skip the hardware.
        A phase with until_input ends when that name equals until_value.
        A phase with until_distance ends when calibrated encoder distance
        reaches target. until_s is the timeout either way.

        A manual call with a duration is cleared here when its deadline
        passes. Only the terminals that call named are forced off. Another
        cylinder that was already moving keeps moving.
        """
        if now is None:
            now = time.monotonic()
        if inputs is None:
            inputs = self._io.inputs()
        inputs = with_input_aliases(inputs)
        with self._lock:
            self._io.encoder_clear_ctrl()
            if encoder_ticks is None:
                encoder_ticks = self._io.encoder_ticks()

            if self._mode == "sequence":
                phase = self._sequencer.tick(
                    now, inputs, encoder_ticks=encoder_ticks, refs=self._refs
                )
                if phase is not None:
                    self._apply(phase.call)
                    return
                code = self._sequencer.take_fault()
                if code is not None:
                    self._trip(code)
                elif not self._sequencer.state(now)["running"]:
                    self._mode = "idle"
                return
            hold = self._hold
            if self._mode != "manual" or hold is None or hold.duration_s is None:
                return
            if self._hold_started is None or now - self._hold_started < hold.duration_s:
                return
            cleared = tuple(0 if value is not None else None for value in hold.bits)
            self._apply(Actuation("stop", hold.actuators, None, cleared))
            self._hold = None
            self._hold_started = None
            self._mode = "idle"

    def abort(self) -> None:
        """Stop everything now: end any running sequence and force outputs off.

        This is the way out of a sequence in progress. actuate() refuses a
        manual command during a sequence, and request_stop_loop() only lets
        the current cycle finish.
        """
        with self._lock:
            self._sequencer.abort()
            self._apply(stop())
            self._hold = None
            self._hold_started = None
            if self._mode != "fault":
                self._mode = "idle"

    def _check_refs(self, sequence) -> None:
        """Refuse a sequence that needs a saved position or calibration it lacks.

        Called with the lock held. A missing pick position is the PDF's
        pick_pos_flag_false fault.
        """
        needed = {p.until_ref for p in sequence.phases if p.until_ref}
        if not needed:
            return
        if any(ref not in self._refs for ref in needed):
            self._trip(PICK_POS_FLAG_FALSE)
            raise RuntimeError(self._fault_message())
        cal = load_encoder_cal()
        if not cal.calibrated:
            raise RuntimeError("encoder is not calibrated; run 'enc cal' first")
        # Raises ValueError here, not in the clock thread, if the unit is unusable.
        inches_to_ticks(1.0, cal)

    @property
    def offset_start(self) -> int | None:
        """The saved pick position in encoder ticks, or None if not set."""
        return self._refs.get("offset_start")

    def save_offset_start(self) -> int:
        """Save the current encoder position as offset_start and return it.

        Called by the pick position step once the operator says there is no
        slack. Not allowed during a sequence or a fault.
        """
        with self._lock:
            if self._faults.any():
                raise RuntimeError(self._fault_message())
            if self._mode == "sequence":
                raise RuntimeError("wait for the running sequence to finish")
            ticks = self._io.encoder_ticks()
            self._refs["offset_start"] = ticks
            return ticks

    def _trip(self, code: str) -> None:
        """Raise a fault, force every output off, and block new motion.

        Called with the lock held. The mode becomes "fault" until
        reset_faults() clears it.
        """
        self._faults.raise_fault(code)
        self._apply(stop())
        self._hold = None
        self._hold_started = None
        self._mode = "fault"

    def _fault_message(self) -> str:
        codes = ", ".join(f.code for f in self._faults.active())
        return f"fault active ({codes}); run 'faults reset' after fixing it"

    def reset_faults(self) -> list:
        """Clear every active fault and return the engine to idle.

        Outputs stay off. The cleared faults are returned so the caller can
        report them. The log keeps the record. Fix the cause first: a
        sequence that faults again will raise the same fault again.
        """
        with self._lock:
            cleared = self._faults.clear()
            if self._mode == "fault":
                self._mode = "idle"
            return cleared

    def encoder_zero(self) -> None:
        """Reset software unwrapped ticks and pulse 750-631 hardware zero."""
        with self._lock:
            self._io.encoder_zero()
            self._refs.clear()  # saved ticks mean nothing after a zero

    def encoder_debug(self) -> dict:
        """Return raw 750-631 status, unwrapped ticks, and calibrated distance."""
        with self._lock:
            dbg = self._io.encoder_debug()
            cal = load_encoder_cal()
            dbg["distance"] = round(ticks_to_distance(dbg["total_ticks"], cal), 4)
            dbg["unit"] = cal.unit
            dbg["calibrated"] = cal.calibrated
            dbg["ticks_per_unit"] = cal.ticks_per_unit
            return dbg

    def request_stop_loop(self) -> bool:
        """Do not start another cycle after the current one finishes.

        The sequencer lets the current cycle complete, skips the gap, and
        does not start the remaining cycles. Outputs stay as the last phase
        left them. actuate(stop()) is what forces the terminals off.
        """
        with self._lock:
            return self._sequencer.request_stop()

    def reset_count(self) -> int:
        """Zero the sequencer's completed-cycle count.

        Rejected while a sequence is running. Does not change the outputs
        or the cycle count requested by the last run_loop().
        """
        with self._lock:
            return self._sequencer.reset_count()

    def state(self) -> dict:
        """Return the mode, the stored image, and the sequencer readout."""
        with self._lock:
            dbg = self._io.encoder_debug()
            cal = load_encoder_cal()
            dbg["distance"] = round(ticks_to_distance(dbg["total_ticks"], cal), 4)
            dbg["unit"] = cal.unit
            dbg["calibrated"] = cal.calibrated
            return {
                "mode": self._mode,
                "image": list(self._image),
                "faults": [f.as_dict() for f in self._faults.active()],
                "offset_start": self._refs.get("offset_start"),
                "encoder": dbg,
                "sequence": self._sequencer.state(time.monotonic()),
            }
