"""Window for the generated HMI UI (ui/gui.py, from Qt Designer; do not edit it).

This file builds the window, connects every widget to an Engine call, and
paints engine.state() back onto the labels. It does not open shared memory
and it does not name a terminal. The CLI calls the same Engine methods, so
whatever one does the other sees.

Widget -> engine map (the full table is in the PR description):
  btnHomeAct1               engine.start_loop(run_loop(1, "drop_actuator_homing"))
  btnConfirmDroppedPosition engine.confirm_drop_position(); START PICK waits for it
  btnStartPickCalibration   engine.pick_start()
  btnJogUpAct1              engine.pick_jog(spinPickJogIncrement)
  btnJogDownAct1            engine.pick_jog(-spinPickJogIncrement); added in code, not in ui/gui.py
  btnSavePickPosition       engine.pick_save()
  btnCancelSetup, btnStopAllMotion, Esc   engine.abort()
  btnStartLoop              engine.start_loop(run_loop(cycles, "drop_cycle_guarded", gap_s))
  btnStopLoop               engine.request_stop_loop()
  btnResetCycles            engine.reset_count()
  btnJogExtend/Retract      engine.actuate(extend/retract("drop")) while held
  btnMagnetOn/Off           engine.magnet_on()/magnet_off(); added in code, not in ui/gui.py
  btnResetFaults            engine.reset_faults()
  F12 / Debug menu          DebugWindow (LiveDebug)

Controls with no machine behind them yet (ACT2, HAL2, magnet release,
global bounds, HAL feedback, pick calibration) stay disabled and read N/A.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QColor, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QGroupBox,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# ui/ sits next to python/. Add the project root so the generated file imports.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui.gui import Ui_MainWindow

import faults as fc
from debug import LiveDebug
from engine import Engine
from funct import ACTUATORS, extend, retract, run_loop

REFRESH_MS = 100
FLASH_MS = 500
HISTORY_PAGE = 5
JOG_ACTUATOR = "drop"

# Tab order in tabWidgetMain.
TAB_CYCLE, TAB_CAL, TAB_JOG, TAB_FAULTS = range(4)

# Fault codes that have their own indicator on the FAULTS tab.
FAULT_INDICATORS = {
    fc.ZERO_POS_FLAG_FALSE: "lblFaultZeroPosFlagFalse",
    fc.PICK_POS_FLAG_FALSE: "lblFaultPickPosFlagFalse",
    fc.DROP_RETRACT_TIMEOUT: "lblFaultAct1RetractTimeout",
}
# Indicators with no backend: shown as N/A.
UNAVAILABLE = (
    "lblFaultPickCalibration", "lblFaultMagRelease", "lblFaultHalFeedbackCmd",
    "lblFaultMultiAct", "lblFaultGlobalBoundZero", "lblFaultGlobalBoundOffset",
    "lblGuardCalibrationValid", "lblGuardHalFeedback", "lblGuardMutualExclusion",
    "lblGuardGlobalBounds", "lblGuardSwitchRelease", "lblGuardFeedbackFreshness",
    "lblGuardExclusionFaultTab", "lblSequenceMagRelease", "lblSequenceRetractWatchdog",
    "lblHal2Pos", "lblAct2Motion", "lblAct2Command", "lblHalZeroPos",
)
# ACT2 and the dropped-position steps have no machine behind them yet.
DISABLED = (
    "btnBeginDroppedPosition", "btnCalJogAct2Raise", "btnCalJogAct2Lower",
    "btnJogAct2Raise", "btnJogAct2Lower",
)


class DebugWindow(QWidget):
    """Live debug on the GUI: the LiveDebug snapshot above, its event log below.

    LiveDebug is the same object the CLI's `debug` command reads, so the two
    always show the same thing. Closing this window hides it; the debug
    sampler keeps running.
    """

    def __init__(self, debug: LiveDebug, parent: QWidget | None = None) -> None:
        super().__init__(parent, Qt.Tool)
        self.debug = debug
        self.setWindowTitle("Live debug")
        self.resize(640, 520)
        self._last_seq = 0
        self.snapshot = QPlainTextEdit(readOnly=True)
        self.snapshot.setMaximumHeight(190)
        self.log = QPlainTextEdit(readOnly=True)
        self.log.setMaximumBlockCount(2000)
        for box in (self.snapshot, self.log):
            box.setStyleSheet("font-family: monospace; font-size: 11px;")
        self.pause = QPushButton("Pause")
        self.pause.setCheckable(True)
        clear = QPushButton("Clear log")
        clear.clicked.connect(self.log.clear)
        layout = QVBoxLayout(self)
        layout.addWidget(self.snapshot)
        layout.addWidget(self.log, 1)
        layout.addWidget(self.pause)
        layout.addWidget(clear)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(200)

    def refresh(self) -> None:
        """Repaint the snapshot and append events new since the last call."""
        if not self.isVisible() or self.pause.isChecked():
            return
        self.snapshot.setPlainText(self.debug.format_snapshot())
        for event in self.debug.events_since(self._last_seq):
            self.log.appendPlainText(event.line())
            self._last_seq = event.seq


class Gui(QMainWindow, Ui_MainWindow):
    """The HMI window. One Engine, shared with the CLI if both run."""

    def __init__(self, engine: Engine, debug: LiveDebug | None = None) -> None:
        super().__init__()
        self.engine = engine
        self.debug = debug or LiveDebug(engine)
        self.debug.start()  # does nothing if main.py already started it
        # Set before setupUi: Qt sends changeEvent while the UI is being built.
        self._jogging = False
        self._history_page = 0
        self._flash_on = False
        self.setupUi(self)
        self._add_jog_down_button()
        self._add_magnet_controls()
        self._last_tab = self.tabWidgetMain.currentIndex()

        self.debug_window = DebugWindow(self.debug, self)
        self._build_debug_access()
        self._connect()
        self._static_state()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(REFRESH_MS)
        self._flash_timer = QTimer(self)
        self._flash_timer.timeout.connect(self._flash)
        self._flash_timer.start(FLASH_MS)
        self._refresh()

    # ----- wiring -------------------------------------------------------

    def _add_jog_down_button(self) -> None:
        """ACT1 EXTEND STEP: undo an overshoot while taking the slack out.

        ui/gui.py is generated, so the button is made here and placed under
        ACT1 RETRACT STEP. It copies that button's size and style.
        """
        up = self.btnJogUpAct1
        self.btnJogDownAct1 = QPushButton("ACT1 EXTEND STEP", self.groupPickCalibration)
        self.btnJogDownAct1.setObjectName("btnJogDownAct1")
        self.btnJogDownAct1.setEnabled(False)
        self.btnJogDownAct1.setMinimumSize(up.minimumSize())
        self.btnJogDownAct1.setToolTip(
            "One guarded incremental extend, to undo a retract overshoot. "
            "Stops at the plate; never goes below where SW1 closed.")
        index = self.layoutPickCalibration.indexOf(up)
        self.layoutPickCalibration.insertWidget(index + 1, self.btnJogDownAct1)

    def _add_magnet_controls(self) -> None:
        """MAGNET group on the MANUAL JOG tab (ui/gui.py is generated, so it is built here).

        ON holds until OFF is pressed: there is no timer, and releasing the
        button, changing tabs or losing focus does not touch it.
        """
        box = QGroupBox("MAGNET", self.groupManualControl)
        layout = QVBoxLayout(box)
        layout.setSpacing(12)
        layout.setContentsMargins(12, 12, 12, 12)
        self.btnMagnetOn = QPushButton("MAGNET ON", box)
        self.btnMagnetOff = QPushButton("MAGNET OFF", box)
        for button in (self.btnMagnetOn, self.btnMagnetOff):
            button.setEnabled(False)
            button.setMinimumSize(150, 100)
            layout.addWidget(button)
        self.btnMagnetOn.setToolTip("Energize the magnet. Stays on until MAGNET OFF; no timeout.")
        self.btnMagnetOff.setToolTip("De-energize the magnet. A held weight will drop.")
        self.lblManualMagnetState = QLabel("UNKNOWN", box)
        self.lblManualMagnetState.setAlignment(Qt.AlignCenter)
        self.lblManualMagnetState.setMinimumSize(120, 45)
        self.lblManualMagnetState.setProperty("uiRole", "status")
        self.lblManualMagnetState.setProperty("statusLevel", "unknown")
        layout.addWidget(self.lblManualMagnetState)
        self.horizontalLayoutManual.addWidget(box)

    def _magnet_off(self) -> None:
        if self._confirm("De-energize magnet",
                         "Turn the magnet off? A weight it is holding will drop."):
            self._call(self.engine.magnet_off)

    def _build_debug_access(self) -> None:
        """F12 and a menubar action open the debug window."""
        action = QAction("Live debug", self)
        action.setShortcut(QKeySequence("F12"))
        action.triggered.connect(self.toggle_debug)
        self.menuBar().addAction(action)
        QShortcut(QKeySequence(Qt.Key_Escape), self, activated=self._abort)

    def toggle_debug(self) -> None:
        if self.debug_window.isVisible():
            self.debug_window.hide()
        else:
            self.debug_window.show()
            self.debug_window.raise_()

    def _connect(self) -> None:
        """One engine call per widget. See the table in the module docstring."""
        self.btnStartLoop.clicked.connect(self._start_loop)
        self.btnStopLoop.clicked.connect(lambda: self.engine.request_stop_loop())
        self.btnResetCycles.clicked.connect(lambda: self._call(self.engine.reset_count))
        self.btnStopAllMotion.clicked.connect(self._abort)
        self.btnCancelSetup.clicked.connect(self._abort)

        self.btnHomeAct1.clicked.connect(self._home)
        self.btnConfirmDroppedPosition.clicked.connect(self._confirm_drop)
        self.btnStartPickCalibration.clicked.connect(self._pick_start)
        self.btnJogUpAct1.clicked.connect(
            lambda: self._call(self.engine.pick_jog, self.spinPickJogIncrement.value())
        )
        self.btnJogDownAct1.clicked.connect(
            lambda: self._call(self.engine.pick_jog, -self.spinPickJogIncrement.value())
        )
        self.btnSavePickPosition.clicked.connect(self._pick_save)

        self.btnMagnetOn.clicked.connect(lambda: self._call(self.engine.magnet_on))
        self.btnMagnetOff.clicked.connect(self._magnet_off)

        self.btnJogExtend.pressed.connect(lambda: self._jog(extend))
        self.btnJogRetract.pressed.connect(lambda: self._jog(retract))
        self.btnJogExtend.released.connect(self._jog_release)
        self.btnJogRetract.released.connect(self._jog_release)
        # Never leave the actuator running if the user moves away.
        self.tabWidgetMain.currentChanged.connect(self._tab_changed)

        self.btnResetFaults.clicked.connect(self._reset_faults)
        self.btnFaultHistoryOlder.clicked.connect(lambda: self._page(1))
        self.btnFaultHistoryNewer.clicked.connect(lambda: self._page(-1))

    def _static_state(self) -> None:
        """Mark what has no backend. Done once; _refresh never touches these."""
        for name in DISABLED:
            getattr(self, name).setEnabled(False)
            getattr(self, name).setToolTip("Not available: no ACT2 hardware in this build")
        for name in UNAVAILABLE:
            self._set(name, "N/A", "unknown")

    # ----- helpers ------------------------------------------------------

    def _set(self, name: str, text: str, level: str = "unknown") -> None:
        """Set a label's text and its statusLevel style (unknown/active/warning/clear)."""
        label = getattr(self, name)
        label.setText(text)
        if label.property("statusLevel") != level:
            label.setProperty("statusLevel", level)
            label.style().unpolish(label)
            label.style().polish(label)

    def _confirm(self, title: str, text: str) -> bool:
        """Yes/no dialog. Tests replace this."""
        box = QMessageBox.question(self, title, text)
        return box == QMessageBox.Yes

    def _message(self, text: str) -> None:
        self.statusbar.showMessage(text, 5000)

    def _call(self, fn, *args) -> None:
        """Call an engine method and show a refusal in the status bar."""
        try:
            fn(*args)
        except (ValueError, RuntimeError) as exc:
            self._message(str(exc))

    # ----- actions ------------------------------------------------------

    def _abort(self) -> None:
        """STOP ALL MOTION: every output off now, sequence and pick step ended.

        The magnet is left as it is: if it is energized it stays energized, so
        a held weight is not dropped. Use MAGNET OFF to release it.
        """
        self._jogging = False
        self.engine.abort()
        self._message("stopped (magnet left as it was)")

    def _start_loop(self) -> None:
        self._call(
            self.engine.start_loop,
            run_loop(self.spinCycles.value(), "drop_cycle_guarded",
                     gap_s=self.spinDelay.value()),
        )

    def _home(self) -> None:
        if self._confirm("Home drop actuator",
                         "The drop actuator will retract to the home switch. Continue?"):
            self._call(self.engine.start_loop, run_loop(1, "drop_actuator_homing"))

    def _confirm_drop(self) -> None:
        """CONFIRM POSITION: the operator set ACT2 (outside this software).

        Unlocks the pick position step. Confirming again clears a saved pick.
        """
        if self._confirm("Confirm drop position",
                         "Is ACT2 at the correct drop position?\n\n"
                         "Confirming unlocks pick position. Any saved pick "
                         "position is cleared."):
            self._call(self.engine.confirm_drop_position)

    def _pick_start(self) -> None:
        if self._confirm("Pick position",
                         "Caution: the drop actuator will lower to pick the plate. Continue?"):
            self._call(self.engine.pick_start)

    def _pick_save(self) -> None:
        self._call(self.engine.pick_save)

    def _reset_faults(self) -> None:
        self._call(self.engine.reset_faults)

    def _jog(self, make) -> None:
        """Press-and-hold. The engine's max_hold_s is the watchdog."""
        self._jogging = True
        hold = ACTUATORS[JOG_ACTUATOR]["max_hold_s"]
        try:
            self.engine.actuate(make(JOG_ACTUATOR, duration_s=hold))
        except (ValueError, RuntimeError) as exc:
            self._jogging = False
            self._message(str(exc))

    def _jog_release(self) -> None:
        if not self._jogging:
            return
        self._jogging = False
        from funct import stop
        self._call(self.engine.actuate, stop(JOG_ACTUATOR))

    def _tab_changed(self, index: int) -> None:
        self._jog_release()
        self._last_tab = index

    def changeEvent(self, event) -> None:  # noqa: N802 (Qt name)
        """Stop a held jog if the window loses focus."""
        if not self.isActiveWindow():
            self._jog_release()
        super().changeEvent(event)

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt name)
        self._jog_release()
        self.debug_window.hide()
        super().closeEvent(event)

    def _page(self, delta: int) -> None:
        self._history_page = max(0, self._history_page + delta)
        self._paint_history()

    # ----- painting -----------------------------------------------------

    def _refresh(self) -> None:
        """Paint engine.state() onto every label and set which buttons are usable."""
        s = self.engine.state()
        inputs = s["inputs"]
        enc = s["encoder"]
        seq = s["sequence"]
        faults = s["faults"]
        mode = s["mode"]
        stage = s["pick_stage"]
        zero, pick = s["zero_pos_flag"], s["pick_pos_flag"]
        faulted = bool(faults)
        busy = mode == "sequence" or stage in ("lowering", "returning")
        unit = enc.get("unit", "")
        calibrated = bool(enc.get("calibrated"))

        # header
        self._set("lblRuntimeState", mode.upper() if not faulted else "FAULT",
                  "warning" if faulted else ("active" if mode != "idle" else "clear"))
        self._set("lblZeroPosFlag", f"ZERO POS: {'TRUE' if zero else 'FALSE'}",
                  "clear" if zero else "warning")
        self._set("lblPickPosFlag", f"PICK POS: {'TRUE' if pick else 'FALSE'}",
                  "clear" if pick else "warning")
        self._set("lblActiveFaultCount", f"FAULTS: {len(faults)}",
                  "warning" if faulted else "clear")
        ready = not faulted and zero and pick and calibrated and not busy
        self._set("lblGuardCycleReady", "CYCLE READY" if ready else "CYCLE NOT READY",
                  "clear" if ready else "warning")
        self._set("lblCalibrationRequired",
                  "CALIBRATED" if zero and pick else "CALIBRATION REQUIRED",
                  "clear" if zero and pick else "warning")
        self._set("lblGuardSummary", "GUARDS OK" if ready else "GUARDS BLOCKING",
                  "clear" if ready else "warning")
        self._set("lblCycleStatus", f"CYCLE {seq['current_n']}/{seq['cycles']}"
                  if seq["running"] else "CYCLE IDLE",
                  "active" if seq["running"] else "unknown")

        # live overlay
        self._set("lblHalCurrentPos", f"{enc['distance']:.2f} {unit}", "active")
        off = s["offset_start"]
        self._set("lblOffsetStart", "NOT SET" if off is None else f"{off} ticks",
                  "clear" if off is not None else "warning")
        sw1 = inputs.get("magnet_plate_switch", 0)
        sw2 = inputs.get("home_switch", 0)
        self._set("lblSw1State", "CLOSED" if sw1 else "OPEN", "active" if sw1 else "unknown")
        self._set("lblSw2State", "CLOSED" if sw2 else "OPEN", "active" if sw2 else "unknown")
        out = s["outputs"]
        self._set("lblAct1Motion", out["drop"].upper(),
                  "active" if out["drop"] != "off" else "unknown")
        self._set("lblMagnetState", out["magnet"].upper(),
                  "active" if out["magnet"] == "on" else "unknown")

        # drop cycle tab
        self._set("lblCyclesCompleted", str(seq["current_n"]), "unknown")
        if seq["running"] and seq["phase_id"] is not None:
            self._set("lblSequenceStage", f"{seq['phase_id']} {seq['phase_name']}", "active")
        elif seq["in_gap"]:
            self._set("lblSequenceStage", "waiting between cycles", "active")
        else:
            self._set("lblSequenceStage", "IDLE", "unknown")
        self._set("lblSequenceDelay", f"{seq['remaining_s']:.1f} s" if seq["running"] else "--",
                  "unknown")
        self._set("lblGuardNoActiveFault", "OK" if not faulted else "FAULT",
                  "clear" if not faulted else "warning")
        self.btnStartLoop.setEnabled(ready)
        self.btnStopLoop.setEnabled(bool(seq["running"]) and mode == "sequence")
        self.btnResetCycles.setEnabled(not seq["running"])

        # calibration tab
        homing = seq["running"] and seq["sequence"] == "drop_actuator_homing"
        confirmed = s["drop_pos_confirmed"]
        self._set("lblHomeStageState",
                  "HOMING" if homing else ("HOMED" if zero else "NOT HOMED"),
                  "active" if homing else ("clear" if zero else "warning"))
        positioning = zero and not confirmed
        self._set("lblDroppedStageState",
                  "CONFIRMED" if zero and confirmed
                  else "POSITION ACT2, THEN CONFIRM" if positioning else "HOME FIRST",
                  "clear" if zero and confirmed else ("warning" if positioning else "unknown"))
        stage_text = {"idle": "IDLE" if not pick else "SAVED", "lowering": "LOWERING TO PLATE",
                      "ready": "READY: JOG UP / SAVE", "returning": "RETURNING HOME"}[stage]
        self._set("lblPickStageState", stage_text,
                  "active" if stage != "idle" else ("clear" if pick else "unknown"))
        can_setup = not faulted and not busy
        self.btnHomeAct1.setEnabled(can_setup and mode in ("idle", "manual") and not self._jogging)
        self.btnConfirmDroppedPosition.setEnabled(
            can_setup and zero and mode == "idle" and stage == "idle")
        self.btnStartPickCalibration.setEnabled(
            can_setup and zero and confirmed and stage == "idle")
        self.btnJogUpAct1.setEnabled(stage == "ready" and mode == "idle" and not faulted)
        self.btnJogDownAct1.setEnabled(stage == "ready" and mode == "idle" and not faulted)
        self.btnSavePickPosition.setEnabled(stage == "ready" and mode == "idle" and not faulted)
        self.btnCancelSetup.setEnabled(busy or stage != "idle")

        # manual jog tab
        jog_ok = not faulted and not busy and stage == "idle"
        self.btnJogExtend.setEnabled(jog_ok)
        self.btnJogRetract.setEnabled(jog_ok)
        magnet_on = out["magnet"] == "on"
        manual_ok = not busy and stage == "idle"
        self.btnMagnetOn.setEnabled(manual_ok and not faulted and not magnet_on)
        self.btnMagnetOff.setEnabled(manual_ok and magnet_on)
        self._set("lblManualMagnetState", "ENERGIZED" if magnet_on else "OFF",
                  "active" if magnet_on else "unknown")
        self._set("lblManualJogPermission", "JOG ALLOWED" if jog_ok else "JOG BLOCKED",
                  "clear" if jog_ok else "warning")
        self._set("lblAct1Command", out["drop"].upper(),
                  "active" if out["drop"] != "off" else "unknown")
        self._set("lblMagnetCommand", out["magnet"].upper(),
                  "active" if out["magnet"] == "on" else "unknown")

        # faults tab
        codes = {f["code"] for f in faults}
        for code, name in FAULT_INDICATORS.items():
            self._set(name, "FAULT" if code in codes else "OK",
                      "warning" if code in codes else "clear")
        if faulted:
            self._set("lblFaultHeadline", f"{len(faults)} ACTIVE FAULT(S)", "warning")
            self.lblFaultMessage.setText("\n".join(f["message"] for f in faults))
        else:
            self._set("lblFaultHeadline", "NO ACTIVE FAULTS", "clear")
            self.lblFaultMessage.setText("")
        self._set("lblFaultResetPermission", "RESET ALLOWED" if faulted else "NOTHING TO RESET",
                  "active" if faulted else "unknown")
        self._set("lblCalibrationValidityFaultTab",
                  "VALID" if zero and pick else "REQUIRED", "clear" if zero and pick else "warning")
        self.btnResetFaults.setEnabled(faulted)
        self._paint_history()
        self._tabs(faulted)

    def _paint_history(self) -> None:
        """Newest first, HISTORY_PAGE lines per page. Older/Newer move the page."""
        entries = list(reversed(self.engine.faults.history(10000)))
        pages = max(1, -(-len(entries) // HISTORY_PAGE))
        self._history_page = min(self._history_page, pages - 1)
        start = self._history_page * HISTORY_PAGE
        lines = [f"{e['time']}  {e['event']:<7} {e['code']}" for e in entries[start:start + HISTORY_PAGE]]
        text = "\n".join(lines) or "no fault history"
        if self.txtFaultHistory.toPlainText() != text:
            self.txtFaultHistory.setPlainText(text)
        self.lblFaultHistoryPage.setText(f"{self._history_page + 1}/{pages}")
        self.btnFaultHistoryOlder.setEnabled(self._history_page < pages - 1)
        self.btnFaultHistoryNewer.setEnabled(self._history_page > 0)

    def _tabs(self, faulted: bool) -> None:
        """Enable rules: while faulted only FAULTS is usable (switch to it first).

        While a cycle runs, only DROP CYCLE and FAULTS are usable. While a
        setup step runs, CALIBRATION stays usable so its Cancel button works;
        MANUAL JOG is blocked for both, so a jog cannot fight the running move.
        """
        tabs = self.tabWidgetMain
        state = self.engine.state()
        sequencing = state["mode"] == "sequence"
        cycling = sequencing and state["sequence"]["sequence"] == "drop_cycle_guarded"
        if faulted and tabs.currentIndex() != TAB_FAULTS:
            tabs.setCurrentIndex(TAB_FAULTS)
        tabs.setTabEnabled(TAB_CYCLE, not faulted)
        tabs.setTabEnabled(TAB_CAL, not faulted and not cycling)
        tabs.setTabEnabled(TAB_JOG, not faulted and not sequencing)
        tabs.setTabEnabled(TAB_FAULTS, True)

    def _flash(self) -> None:
        """Flash the FAULTS tab while faulted and CALIBRATION while required."""
        self._flash_on = not self._flash_on
        s = self.engine.state()
        bar = self.tabWidgetMain.tabBar()
        red = QColor("#C0392B") if self._flash_on else QColor()
        amber = QColor("#B9770E") if self._flash_on else QColor()
        bar.setTabTextColor(TAB_FAULTS, red if s["faults"] else QColor())
        needs = not (s["zero_pos_flag"] and s["pick_pos_flag"])
        bar.setTabTextColor(TAB_CAL, amber if needs else QColor())

    # ----- run ----------------------------------------------------------

    def run(self) -> None:
        """Show the window. Return when it is closed.

        QApplication is created in main.py before this object. Creating it
        here is too late, because this window already exists.
        """
        self.show()
        QApplication.instance().exec()
