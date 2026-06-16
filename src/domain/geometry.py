from dataclasses import dataclass

@dataclass(frozen=True)
class TileRect:
    x: int
    y: int
    w: int
    h: int

    def contains_tile_point(self, tx: float, ty: float) -> bool:
        return self.x <= tx < self.x + self.w and self.y <= ty < self.y + self.h
