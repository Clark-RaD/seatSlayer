"""Operator console. One typed line becomes one call.

extend, retract, stop, and run_loop come from funct.py. The engine writes
the result. This file does not name a terminal and does not build a phase.
"""

from __future__ import annotations

import time
from debug import LiveDebug
from engine import Engine, PICK_JOG_IN
from sequence import RELEASE_LIFT_IN
from funct import (
    calibrate_from_points,
    calibrate_from_samples,
    inches_to_ticks,
    inches_to_units,
    save_encoder_cal,
    extend,
    load_encoder_cal,
    retract,
    run_loop,
    stop,
    ticks_to_distance,
    with_input_aliases,
)


class Cli:
    """Read lines and call the public functions."""

    def __init__(self, engine: Engine, debug: LiveDebug | None = None) -> None:
        self.engine = engine
        self._cal_samples: list[tuple[float, int]] = []
        self._cal_unit = "mm"
        self._cal_moved: int | None = None
        self.debug = debug  # shared with the GUI when main.py passes one

    def repl(self) -> None:
        """Read until quit, EOF, or Ctrl-C."""
        print("SeatSlayer  (type help for commands)")
        while True:
            try:
                line = input("seat> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if line and self.handle(line):
                return

    def _print_help(self) -> None:
        """Print every command the REPL accepts."""
        print("extend_by <inches> | retract_by <inches>   (drop actuator, measured by the encoder)")
        print("extend <actuator> [seconds]")
        print("retract <actuator> [seconds]")
        print("stop [actuator]")
        print("magnet on | magnet off   (holds until turned off; no timeout)")
        print("run <cycles> <sequence> [gap]")
        print("stop_loop")
        print("reset")
        print("status")
        print("inputs")
        print("faults | faults reset | faults log [count]")
        print("enc status | enc zero | enc watch [seconds] | enc move <actuator> <target_ticks> [timeout_s] | enc cal <distance> [unit] | enc cal start|point|fit|show|clear|info|verify|adjust")
        print("home_drop | confirm_drop   (home, position ACT2, confirm_drop, then pick_pos)")
        print("pick_pos | pick_jog [inches] (negative = down) | pick_save | pick_abort")
        print("debug | debug on | debug off | debug watch [seconds] | debug log [count]")
        print("abort   (stop everything now, even in a sequence; an energized magnet stays on)")
        print("set_input <name> <0|1>   (mock only)")
        print("help")
        print("quit")

    def handle(self, line: str) -> bool:
        """Run one command. Return True if the console should exit."""
        parts = line.split()
        cmd, args = parts[0], parts[1:]
        try:
            if cmd == "quit":
                return True
            if cmd == "extend":
                self.engine.actuate(extend(*_names(args), duration_s=_seconds(args)))
            elif cmd == "retract":
                self.engine.actuate(retract(*_names(args), duration_s=_seconds(args)))
            elif cmd == "stop":
                self.engine.actuate(stop(*args))
            elif cmd == "run":
                gap = float(args[2]) if len(args) > 2 else 0.0
                request = run_loop(int(args[0]), args[1], gap_s=gap)
                self.engine.start_loop(request)
            elif cmd == "home_drop":
                answer = input(
                    "Ready to zero? Caution: drop actuator will raise the plate. (Y/N) "
                ).strip().lower()
                if answer != "y":
                    print("homing cancelled")
                    return False
                self.engine.start_loop(run_loop(1, "drop_actuator_homing"))
                print("homing started; when it finishes, position ACT2 and run confirm_drop")
            elif cmd in ("extend_by", "retract_by"):
                self._move_by(cmd, args)
            elif cmd == "confirm_drop":
                self.engine.confirm_drop_position()
                print("drop position confirmed; pick_pos is now allowed")
            elif cmd == "magnet":
                self._magnet(args)
            elif cmd == "stop_loop":
                self.engine.request_stop_loop()
            elif cmd == "reset":
                self.engine.reset_count()
            elif cmd == "status":
                print(self.engine.state())
            elif cmd == "enc":
                self._handle_enc(args)
            elif cmd in ("help", "?"):
                self._print_help()
            elif cmd == "pick_pos":
                self._pick_position()
            elif cmd == "pick_jog":
                self._pick_jog(args)
            elif cmd == "pick_save":
                self._pick_save()
            elif cmd in ("pick_abort", "abort"):
                self._pick_abort()
            elif cmd == "faults":
                self._handle_faults(args)
            elif cmd == "debug":
                self._handle_debug(args)
            elif cmd == "inputs":
                print(with_input_aliases(self.engine.shm.inputs()))
            elif cmd == "set_input":
                if len(args) != 2:
                    print("usage: set_input <name> <0|1>")
                    return False
                if not hasattr(self.engine.shm, "set_input"):
                    print("set_input is only available with --mock")
                    return False
                self.engine.shm.set_input(args[0], int(args[1]))
                print(f"{args[0]} = {int(args[1])}")
            else:
                print("unknown command")
        except (IndexError, TypeError, ValueError, RuntimeError) as exc:
            print(f"error: {exc}")
        return False

    def _pick_position(self) -> None:
        """Start the pick position step (Drop Cycle Guarded.pdf, Pick position lane).

        Lowers the drop actuator until SW1 closes, stops, and energizes the
        magnet. Returns at once, so status, set_input, faults and debug keep
        working while it lowers. The engine owns the step, so the GUI's
        pick buttons drive the same thing. Then:
          pick_jog [inches]  retract a small step (repeat until no slack);
                             a negative number jogs down to undo an overshoot
          pick_save          no slack: save offset_start, magnet off, drop returns home
          pick_abort         stop and leave offset_start as it was
        """
        answer = input(
            "Ready to calibrate pick position? Caution: drop actuator will "
            "lower to pick the plate. (Y/N) "
        ).strip().lower()
        if answer != "y":
            print("pick position cancelled")
            return
        self.engine.pick_start()
        print("lowering to the plate. Use status or debug to watch; when the magnet is on:")
        print("  pick_jog [inches] (negative = down) | pick_save | pick_abort   (abort = stop everything now)")

    def _magnet(self, args: list[str]) -> None:
        if len(args) != 1 or args[0] not in ("on", "off"):
            print("usage: magnet on | magnet off")
        elif args[0] == "on":
            self.engine.magnet_on()
            print("magnet ON. It stays on until 'magnet off' (abort and faults leave it on).")
        else:
            answer = input("De-energize the magnet? A held weight will drop. (Y/N) ").strip().lower()
            if answer != "y":
                print("magnet left as it is")
                return
            self.engine.magnet_off()
            print("magnet OFF")

    def _pick_jog(self, args: list[str]) -> None:
        step = float(args[0]) if args else PICK_JOG_IN
        self.engine.pick_jog(step)
        print(f"jogging {'up' if step > 0 else 'down'} {abs(step):g} in")

    def _pick_save(self) -> None:
        ticks = self.engine.pick_save()
        cal = load_encoder_cal()
        dist = ticks_to_distance(ticks, cal)
        print(f"offset_start saved: {ticks} ticks ({dist:.2f} {cal.unit}). Magnet off.")
        print("returning the drop actuator to home. Use status or debug to watch.")

    def _pick_abort(self) -> None:
        was = self.engine.pick_stage
        self.engine.abort()
        print("pick position aborted, offset_start not changed" if was != "idle" else "stopped")

    def _live(self) -> LiveDebug:
        """The shared LiveDebug, or one of our own if main.py did not pass one."""
        if self.debug is None:
            self.debug = LiveDebug(self.engine)
        self.debug.start()  # does nothing if it is already running
        return self.debug

    def _print_event(self, event) -> None:
        print(event.line())

    def _handle_debug(self, args: list[str]) -> None:
        """debug | debug on | debug off | debug watch [seconds] | debug log [count]"""
        live = self._live()
        sub = args[0] if args else "show"
        if sub == "show":
            print(live.format_snapshot())
        elif sub == "on":
            live.subscribe(self._print_event)
            print("live debug on: events print as they happen (debug off to stop)")
        elif sub == "off":
            live.unsubscribe(self._print_event)
            print("live debug off")
        elif sub == "watch":
            duration = float(args[1]) if len(args) > 1 else 10.0
            end_time = time.monotonic() + duration
            print(f"watching for {duration:.0f}s (Ctrl-C to stop)...")
            try:
                while time.monotonic() < end_time:
                    print(live.format_line())
                    time.sleep(0.25)
            except KeyboardInterrupt:
                print()
        elif sub == "log":
            count = int(args[1]) if len(args) > 1 else 20
            events = live.recent(count)
            if not events:
                print("no events yet")
            for event in events:
                print(event.line())
        else:
            raise ValueError("usage: debug | debug on | debug off | debug watch [seconds] | debug log [count]")

    def _handle_faults(self, args: list[str]) -> None:
        """Show active faults, clear them, or show the fault log."""
        faults = self.engine.faults
        if not args:
            active = faults.active()
            if not active:
                print("no active faults")
            for fault in active:
                print(f"FAULT {fault.code}: {fault.message} (since {fault.as_dict()['raised_at']})")
        elif args[0] == "reset":
            cleared = self.engine.reset_faults()
            if not cleared:
                print("no active faults to reset")
            for fault in cleared:
                print(f"cleared {fault.code}")
        elif args[0] == "log":
            count = int(args[1]) if len(args) > 1 else 20
            entries = faults.history(count)
            if not entries:
                print("fault log is empty")
            for entry in entries:
                print(f"{entry['time']}  {entry['event']:7s} {entry['code']}")
        else:
            raise ValueError("usage: faults | faults reset | faults log [count]")

    def _handle_enc(self, args: list[str]) -> None:
        """Handle 750-631 encoder diagnostics, raw tick moves, and calibration."""
        if not args or args[0] == "status":
            self._print_enc_status()
            return

        sub = args[0]
        shm = self._get_shm()

        if sub == "zero":
            had_pick = getattr(self.engine, "offset_start", None) is not None
            if hasattr(self.engine, "encoder_zero"):
                self.engine.encoder_zero()
            else:
                shm.encoder_zero()
                time.sleep(0.01)
                shm.encoder_clear_ctrl()
            print("encoder zeroed (ticks=0, distance=0.0)")
            print("zero_pos_flag cleared; run home_drop to set it")
            if had_pick:
                print("offset_start cleared; run pick_pos again")

        elif sub == "watch":
            duration = float(args[1]) if len(args) > 1 else 5.0
            end_time = time.monotonic() + duration
            print(f"watching 750-631 for {duration:.1f}s (Ctrl-C to stop)...")
            try:
                while time.monotonic() < end_time:
                    self._print_enc_status()
                    time.sleep(0.25)
            except KeyboardInterrupt:
                print()

        elif sub == "move":
            if len(args) < 3:
                raise ValueError("usage: enc move <actuator> <target_ticks> [timeout_s]")
            actuator = args[1]
            target_ticks = int(args[2])
            timeout_s = float(args[3]) if len(args) > 3 else 15.0
            self._move_to_ticks(actuator, target_ticks, timeout_s)

        elif sub == "cal" and len(args) > 1 and args[1] in (
            "start", "point", "fit", "show", "clear", "info", "verify", "adjust"
        ):
            self._cal_points(args[1:], shm)

        elif sub == "cal":
            if len(args) < 2:
                raise ValueError("usage: enc cal <known_distance> [unit]")
            known_distance = float(args[1])
            unit = args[2] if len(args) > 2 else "mm"

            # Two points: nothing is zeroed, so zero_pos_flag and offset_start survive.
            input("1) Move actuator to start mark, then press Enter... ")
            start_ticks = shm.encoder_ticks()

            input(f"2) Move actuator by {known_distance} {unit}, then press Enter... ")
            end_ticks = shm.encoder_ticks()

            cal = calibrate_from_points(
                start_ticks=start_ticks,
                end_ticks=end_ticks,
                known_distance=known_distance,
                unit=unit,
            )
            print(
                f"calibrated: {cal.ticks_per_unit:.4f} ticks/{cal.unit} "
                f"(delta={end_ticks - start_ticks} ticks over {known_distance} {cal.unit})"
            )
        else:
            raise ValueError(
                "usage: enc status | enc zero | enc watch [s] | "
                "enc move <actuator> <target_ticks> [timeout_s] | enc cal <dist> [unit]"
            )

    def _cal_points(self, args: list[str], shm) -> None:
        """Multi-point encoder calibration: enc cal start | point | fit | show | clear.

        Jog the drop actuator (manual jog or the GUI), measure each stop
        against a tape or a mark, and enter the distance from the start mark.
        Distance is positive in the extend direction. Nothing is zeroed, so
        zero_pos_flag and offset_start are not touched. fit saves the scale.
        """
        sub = args[0]
        points = self._cal_samples
        if sub == "info":
            self._cal_info(shm)
        elif sub == "verify":
            self._cal_verify(args, shm)
        elif sub == "adjust":
            self._cal_adjust(args)
        elif sub == "start":
            self._cal_unit = args[1] if len(args) > 1 else load_encoder_cal().unit
            points.clear()
            points.append((0.0, shm.encoder_ticks()))
            print(f"start mark recorded at {points[0][1]} ticks; unit {self._cal_unit}")
            print("move the actuator, measure from the start mark, then: enc cal point <distance>")
        elif sub == "point":
            if not points:
                raise ValueError("run enc cal start first")
            if len(args) < 2:
                raise ValueError("usage: enc cal point <distance from start mark>")
            distance = float(args[1])
            ticks = shm.encoder_ticks()
            points.append((distance, ticks))
            delta = ticks - points[0][1]
            note = f", about {delta / distance:.4f} ticks/{self._cal_unit}" if distance else ""
            print(f"point {len(points) - 1}: {distance:g} {self._cal_unit} = {delta} ticks{note}")
        elif sub == "show":
            for i, (distance, ticks) in enumerate(points):
                print(f"  {i}: {distance:g} {self._cal_unit}  {ticks} ticks")
            if not points:
                print("no points; run enc cal start")
        elif sub == "clear":
            points.clear()
            print("calibration points cleared")
        elif sub == "fit":
            cal, residuals = calibrate_from_samples(points, self._cal_unit)
            travel = max(d for d, _ in points) - min(d for d, _ in points)
            worst = max(abs(r) for r in residuals)
            print(f"calibrated: {cal.ticks_per_unit:.4f} ticks/{cal.unit} from {len(points)} points")
            for i, ((distance, _), r) in enumerate(zip(points, residuals)):
                print(f"  point {i}: {distance:g} {cal.unit}, off the line by {r:+.3f} {cal.unit}")
            if worst > 0.02 * travel:
                print(
                    f"warning: worst point is {worst:.3f} {cal.unit} off ({100 * worst / travel:.1f}% of travel). "
                    "One scale does not fit; check the encoder coupling for slip, "
                    "or send me these points."
                )
            else:
                print("fit is linear within 2% of travel.")
            print(f"1.5 in is now {inches_to_ticks(1.5)} ticks. Check it on the machine with: enc cal verify 1.5")

    def _cal_info(self, shm) -> None:
        """Show what the saved scale means in ticks, and what the cycle will do with it."""
        cal = load_encoder_cal()
        now = shm.encoder_ticks()
        print(f"scale: {cal.ticks_per_unit:.4f} ticks/{cal.unit}  calibrated: {cal.calibrated}")
        print(f"1.0 in = {inches_to_ticks(1.0, cal)} ticks   1.5 in = {inches_to_ticks(1.5, cal)} ticks")
        print(f"encoder now: {now} ticks ({ticks_to_distance(now, cal):.3f} {cal.unit})")
        offset = self.engine.offset_start
        if offset is None:
            print("offset_start: not set")
        else:
            lift = inches_to_ticks(-RELEASE_LIFT_IN, cal)
            print(f"offset_start: {offset} ticks")
            print(f"cycle lift target: {offset + lift} ticks ({RELEASE_LIFT_IN} in above offset_start)")
        if cal.ticks_per_unit < 0:
            print("note: the scale is negative, so the encoder counts DOWN as the actuator extends")

    def _move_by(self, cmd: str, args: list[str]) -> None:
        """extend_by / retract_by <inches>: move the drop actuator by the encoder.

        Use it to check the encoder scale against a tape before a cycle: mark
        the plate, run it, measure. abort stops it. A fault stops it too.
        """
        if not args:
            raise ValueError(f"usage: {cmd} <inches>")
        inches = float(args[0])
        if inches <= 0:
            raise ValueError("distance must be greater than zero")
        signed = inches if cmd == "extend_by" else -inches
        cal = load_encoder_cal()
        shm = self._get_shm()
        planned = inches_to_ticks(signed, cal)
        print(f"{cmd} {inches:g} in = {planned:+d} ticks at {cal.ticks_per_unit:.4f} ticks/{cal.unit}")
        if signed > 0:
            answer = input("Caution: the drop actuator will extend. Keep clear. (Y/N) ").strip().lower()
            if answer != "y":
                print("cancelled")
                return
        start = shm.encoder_ticks()
        self.engine.move_by(signed)
        deadline = time.monotonic() + 16.0
        try:
            while self.engine.state()["mode"] == "manual" and time.monotonic() < deadline:
                time.sleep(0.05)
        except KeyboardInterrupt:
            self.engine.abort()  # Ctrl-C stops the move
            print("stopped")
        moved = shm.encoder_ticks() - start
        print(f"done: the encoder moved {moved:+d} ticks ({ticks_to_distance(moved, cal):+.3f} {cal.unit}), planned {planned:+d}")
        if self.engine.faults.any():
            print("a fault stopped it: " + ", ".join(f.code for f in self.engine.faults.active()))
        elif planned and moved * planned < 0:
            print("WRONG DIRECTION: the encoder counted the opposite way; see enc cal adjust")
        if cmd == "retract_by":
            self._cal_moved = moved
        print("measure the real travel with a tape; if it differs, retract_by then: enc cal adjust <measured inches>")

    def _cal_verify(self, args: list[str], shm) -> None:
        """Retract the drop actuator by the encoder and compare with a tape measure.

        enc cal verify [inches]   (default 1.5, the cycle's lift)
        Mark the plate (or measure from a fixed point) first. After the move,
        measure the real travel and run: enc cal adjust <measured inches>.
        """
        inches = float(args[1]) if len(args) > 1 else RELEASE_LIFT_IN
        cal = load_encoder_cal()
        expected = inches_to_ticks(-inches, cal)
        print(f"scale {cal.ticks_per_unit:.4f} ticks/{cal.unit}: {inches:g} in = {abs(expected)} ticks")
        input("Mark where the actuator is now, keep clear, then press Enter to retract it... ")
        start = shm.encoder_ticks()
        self.engine.move_by(-inches)
        deadline = time.monotonic() + 16.0
        while self.engine.state()["mode"] == "manual" and time.monotonic() < deadline:
            time.sleep(0.05)
        moved = shm.encoder_ticks() - start
        self._cal_moved = moved
        print(f"retracted: the encoder moved {moved} ticks (planned {expected})")
        if self.engine.faults.any():
            print("a fault stopped it: " + ", ".join(f.code for f in self.engine.faults.active()))
            print("the encoder is counting the wrong way for this scale. After faults reset, "
                  "measure the travel and run enc cal adjust <inches>")
        elif expected and moved * expected < 0:
            print("WRONG DIRECTION: the encoder counted the opposite way. enc cal adjust will fix the sign.")
        print("Now measure how far it really moved, then run: enc cal adjust <measured inches>")

    def _cal_adjust(self, args: list[str]) -> None:
        """Set the scale from the last verify move: enc cal adjust <measured inches>.

        The verify move was a retract, so the measured travel is toward the
        top. The sign of the scale follows from the real direction of the ticks.
        """
        if len(args) < 2:
            raise ValueError("usage: enc cal adjust <measured inches>")
        if self._cal_moved is None or self._cal_moved == 0:
            raise ValueError("run enc cal verify first (the encoder did not move)")
        measured = float(args[1])
        if measured <= 0:
            raise ValueError("measured travel must be greater than zero")
        cal = load_encoder_cal()
        measured_units = inches_to_units(measured, cal.unit)
        new = save_encoder_cal(self._cal_moved / -measured_units, cal.unit)
        print(f"scale set to {new.ticks_per_unit:.4f} ticks/{new.unit} "
              f"({self._cal_moved} ticks for {measured:g} in)")
        print(f"1.5 in is now {inches_to_ticks(1.5, new)} ticks. Run enc cal verify 1.5 to check.")

    def _move_to_ticks(self, actuator: str, target_ticks: int, timeout_s: float) -> None:
        """Jog actuator toward target_ticks and stop immediately upon arrival."""
        shm = self._get_shm()
        start_ticks = shm.encoder_ticks()
        delta = target_ticks - start_ticks
        if delta == 0:
            print(f"already at {target_ticks} ticks")
            return

        cal = load_encoder_cal()
        sign = -1 if (cal.calibrated and cal.ticks_per_unit < 0) else 1
        effective_delta = delta * sign

        if effective_delta > 0:
            call = extend(actuator, duration_s=timeout_s)
            direction = "extending"
        else:
            call = retract(actuator, duration_s=timeout_s)
            direction = "retracting"

        print(f"{direction} {actuator}: start={start_ticks} -> target={target_ticks} (timeout={timeout_s:.1f}s)...")
        self.engine.actuate(call)
        deadline = time.monotonic() + timeout_s
        last_print = 0.0
        reached = False

        try:
            while time.monotonic() < deadline:
                curr = shm.encoder_ticks()
                now = time.monotonic()
                if now - last_print >= 0.25:
                    print(f"  ticks={curr:8d} (remaining={target_ticks - curr:+d})")
                    last_print = now

                if delta > 0 and curr >= target_ticks:
                    reached = True
                    break
                if delta < 0 and curr <= target_ticks:
                    reached = True
                    break
                time.sleep(0.005)
        finally:
            self.engine.actuate(stop(actuator))

        final_ticks = shm.encoder_ticks()
        status_msg = "reached target" if reached else "TIMED OUT"
        print(f"{status_msg}: final_ticks={final_ticks} (moved {final_ticks - start_ticks:+d} ticks)")

    def _print_enc_status(self) -> None:
        shm = self._get_shm()
        dbg = shm.encoder_debug()
        cal = load_encoder_cal()
        dist = ticks_to_distance(dbg["total_ticks"], cal)
        cal_flag = "CAL" if cal.calibrated else "UNCAL"
        print(
            f"750-631 | raw={dbg['raw_count']:5d} | ticks={dbg['total_ticks']:8d} | "
            f"dist={dist:8.3f} {cal.unit} ({cal_flag}) | "
            f"status=0x{dbg['status_byte']:02X} | ctrl=0x{dbg['ctrl_byte']:02X}"
        )

    def _get_shm(self):
        shm = getattr(self.engine, "_shm", None) or getattr(self.engine, "shm", None)
        if shm is None:
            shm = getattr(self.engine, "_io", None)
        if shm is None:
            raise RuntimeError("shared memory handle not exposed on Engine")
        return shm


def _names(args: list[str]) -> list[str]:
    """Drop a trailing number. That number is the duration, not an actuator."""
    if args and _is_number(args[-1]):
        return args[:-1]
    return args


def _seconds(args: list[str]) -> float | None:
    if args and _is_number(args[-1]):
        return float(args[-1])
    return None


def _is_number(text: str) -> bool:
    try:
        float(text)
    except ValueError:
        return False
    return True
