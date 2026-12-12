from collections import Counter, deque
from math import ceil


class Completions:
    def __init__(self):
        self.recent = {}
        self.finished = 0
        self.totals = Counter()
        self.waits = deque(maxlen=100)

    def record(self, item, state, result):
        item.finish(state, result)
        self.finished += 1
        self.totals[state] += 1
        if item.started is not None:
            self.waits.append((item.started - item.received) * 1000)
        if state == 'done':
            self.totals['sectors'] += item.progress
        self.recent[item.serial] = item
        if len(self.recent) > 512:
            del self.recent[next(iter(self.recent))]

    def summary(self):
        p95 = sorted(self.waits)[ceil(len(self.waits) * .95) - 1] if self.waits else None
        return dict(finished=self.finished, oldest_after=self.finished - len(self.recent),
                    totals=dict(self.totals), samples=len(self.waits),
                    p95=None if p95 is None else round(p95, 2))
