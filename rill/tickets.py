from dataclasses import dataclass, field
from time import monotonic
from .geometry import Span
from .validation import Operation


@dataclass
class Ticket:
    serial: int
    op: Operation
    guard: Span
    revision: int
    received: float = field(default_factory=monotonic)
    state: str = 'waiting'
    started: float | None = None
    ended: float | None = None
    progress: int = 0
    result: dict = field(default_factory=dict)

    def start(self):
        self.started = monotonic()
        self.state = 'running'

    def finish(self, state, result):
        self.ended = monotonic()
        self.state, self.result = state, result

    def receipt(self, now):
        end = self.ended or now
        span = self.op.span
        return dict(id=self.serial, volume=span.volume, start=span.start, end=span.end,
                    kind=self.op.kind, value=self.op.value, pace=self.op.pace,
                    guard=[self.guard.start, self.guard.end], revision=self.revision,
                    state=self.state, progress=self.progress, **self.result,
                    wait_ms=round(((self.started or end) - self.received) * 1000, 3),
                    run_ms=round((end - (self.started or end)) * 1000, 3))
