#!/usr/bin/env python3
"""Terminal stand-in for the future PyQt GUI.

Start the C engine first, then:

    python3 cli.py

Commands (same operations the GUI will call):

    start     begin the A/B sequence
    stop      idle, outputs off
    reset     zero the Python cycle counter
    status    print whiteboard + sequence
    a         jog Channel A (sequence must be stopped)
    b         jog Channel B
    off       both outputs off (stays in RUN until stop)
    help
    quit
"""

from __future__ import annotations

import sys
import time
import select
import threading

from sequence import DropSequence
from wago_shm import SharedIO, CMD_RUN, CMD_STOP

TICK_S = 0.05


def apply(io: SharedIO, seq: DropSequence) -> None:
    if seq.active:
        a, b = seq.outputs()
        io.run()
        io.request(a, b)
    else:
        # Leave command as last set; stop() already wrote STOP + zeros.
        pass


def print_status(io: SharedIO, seq: DropSequence) -> None:
    s = io.snapshot()
    phase = seq.current_phase()
    print(
        f"seq_active={int(seq.active)}  phase={phase.name if phase else 'IDLE'}  "
        f"cycles={seq.cycle_count}  "
        f"cmd={s['command']} running={s['running']} err={s['error']}  "
        f"req A/B={s['out_a']}/{s['out_b']}  "
        f"applied A/B={s['applied_a']}/{s['applied_b']}  "
        f"io_cycles={s['cycle_seq']}"
    )


def main() -> int:
    try:
        io = SharedIO()
    except (FileNotFoundError, RuntimeError) as exc:
        print(exc, file=sys.stderr)
        return 1

    seq = DropSequence()
    stop_flag = threading.Event()

    def ticker() -> None:
        last = time.monotonic()
        while not stop_flag.is_set():
            now = time.monotonic()
            dt = now - last
            last = now
            seq.tick(dt)
            if seq.active:
                apply(io, seq)
            io.data.heartbeat_py += 1
            time.sleep(TICK_S)

    thread = threading.Thread(target=ticker, daemon=True)
    thread.start()

    print("Connected to wago_io. Type 'help'.")
    print_status(io, seq)

    try:
        while True:
            # Non-blocking line read so status can stay live if you want.
            ready, _, _ = select.select([sys.stdin], [], [], 0.25)
            if not ready:
                continue
            line = sys.stdin.readline()
            if not line:
                break
            cmd = line.strip().lower()
            if cmd in ("",):
                continue
            if cmd in ("quit", "exit", "q"):
                break
            if cmd == "help":
                print(__doc__)
            elif cmd == "start":
                seq.start()
                io.run()
                apply(io, seq)
                print("sequence START")
            elif cmd == "stop":
                seq.stop()
                io.stop()
                print("sequence STOP")
            elif cmd == "reset":
                seq.reset_counter()
                print("cycle counter RESET")
            elif cmd == "status":
                print_status(io, seq)
            elif cmd == "a":
                seq.stop()
                io.run()
                io.request(1, 0)
                print("jog A")
            elif cmd == "b":
                seq.stop()
                io.run()
                io.request(0, 1)
                print("jog B")
            elif cmd == "off":
                seq.stop()
                io.request(0, 0)
                print("outputs requested OFF (still RUN until 'stop')")
            else:
                print(f"unknown: {cmd}")
    except KeyboardInterrupt:
        print()
    finally:
        seq.stop()
        io.stop()
        stop_flag.set()
        thread.join(timeout=1.0)
        io.close()
        print("CLI stopped, requested STOP.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
