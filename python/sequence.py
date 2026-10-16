"""Predefined sequences.

A sequence decides which actuators move, in which order, and for how long.
It does not repeat itself. run_loop() supplies the cycle count and the gap
between cycles.
"""

from __future__ import annotations

from dataclasses import dataclass

from funct import Actuation, extend, retract, stop

# Phase times for this sequence. Change these here, not in run_loop().
EXTEND_S = 1.0
OFF_DELAY_S = 0.5
RETRACT_S = 1.0


@dataclass(frozen=True)
class Phase:
    """One checked call and the condition that ends it.
    
    call is an Actuation from funct.py. None in its bits means leave that
    terminal alone. until_s ends the phase after that many seconds. This
    is the condition used while there's no position sensors.
    
    until_input ends the phase when that input equals until_value.
    The input names are funct.INPUTS, such as "di1_a". until_s is then the
    timeout, so a missed sensor cannot hold the actuator on. A phase uses
    one condition: time now, an input later. The sequencer is what waits.
    """

    phase_id: str
    name: str
    call: Actuation
    until_s: float
    until_input: str | None = None
    until_value: int = 1


@dataclass(frozen=True)
class Sequence:
    """An ordered list of phases."""

    name: str
    phases: tuple[Phase, ...]


def drop_test_sequence() -> Sequence:
    """Build the drop test: extend, off, retract.
    
    This sequence moves "drop".
    Phase 1.a extends drop for EXTEND_S. Phase 1.b clears both drop
    terminals for OFF_DELAY_S. Phase 1.c retracts drop for RETRACT_S.
    
    until_input is None on every phase. When a position sensor is wired
    the extend phase can name that input and keep until_s as the timout.
    """
    actuator = "drop"
    extend_call = extend(actuator, duration_s=EXTEND_S)
    off_call = stop(actuator)
    retract_call = retract(actuator, duration_s=RETRACT_S)
    phases = (
        Phase("1.a", "extend", extend_call, EXTEND_S),
        Phase("1.b", "off_delay", off_call, OFF_DELAY_S),
        Phase("1.c", "retract", retract_call, RETRACT_S),
        Phase("1.b", "off_delay", off_call, OFF_DELAY_S),
    )
    return Sequence("drop_test_sequence", phases)


SEQUENCES = {
    "drop_test_sequence": drop_test_sequence,
}


def get_sequence(name: str) -> Sequence:
    """Builds the names sequence.
    
    get_sequence("drop_test_sequence") calls drop_test_sequence() and
    returns its phases. The name is the same string run_loop() puts on a
    LoopRequest. An unknown name fails here, before the sequencer starts.
    """
    try:
        build = SEQUENCES[name]
    except KeyError as exc:
        known = ",".join(sorted(SEQUENCES)) or "(none)"
        raise ValueError(f"unknown sequence {name!r}; known: {known}") from exc
    return build()