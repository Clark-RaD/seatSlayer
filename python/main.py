"""Desktop entry. Start the engine, then the callers that were asked for.

The GUI and the CLI share one Engine. This file does not tick, parse
bench commands, or name an actuator.
"""

from __future__ import annotations

import argparse
import threading
import os

from cli import Cli
from engine import Engine
#from gui_funct import Gui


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
    args = parser.parse_args()
    use_cli = args.cli or not args.gui
    use_gui = args.gui

    if args.mock:
        os.environ["SEATSLAYER_MOCK"] = "1"

    if use_gui:
        from PySide6.QtWidgets import QApplication
        from gui_funct import Gui
        app = QApplication.instance() or QApplication([])

    try:
        engine = Engine()
    except FileNotFoundError as exc:
        print(exc)
        print("start wago_io first, then run this file again")
        return 1

    engine.start()
    try:
        if use_gui and use_cli:
            threading.Thread(target=Cli(engine).repl, daemon=True).start()
            Gui(engine).run()
        elif use_gui:
            Gui(engine).run()
        else:
            Cli(engine).repl()
    finally:
        engine.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())