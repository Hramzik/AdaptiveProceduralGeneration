from dataclasses import dataclass, field

from src.config.game_config import GameConfig
from src.domain.entities import Enemy, Player
from src.domain.geometry import TileRect
from src.domain.level_builder import room_corridor_entrance_walls, room_floor_rect
from src.domain.level_model import LevelDefinition, RoomDefinition
from src.systems.collision_system import CollisionSystem

@dataclass
class RoomClosureEvents:

    just_locked: list[str] = field(default_factory=list)
    just_cleared: list[str] = field(default_factory=list)

class RoomClosureSystem:
    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.collision_system = CollisionSystem(tile_size_px=config.tile_size_px)
        self.locked_room_ids: set[str] = set()
        self.closure_wall_rects: list[TileRect] = []

    def reset(self) -> None:
        self.locked_room_ids.clear()
        self.closure_wall_rects = []

    def update(
        self,
        current_room_id: str | None,
        player: Player,
        enemies: list[tuple[str, Enemy]],
        level: LevelDefinition,
    ) -> RoomClosureEvents:
        just_locked: list[str] = []

        if (
            current_room_id is not None
            and current_room_id not in self.locked_room_ids
            and self._player_fully_inside_room(player, level.rooms[current_room_id])
            and self._room_has_active_enemies(current_room_id, enemies)
        ):
            self.locked_room_ids.add(current_room_id)
            just_locked.append(current_room_id)

        still_active = {
            room_id
            for room_id in self.locked_room_ids
            if self._room_has_active_enemies(room_id, enemies)
        }
        just_cleared = [room_id for room_id in self.locked_room_ids if room_id not in still_active]
        self.locked_room_ids = still_active

        self.closure_wall_rects = []
        for room_id in self.locked_room_ids:
            room = level.rooms[room_id]
            self.closure_wall_rects.extend(
                room_corridor_entrance_walls(room, room_id, level, self.config)
            )

        return RoomClosureEvents(just_locked=just_locked, just_cleared=just_cleared)

    def _room_has_active_enemies(self, room_id: str, enemies: list[tuple[str, Enemy]]) -> bool:
        return any(room_id == enemy_room_id and enemy.health > 0 for enemy_room_id, enemy in enemies)

    def _player_fully_inside_room(self, player: Player, room: RoomDefinition) -> bool:
        player_bbox = self.collision_system._player_bbox(player)
        room_bbox = self._room_bbox(room_floor_rect(room, self.config))
        return (
            player_bbox[0] >= room_bbox[0]
            and player_bbox[1] >= room_bbox[1]
            and player_bbox[2] <= room_bbox[2]
            and player_bbox[3] <= room_bbox[3]
        )

    def _room_bbox(self, room: TileRect) -> tuple[float, float, float, float]:
        x1 = room.x * self.config.tile_size_px
        y1 = room.y * self.config.tile_size_px
        x2 = x1 + room.w * self.config.tile_size_px
        y2 = y1 + room.h * self.config.tile_size_px
        return x1, y1, x2, y2
