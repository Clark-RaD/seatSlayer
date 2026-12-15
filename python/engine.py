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
import traceback

from faults import ENCODER_DIRECTION, ENGINE_ERROR, PICK_POS_FLAG_FALSE, ZERO_POS_FLAG_FALSE, Faults
from funct import (
    ACTUATORS,
    OUTPUTS,
    Actuation,
    LoopRequest,
    extend,
    load_encoder_cal,
    retract,
    run_loop,
    stop,
    inches_to_ticks,
    ticks_to_distance,
    with_input_aliases,
    wrong_way,
)
from mock_io import MockIO
from sequence import get_sequence
from sequencer import Sequencer
from wago_shm import SharedIO

TICK_S = 0.02

# One pick position jog moves the drop actuator up this far, in inches, and
# gives up (stops) after PICK_JOG_TIMEOUT_S if the encoder has not moved.
PICK_JOG_IN = 0.1
PICK_JOG_TIMEOUT_S = 5.0
# A down jog stops this many ticks short of the plate contact position.
PICK_CONTACT_TOLERANCE_TICKS = 5

# Drop Cycle Guarded.pdf: a fault sets zero_pos_flag and pick_pos_flag FALSE,
# so the operator must home and set the pick position again after a fault.
# Set this False to keep the calibration through a fault.
FAULT_INVALIDATES_CALIBRATION = True

# These sequences refuse to start until the drop actuator has been homed.
_NEEDS_ZERO = ("drop_pick_approach", "drop_cycle_guarded")

# Setup sequences. They do not count as completed drop cycles.
_SETUP_SEQUENCES = ("drop_actuator_homing", "drop_pick_approach", "drop_return_home")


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
        # zero_pos_flag: set when homing finishes. Cleared by a fault (see
        # FAULT_INVALIDATES_CALIBRATION) and by any encoder zero that is not homing.
        self._zero_pos_flag = False
        # drop_pos_confirmed: ACT2 was set to the drop position (outside this
        # software) and the operator confirmed it. Pick position needs it.
        self._drop_pos_confirmed = False
        self._active_sequence: str | None = None
        # pick_stage: idle, lowering, ready (jog and save), returning.
        self._pick_stage = "idle"
        self._pick_contact: int | None = None  # encoder ticks where SW1 closed
        self._step: dict | None = None  # a distance-limited jog in progress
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
        reported = False
        while self._alive.is_set():
            try:
                self.tick()
            except Exception:  # noqa: BLE001 (a bug must not leave an output on)
                if not reported:
                    traceback.print_exc()
                    reported = True
                self._clock_failed()
            time.sleep(TICK_S)

    def _clock_failed(self) -> None:
        """A tick raised. Force every output off and fault, so the actuator stops.

        Without this, an exception ends the clock thread with the last
        outputs still on and nothing left to stop them.
        """
        try:
            with self._lock:
                if self._mode != "fault":
                    self._trip(ENGINE_ERROR)
        except Exception:  # noqa: BLE001
            self._io.stop()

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
            self._step = None
            self._apply(call)
            return call

    def magnet_on(self) -> None:
        """Energize the magnet by hand. It stays on until magnet_off().

        There is no timeout: the call carries no duration and is not stored as
        the manual hold, so neither tick() nor a later jog can clear it. Stop
        All and a fault leave it on too; only magnet_off() de-energizes it, so
        a lifted weight is not dropped by a timer, a stop or a fault. Refused during a sequence or the pick step,
        which drive the magnet themselves.
        """
        with self._lock:
            if self._faults.any():
                raise RuntimeError(self._fault_message())
            self._magnet_manual_ok()
            self._apply(extend("magnet"))

    def magnet_off(self) -> None:
        """De-energize the magnet by hand. A held weight drops."""
        with self._lock:
            self._magnet_manual_ok()
            self._apply(stop("magnet"))

    def magnet_is_on(self) -> bool:
        with self._lock:
            return self._magnet_energized()

    def _stop_motion(self) -> None:
        """Force every terminal off except the magnet's, which stays as it is.

        Used by abort() and a fault. A lifted weight is not dropped by Stop All
        or a fault; only magnet_off() (or the pick save) de-energizes the
        magnet. Lock held.
        """
        keep = ACTUATORS["magnet"]["extend"]
        bits = tuple(None if channel == keep else 0 for channel in OUTPUTS)
        self._apply(Actuation("stop", (), None, bits))

    def _magnet_energized(self) -> bool:
        return bool(self._image[OUTPUTS.index(ACTUATORS["magnet"]["extend"])])

    def _magnet_manual_ok(self) -> None:
        """Raise RuntimeError if a sequence or the pick step owns the magnet. Lock held."""
        if self._mode == "sequence" or self._pick_stage != "idle":
            raise RuntimeError("a sequence or the pick step is running; use its own controls")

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
            if self._pick_stage == "idle" and self._magnet_energized():
                # A sequence ends by clearing every output, which would drop
                # the weight. Turn the magnet off on purpose first.
                raise RuntimeError("the magnet is on; turn it off before starting a sequence")
            self._check_zero(request.sequence)
            self._check_refs(sequence)
            ticks = self._io.encoder_ticks()
            self._sequencer.load(sequence, request.cycles, request.gap_s)
            phase = self._sequencer.start(encoder_ticks=ticks)
            self._mode = "sequence"
            self._hold = None
            self._step = None
            self._active_sequence = request.sequence
            if request.sequence == "drop_pick_approach":
                self._pick_stage = "lowering"
            elif request.sequence == "drop_return_home":
                self._pick_stage = "returning"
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
                    self._sequence_finished()
                return
            hold = self._hold
            if self._mode != "manual" or hold is None:
                return
            step = self._step
            if step is not None and wrong_way(step["target"], step["start"], encoder_ticks):
                self._trip(ENCODER_DIRECTION)
                return
            step_done = step is not None and _reached(
                step["target"], step["start"], encoder_ticks
            )
            timed_out = (
                hold.duration_s is not None
                and self._hold_started is not None
                and now - self._hold_started >= hold.duration_s
            )
            if not (step_done or timed_out):
                return
            cleared = tuple(0 if value is not None else None for value in hold.bits)
            self._apply(Actuation("stop", hold.actuators, None, cleared))
            self._hold = None
            self._hold_started = None
            self._step = None
            self._mode = "idle"

    def _sequence_finished(self) -> None:
        """A sequence ended without a fault. Called with the lock held.

        Homing zeroes the encoder and sets zero_pos_flag. The pick approach
        leaves the pick step ready for jogs. The return home ends the pick
        step.
        """
        name, self._active_sequence = self._active_sequence, None
        if name in _SETUP_SEQUENCES:
            self._sequencer.uncount()
        if name == "drop_actuator_homing":
            self._io.encoder_zero()
            self._refs.clear()  # saved ticks mean nothing after a zero
            self._zero_pos_flag = True
            self._drop_pos_confirmed = False  # drop position is set again after a home
        elif name == "drop_pick_approach":
            self._pick_stage = "ready"
            self._pick_contact = self._io.encoder_ticks()  # the lowest a jog may go
        elif name == "drop_return_home":
            self._pick_stage = "idle"
            self._pick_contact = None

    def abort(self) -> None:
        """Stop everything now: end any running sequence and force outputs off.

        The magnet is the exception: if it is energized it stays energized, so
        Stop All does not drop a held weight. Turn it off with magnet_off().

        This is the way out of a sequence in progress. actuate() refuses a
        manual command during a sequence, and request_stop_loop() only lets
        the current cycle finish.
        """
        with self._lock:
            self._sequencer.abort()
            self._stop_motion()
            self._hold = None
            self._hold_started = None
            self._step = None
            self._active_sequence = None
            self._pick_stage = "idle"
            if self._mode != "fault":
                self._mode = "idle"

    def _check_zero(self, name: str) -> None:
        """Refuse a sequence that needs the drop actuator homed first.

        The guarded cycle raises the PDF's zero_pos_flag_false fault. The pick
        approach is only refused. Called with the lock held.
        """
        if name not in _NEEDS_ZERO or self._zero_pos_flag:
            return
        if name == "drop_cycle_guarded":
            self._trip(ZERO_POS_FLAG_FALSE)
            raise RuntimeError(self._fault_message())
        raise RuntimeError("home the drop actuator first (zero_pos_flag is FALSE)")

    @property
    def zero_pos_flag(self) -> bool:
        """True after homing finished, until a fault or a manual encoder zero."""
        return self._zero_pos_flag

    @property
    def pick_pos_flag(self) -> bool:
        """True while offset_start is saved."""
        return "offset_start" in self._refs

    @property
    def pick_stage(self) -> str:
        """idle, lowering, ready, or returning."""
        return self._pick_stage

    @property
    def drop_pos_confirmed(self) -> bool:
        """True once the operator confirmed the drop position (ACT2)."""
        return self._drop_pos_confirmed

    def confirm_drop_position(self) -> None:
        """The operator positioned ACT2 and confirms the drop position.

        ACT2 is moved outside this software, so this is the operator's word.
        It unlocks the pick position step. Confirming again invalidates a
        saved pick position (Drop Cycle Guarded.pdf: moving ACT2 invalidates
        pick_pos_flag), so pick position has to be set again.

        Raises RuntimeError if the drop actuator is not homed, a move is in
        progress, or a fault is active.
        """
        with self._lock:
            if self._faults.any():
                raise RuntimeError(self._fault_message())
            if not self._zero_pos_flag:
                raise RuntimeError("home the drop actuator first (zero_pos_flag is FALSE)")
            if self._mode == "sequence":
                raise RuntimeError("wait for the current move to finish")
            if self._pick_stage != "idle":
                raise RuntimeError("finish or cancel the pick position step first")
            self._refs.pop("offset_start", None)
            self._drop_pos_confirmed = True

    def pick_start(self) -> None:
        """Start the pick position step: lower to the plate and energize the magnet."""
        with self._lock:
            if self._zero_pos_flag and not self._drop_pos_confirmed:
                raise RuntimeError("set the drop position first (confirm_drop)")
        self.start_loop(run_loop(1, "drop_pick_approach"))

    def _pick_ready(self) -> None:
        """Raise RuntimeError unless the pick step can jog or save. Lock held."""
        if self._faults.any():
            raise RuntimeError(self._fault_message())
        if self._pick_stage == "lowering":
            raise RuntimeError("still lowering to the plate (SW1 has not closed yet)")
        if self._pick_stage != "ready":
            raise RuntimeError("no pick position in progress; start pick_pos first")
        if self._mode != "idle":
            raise RuntimeError("wait for the current move to finish")

    def pick_jog(self, step_in: float = PICK_JOG_IN) -> None:
        """Jog the drop actuator step_in inches (measured by the encoder).

        Positive retracts (takes slack out). Negative extends again, to undo an
        overshoot, but never below the plate: the jog is cut short at the
        position where SW1 closed, so a down jog cannot push the plate or
        compress the spring.

        Starts the move and returns. tick() stops it at the target, or after
        PICK_JOG_TIMEOUT_S if the encoder does not get there.
        """
        if step_in == 0:
            raise ValueError("step cannot be zero")
        with self._lock:
            self._pick_ready()
            if step_in > 0:
                self._start_step(-step_in, PICK_JOG_TIMEOUT_S)
                return
            cal = load_encoder_cal()
            if not cal.calibrated:
                raise RuntimeError("encoder is not calibrated; run 'enc cal' first")
            room = 0
            if self._pick_contact is not None:
                room = self._pick_contact - self._io.encoder_ticks()
            if room <= PICK_CONTACT_TOLERANCE_TICKS:
                raise RuntimeError("already at the plate; cannot jog down any further")
            want = inches_to_ticks(-step_in, cal)  # ticks this jog would extend
            down_in = -step_in if want <= room else -step_in * room / want
            self._start_step(down_in, PICK_JOG_TIMEOUT_S)

    def move_by(self, inches: float, timeout_s: float = 15.0) -> None:
        """Move the drop actuator `inches` by the encoder: + extends, - retracts.

        Starts the move and returns. tick() stops it at the target, after
        timeout_s, on a fault, or on abort(). Outside the pick step, so you
        can check the encoder scale against a tape before running a cycle.
        """
        if inches == 0:
            raise ValueError("distance cannot be zero")
        with self._lock:
            if self._faults.any():
                raise RuntimeError(self._fault_message())
            if self._mode != "idle" or self._pick_stage != "idle":
                raise RuntimeError("wait for the current move to finish")
            self._start_step(inches, timeout_s)

    def _start_step(self, inches: float, timeout_s: float) -> None:
        """Start a move that ends when the encoder has moved `inches` (+ extend). Lock held."""
        cal = load_encoder_cal()
        if not cal.calibrated:
            raise RuntimeError("encoder is not calibrated; run 'enc cal' first")
        ticks = self._io.encoder_ticks()
        target = ticks + inches_to_ticks(inches, cal)
        call = (extend if inches > 0 else retract)("drop", duration_s=timeout_s)
        self._mode = "manual"
        self._hold = call
        self._hold_started = time.monotonic()
        self._step = {"start": ticks, "target": target}
        self._apply(call)

    def pick_save(self) -> int:
        """No slack: save offset_start, turn the magnet off, return home.

        Returns the saved position in ticks. The return home runs as a
        sequence (drop_return_home), so this returns at once.
        """
        with self._lock:
            self._pick_ready()
            ticks = self._io.encoder_ticks()
            self._refs["offset_start"] = ticks
            self._apply(stop())
        self.start_loop(run_loop(1, "drop_return_home"))
        return ticks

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
        """Raise a fault, force every output off but the magnet, and block new motion.

        Called with the lock held. The mode becomes "fault" until
        reset_faults() clears it.
        """
        self._faults.raise_fault(code)
        self._stop_motion()
        self._hold = None
        self._hold_started = None
        self._step = None
        self._active_sequence = None
        self._pick_stage = "idle"
        if FAULT_INVALIDATES_CALIBRATION:
            self._zero_pos_flag = False
            self._drop_pos_confirmed = False
            self._refs.clear()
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
            self._zero_pos_flag = False  # only finishing the homing sequence sets it
            self._drop_pos_confirmed = False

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
                "t": time.monotonic(),
                "mode": self._mode,
                "image": list(self._image),
                "outputs": self._outputs(),
                "inputs": with_input_aliases(self._io.inputs()),
                "faults": [f.as_dict() for f in self._faults.active()],
                "zero_pos_flag": self._zero_pos_flag,
                "drop_pos_confirmed": self._drop_pos_confirmed,
                "pick_pos_flag": "offset_start" in self._refs,
                "pick_stage": self._pick_stage,
                "offset_start": self._refs.get("offset_start"),
                "encoder": dbg,
                "sequence": self._sequencer.state(time.monotonic()),
            }

    def _outputs(self) -> dict:
        """What each actuator is doing: extend, retract, off (magnet: on, off)."""
        result = {}
        for name, spec in ACTUATORS.items():
            ext = self._image[OUTPUTS.index(spec["extend"])]
            ret = self._image[OUTPUTS.index(spec["retract"])] if spec["retract"] else 0
            if spec["retract"] is None:
                result[name] = "on" if ext else "off"
            else:
                result[name] = "extend" if ext else ("retract" if ret else "off")
        return result


def _reached(target: int, start: int, current: int) -> bool:
    """True once current has reached target, travelling from start."""
    if target >= start:
        return current >= target
    return current <= target
