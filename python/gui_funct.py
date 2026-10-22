"""Window for the generated UI.

ui/gui.py is produced by Qt Designer. Do not edit it. This file builds
the window, connects the buttons, and calls the same engine methods the
CLI calls. It does not open shared memory and it does not name a terminal.

Sequences come from sequence.SEQUENCES. Actuators come from
funct.ACTUATORS. Adding one there makes it appear here.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QComboBox, QMainWindow

# ui/ sits next to python/. Add the project root so the generated file imports.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui.gui import Ui_MainWindow

from engine import Engine
from funct import ACTUATORS, extend, retract, run_loop, stop
from sequence import SEQUENCES


class Gui(QMainWindow, Ui_MainWindow):
    """The prototype window. One Engine, shared with the CLI if both run."""

    def __init__(self, engine: Engine) -> None:
        super().__init__()
        self.engine = engine
        self.setupUi(self)
        self._add_selectors()
        self._connect()
        self._refresh()

    def _add_selectors(self) -> None:
        """Choices come from the registries, not from this file.

        A new sequence appears here the moment it is registered.
        A new actuator appears here the moment it is in ACTUATORS.
        """
        self.cmbSequence = QComboBox()
        self.cmbSequence.addItems(sorted(SEQUENCES))
        self.horizontalLayoutSequence.insertWidget(0, self.cmbSequence)

        self.cmbActuator = QComboBox()
        self.cmbActuator.addItems(sorted(ACTUATORS))
        self.horizontalLayoutManual.insertWidget(0, self.cmbActuator)

    def _connect(self) -> None:
        """Wire each widget to one engine call.

        The jog buttons are press-and-hold. Pressed starts the move.
        Released stops that cylinder. Start, stop, and reset are clicks.
        """
        self.btnStartLoop.clicked.connect(self._start_loop)
        self.btnStopLoop.clicked.connect(self._stop_loop)
        self.btnResetCycles.clicked.connect(self._reset_cycles)
        self.btnJogExtend.pressed.connect(self._jog_extend)
        self.btnJogExtend.released.connect(self._jog_release)
        self.btnJogRetract.pressed.connect(self._jog_retract)
        self.btnJogRetract.released.connect(self._jog_release)

        # Refresh the cycle count and the button states while the window is open.
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(100)

    def _start_loop(self) -> None:
        """Read the spin boxes and start the selected sequence.

        spinCycles is the cycle count. spinDelay is the gap between cycles.
        The sequence owns the cylinder and the phase times.
        """
        try:
            request = run_loop(
                self.spinCycles.value(),
                self.cmbSequence.currentText(),
                gap_s=self.spinDelay.value(),
            )
            self.engine.start_loop(request)
        except (ValueError, RuntimeError) as exc:
            self.statusbar.showMessage(str(exc), 4000)

    def _stop_loop(self) -> None:
        """Finish the current cycle. Do not cut the outputs."""
        self.engine.request_stop_loop()

    def _reset_cycles(self) -> None:
        """Zero the finished-cycle count. Rejected while a sequence runs."""
        try:
            self.engine.reset_count()
        except RuntimeError as exc:
            self.statusbar.showMessage(str(exc), 4000)

    def _jog_extend(self) -> None:
        """Hold the selected cylinder extended until the button is released."""
        self._jog(extend(self.cmbActuator.currentText()))

    def _jog_retract(self) -> None:
        """Hold the selected cylinder retracted until the button is released."""
        self._jog(retract(self.cmbActuator.currentText()))

    def _jog_release(self) -> None:
        """Clear the selected cylinder. Another one, if moving, keeps moving."""
        self._jog(stop(self.cmbActuator.currentText()))

    def _jog(self, call) -> None:
        """Write one manual call. Show the error if a sequence is running."""
        try:
            self.engine.actuate(call)
        except (ValueError, RuntimeError) as exc:
            self.statusbar.showMessage(str(exc), 4000)

    def _refresh(self) -> None:
        """Update the count and which buttons are usable.

        Start is available when nothing is running. Stop is available while
        a sequence is running. Jog is available only in manual or idle, so a
        button cannot overwrite a test.
        """
        info = self.engine.state()
        seq = info["sequence"]
        running = seq["running"]
        self.lblCyclesCompleted.setText(str(seq["current_n"]))
        self.btnStartLoop.setEnabled(not running)
        self.btnStopLoop.setEnabled(running)
        self.btnJogExtend.setEnabled(not running)
        self.btnJogRetract.setEnabled(not running)
        if running:
            self.statusbar.showMessage(
                f"{seq['phase_id']}  {seq['phase_name']}  {seq['remaining_s']}s"
            )

    def run(self) -> None:
        """Show the window. Return when it is closed.

        QApplication is created in main.py before this object. Creating it
        here is too late, because this window already exists.
        """
        self.show()
        app = QApplication.instance()
        app.exec()