from collections import deque
from .geometry import WIDTHS
from .validation import number, fields, Refusal


class Profiles:
    def __init__(self):
        self.history = deque([dict(revision=1, width=16, source='boot')], maxlen=32)

    @property
    def current(self):
        return self.history[-1]

    def change(self, data, undo=False):
        fields(data, 'revision' if undo else 'revision width')
        base = number(data, 'revision', 1, 2**53 - 1)
        if base != self.current['revision']:
            raise Refusal('保护代已变化，请刷新后重新确认', 409)
        if undo:
            if len(self.history) < 2:
                raise Refusal('还没有可复原的保护代', 409)
            prior = self.history[-2]
            width, source = prior['width'], prior['revision']
        else:
            width, source = number(data, 'width', 1, 64), 'set'
            if width not in WIDTHS:
                raise Refusal('格宽只能选 1、4、16、64')
        self.history.append(dict(revision=base + 1, width=width, source=source))
        return self.current
