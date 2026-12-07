"""Public actuation checks and encoder calibration helpers.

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
import json
from pathlib import Path

# First 8-output module. The letter matches the terminal marking, A through H.
# A second module is do2_a through do2_h, append after these.
OUTPUTS = (
    "do1_a", "do1_e", "do1_b", "do1_f",
    "do1_c", "do1_g", "do1_d", "do1_h",
)

# Change these if the input module is numbered instead of lettered.
INPUTS = (
    "di1_a", "di1_b", "di1_c", "di1_d",
    "di1_e", "di1_f", "di1_g", "di1_h",
)

# Friendly names for wired inputs. Sequences use these, so a sequence does
# not need to know which terminal a switch is on. See docs/wiring.txt.
#   430-1  magnet plate switch (SW1, bottom of magnet)  -> di1_a
#   430-2  drop actuator home switch                    -> di1_b
INPUT_ALIASES = {
    "magnet_plate_switch": "di1_a",
    "home_switch": "di1_b",
    # Names used on the python-refactor branch. Same terminals.
    "weight_bag_plate_switch": "di1_a",
    "drop_actuator_home_switch": "di1_b",
}

# extend and retract name a terminal. None means that action does not exist.
# max_hold_s None means no limit on a timed call (the magnet is held on).
ACTUATORS = {
    "drop": {"extend": "do1_a", "retract": "do1_b", "max_hold_s": 30.0},
    "magnet": {"extend": "do1_c", "retract": None, "max_hold_s": None},
}


def with_input_aliases(inputs: dict[str, int]) -> dict[str, int]:
    """Return inputs plus one key per alias, so until_input can use either."""
    merged = dict(inputs)
    for alias, terminal in INPUT_ALIASES.items():
        if terminal in inputs:
            merged[alias] = inputs[terminal]
    return merged


def resolve_input(name: str) -> str:
    """Map an alias to its terminal name. A terminal name passes through."""
    return INPUT_ALIASES.get(name, name)

CAL_PATH = Path(__file__).with_name("encoder_cal.json")


@dataclass(frozen=True)
class EncoderCalibration:
    """Empirical conversion between 750-631 quadrature ticks and distance."""

    unit: str = "mm"
    ticks_per_unit: float = 1.0
    calibrated: bool = False


def load_encoder_cal(path: Path = CAL_PATH) -> EncoderCalibration:
    """Load saved encoder calibration, or return an uncalibrated default."""
    if not path.exists():
        return EncoderCalibration()
    raw = json.loads(path.read_text(encoding="utf-8"))
    ticks_per_unit = float(raw.get("ticks_per_unit", 1.0))
    if ticks_per_unit == 0:
        ticks_per_unit = 1.0
    return EncoderCalibration(
        unit=str(raw.get("unit", "mm")),
        ticks_per_unit=ticks_per_unit,
        calibrated=bool(raw.get("calibrated", False)),
    )


def save_encoder_cal(
    ticks_per_unit: float,
    unit: str = "mm",
    path: Path = CAL_PATH,
) -> EncoderCalibration:
    """Persist empirical ticks-per-unit conversion factor to disk."""
    if ticks_per_unit == 0:
        raise ValueError("ticks_per_unit cannot be zero")
    if not unit or not unit.strip():
        raise ValueError("unit must be a non-empty string")
    cal = EncoderCalibration(
        unit=unit.strip(),
        ticks_per_unit=float(ticks_per_unit),
        calibrated=True,
    )
    payload = {
        "unit": cal.unit,
        "ticks_per_unit": cal.ticks_per_unit,
        "calibrated": cal.calibrated,
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return cal


def calibrate_from_points(
    start_ticks: int,
    end_ticks: int,
    known_distance: float,
    unit: str = "mm",
    path: Path = CAL_PATH,
) -> EncoderCalibration:
    """Compute ticks_per_unit from two measured points and save it.

    Sign is preserved so negative travel yields a negative scale if the
    encoder direction is inverted relative to actuator extension.
    """
    if known_distance == 0:
        raise ValueError("known_distance cannot be zero")
    delta_ticks = end_ticks - start_ticks
    if delta_ticks == 0:
        raise ValueError("no encoder movement detected between start and end")
    ticks_per_unit = delta_ticks / known_distance
    return save_encoder_cal(ticks_per_unit=ticks_per_unit, unit=unit, path=path)


def fit_ticks_per_unit(samples: list[tuple[float, int]]) -> tuple[float, list[float]]:
    """Least-squares ticks per unit from measured (distance, ticks) samples.

    Fits ticks = k * distance + b, so the starting tick count does not have
    to be zero. Returns k and one residual per sample, in distance units
    (how far each point is from the fitted line). Residuals that are small
    compared with the travel mean the encoder really is linear; large ones
    mean the ticks do not track the actuator with a single scale.
    """
    if len(samples) < 2:
        raise ValueError("need at least two points")
    n = len(samples)
    mean_d = sum(d for d, _ in samples) / n
    mean_t = sum(t for _, t in samples) / n
    spread = sum((d - mean_d) ** 2 for d, _ in samples)
    if spread == 0:
        raise ValueError("all points are at the same distance")
    k = sum((d - mean_d) * (t - mean_t) for d, t in samples) / spread
    if k == 0:
        raise ValueError("no encoder movement detected between the points")
    b = mean_t - k * mean_d
    return k, [(t - (k * d + b)) / k for d, t in samples]


def calibrate_from_samples(
    samples: list[tuple[float, int]],
    unit: str = "mm",
    path: Path = CAL_PATH,
) -> tuple[EncoderCalibration, list[float]]:
    """Fit samples with fit_ticks_per_unit, save the scale, return it and the residuals."""
    k, residuals = fit_ticks_per_unit(samples)
    return save_encoder_cal(ticks_per_unit=k, unit=unit, path=path), residuals


WRONG_WAY_MIN_TICKS = 100


def wrong_way(target: int, start: int, current: int) -> bool:
    """True if the encoder has moved well away from target, not toward it.

    A move toward target should make current approach it. If current has
    gone the other way by more than half the planned travel (and at least
    WRONG_WAY_MIN_TICKS), the encoder sign or the actuator direction is
    not what the calibration says, and the move must stop.
    """
    planned = target - start
    moved = current - start
    if planned == 0 or moved * planned >= 0:
        return False
    return abs(moved) > max(abs(planned) // 2, WRONG_WAY_MIN_TICKS)


def ticks_to_distance(ticks: int, cal: EncoderCalibration | None = None) -> float:
    """Convert unwrapped 750-631 ticks into calibrated distance units."""
    active = cal or load_encoder_cal()
    return ticks / active.ticks_per_unit


def distance_to_ticks(distance: float, cal: EncoderCalibration | None = None) -> int:
    """Convert calibrated distance units into unwrapped 750-631 ticks."""
    active = cal or load_encoder_cal()
    return round(distance * active.ticks_per_unit)


# Calibration units that inches can be converted into.
_UNITS_PER_INCH = {"in": 1.0, "inch": 1.0, "inches": 1.0, "mm": 25.4, "cm": 2.54}


def inches_to_units(inches: float, unit: str) -> float:
    """Convert inches into the encoder calibration unit (mm, cm or in)."""
    try:
        return inches * _UNITS_PER_INCH[unit.strip().lower()]
    except KeyError:
        raise ValueError(
            f"cannot convert inches to calibration unit {unit!r}; "
            "calibrate with mm, cm or in"
        ) from None


def inches_to_ticks(inches: float, cal: EncoderCalibration | None = None) -> int:
    """Signed encoder ticks for a move of this many inches (+ = extension)."""
    active = cal or load_encoder_cal()
    return distance_to_ticks(inches_to_units(inches, active.unit), active)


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


@dataclass(frozen=True)
class LoopRequest:
    """A request for the sequencer to run a predefined sequence.
    
    sequence owns its phases, actuators, and phase times. cycles is how
    many times to repeat it. gap_s is the wait after a cycle finishes
    before the next one starts. The last cycle does not wait.
    """
    sequence: str
    cycles: int
    gap_s: float


SEQUENCES = (
    "drop_test_sequence",
    "drop_sensor_sequence",
    "drop_distance_sequence",
    "drop_actuator_homing",
    "drop_cycle_guarded",
    "drop_pick_approach",
    "drop_return_home",
)


def run_loop(cycles: int, sequence: str, gap_s: float = 0.0) -> LoopRequest:
    """Ask the sequencer to run a predefined sequence.
    
    run_loop(3, "drop_test_sequence") runs three cycles back to back.
    run_loop(3, "drop_test_sequence", gap_s=1.0) waits one second between
    cycles. The sequence decides which actuators move and how long each
    phase lasts.

    A cycle count below 1, a negative gap, or an unknown sequence is
    rejected before the request is returned.
    """

    if cycles < 1:
        raise ValueError("cycles must be >= 1")
    if gap_s < 0:
        raise ValueError("gap_s must be >= 0")
    if sequence not in SEQUENCES:
        raise ValueError(f"unknown sequence {sequence!r}")
    return LoopRequest(sequence, cycles, gap_s)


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


def stop(*actuators: str) -> Actuation:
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
        limit = spec["max_hold_s"]
        if duration_s is not None and limit is not None and duration_s > limit:
            raise ValueError(
                f"duration_s {duration_s} exceeds {name} limit {limit}"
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
    ordered = tuple(bits[channel] for channel in OUTPUTS)
    return Actuation(action, names, duration_s, ordered)


def _names(actuators: tuple[str, ...]) -> tuple[str, ...]:
    """Accept separate strings or one list, and reject duplicates."""
    if len(actuators) == 1 and not isinstance(actuators[0], str):
        actuators = tuple(actuators[0])
    names = tuple(actuators)
    if len(set(names)) != len(names):
        raise ValueError(f"duplicate actuator in {names}")
    return names
