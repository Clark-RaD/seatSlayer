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
OFF_DELAY_S = 1.0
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
    until_position: int | None = None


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
        Phase("1.d", "stop", off_call, 0),
    )
    return Sequence("drop_test_sequence", phases)


def drop_sensor_sequence() -> Sequence:
    """Extend on the rising edge, retract on the next one, end on the fall.

    1.a extends drop until di1_a is 1.
    1.b holds the extend off and waits until di1_a is 0.
    1.c retracts drop until di1_a is 1 again.
    1.d clears both terminals and waits until di1_a is 0. The sequence ends.

    until_s on every phase is the timeout. A missed edge cannot hold the
    cylinder. Change the numbers at the top of this function, not in run_loop.
    """
    actuator = "drop"
    extend_s = 10.0
    wait_s = 30.0
    retract_s = 10.0
    extend_call = extend(actuator, duration_s=extend_s)
    off_call = stop(actuator)
    retract_call = retract(actuator, duration_s=retract_s)
    phases = (
        Phase("1.a", "extend", extend_call,
              until_s=extend_s, until_input="di1_a", until_value=1),
        Phase("1.b", "wait_low", off_call,
              until_s=wait_s, until_input="di1_a", until_value=0),
        Phase("1.c", "retract", retract_call,
              until_s=retract_s, until_input="di1_a", until_value=1),
        Phase("1.d", "wait_low", off_call,
              until_s=wait_s, until_input="di1_a", until_value=0),
    )
    return Sequence("drop_sensor_sequence", phases)

def drop_actuator_homing() -> Sequence:
    """Retract drop until the homing switch is seen, then clear.

    The caller (CLI or GUI) is responsible for the operator prompt
    and for recording the encoder value as zero after this sequence
    finishes. The hall module and the zero flag are not handled here.
    """
    actuator = "drop"
    retract_call = retract(actuator)
    phases = (
        Phase("1.a", "retract_to_home", retract_call,
              until_s=30.0,
              until_input="home_switch",
              until_value=1),
        Phase("1.b", "clear", stop(actuator), until_s=0.1),
    )
    return Sequence("drop_actuator_homing", phases)

def drop_cycle_guarded() -> Sequence:
    """One guarded drop cycle.

    1.a extends until bag_plate_switch is high or the encoder
        reaches a placeholder tick count.
    1.b energizes the magnet for a short fixed time.
    1.c retracts until home_switch is high.
    1.d clears everything.

    The real position window (offset_start ± 10 %) and the
    zero/pick flags are not enforced yet. This phase list is
    enough to exercise the new until_position path under the mock.
    """
    extend_call = extend("drop")
    magnet_on = extend("magnet", duration_s=1.0)
    retract_call = retract("drop")
    clear = stop()
    phases = (
        Phase("1.a", "extend_to_bag", extend_call,
              until_s=15.0,
              until_input="bag_plate_switch", until_value=1,
              until_position=2000),          # placeholder ticks
        Phase("1.b", "energize", magnet_on,
              until_s=1.0),
        Phase("1.c", "retract_home", retract_call,
              until_s=15.0,
              until_input="home_switch", until_value=1),
        Phase("1.d", "clear", clear,
              until_s=0.1),
    )
    return Sequence("drop_cycle_guarded", phases)


SEQUENCES = {
    "drop_test_sequence": drop_test_sequence,
    "drop_sensor_sequence": drop_sensor_sequence,
    "drop_actuator_homing": drop_actuator_homing,
    "drop_cycle_guarded": drop_cycle_guarded,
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