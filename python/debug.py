"""Live debug: watch the machine while it runs, from the CLI or the GUI.

LiveDebug samples engine.state() on its own thread, turns each change into a
one-line event (phase changed, output switched, input edge, fault raised,
flag set), and keeps the latest snapshot. It does not touch shared memory
or move anything. It works the same on real hardware and with --mock,
because it only reads what the Engine reports.

The CLI prints events as they happen (debug on) or redraws a status line
(debug watch). The GUI shows the snapshot and the event log in a window.
Neither needs to know how the other works.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Callable

from funct import INPUT_ALIASES, load_encoder_cal, ticks_to_distance
from engine import Engine

SAMPLE_S = 0.05
MAX_EVENTS = 500


@dataclass(frozen=True)
class Event:
    """One thing that changed. seq counts up so a reader can ask for newer ones."""

    seq: int
    t: float  # seconds since LiveDebug started
    kind: str  # mode, phase, output, input, fault, flag, pick, debug
    text: str

    def line(self) -> str:
        return f"+{self.t:8.3f}s  {self.kind:<6} {self.text}"


class LiveDebug:
    """Sample the Engine, report changes, and format what it sees."""

    def __init__(self, engine: Engine, interval_s: float = SAMPLE_S) -> None:
        self._engine = engine
        self._interval = interval_s
        self._events: deque[Event] = deque(maxlen=MAX_EVENTS)
        self._seq = 0
        self._latest: dict | None = None
        self._prev: dict | None = None
        self._subscribers: list[Callable[[Event], None]] = []
        self._lock = threading.Lock()
        self._alive = threading.Event()
        self._thread: threading.Thread | None = None
        self._t0 = time.monotonic()
        # First alias per terminal, so an input reads home_switch, not di1_b.
        self._names: dict[str, str] = {}
        for alias, terminal in INPUT_ALIASES.items():
            self._names.setdefault(terminal, alias)

    # -- lifecycle -----------------------------------------------------
    def start(self) -> None:
        """Start sampling. A second call does nothing."""
        if self._alive.is_set():
            return
        self._alive.set()
        self._t0 = time.monotonic()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._alive.clear()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=1.0)
            self._thread = None

    def _run(self) -> None:
        while self._alive.is_set():
            try:
                self.sample()
            except Exception as exc:  # debug must never take the machine down
                self._emit("debug", f"sample failed: {exc!r}")
                time.sleep(1.0)
            time.sleep(self._interval)

    # -- reading -------------------------------------------------------
    def sample(self) -> dict:
        """Take one snapshot now, record the events it implies, and return it."""
        snap = self._engine.state()
        for kind, text in self._diff(self._prev, snap):
            self._emit(kind, text)
        self._prev = snap
        with self._lock:
            self._latest = snap
        return snap

    def latest(self) -> dict | None:
        """The most recent snapshot, or None before the first sample."""
        with self._lock:
            return self._latest

    def events_since(self, seq: int) -> list[Event]:
        """Events newer than seq (pass 0 for everything kept)."""
        with self._lock:
            return [e for e in self._events if e.seq > seq]

    def recent(self, count: int = 20) -> list[Event]:
        with self._lock:
            return list(self._events)[-count:]

    def subscribe(self, callback: Callable[[Event], None]) -> None:
        """Call callback(event) for each new event, on the sampling thread."""
        with self._lock:
            if callback not in self._subscribers:
                self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[Event], None]) -> None:
        with self._lock:
            if callback in self._subscribers:
                self._subscribers.remove(callback)

    def _emit(self, kind: str, text: str) -> None:
        with self._lock:
            self._seq += 1
            event = Event(self._seq, time.monotonic() - self._t0, kind, text)
            self._events.append(event)
            listeners = list(self._subscribers)
        for callback in listeners:
            try:
                callback(event)
            except Exception:
                pass  # a broken listener must not stop the others

    # -- change detection ----------------------------------------------
    def _diff(self, old: dict | None, new: dict) -> list[tuple[str, str]]:
        if old is None:
            return [("debug", "live debug started")]
        out: list[tuple[str, str]] = []

        if old["mode"] != new["mode"]:
            out.append(("mode", f"{old['mode']} -> {new['mode']}"))

        a, b = old["sequence"], new["sequence"]
        enc = new["encoder"]
        where = f"  @ {enc['total_ticks']} ticks ({enc['distance']:.3f} {enc['unit']})"
        if b["running"] and (not a["running"] or a["sequence"] != b["sequence"]):
            out.append(("phase", f"sequence {b['sequence']} started ({b['cycles']} cycle(s))"))
        if b["running"]:
            key_a = (a["phase_id"], a["current_n"], a["in_gap"])
            key_b = (b["phase_id"], b["current_n"], b["in_gap"])
            if key_a != key_b or not a["running"]:
                if b["in_gap"]:
                    out.append(("phase", f"cycle delay (cycle {b['current_n']} of {b['cycles']} done)"))
                else:
                    out.append((
                        "phase",
                        f"{b['phase_id']} {b['phase_name']}  cycle {b['current_n'] + 1}/{b['cycles']}{where}",
                    ))
        elif a["running"]:
            out.append(("phase", f"sequence {a['sequence']} ended ({b['current_n']} cycle(s) complete){where}"))

        for name, state in new["outputs"].items():
            if old["outputs"].get(name) != state:
                out.append(("output", f"{name}: {old['outputs'].get(name)} -> {state}"))

        for key, value in new["inputs"].items():
            if not self._shown(key):
                continue  # a raw terminal or second alias of one already shown
            if old["inputs"].get(key) != value:
                out.append(("input", f"{self._label(key)}: {old['inputs'].get(key)} -> {value}"))

        codes_old = {f["code"] for f in old["faults"]}
        for fault in new["faults"]:
            if fault["code"] not in codes_old:
                out.append(("fault", f"RAISED {fault['code']}: {fault['message']}"))
        codes_new = {f["code"] for f in new["faults"]}
        for code in sorted(codes_old - codes_new):
            out.append(("fault", f"cleared {code}"))

        for flag in ("zero_pos_flag", "drop_pos_confirmed", "pick_pos_flag"):
            if old[flag] != new[flag]:
                out.append(("flag", f"{flag} -> {str(new[flag]).upper()}"))
        if old["offset_start"] != new["offset_start"]:
            text = "offset_start cleared" if new["offset_start"] is None else (
                f"offset_start saved: {new['offset_start']} ticks"
            )
            out.append(("flag", text))
        if old["pick_stage"] != new["pick_stage"]:
            out.append(("pick", f"{old['pick_stage']} -> {new['pick_stage']}"))
        return out

    def _shown(self, key: str) -> bool:
        """True for the one name we report per input: the first alias, or a raw
        terminal that has no alias."""
        if key in INPUT_ALIASES:
            return self._names[INPUT_ALIASES[key]] == key
        return key not in self._names

    def _label(self, key: str) -> str:
        """home_switch (di1_b), or just di1_c for an input with no alias."""
        if key in INPUT_ALIASES:
            return f"{key} ({INPUT_ALIASES[key]})"
        return key

    # -- formatting ----------------------------------------------------
    def format_snapshot(self, snap: dict | None = None) -> str:
        """A multi-line picture of the machine right now."""
        snap = snap or self.latest() or self._engine.state()
        cal = load_encoder_cal()
        enc = snap["encoder"]
        seq = snap["sequence"]
        lines = [
            f"mode: {snap['mode']:<9} zero_pos_flag: {_yn(snap['zero_pos_flag'])}"
            f"   pick_pos_flag: {_yn(snap['pick_pos_flag'])}   pick step: {snap['pick_stage']}",
        ]
        if seq["running"]:
            gap = "  (cycle delay)" if seq["in_gap"] else ""
            lines.append(
                f"sequence: {seq['sequence']}  {seq['phase_id']} {seq['phase_name']}  "
                f"cycle {seq['current_n'] + 1}/{seq['cycles']}  "
                f"{seq['remaining_s']:.1f}s left in phase{gap}"
            )
        else:
            lines.append(f"sequence: idle  ({seq['current_n']} cycle(s) complete)")
        lines.append("outputs:  " + "  ".join(f"{n}={s}" for n, s in snap["outputs"].items()))
        named = [(k, v) for k, v in snap["inputs"].items() if k in INPUT_ALIASES and self._shown(k)]
        raw_on = [k for k, v in snap["inputs"].items() if k not in INPUT_ALIASES and self._shown(k) and v]
        lines.append(
            "inputs:   "
            + "  ".join(f"{k}={v}" for k, v in named)
            + ("   other on: " + ", ".join(raw_on) if raw_on else "")
        )
        dist = ticks_to_distance(enc["total_ticks"], cal)
        enc_line = f"encoder:  {enc['total_ticks']} ticks = {dist:.2f} {cal.unit}"
        if not cal.calibrated:
            enc_line += " (UNCALIBRATED)"
        if snap["offset_start"] is not None:
            off = ticks_to_distance(snap["offset_start"], cal)
            enc_line += (
                f"   offset_start {snap['offset_start']} ticks = {off:.2f} {cal.unit}"
                f"   from offset {dist - off:+.2f} {cal.unit}"
            )
        lines.append(enc_line)
        if snap["faults"]:
            for fault in snap["faults"]:
                lines.append(f"FAULT:    {fault['code']}  {fault['message']}  (since {fault['raised_at']})")
        else:
            lines.append("faults:   none")
        return "\n".join(lines)

    def format_line(self, snap: dict | None = None) -> str:
        """The same picture on one line, for a scrolling watch."""
        snap = snap or self.latest() or self._engine.state()
        seq = snap["sequence"]
        step = f"{seq['phase_id']}" if seq["running"] else "-"
        outs = ",".join(f"{n}:{s}" for n, s in snap["outputs"].items() if s != "off") or "all off"
        ins = ",".join(k for k, v in snap["inputs"].items() if v and self._shown(k)) or "-"
        faults = ",".join(f["code"] for f in snap["faults"]) or "-"
        return (
            f"{snap['mode']:<8} step={step:<4} out={outs:<22} in={ins:<22} "
            f"ticks={snap['encoder']['total_ticks']:>8} faults={faults}"
        )


def _yn(value: bool) -> str:
    return "TRUE " if value else "FALSE"
