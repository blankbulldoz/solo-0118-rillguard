import os
import tempfile
from contextlib import ExitStack
from .geometry import VOLUMES, SECTOR, COUNT


class Scratch:
    def __init__(self):
        self.resources = ExitStack()
        self.fd = {}
        try:
            for volume in VOLUMES:
                file = self.resources.enter_context(tempfile.TemporaryFile(buffering=0))
                self.fd[volume] = file.fileno()
                for index in range(COUNT):
                    value = index if volume == 'jade' else 255 - index
                    self.write(volume, index, bytes([value]) * SECTOR)
        except Exception:
            self.close()
            raise

    def read(self, volume, index):
        block = os.pread(self.fd[volume], SECTOR, index * SECTOR)
        if len(block) != SECTOR:
            raise OSError('扇区短读')
        return block

    def write(self, volume, index, block):
        offset = index * SECTOR
        while block:
            count = os.pwrite(self.fd[volume], block, offset)
            if count <= 0:
                raise OSError('扇区写入未推进')
            offset += count
            block = block[count:]

    def close(self):
        self.resources.close()
