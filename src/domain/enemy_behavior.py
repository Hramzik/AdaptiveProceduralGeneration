from dataclasses import dataclass

from src.config.game_config import GameConfig
from src.domain.entities import Enemy, Player
from src.domain.enemy_types import EnemyType
from src.domain.geometry import TileRect
from src.systems.collision_system import CollisionSystem

@dataclass
class ShooterEnemyBehavior:
    config: GameConfig

    def can_see_player(self, enemy: Enemy, player: Player, wall_rects: list[TileRect], floor_rects: list[TileRect]) -> bool:
        start_x, start_y = enemy.x_px, enemy.y_px
        end_x, end_y = player.x_px, player.y_px
        collision_system = CollisionSystem(self.config.tile_size_px)

        segments = 16
        for step in range(1, segments + 1):
            t = step / segments
            sample_x = start_x + (end_x - start_x) * t
            sample_y = start_y + (end_y - start_y) * t
            sample_bbox = (sample_x, sample_y, sample_x, sample_y)
            if collision_system.is_inside_of_any(sample_bbox, wall_rects):
                return False
            if not collision_system.is_inside_of_any(sample_bbox, floor_rects):
                return False
        return True

    def update(self, enemy: Enemy, player: Player, dt: float, can_see_player: bool, is_enemy_visible: bool) -> bool:
        if enemy.enemy_type != EnemyType.SHOOTER or not is_enemy_visible:
            return False

        enemy.shoot_timer += dt
        if enemy.shoot_timer < self.config.enemy_shot_interval_seconds:
            return False

        if not can_see_player:
            enemy.alert_timer = 0.0
            return False

        enemy.alert_timer += dt
        if enemy.alert_timer < self.config.enemy_alert_delay_seconds:
            return False

        enemy.shoot_timer = 0.0
        return True

    def player_direction(self, enemy: Enemy, player: Player) -> tuple[float, float]:
        dx = player.x_px - enemy.x_px
        dy = player.y_px - enemy.y_px
        length = (dx * dx + dy * dy) ** 0.5
        if length == 0.0:
            return 0.0, 0.0
        return dx / length, dy / length

    def _point_in_rect(self, x: float, y: float, rect: TileRect) -> bool:
        left = rect.x * self.config.tile_size_px
        bottom = rect.y * self.config.tile_size_px
        right = left + rect.w * self.config.tile_size_px
        top = bottom + rect.h * self.config.tile_size_px
        return left <= x <= right and bottom <= y <= top
