from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from src.domain.enemy_types import EnemySpawn, EnemyType
from src.domain.geometry import TileRect
from src.domain.level_model import RoomDefinition

if TYPE_CHECKING:
    import random as _random_module
    from src.config.game_config import GameConfig
    from src.domain.level_model import LevelDefinition

@dataclass
class RoomGenotype:

    enemy_count: int
    shooter_ratio: float
    walls: list[TileRect] = field(default_factory=list)

    enemy_spawns: list[EnemySpawn] = field(default_factory=list)

    def to_room_definition(
        self,
        room_id: str,
        grid_x: int,
        grid_y: int,
        level: "LevelDefinition",
        config: "GameConfig",
        rng: random.Random,
    ) -> RoomDefinition:

        from src.domain.room_layout import (
            room_reachable_tiles_local,
            room_walls_are_valid,
        )

        proto = RoomDefinition(
            room_id=room_id,
            grid_x=grid_x,
            grid_y=grid_y,
            walls_local=list(self.walls),
            enemies_local=[],
            fairies_local=[],
        )

        valid_walls = self.walls
        if not room_walls_are_valid(valid_walls, proto, level, config):
            valid_walls = []

        proto = RoomDefinition(
            room_id=room_id,
            grid_x=grid_x,
            grid_y=grid_y,
            walls_local=list(valid_walls),
            enemies_local=[],
            fairies_local=[],
        )

        reachable = list(room_reachable_tiles_local(proto, config))
        rng.shuffle(reachable)

        n_enemies = max(0, self.enemy_count)
        n_shooters = round(n_enemies * max(0.0, min(1.0, self.shooter_ratio)))
        n_passive = n_enemies - n_shooters

        enemies: list[EnemySpawn] = []
        used: set[tuple[int, int]] = set()
        for _ in range(n_enemies):
            if not reachable:
                break
            tx, ty = reachable.pop()
            used.add((tx, ty))
            if n_shooters > 0:
                enemies.append(EnemySpawn(tx=tx, ty=ty, type=EnemyType.SHOOTER))
                n_shooters -= 1
            else:
                enemies.append(EnemySpawn(tx=tx, ty=ty, type=EnemyType.PASSIVE))

        fairies: list[tuple[int, int]] = []
        remaining = [t for t in reachable if t not in used]
        if remaining:
            fx, fy = remaining[0]
            fairies.append((fx, fy))

        return RoomDefinition(
            room_id=room_id,
            grid_x=grid_x,
            grid_y=grid_y,
            walls_local=list(valid_walls),
            enemies_local=enemies,
            fairies_local=fairies,
        )

    @classmethod
    def from_room_definition(cls, room: RoomDefinition) -> "RoomGenotype":

        enemies = room.enemies_local
        n_total = len(enemies)
        n_shooters = sum(1 for e in enemies if e.type == EnemyType.SHOOTER)
        shooter_ratio = (n_shooters / n_total) if n_total > 0 else 0.0

        return cls(
            enemy_count=n_total,
            shooter_ratio=shooter_ratio,
            walls=list(room.walls_local),
            enemy_spawns=list(enemies),
        )
