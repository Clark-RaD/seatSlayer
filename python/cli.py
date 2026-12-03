"""Operator console. One typed line becomes one call.

extend, retract, stop, and run_loop come from funct.py. The engine writes
the result. This file does not name a terminal and does not build a phase.
"""

from __future__ import annotations

import time
from engine import Engine
from funct import (
    calibrate_from_points,
    extend,
    load_encoder_cal,
    retract,
    run_loop,
    stop,
    ticks_to_distance,
    with_input_aliases,
)


# How long one pick position jog retracts the drop actuator, in seconds.
PICK_JOG_S = 0.2


class Cli:
    """Read lines and call the public functions."""

    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        self._pick_active = False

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
        print("extend <actuator> [seconds]")
        print("retract <actuator> [seconds]")
        print("stop [actuator]")
        print("run <cycles> <sequence> [gap]")
        print("stop_loop")
        print("reset")
        print("status")
        print("inputs")
        print("faults | faults reset | faults log [count]")
        print("enc status | enc zero | enc watch [seconds] | enc move <actuator> <target_ticks> [timeout_s] | enc cal <distance> [unit]")
        print("home_drop")
        print("pick_pos | pick_jog | pick_save | pick_abort")
        print("abort   (stop everything now, even in a sequence)")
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
                print("homing started")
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
                self._pick_jog()
            elif cmd == "pick_save":
                self._pick_save()
            elif cmd in ("pick_abort", "abort"):
                self._pick_abort()
            elif cmd == "faults":
                self._handle_faults(args)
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
        magnet. This returns at once, so status, set_input, faults and the
        rest keep working while it lowers. Then:
          pick_jog    jog up a small amount (repeat until the bag has no slack)
          pick_save   no slack: save offset_start, magnet off, drop returns home
          pick_abort  stop and leave offset_start as it was
        """
        answer = input(
            "Ready to calibrate pick position? Caution: drop actuator will "
            "lower to pick the plate. (Y/N) "
        ).strip().lower()
        if answer != "y":
            print("pick position cancelled")
            return
        self.engine.start_loop(run_loop(1, "drop_pick_approach"))
        self._pick_active = True
        print("lowering to the plate. Use status to watch; when the magnet is on:")
        print("  pick_jog | pick_save | pick_abort   (abort = stop everything now)")

    def _pick_ready(self) -> bool:
        """True when the plate is found and the pick step can jog or save."""
        if not self._pick_active:
            print("no pick position in progress; run pick_pos first")
            return False
        mode = self.engine.state()["mode"]
        if mode == "sequence":
            print("still lowering to the plate (SW1 has not closed yet)")
            return False
        if mode == "fault":
            self._pick_active = False
            self._handle_faults([])
            return False
        return True

    def _pick_jog(self) -> None:
        if not self._pick_ready():
            return
        self.engine.actuate(retract("drop", duration_s=PICK_JOG_S))
        time.sleep(PICK_JOG_S + 0.1)
        print(f"  ticks={self.engine.shm.encoder_ticks()}")

    def _pick_save(self) -> None:
        if not self._pick_ready():
            return
        ticks = self.engine.save_offset_start()
        self.engine.actuate(stop())
        self._pick_active = False
        cal = load_encoder_cal()
        dist = ticks_to_distance(ticks, cal)
        print(f"offset_start saved: {ticks} ticks ({dist:.2f} {cal.unit}). Magnet off.")
        self.engine.start_loop(run_loop(1, "drop_return_home"))
        print("returning the drop actuator to home. Use status to watch.")

    def _pick_abort(self) -> None:
        self.engine.abort()
        if self._pick_active:
            print("pick position aborted, offset_start not changed")
        else:
            print("stopped")
        self._pick_active = False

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

        elif sub == "cal":
            if len(args) < 2:
                raise ValueError("usage: enc cal <known_distance> [unit]")
            known_distance = float(args[1])
            unit = args[2] if len(args) > 2 else "mm"

            input("1) Move actuator to start mark, then press Enter to zero... ")
            if hasattr(self.engine, "encoder_zero"):
                self.engine.encoder_zero()
            else:
                shm.encoder_zero()
                time.sleep(0.01)
                shm.encoder_clear_ctrl()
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
