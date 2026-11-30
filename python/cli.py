"""Operator console. One typed line becomes one call.

extend, retract, stop, and run_loop come from funct.py. The engine writes
the result. This file does not name a terminal and does not build a phase.
"""

from __future__ import annotations

from engine import Engine
from funct import extend, retract, run_loop, stop


class Cli:
    """Read lines and call the public functions."""

    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def repl(self) -> None:
        """Read until quit, EOF, or Ctrl-C."""
        print("SeatSlayer")
        print("extend <actuator> [seconds]")
        print("retract <actuator> [seconds]")
        print("stop [actuator]")
        print("run <cycles> <sequence> [gap]")
        print("stop_loop")
        print("reset")
        print("status")
        print("quit")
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
        print("enc status | enc zero | enc watch [seconds] | enc move <actuator> <target_ticks> [timeout_s] | enc cal <distance> [unit]")
        print("help")
        print("quit")
        print("home_drop")
        print("set_input <name> <0|1>   (mock only)")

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
                answer = input("Ready to zero? Caution: drop actuator will raise the plate. (Y/N) ").strip().lower()
                if answer != "y":
                    print("homing cancelled")
                    return False
                request = run_loop(1, "drop_actuator_homing")
                self.engine.start_loop(request)
                print("homing started")
            elif cmd == "stop_loop":
                self.engine.request_stop_loop()
            elif cmd == "reset":
                self.engine.reset_count()
            elif cmd == "status":
                print(self.engine.state())
            elif cmd in ("help", "?"):
                self._print_help()
            elif cmd == "set_input":
                if len(args) != 2:
                    print("usage: set_input <name> <0|1>")
                    return False
                if not hasattr(self.engine._io, "set_input"):
                    print("set_input is only available with --mock")
                    return False
                name, val = args
                try:
                    self.engine._io.set_input(name, int(val))
                except ValueError:
                    print("value must be 0 or 1")
                    return False
                print(f"{name} = {val}")
            else:
                print("unknown command")
        except (IndexError, TypeError, ValueError, RuntimeError) as exc:
            print(f"error: {exc}")
        return False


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