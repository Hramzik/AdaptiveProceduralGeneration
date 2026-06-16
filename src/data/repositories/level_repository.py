from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol

from src.config.game_config import GameConfig
from src.data.levels.level_01_manual import build_level_01
from src.domain.level_builder import validate_level_connectivity
from src.domain.level_model import LevelDefinition

if TYPE_CHECKING:
    from src.domain.room_pool import RoomPool

@dataclass
class LevelGenerationContext:

    room_pool: "RoomPool | None" = field(default=None)

class LevelRepository(Protocol):
    def initial_level(self, config: GameConfig) -> LevelDefinition: ...
    def next_level(self, config: GameConfig, context: LevelGenerationContext) -> LevelDefinition | None: ...

class ManualLevelRepository:
    def initial_level(self, config: GameConfig) -> LevelDefinition:
        level = build_level_01(config)
        validate_level_connectivity(level)
        return level

    def next_level(self, config: GameConfig, context: LevelGenerationContext) -> LevelDefinition | None:
        return None
