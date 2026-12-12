import os
import resource
import sys
import time
import uuid
from pathlib import Path


class Identity:
    def __init__(self):
        self.instance = uuid.uuid4().hex
        self.birth = time.monotonic()

    def sample(self):
        usage = resource.getrusage(resource.RUSAGE_SELF)
        scale = 1024 if sys.platform == 'darwin' else 1
        sample = dict(instance=self.instance, pid=os.getpid(),
                      uptime=round(time.monotonic() - self.birth, 2),
                      cpu_ms=round((usage.ru_utime + usage.ru_stime) * 1000),
                      peak_kib=int(usage.ru_maxrss / scale))
        try:
            lines = Path('/proc/self/io').read_text().splitlines()
            sample['io'] = {k: int(v) for k, v in (line.split(':') for line in lines)}
        except OSError:
            sample['io'] = None
        return sample
