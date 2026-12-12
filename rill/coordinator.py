from threading import Condition, Thread
from time import monotonic
from .arbitration import eligible, blockers
from .completions import Completions
from .media import Scratch
from .policy import Profiles
from .process import Identity
from .tickets import Ticket
from .transfer import execute
from .validation import Refusal, parse


class Coordinator:
    def __init__(self):
        self.signal = Condition()
        self.media = Scratch()
        self.profiles, self.completions, self.identity = Profiles(), Completions(), Identity()
        self.waiting, self.running = {}, {}
        self.last = 0
        self.closing = False
        self.workers = [Thread(target=self._serve, name=f'rill-{i}', daemon=True) for i in range(4)]
        for worker in self.workers:
            worker.start()

    def submit(self, data):
        op = parse(data)
        with self.signal:
            if self.closing or len(self.waiting) + len(self.running) >= 128:
                raise Refusal('没有可用排队空间', 503)
            self.last += 1
            profile = self.profiles.current
            item = Ticket(self.last, op, op.span.cover(profile['width']), profile['revision'])
            self.waiting[item.serial] = item
            self.signal.notify_all()
            return item.receipt(monotonic())

    def _serve(self):
        while True:
            with self.signal:
                while (item := eligible(self.running, self.waiting)) is None:
                    if self.closing and not self.waiting:
                        return
                    self.signal.wait()
                self.running[item.serial] = self.waiting.pop(item.serial)
                item.start()
            try:
                state, result = execute(self.media, item.op, lambda n: self._advance(item, n))
            except OSError as exc:
                state, result = 'failed', {'error': f'卷访问失败，系统错误号 {exc.errno}'}
            with self.signal:
                del self.running[item.serial]
                self.completions.record(item, state, result)
                self.signal.notify_all()

    def _advance(self, item, value):
        with self.signal:
            item.progress = value

    def _lookup(self, serial):
        item = self.waiting.get(serial) or self.running.get(serial) or self.completions.recent.get(serial)
        if not item:
            raise Refusal('票号不存在或回执已淘汰', 404)
        return item

    def inspect(self, serial, timeout):
        with self.signal:
            item = self._lookup(serial)
            self.signal.wait_for(lambda: item.ended is not None, timeout)
            return item.receipt(monotonic())

    def withdraw(self, serial):
        with self.signal:
            item = self._lookup(serial)
            if item.state != 'waiting':
                raise Refusal('只能撤回尚在等待的操作', 409)
            del self.waiting[serial]
            self.completions.record(item, 'cancelled', {})
            self.signal.notify_all()
            return item.receipt(monotonic())

    def tune(self, data, undo):
        with self.signal:
            settings = self.profiles.change(data, undo)
            return dict(**settings, running=list(self.running), waiting=list(self.waiting),
                        through=self.last, instance=self.identity.instance)

    def view(self):
        sample = self.identity.sample()
        with self.signal:
            now = monotonic()
            live = [i.receipt(now) for i in self.running.values()]
            for item in self.waiting.values():
                live.append(dict(**item.receipt(now),
                                 blockers=list(blockers(item, self.running, self.waiting))))
            latest = list(self.completions.recent.values())[-24:]
            return dict(process=sample, profile=self.profiles.current, through=self.last,
                        history=list(self.profiles.history), live=live, slots=len(self.workers),
                        recent=[i.receipt(now) for i in reversed(latest)], **self.completions.summary())

    def close(self):
        with self.signal:
            self.closing = True
            self.signal.notify_all()
        for worker in self.workers:
            worker.join()
        self.media.close()
