"""Index a sequence and report current phase.

The sequencer does not decide which actuators move. sequence.py did that.
It does not write shared memory. engine.py applies the current phase.
A phase ends on its own condition: time now, an input, raw ticks, or
calibrated encoder distance later.
"""


from __future__ import annotations

import time
from faults import ENCODER_DIRECTION
from funct import inches_to_ticks, load_encoder_cal, ticks_to_distance, wrong_way
from sequence import Phase, Sequence


class Sequencer:
    """Hold the phase index, the finished-cycle count, and the stop request.

    current_n is how many cycles have finished. stop_requested lets the
    current cycle finish and then refuses the next one. gap_s is the pause
    between cycles. The last cycle does not pause.
    """

    def __init__(self) -> None:
        self._sequence: Sequence | None = None
        self._index = 0
        self._current_n = 0
        self._cycles = 0
        self._gap_s = 0.0
        self._running = False
        self._stop_requested = False
        self._in_gap = False
        self._phase_started: float | None = None
        self._phase_start_ticks: int | None = None
        self._fault: str | None = None


    def load(self, sequence: Sequence, cycles: int, gap_s: float = 0.0) -> None:
        """Store a sequence. Do not start it.

        cycles is the count from run_loop(). gap_s is the wait between
        cycles. A load while a sequence is running is rejected, so a new
        request cannot replace the phase that is already in progress.
        current_n is left as it is. reset_cycle_count() is what zeros it.
        """
        if self._running:
            raise RuntimeError("cannot load while a sequence is running")
        if cycles < 1:
            raise ValueError("cycles must be >= 1")
        if gap_s < 0:
            raise ValueError("gap_s must be >= 0")
        self._sequence = sequence
        self._cycles = cycles
        self._gap_s = gap_s
        self._index = 0
        self._in_gap = False
        self._phase_started = None
        self._phase_start_ticks = None
        self._stop_requested = False
        self._fault = None


    def start(self, now: float | None = None, encoder_ticks: int = 0) -> Phase:
        """Begin at phase 0 of the loaded sequence.

        The returned phase is the one the engine should apply. now is the
        clock the phase will be timed against. Omit it to use time.monotonic().
        current_n is not cleared. A start with nothing loaded, or a start while
        already running, is rejected.

        A stop request from an earlier run is cleared here. request_stop_loop()
        during this run sets it again.
        """
        if self._sequence is None:
            raise RuntimeError("no sequence loaded")
        if self._running:
            raise RuntimeError("sequence is already running")
        self._running = True
        self._stop_requested = False
        self._in_gap = False
        self._index = 0
        self._phase_started = time.monotonic() if now is None else now
        self._phase_start_ticks = encoder_ticks
        phase = self._sequence.phases[self._index]
        return phase


    def tick(
        self,
        now: float | None = None,
        inputs: dict[str, int] | None = None,
        encoder_ticks: int | None = None,
        refs: dict[str, int] | None = None,
    ) -> Phase | None:
        """Advance the sequence if the current phase is done.

        Returns the phase the engine should apply. None means apply nothing
        new: the run is over, or the gap between cycles is still counting.
        During a gap the outputs stay as the last phase left them.

        A phase ends on until_input, until_ticks, or until_distance before
        falling back to the until_s timeout.
        """
        if not self._running or self._sequence is None:
            return None
        if now is None:
            now = time.monotonic()
        if self._phase_started is None:
            self._phase_started = now
        if self._phase_start_ticks is None and encoder_ticks is not None:
            self._phase_start_ticks = encoder_ticks

        if self._in_gap:
            if now - self._phase_started < self._gap_s:
                return None
            self._in_gap = False
            self._index = 0
            self._phase_started = now
            self._phase_start_ticks = encoder_ticks
            return self._sequence.phases[0]

        phase = self._sequence.phases[self._index]
        if not self._phase_done(phase, now, inputs or {}, encoder_ticks, refs or {}):
            return phase

        if self._fault is not None:
            # The phase timed out and its fault_on_timeout is set. Stop the
            # run. The engine collects the code with take_fault().
            self._running = False
            self._phase_started = None
            self._phase_start_ticks = None
            return None

        self._index += 1
        self._phase_started = now
        self._phase_start_ticks = encoder_ticks
        if self._index < len(self._sequence.phases):
            return self._sequence.phases[self._index]

        self._current_n += 1
        self._index = 0
        if self._stop_requested or self._current_n >= self._cycles:
            self._running = False
            self._phase_started = None
            self._phase_start_ticks = None
            return None
        if self._gap_s > 0:
            self._in_gap = True
            return None
        return self._sequence.phases[0]


    def _phase_done(
        self,
        phase: Phase,
        now: float,
        inputs: dict[str, int],
        encoder_ticks: int | None = None,
        refs: dict[str, int] | None = None,
    ) -> bool:
        """True when this phase's end condition is met.

        Input, raw tick, and calibrated distance checks come first so sensors
        finish the phase before the safety timeout.
        """
        if phase.fault_on_input is not None:
            name, value, code = phase.fault_on_input
            if inputs.get(name) == value:
                self._fault = code
                return True

        if phase.until_input is not None:
            if inputs.get(phase.until_input) == phase.until_value:
                return True

        if phase.until_ticks is not None and encoder_ticks is not None:
            start_ticks = self._phase_start_ticks if self._phase_start_ticks is not None else encoder_ticks
            if phase.distance_mode == "rel":
                if abs(encoder_ticks - start_ticks) >= abs(phase.until_ticks):
                    return True
            else:
                if phase.until_ticks >= start_ticks and encoder_ticks >= phase.until_ticks:
                    return True
                if phase.until_ticks < start_ticks and encoder_ticks <= phase.until_ticks:
                    return True

        if phase.until_distance is not None and encoder_ticks is not None:
            cal = load_encoder_cal()
            start_ticks = self._phase_start_ticks if self._phase_start_ticks is not None else encoder_ticks
            if phase.distance_mode == "rel":
                traveled = abs(ticks_to_distance(encoder_ticks - start_ticks, cal))
                if traveled >= abs(phase.until_distance):
                    return True
            else:
                start_dist = ticks_to_distance(start_ticks, cal)
                curr_dist = ticks_to_distance(encoder_ticks, cal)
                if phase.until_distance >= start_dist and curr_dist >= phase.until_distance:
                    return True
                if phase.until_distance < start_dist and curr_dist <= phase.until_distance:
                    return True

        if phase.until_ref is not None and encoder_ticks is not None:
            base = (refs or {}).get(phase.until_ref)
            if base is not None:
                target = base + inches_to_ticks(phase.until_ref_offset_in)
                start_ticks = self._phase_start_ticks if self._phase_start_ticks is not None else encoder_ticks
                if _reached(target, start_ticks, encoder_ticks):
                    return True
                if wrong_way(target, start_ticks, encoder_ticks):
                    self._fault = ENCODER_DIRECTION
                    return True

        started = self._phase_started if self._phase_started is not None else now
        if now - started >= phase.until_s:
            if phase.fault_on_timeout is not None:
                self._fault = phase.fault_on_timeout
            return True
        return False


    def abort(self) -> None:
        """End the run now, whatever phase it is in. The engine forces outputs off."""
        self._running = False
        self._in_gap = False
        self._phase_started = None
        self._phase_start_ticks = None
        self._fault = None


    def uncount(self) -> None:
        """Take back the cycle that just finished.

        Setup sequences (homing, the pick approach, the return home) are one
        phase list each, so each would count as a completed cycle and make a
        later run of drop_cycle_guarded stop early. The engine calls this
        when one of them finishes.
        """
        if self._current_n > 0:
            self._current_n -= 1


    def take_fault(self) -> str | None:
        """Return the fault code from a faulted run, once, then forget it."""
        code, self._fault = self._fault, None
        return code


    def request_stop(self) -> bool:
        """Do not start another cycle after the current one finishes.

        The current cycle runs through its remaining phases. The gap after
        this cycle is skipped, and the remaining cycles are not run. Outputs
        stay as the last phase left them. stop() in funct.py is what forces
        the terminals off.

        Returns True so the caller can see the request was recorded. A second
        call while the flag is already set does nothing. start() clears the
        flag, so an old request cannot stop the next run.
        """
        self._stop_requested = True
        return self._stop_requested


    def reset_count(self) -> int:
        """Zero the completed-cycle count.

        current n is how many cycles have finished, not how many run_loop()
        requested. This sets that count back to 0 and returns 0. It does not
        change the loaded sequence, the outputs, or the cycle request.

        A reset during a run is rejected. Stop the loop first, then reset.
        """
        if self._running:
            raise RuntimeError("stop the sequence before resetting current n")
        self._current_n = 0
        return self._current_n


    def state(self, now: float | None = None) -> dict:
        """Return the current phase, count, and remaining time.

        This does not advance the sequence. now defaults to time.monotonic()
        and is only used to compute remaining seconds. During the gap between
        cycles, phase_id is None and in_gap is True. After the run finishes,
        running is False and current_n is the number of cycles that finished.
        """
        if now is None:
            now = time.monotonic()
        phase = None
        remaining = 0.0
        if self._sequence is not None and self._running and not self._in_gap:
            if 0 <= self._index < len(self._sequence.phases):
                phase = self._sequence.phases[self._index]
                started = self._phase_started if self._phase_started is not None else now
                remaining = max(0.0, phase.until_s - (now - started))
        elif self._in_gap:
                started = self._phase_started if self._phase_started is not None else now
                remaining = max(0.0, self._gap_s - (now - started))
        return {
            "sequence": None if self._sequence is None else self._sequence.name,
            "running": self._running,
            "in_gap": self._in_gap,
            "stop_requested": self._stop_requested,
            "phase_id": None if phase is None else phase.phase_id,
            "phase_name": None if phase is None else phase.name,
            "until_input": None if phase is None else phase.until_input,
            "until_ticks": None if phase is None else phase.until_ticks,
            "until_distance": None if phase is None else phase.until_distance,
            "remaining_s": round(remaining, 3),
            "current_n": self._current_n,
            "cycles": self._cycles,
        }


def _reached(target: int, start: int, current: int) -> bool:
    """True once current has reached target, travelling from start.

    Works in either encoder direction: if the target is above the start,
    the move ends when current is at or above it, and the reverse.
    """
    if target >= start:
        return current >= target
    return current <= target
