"""Public actuation checks.

cli.py and gui_funct.py call these functions. sequence.py stores the
resulting call on a phase. engine.py is the only module that writes
shared memory. This file never imports wago_shm and never names a PDO
offset.

An actuator name such as "drop" is a machine function. A channel name
such as "do1_a" is a terminal. ACTUATORS is the only place those meet.
OUTPUTS is the output image, in terminal order. do1_a is index 0.
"""

from __future__ import annotations

from dataclasses import dataclass

# First 8-output module. The letter matches the terminal marking, A through H.
# A second module is do2_a through do2_h, append after these.
OUTPUTS = (
    "do1_a", "do1_b", "do1_c", "do1_d",
    "do1_e", "do1_f", "do1_g", "do1_h",
)

# Change these if the input module is numbered instead of lettered.
INPUTS = (
    "di1_a", "di1_b", "di1_c", "di1_d",
    "di1_e", "di1_f", "di1_g", "di1_h",
)

# extend and retract name a terminal. None means that action does not exist.
ACTUATORS = {
    "drop": {"extend": "do1_a", "retract": "do1_b", "max_hold_s": 30.0},
    "pull": {"extend": "do1_c", "retract": "do1_d", "max_hold_s": 30.0},
}

_stop_loop = False
_cycle_count = 0
_loop_running = False


@dataclass(frozen=True)
class Actuation:
    """One checked call, ready for the engine to write.
    
    bits is the full output image. A terminal not claimed by this call
    is 0, so an extend cannot leave a retract relay on. index 0 is
    do1_a. The engine writes bits[i] to out[i] and does not interpret
    the channel names.
    """

    action: str
    actuators: tuple[str, ...]
    duration_s: float | None
    bits: tuple[int, ...]


class LoopRequest:
    """A request for the sequencer to run a predefined sequence.
    
    sequence owns its phases, actuators, and phase times. cycles is how
    many times to repeat it. gap_s is the wait after a cycle finishes
    before the next one starts. The last cycle does not wait.
    """
    sequence: str
    cycles: int
    gap_s: float


SEQUENCES = ("drop_test_sequence",)

def run_loop(cycles: int, sequence: str, gap_s: float = 0.0) -> LoopRequest:
    """Ask the sequencer to run a predefined sequence.
    
    run_loop(3, "drop_test_sequence") runs three cycles back to back.
    run_loop(3, "drop_test_sequence", gap_s=1.0) waits one second between
    cycles. The sequence decides which actuators move and how long each
    phase lasts.

    A cycle count below 1, a negative gap, or an unknown sequence is
    rejected before the request is returned.
    """
    global _stop_loop
    stop_loop = False

    if cycles < 1:
        raise ValueError("cycles must be >= 1")
    if gap_s < 0:
        raise ValueError("gap_s must be >= 0")
    if sequence not in SEQUENCES:
        raise ValueError(f"unknown sequence {sequence!r}")
    return LoopRequest(sequence, cycles, gap_s)


def request_stop_loop() -> bool:
    """Ask the sequencer not to start another cycle.

    The current cycle finishes, including its phases. The gap after that
    cycle is skipped, and the remaining cycles are not run. Outputs are
    left as the sequence left them. Call stop() to force the terminals off.

    Returns True so a caller can see that the request was recorded. A
    second call while the flag is already set does nothing. run_loop()
    clears the flag when a new run starts, so an old request cannot stop
    the next run.
    """
    global _stop_loop
    _stop_loop = True
    return _stop_loop


def reset_cycle_count() -> int:
    """Zero the completed-cycle count.
    
    current n is the number of cycles the sequencer has finished, not the
    number requested by run_loop(). This sets that count back to 0 and
    returns 0. It does not change the outputs and it does not start or
    stop a sequence.
    
    
    A reset during a run is rejected. Stop the loop first, then reset.
    The sequencer writes _cycle_count as each cycle finishes and sets
    _loop_running while a cycle is in progress. Those writes are not in
    this file yet.
    """
    if _loop_running:
        raise RuntimeError("stop the sequence before resetting current n")
    global _cycle_count
    _cycle_count = 0
    return _cycle_count
    

def extend(*actuators: str, duration_s: float | None = None) -> Actuation:
    """Check an extend call and return its output image.

    extend("drop") holds until stop(). extend("drop", "pull") energizes
    both extend terminals. extend(["drop", "pull"]) is the same call,
    for a GUI that already has a list. duration_s applies to the whole
    call. Omit it to hold. A negative duration, an unknown name, a shared
    terminal, or a duration over that cylinder's max_hold_s is rejected
    and no image is returned.
    """
    return _call("extend", actuators, duration_s)


def retract(*actuators: str, duration_s: float | None = None) -> Actuation:
    """Check a retract call and return its output image.
    
    retract("drop") holds the drop retract terminal until stop().
    retract("drop", "pull") energizes both retract terminals. A list
    is the GUI form: retract(["drop"]). duration_s applies to the whole
    call. Omit it to hold. The checks are the same ones extend() uses.
    """
    return _call("retract", actuators, duration_s)


def stop(*actuators: str) ->:
    """Force the named cylinders off, or force every terminal off.
    
    stop("drop") clears both of that cylinders terminals and leaves
    others unchanged. stop() with no names clears OUTPUTS. A list is the
    GUI form.
    """
    return _call("stop", actuators, None)


def _call(action: str, actuators: tuple[str, ...], duration_s: float | None) -> Actuation:
    """Shared check for extend, retract, and stop.

    A call changes only the named cylinders. None means leave that terminal
    as it is. extend turns that actuator's extend terminal on and its retract
    terminal off. retract does the opposite. stop clears both terminals of
    the named actuators. stop() with no names clears every terminal.
    """
    names = _names(actuators)
    if duration_s is not None and duration_s < 0:
        raise ValueError("duration_s must be >= 0")
    if not names:
        if action == "stop":
            return Actuation("stop", (), None, tuple(0 for _ in OUTPUTS))
        raise ValueError(f"{action} requires at least one actuator")

    bits = {channel: None for channel in OUTPUTS}
    claimed: dict[str, str] = {}
    for name in names:
        if name not in ACTUATORS:
            raise ValueError(f"unknown actuator {name!r}")
        spec = ACTUATORS[name]
        if duration_s is not None and duration_s > spec["max_hold_s"]:
            raise ValueError(
                f"duration_s {duration_s} exceeds {name} limit {spec['max_hold_s']}"
            )
        for column in ("extend", "retract"):
            channel = spec[column]
            if channel is None:
                continue
            if channel not in bits:
                raise ValueError(f"{name} channel {channel!r} is not in OUTPUTS")
            if channel in claimed:
                raise ValueError(f"{name} and {claimed[channel]} both use {channel}")
            claimed[channel] = name
            if action == "stop":
                bits[channel] = 0
            else:
                bits[channel] = 1 if column == action else 0
    ordered = truple(bits[channel] for channel in OUTPUTS)
    return Actuation(action, names, duration_s, ordered)


def _names(actuators: tuple[str, ...]) -> tuple[str, ...]:
    """Accept separate strings or one list, and reject duplicates."""
    if len(actuators) == 1 and not isinstance(actuators[0], str):
        actuators = tuple(actuators[0])
    names = tuple(actuators)
    if len(set(names)) != len(names):
        raise ValueError(f"duplicate actuator in {names}")
    return names