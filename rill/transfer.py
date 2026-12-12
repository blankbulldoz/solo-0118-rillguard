import hashlib
import time
from .geometry import SECTOR


def digest(blocks):
    result = hashlib.sha256()
    for block in blocks:
        result.update(block)
    return result.hexdigest()


def execute(media, op, progress):
    span = op.span
    blocks = [media.read(span.volume, i) for i in span.indices()]
    before = digest(blocks)
    if op.expected is not None and op.expected != before:
        return 'mismatch', dict(before=before, after=before, heads=[b[0] for b in blocks])
    if op.kind == 'xor':
        table = bytes(i ^ op.value for i in range(256))
    for slot, i in enumerate(span.indices()):
        if op.pace:
            time.sleep(op.pace / 1000)
        if op.kind == 'fill':
            blocks[slot] = bytes([op.value]) * SECTOR
        elif op.kind == 'xor':
            blocks[slot] = blocks[slot].translate(table)
        if op.kind != 'read':
            media.write(span.volume, i, blocks[slot])
        progress(slot + 1)
    return 'done', dict(before=before, after=digest(blocks), heads=[b[0] for b in blocks])
