"""Drop-test sequence.

Timing lives here, not in C. C only applies the latest out_a / out_b.

A full cycle is: A on, pause, B on, pause.
Extend this by editing PHASES or adding new Sequence subclasses later.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Phase:
    name: str
    duration_s: float
    out_a: int
    out_b: int
    counts_as_cycle: bool = False


# Default chair-stroke profile. GUI will eventually load this from a file.
PHASES: List[Phase] = [
    Phase("A_ON", 3.0, 1, 0),
    Phase("PAUSE_1", 3.0, 0, 0),
    Phase("B_ON", 3.0, 0, 1),
    Phase("PAUSE_2", 3.0, 0, 0, counts_as_cycle=True),
]


class DropSequence:
    def __init__(self, phases: Optional[List[Phase]] = None):
        self.phases = list(phases or PHASES)
        self.active = False
        self.cycle_count = 0
        self._index = 0
        self._elapsed = 0.0

    def start(self) -> None:
        self.active = True
        self._index = 0
        self._elapsed = 0.0

    def stop(self) -> None:
        self.active = False
        self._elapsed = 0.0

    def reset_counter(self) -> None:
        self.cycle_count = 0

    def current_phase(self) -> Optional[Phase]:
        if not self.active:
            return None
        return self.phases[self._index]

    def outputs(self) -> tuple[int, int]:
        phase = self.current_phase()
        if phase is None:
            return 0, 0
        return phase.out_a, phase.out_b

    def tick(self, dt: float) -> None:
        """Advance by dt seconds. Call from the CLI/GUI timer."""
        if not self.active or not self.phases:
            return

        self._elapsed += dt
        phase = self.phases[self._index]
        if self._elapsed < phase.duration_s:
            return

        if phase.counts_as_cycle:
            self.cycle_count += 1

        self._elapsed = 0.0
        self._index = (self._index + 1) % len(self.phases)
