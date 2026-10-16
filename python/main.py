"""Desktop entry. Start the engine, then the CLI.

The GUI is the other workstream. This file does not tick, parse commands,
or name an actuator. cli.py is the caller until that GUI lands.
"""

from __future__ import annotations

from cli import Cli
from engine import Engine


def main() -> int:
    """Open the engine, start its clock, and hand the console to cli.py.

    wago_io has to already be running. quit in the CLI returns here, and
    shutdown stops the clock and forces every terminal off.
    """
    try:
        engine = Engine()
    except FileNotFoundError as exc:
        print(exc)
        print("start wago_io first, then run this file again")
        return 1

    engine.start()
    try:
        Cli(engine).repl()
    finally:
        engine.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())