from itertools import chain


def conflicts(a, b):
    return (a.op.kind != 'read' or b.op.kind != 'read') and a.guard.overlaps(b.guard)


def blockers(item, running, waiting):
    for other in chain(running.values(), waiting.values()):
        if other.serial == item.serial:
            break
        if conflicts(item, other):
            yield other.serial


def eligible(running, waiting):
    # Earlier waiters keep their place even when blocked by another operation.
    for item in waiting.values():
        if next(blockers(item, running, waiting), None) is None:
            return item
    return None
