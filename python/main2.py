"""Desktop entry. Start the engine, then the callers that were asked for.

The GUI and the CLI share one Engine. This file does not tick, parse
bench commands, or name an actuator.


python3 main.py            CLI only
python3 main.py --gui      GUI only
python3 main.py --cli --gui
"""

from __future__ import annotations

import argparse
import threading

from cli import Cli
from engine import Engine
from gui import Gui


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", action="store_true")
    parser.add_argument("--gui", action="store_true")
    args = parser.parse_args()
    use_cli = args.cli or not args.gui
    use_gui = args.gui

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


"""
This is what the GUI class should look like.

class Gui:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def run(self) -> None:
        Show the window and return when it closes.


Buttons will call the same funcitons the cli calls:
    self.engine.actuate(extend("drop"))
    self.engine.start_loop(run_loop(3, "drop_test_sequence", gap_s=1.0))
    self.engine.request_stop_loop()
    self.engine.state()
"""