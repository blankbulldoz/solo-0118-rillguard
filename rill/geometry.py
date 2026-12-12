from dataclasses import dataclass

SECTOR = 4096
COUNT = 256
VOLUMES = ('jade', 'rust')
WIDTHS = (1, 4, 16, 64)


@dataclass(frozen=True)
class Span:
    volume: str
    start: int
    end: int

    def cover(self, width):
        return Span(self.volume, self.start // width * width,
                    (self.end + width - 1) // width * width)

    def overlaps(self, other):
        return (self.volume == other.volume and self.start < other.end
                and other.start < self.end)

    def indices(self):
        return range(self.start, self.end)
