import re
from dataclasses import dataclass
from .geometry import Span, COUNT, VOLUMES


class Refusal(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def number(data, key, low, high):
    value = data.get(key)
    if type(value) is not int or not low <= value <= high:
        raise Refusal(f'{key} 应为 {low} 到 {high} 的整数')
    return value


def fields(data, allowed):
    if not isinstance(data, dict) or set(data) - set(allowed.split()):
        raise Refusal('请求包含未定义的字段或格式不正确')


@dataclass(frozen=True)
class Operation:
    span: Span
    kind: str
    pace: int
    value: int | None
    expected: str | None


def parse(data):
    fields(data, 'volume start count kind pace value expected')
    kind, volume = data.get('kind'), data.get('volume')
    if volume not in VOLUMES or kind not in ('read', 'fill', 'xor'):
        raise Refusal('卷名或操作不受支持')
    start = number(data, 'start', 0, COUNT - 1)
    end = start + number(data, 'count', 1, 64)
    if end > COUNT:
        raise Refusal('范围超过卷末')
    pace = number({'pace': data.get('pace', 0)}, 'pace', 0, 80)
    if kind == 'read' and ('value' in data or 'expected' in data):
        raise Refusal('读取不接受写入参数')
    value = number(data, 'value', 0, 255) if kind != 'read' else None
    expected = data.get('expected')
    if 'expected' in data and (not isinstance(expected, str) or not re.fullmatch('[0-9a-f]{64}', expected)):
        raise Refusal('前置摘要须为 64 位小写十六进制')
    return Operation(Span(volume, start, end), kind, pace, value, expected)
