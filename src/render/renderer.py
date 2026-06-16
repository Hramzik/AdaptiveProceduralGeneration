import arcade

from src.config.game_config import GameConfig
from src.domain.entities import Bullet, Enemy, ExitPoint, Fairy, Player
from src.domain.enemy_types import EnemyType
from src.domain.geometry import TileRect
from src.domain.level_builder import room_enemies_global, room_fairies_global, room_floor_rect, room_walls_global
from src.domain.level_model import LevelDefinition
from src.systems.visibility_system import VisibilityState

class GameRenderer:
    def __init__(self, config: GameConfig) -> None:
        self.config = config

    def _draw_tile_rect(self, rect: TileRect, color: tuple[int, int, int]) -> None:
        center_x = (rect.x + rect.w / 2.0) * self.config.tile_size_px
        center_y = (rect.y + rect.h / 2.0) * self.config.tile_size_px
        width = rect.w * self.config.tile_size_px
        height = rect.h * self.config.tile_size_px
        arcade.draw_rect_filled(
            arcade.rect.XYWH(
                center_x,
                center_y,
                width,
                height,
            ),
            color,
        )

    def draw_world(self, level: LevelDefinition, visibility: VisibilityState) -> None:
        for room_id, room in level.rooms.items():
            if room_id not in visibility.visible_rooms:
                continue
            self._draw_tile_rect(room_floor_rect(room, self.config), self.config.floor_color)

        for corridor_id, corridor in level.corridors.items():
            if corridor_id not in visibility.visible_corridors:
                continue
            self._draw_tile_rect(corridor.rect, self.config.floor_color)

        for room_id, room in level.rooms.items():
            if room_id not in visibility.visible_rooms:
                continue
            for wall in room_walls_global(room, self.config):
                self._draw_tile_rect(wall, self.config.wall_color)

    def build_enemies(self, level: LevelDefinition) -> list[tuple[str, Enemy]]:
        enemies: list[tuple[str, Enemy]] = []
        size = self.config.tile_size_px * self.config.enemy_size_ratio
        for room_id, room in level.rooms.items():
            for spawn in room_enemies_global(room, self.config):
                enemies.append(
                    (
                        room_id,
                        Enemy(
                            x_px=(spawn.tx + 0.5) * self.config.tile_size_px,
                            y_px=(spawn.ty + 0.5) * self.config.tile_size_px,
                            health=1,
                            size_px=size,
                            enemy_type=spawn.type,
                        ),
                    )
                )
        return enemies

    def build_fairies(self, level: LevelDefinition) -> list[tuple[str, Fairy]]:
        fairies: list[tuple[str, Fairy]] = []
        size = self.config.tile_size_px * 0.5
        for room_id, room in level.rooms.items():
            for fx, fy in room_fairies_global(room, self.config):
                fairies.append(
                    (
                        room_id,
                        Fairy(
                            x_px=(fx + 0.5) * self.config.tile_size_px,
                            y_px=(fy + 0.5) * self.config.tile_size_px,
                            size_px=size,
                        ),
                    )
                )
        return fairies

    def draw_player(self, player: Player) -> None:
        arcade.draw_rect_filled(
            arcade.rect.XYWH(player.x_px, player.y_px, player.size_px, player.size_px),
            self.config.player_color,
        )

    def draw_bullets(self, bullets: list[Bullet]) -> None:
        for bullet in bullets:
            arcade.draw_rect_filled(
                arcade.rect.XYWH(bullet.x_px, bullet.y_px, bullet.size_px, bullet.size_px),
                (240, 220, 60),
            )

    def draw_enemies(self, enemies: list[tuple[str, Enemy]], visibility: VisibilityState) -> None:
        for room_id, enemy in enemies:
            if room_id not in visibility.visible_rooms:
                continue
            color = (
                self.config.shooter_enemy_color
                if enemy.enemy_type == EnemyType.SHOOTER
                else self.config.passive_enemy_color
            )
            arcade.draw_rect_filled(
                arcade.rect.XYWH(enemy.x_px, enemy.y_px, enemy.size_px, enemy.size_px),
                color,
            )

    def draw_fairies(self, fairies: list[tuple[str, Fairy]], visibility: VisibilityState) -> None:
        for room_id, fairy in fairies:
            if room_id not in visibility.visible_rooms:
                continue
            arcade.draw_rect_filled(
                arcade.rect.XYWH(fairy.x_px, fairy.y_px, fairy.size_px, fairy.size_px),
                self.config.fairy_color,
            )

    def draw_exit(self, exit_room_id: str, exit_point: ExitPoint, visibility: VisibilityState) -> None:
        if exit_room_id not in visibility.visible_rooms:
            return
        arcade.draw_rect_filled(
            arcade.rect.XYWH(exit_point.x_px, exit_point.y_px, exit_point.size_px, exit_point.size_px),
            self.config.exit_color,
        )

    def draw_closure_walls(self, closure_wall_rects: list[TileRect]) -> None:
        for rect in closure_wall_rects:
            self._draw_tile_rect(rect, self.config.closure_wall_color)

    def draw_hud(
        self,
        level_number: int,
        fairy_collected: int = 0,
        fairy_total: int = 0,
        player_health: int = 0,
        player_max_health: int = 0,
    ) -> None:
        fairy_text = ""
        if fairy_total > 0:
            fairy_text = f" | Fairies {fairy_collected}/{fairy_total}"
        health_text = ""
        if player_max_health > 0:
            health_text = f" | Health: {player_health}/{player_max_health}"
        arcade.draw_text(
            text=f"Level {level_number + 1} | WASD move | SPACE shoot | Reach green square{fairy_text}{health_text}",
            x=self.config.hud_margin_x,
            y=self.config.window_height - self.config.hud_margin_y,
            color=self.config.text_color,
            font_size=self.config.hud_font_size,
        )
