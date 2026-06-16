from src.config.game_config import GameConfig
from src.domain.entities import Fairy, Player
from src.systems.collision_system import CollisionSystem

class FairySystem:
    def __init__(self, config: GameConfig) -> None:
        self.collision_system = CollisionSystem(tile_size_px=config.tile_size_px)

    def collect_fairies(self, player: Player, fairies: list[tuple[str, Fairy]]) -> list[tuple[str, Fairy]]:
        player_bbox = self.collision_system._get_bbox(player.x_px, player.y_px, player.size_px)
        collected: list[tuple[str, Fairy]] = []
        for fairy_entry in fairies:
            _, fairy = fairy_entry
            fairy_bbox = self.collision_system._get_bbox(fairy.x_px, fairy.y_px, fairy.size_px)
            if self.collision_system._aabb_intersect(player_bbox, fairy_bbox):
                collected.append(fairy_entry)
        return collected
