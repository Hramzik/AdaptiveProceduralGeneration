from src.domain.entities import Player
from src.domain.level_builder import room_origin_tiles
from src.domain.level_model import LevelDefinition
from src.config.game_config import GameConfig

class ObjectiveSystem:
    def __init__(self, config: GameConfig, level: LevelDefinition) -> None:
        self.config = config
        self.level = level

    def exit_center_px(self) -> tuple[float, float]:
        room = self.level.rooms[self.level.exit_room_id]
        ox, oy = room_origin_tiles(room, self.config)
        tx, ty = self.level.exit_local_tile
        center_x = (ox + tx + 0.5) * self.config.tile_size_px
        center_y = (oy + ty + 0.5) * self.config.tile_size_px
        return center_x, center_y

    def is_level_complete(self, player: Player) -> bool:
        ex, ey = self.exit_center_px()
        threshold = self.config.tile_size_px * 0.45
        return abs(player.x_px - ex) <= threshold and abs(player.y_px - ey) <= threshold
