from dataclasses import dataclass, field

from src.domain.enemy_types import EnemySpawn
from src.domain.geometry import TileRect

@dataclass(frozen=True)
class RoomDefinition:
    room_id: str
    grid_x: int
    grid_y: int
    walls_local: list[TileRect]
    enemies_local: list[EnemySpawn]
    fairies_local: list[tuple[int, int]] = field(default_factory=list)

@dataclass(frozen=True)
class CorridorDefinition:
    corridor_id: str
    room_a: str
    room_b: str
    rect: TileRect

@dataclass(frozen=True)
class LevelDefinition:
    level_id: str
    rooms: dict[str, RoomDefinition]
    corridors: dict[str, CorridorDefinition]
    start_room_id: str
    start_local_tile: tuple[int, int]
    exit_room_id: str
    exit_local_tile: tuple[int, int]

    def room_node(self, room_id: str) -> str:
        return f"room:{room_id}"

    def corridor_node(self, corridor_id: str) -> str:
        return f"corridor:{corridor_id}"
