from dataclasses import dataclass

from src.domain.entities import Bullet, Enemy, Player
from src.domain.geometry import TileRect
from src.systems.collision_system import CollisionSystem

@dataclass
class BulletUpdateResult:
    bullets_to_despawn: list[Bullet]
    enemies_to_despawn: list[Enemy]
    player_damage_taken: int = 0

class BulletSystem:
    def __init__(self, tile_size_px: int) -> None:
        self.tile_size_px = tile_size_px
        self.collision_system = CollisionSystem(tile_size_px=tile_size_px)

    def spawn_bullet(self, player: Player, speed_px: float, size_px: float, offset: float) -> Bullet:
        dx, dy = player.last_direction
        return self.spawn_bullet_at(
            x_px=player.x_px,
            y_px=player.y_px,
            dir_x=dx,
            dir_y=dy,
            speed_px=speed_px,
            size_px=size_px,
            offset=offset,
        )

    def spawn_bullet_at(
        self,
        x_px: float,
        y_px: float,
        dir_x: float,
        dir_y: float,
        speed_px: float,
        size_px: float,
        offset: float,
    ) -> Bullet:
        return Bullet(
            x_px=x_px + (size_px / 2 + offset) * dir_x,
            y_px=y_px + (size_px / 2 + offset) * dir_y,
            size_px=size_px,
            dir_x=dir_x,
            dir_y=dir_y,
            speed_px=speed_px,
        )

    def move_bullets(self, bullets: list[Bullet], dt: float) -> None:
        for bullet in bullets:
            bullet.x_px += bullet.dir_x * bullet.speed_px * dt
            bullet.y_px += bullet.dir_y * bullet.speed_px * dt

    def resolve_bullet_collisions(
        self,
        bullets: list[Bullet],
        player: Player,
        enemies: list[Enemy],
        floor_rects: list[TileRect],
        wall_rects: list[TileRect],
    ) -> BulletUpdateResult:
        bullets_to_despawn: list[Bullet] = []
        enemies_to_despawn: list[tuple[str, Enemy]] = []
        enemy_hits: dict[int, int] = {}
        player_hits: int = 0

        for bullet in bullets:
            bullet_box = self.collision_system._bullet_bbox(bullet)
            if self.collision_system.does_intersect_any(bullet_box, wall_rects):
                bullets_to_despawn.append(bullet)
                continue

            hit_enemy_index = self._find_enemy_collision(bullet_box, enemies)
            if hit_enemy_index is not None:
                enemy_hits[hit_enemy_index] = enemy_hits.get(hit_enemy_index, 0) + 1
                bullets_to_despawn.append(bullet)
                continue

            if self.collision_system._aabb_intersect(bullet_box, self.collision_system._player_bbox(player)):
                bullets_to_despawn.append(bullet)
                player_hits += 1
                continue

            if not self.collision_system.is_inside_of_any(bullet_box, floor_rects):
                bullets_to_despawn.append(bullet)
                continue

        for index, enemy in enumerate(enemies):
            damage = enemy_hits.get(index, 0)
            if damage <= 0:
                continue
            enemy.health -= damage
            if enemy.health <= 0:
                enemies_to_despawn.append(enemy)

        return BulletUpdateResult(
            bullets_to_despawn=bullets_to_despawn,
            enemies_to_despawn=enemies_to_despawn,
            player_damage_taken=player_hits,
        )

    def _find_enemy_collision(self, bullet_box: tuple[float, float, float, float], enemies: list[Enemy]) -> int | None:
        bboxes = [self.collision_system._enemy_bbox(enemy) for enemy in enemies]
        return self.collision_system.first_collision_index(bullet_box, bboxes)

    def bullets_alive(self, bullets: list[Bullet], floor_rects: list[TileRect], wall_rects: list[TileRect]) -> list[Bullet]:
        alive: list[Bullet] = []
        for bullet in bullets:
            bbox = self.collision_system._bullet_bbox(bullet)
            if self.collision_system.does_intersect_any(bbox, wall_rects):
                continue
            if not self.collision_system.is_inside_of_any(bbox, floor_rects):
                continue
            alive.append(bullet)
        return alive
