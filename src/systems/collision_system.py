from src.domain.entities import Bullet, Enemy, Player
from src.domain.geometry import TileRect

class CollisionSystem:
    def __init__(self, tile_size_px: int) -> None:
        self.tile_size_px = tile_size_px

    @staticmethod
    def _aabb_intersect(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        return ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1

    def _to_px_rect(self, rect: TileRect) -> tuple[float, float, float, float]:
        x1 = rect.x * self.tile_size_px
        y1 = rect.y * self.tile_size_px
        x2 = (rect.x + rect.w) * self.tile_size_px
        y2 = (rect.y + rect.h) * self.tile_size_px
        return x1, y1, x2, y2

    def _get_bbox(self, x_px: float, y_px: float, size_px: float) -> tuple[float, float, float, float]:
        half = size_px / 2.0
        return (x_px - half, y_px - half, x_px + half, y_px + half)

    def _player_bbox(self, player: Player) -> tuple[float, float, float, float]:
        half = player.size_px / 2.0
        return (player.x_px - half, player.y_px - half, player.x_px + half, player.y_px + half)

    def _enemy_bbox(self, enemy: Enemy) -> tuple[float, float, float, float]:
        half = enemy.size_px / 2.0
        return (enemy.x_px - half, enemy.y_px - half, enemy.x_px + half, enemy.y_px + half)

    def _bullet_bbox(self, bullet: Bullet) -> tuple[float, float, float, float]:
        half = bullet.size_px / 2.0
        return (bullet.x_px - half, bullet.y_px - half, bullet.x_px + half, bullet.y_px + half)

    def _is_inside_of_any(
        self,
        bbox: tuple[float, float, float, float],
        rects_px: list[tuple[float, float, float, float]],
    ) -> bool:
        x1, y1, x2, y2 = bbox
        corners = [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]
        for cx, cy in corners:
            inside_any = any(rx1 <= cx <= rx2 and ry1 <= cy <= ry2 for rx1, ry1, rx2, ry2 in rects_px)
            if not inside_any:
                return False
        return True

    def _does_intersect_any(
        self,
        bbox: tuple[float, float, float, float],
        rects_px: list[tuple[float, float, float, float]],
    ) -> bool:
        return any(self._aabb_intersect(bbox, rect) for rect in rects_px)

    def first_collision_index(self, bbox: tuple[float, float, float, float], bboxes: list[tuple[float, float, float, float]]) -> int | None:
        for index, other_bbox in enumerate(bboxes):
            if self._aabb_intersect(bbox, other_bbox):
                return index
        return None

    def is_inside_of_any(
        self,
        bbox: tuple[float, float, float, float],
        rects: list[TileRect],
    ) -> bool:
        rects_px = [self._to_px_rect(rect) for rect in rects]
        return self._is_inside_of_any(bbox, rects_px)

    def does_intersect_any(
        self,
        bbox: tuple[float, float, float, float],
        rects: list[TileRect],
    ) -> bool:
        rects_px = [self._to_px_rect(rect) for rect in rects]
        return self._does_intersect_any(bbox, rects_px)

    def resolve_player_move(
        self,
        player: Player,
        target_x_px: float,
        target_y_px: float,
        floor_rects: list[TileRect],
        wall_rects: list[TileRect],
    ) -> tuple[float, float]:
        new_x = player.x_px
        new_y = player.y_px

        cand_bbox_x = self._get_bbox(target_x_px, new_y, player.size_px)
        if self.is_inside_of_any(cand_bbox_x, floor_rects) and not self.does_intersect_any(cand_bbox_x, wall_rects):
            new_x = target_x_px

        cand_bbox_y = self._get_bbox(new_x, target_y_px, player.size_px)
        if self.is_inside_of_any(cand_bbox_y, floor_rects) and not self.does_intersect_any(cand_bbox_y, wall_rects):
            new_y = target_y_px

        return new_x, new_y
