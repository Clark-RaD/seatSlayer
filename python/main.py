"""Desktop entry. Start the engine, then the callers that were asked for.

The GUI and the CLI share one Engine. This file does not tick, parse
bench commands, or name an actuator.
"""

from __future__ import annotations

import argparse
import os
import threading

from cli import Cli
from debug import LiveDebug
from engine import Engine


def main() -> int:
    """Open the engine, start its clock, and hand off to the CLI, the GUI, or both.

    wago_io has to already be running. QApplication is created before the
    window, because Qt requires it. quit in the CLI, or closing the window,
    returns here, and shutdown stops the clock and forces every terminal off.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", action="store_true")
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--mock", action="store_true",
                        help="use in-memory I/O instead of the real coupler")
    parser.add_argument("--debug", action="store_true",
                        help="print live debug events to the terminal as they happen")
    args = parser.parse_args()
    use_cli = args.cli or not args.gui
    use_gui = args.gui

    if args.mock:
        os.environ["SEATSLAYER_MOCK"] = "1"

    if use_gui:
        from gui_funct import Gui
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance() or QApplication([])

    try:
        engine = Engine()
    except FileNotFoundError as exc:
        print(exc)
        print("start wago_io first, then run this file again")
        return 1

    engine.start()
    # One LiveDebug, shared by the CLI (debug commands) and the GUI (debug window).
    debug = LiveDebug(engine)
    debug.start()
    if args.debug:
        debug.subscribe(lambda event: print(event.line()))
    try:
        if use_gui and use_cli:
            threading.Thread(target=Cli(engine, debug).repl, daemon=True).start()
            Gui(engine, debug).run()
        elif use_gui:
            Gui(engine, debug).run()
        else:
            Cli(engine, debug).repl()
    finally:
        debug.stop()
        engine.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())