from dataclasses import dataclass

from src.config.game_config import GameConfig
from src.domain.entities import Bullet, Enemy, Player
from src.domain.enemy_behavior import ShooterEnemyBehavior
from src.systems.bullet_system import BulletSystem
from src.systems.collision_system import CollisionSystem
from src.systems.visibility_system import VisibilityState

class EnemySystem:
    def __init__(
        self,
        config: GameConfig,
        bullet_system: BulletSystem,
        enemy_behavior: ShooterEnemyBehavior,
    ) -> None:
        self.config = config
        self.bullet_system = bullet_system
        self.enemy_behavior = enemy_behavior
        self.collision_system = CollisionSystem(tile_size_px=config.tile_size_px)

    def update(self, enemies: list[tuple[str, Enemy]], player: Player, wall_rects: list, floor_rects: list, visibility_state: VisibilityState, delta_time: float) -> list[Bullet]:
        from src.domain.enemy_types import EnemyType
        bullets: list[Bullet] = []
        for room_id, enemy in enemies:
            if enemy.enemy_type != EnemyType.SHOOTER:
                continue

            can_see_player = self.enemy_behavior.can_see_player(enemy, player, wall_rects, floor_rects)
            is_enemy_visible = room_id in visibility_state.visible_rooms
            should_shoot = self.enemy_behavior.update(enemy, player, delta_time, can_see_player, is_enemy_visible)
            if not should_shoot:
                continue

            dir_x, dir_y = self.enemy_behavior.player_direction(enemy, player)

            bullets.append(
                self.bullet_system.spawn_bullet_at(
                    x_px=enemy.x_px,
                    y_px=enemy.y_px,
                    dir_x=dir_x,
                    dir_y=dir_y,
                    speed_px=self.config.enemy_bullet_speed_px,
                    size_px=self.config.tile_size_px * self.config.bullet_size_ratio,
                    offset=enemy.size_px / 2 + 2.0,
                )
            )

        return bullets

    def check_contact_damage(
        self,
        enemies: list[tuple[str, Enemy]],
        player: Player,
        delta_time: float,
    ) -> int:

        total_damage = 0
        interval = self.config.enemy_contact_damage_interval_seconds
        player_bbox = self.collision_system._player_bbox(player)
        for _room_id, enemy in enemies:
            if enemy.health <= 0:
                enemy.contact_damage_timer = 0.0
                continue
            enemy_bbox = self.collision_system._enemy_bbox(enemy)
            if self.collision_system._aabb_intersect(enemy_bbox, player_bbox):
                enemy.contact_damage_timer -= delta_time
                if enemy.contact_damage_timer <= 0.0:
                    total_damage += 1
                    enemy.contact_damage_timer = interval
            else:
                enemy.contact_damage_timer = 0.0
        return total_damage
