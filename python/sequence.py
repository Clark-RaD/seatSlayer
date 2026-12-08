"""Predefined sequences.

A sequence decides which actuators move, in which order, and for how long.
It does not repeat itself. run_loop() supplies the cycle count and the gap
between cycles.
"""

from __future__ import annotations

from dataclasses import dataclass

from faults import (
    MAGNET_PLATE_TIMEOUT,
    DROP_RETRACT_TIMEOUT,
    DROP_HOME_TIMEOUT,
    DROP_LIFT_OVERTRAVEL,
)
from funct import Actuation, extend, retract, stop

# Phase times for this sequence. Change these here, not in run_loop().
EXTEND_S = 1.0
OFF_DELAY_S = 1.0
RETRACT_S = 1.0
EXTEND_TIMEOUT_S = 30.0  # drop_cycle_guarded: SW1 must close within this
RETRACT_TIMEOUT_S = 15.0  # drop_cycle_guarded: the lift must finish within this
RELEASE_LIFT_IN = 1.5  # drop_cycle_guarded: lift this far above offset_start
DROP_DELAY_S = 5.0  # drop_cycle_guarded: hold at the drop height before releasing
HOME_TIMEOUT_S = 30.0  # drop_return_home: the home switch must close within this


@dataclass(frozen=True)
class Phase:
    """One checked call and the condition that ends it.
    
    call is an Actuation from funct.py. None in its bits means leave that
    terminal alone. until_s ends the phase after that many seconds. This
    is the condition used while there's no position sensors.
    
    until_input ends the phase when that input equals until_value.
    The input names are funct.INPUTS, such as "di1_a", or an alias from
    funct.INPUT_ALIASES, such as "home_switch". until_s is then the
    timeout, so a missed sensor cannot hold the actuator on.

    until_distance ends the phase when the calibrated 750-631 encoder
    reaches target position (or relative travel when distance_mode is
    "rel").

    fault_on_timeout is a fault code from faults.py. When set, reaching
    until_s without another end condition is a fault, not a normal finish.
    The sequencer stops and the engine raises the fault.

    until_ref names a saved position (the engine holds it, such as
    "offset_start" from the pick position step). The phase ends when the
    encoder reaches that position plus until_ref_offset_in inches. Positive
    is the extend direction, so a negative offset is toward the top. The
    engine will not start a sequence whose reference has not been saved.

    fault_on_input is (input name, value, fault code). If that input reaches
    that value during the phase, the sequence faults at once. It is a
    physical limit that does not depend on the encoder: the lift in
    drop_cycle_guarded faults if the home switch closes.

    until_ticks ends the phase when raw unwrapped 750-631 ticks reach
    target (or relative delta when distance_mode is "rel"), independent of
    calibration. until_s still acts as the hard safety timeout.
    """

    phase_id: str
    name: str
    call: Actuation
    until_s: float
    until_input: str | None = None
    until_value: int = 1
    until_distance: float | None = None
    until_ticks: int | None = None
    distance_mode: str = "abs"
    fault_on_timeout: str | None = None
    until_ref: str | None = None
    until_ref_offset_in: float = 0.0
    fault_on_input: tuple[str, int, str] | None = None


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


def drop_distance_sequence() -> Sequence:
    """Extend to target calibrated distance, pause, and retract to zero.

    Uses the 750-631 incremental encoder calibrated via funct.py.
    until_s acts as a safety timeout if the actuator stalls.
    """
    actuator = "drop"
    target_distance = 50.0
    home_distance = 0.0
    timeout_s = 15.0

    extend_call = extend(actuator, duration_s=timeout_s)
    off_call = stop(actuator)
    retract_call = retract(actuator, duration_s=timeout_s)

    phases = (
        Phase("1.a", "extend_to_target", extend_call,
              until_s=timeout_s, until_distance=target_distance, distance_mode="abs"),
        Phase("1.b", "off_delay", off_call, until_s=OFF_DELAY_S),
        Phase("1.c", "retract_to_home", retract_call,
              until_s=timeout_s, until_distance=home_distance, distance_mode="abs"),
        Phase("1.d", "stop", off_call, until_s=0),
    )
    return Sequence("drop_distance_sequence", phases)


def drop_actuator_homing() -> Sequence:
    """Retract drop until the home switch is seen, then clear.

    The caller (CLI or GUI) is responsible for the operator prompt. When the
    sequence finishes without a fault, the engine zeroes the encoder and sets
    zero_pos_flag. If the switch is not seen in HOME_TIMEOUT_S it faults.
    """
    actuator = "drop"
    retract_call = retract(actuator)
    phases = (
        Phase("1.a", "retract_to_home", retract_call,
              until_s=HOME_TIMEOUT_S,
              until_input="home_switch",
              until_value=1,
              fault_on_timeout=DROP_HOME_TIMEOUT),
        Phase("1.b", "clear", stop(actuator), until_s=0.1),
    )
    return Sequence("drop_actuator_homing", phases)


def drop_cycle_guarded() -> Sequence:
    """One guarded drop cycle (WORK IN PROGRESS, see Drop Cycle Guarded.pdf).

    1.a extends drop until the magnet plate switch (SW1) closes. If it
        has not closed in 30 s the sequence faults and every output is
        forced off. Nothing else ends this phase, so the magnet can never
        energize without SW1.
    1.b stops drop.
    1.c energizes the magnet and lets it settle. The magnet stays on
        because later phases do not name it.
    1.d retracts drop until the encoder is RELEASE_LIFT_IN above
        offset_start (the saved pick position). If it gets there late, past
        RETRACT_TIMEOUT_S, the sequence faults and every output is forced
        off, which also releases the magnet.
    1.e holds there for DROP_DELAY_S with the magnet still on.
    1.f clears everything, which drops the magnet and the weight.

    Needs offset_start (see pick_pos in the CLI) and a calibrated encoder.
    Not enforced yet: the zero flag, the offset_start +/- 10 % window at
    SW1, the SW1-open release check, and the global bounds monitor.
    """
    phases = (
        Phase("1.a", "extend_to_plate", extend("drop"),
              until_s=EXTEND_TIMEOUT_S,
              until_input="magnet_plate_switch", until_value=1,
              fault_on_timeout=MAGNET_PLATE_TIMEOUT),
        Phase("1.b", "stop_drop", stop("drop"), until_s=0.2),
        Phase("1.c", "energize_magnet", extend("magnet"), until_s=0.5),
                Phase("1.d", "retract_to_release", retract("drop"),
              until_s=RETRACT_TIMEOUT_S,
              until_ref="offset_start", until_ref_offset_in=-RELEASE_LIFT_IN,
              fault_on_timeout=DROP_RETRACT_TIMEOUT,
              fault_on_input=("home_switch", 1, DROP_LIFT_OVERTRAVEL)),
        Phase("1.e", "hold_at_drop_height", stop("drop"), until_s=DROP_DELAY_S),
        Phase("1.f", "release", stop(), until_s=0.1),
    )
    return Sequence("drop_cycle_guarded", phases)


def drop_pick_approach() -> Sequence:
    """Find the plate for the pick position step, and hold it with the magnet.

    1.a extends drop until the magnet plate switch (SW1) closes, with the
        same 30 s fault as drop_cycle_guarded.
    1.b stops drop.
    1.c energizes the magnet. It stays on after the sequence ends, so the
        operator can jog up and save offset_start (pick_pos in the CLI).
    """
    phases = (
        Phase("1.a", "extend_to_plate", extend("drop"),
              until_s=EXTEND_TIMEOUT_S,
              until_input="magnet_plate_switch", until_value=1,
              fault_on_timeout=MAGNET_PLATE_TIMEOUT),
        Phase("1.b", "stop_drop", stop("drop"), until_s=0.2),
        Phase("1.c", "energize_magnet", extend("magnet"), until_s=0.5),
    )
    return Sequence("drop_pick_approach", phases)


def drop_return_home() -> Sequence:
    """Turn everything off, then retract drop until the home switch closes.

    Runs at the end of the pick position step, so the drop actuator is up
    and out of the way before drop_cycle_guarded starts and extends to the
    plate. offset_start is not touched and the encoder is not zeroed.

    1.a clears every output, which de-energizes the magnet, and waits for
        it to release.
    1.b retracts drop until home_switch closes. If it has not closed in
        HOME_TIMEOUT_S the sequence faults and every output is forced off.
    1.c clears everything.
    """
    phases = (
        Phase("1.a", "magnet_off", stop(), until_s=0.3),
        Phase("1.b", "retract_to_home", retract("drop"),
              until_s=HOME_TIMEOUT_S,
              until_input="home_switch", until_value=1,
              fault_on_timeout=DROP_HOME_TIMEOUT),
        Phase("1.c", "clear", stop(), until_s=0.1),
    )
    return Sequence("drop_return_home", phases)


SEQUENCES = {
    "drop_test_sequence": drop_test_sequence,
    "drop_sensor_sequence": drop_sensor_sequence,
    "drop_distance_sequence": drop_distance_sequence,
    "drop_actuator_homing": drop_actuator_homing,
    "drop_cycle_guarded": drop_cycle_guarded,
    "drop_pick_approach": drop_pick_approach,
    "drop_return_home": drop_return_home,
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
