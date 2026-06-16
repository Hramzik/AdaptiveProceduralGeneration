from dataclasses import dataclass, field

from src.config.game_config import GameConfig
from src.domain.level_builder import build_adjacency, room_floor_rect
from src.domain.level_model import LevelDefinition

@dataclass
class VisibilityState:
    visible_rooms: set[str] = field(default_factory=set)
    visible_corridors: set[str] = field(default_factory=set)

class VisibilitySystem:
    def __init__(self, config: GameConfig, level: LevelDefinition) -> None:
        self.config = config
        self.level = level
        self.adjacency = build_adjacency(level)

    def initialize(self) -> VisibilityState:
        state = VisibilityState(visible_rooms={self.level.start_room_id}, visible_corridors=set())
        start_node = self.level.room_node(self.level.start_room_id)
        for neighbor in self.adjacency.get(start_node, set()):
            if neighbor.startswith("corridor:"):
                state.visible_corridors.add(neighbor.split(":", 1)[1])
        return state

    def resolve_node_at_position(self, x_px: float, y_px: float) -> str | None:
        tx = x_px / self.config.tile_size_px
        ty = y_px / self.config.tile_size_px

        for room_id, room in self.level.rooms.items():
            rect = room_floor_rect(room, self.config)
            if rect.contains_tile_point(tx, ty):
                return self.level.room_node(room_id)

        for corridor_id, corridor in self.level.corridors.items():
            if corridor.rect.contains_tile_point(tx, ty):
                return self.level.corridor_node(corridor_id)

        return None

    def reveal_from_node(self, node: str, state: VisibilityState) -> None:
        self._reveal_node(node, state)
        for neighbor in self.adjacency.get(node, set()):
            self._reveal_node(neighbor, state)

    def _reveal_node(self, node: str, state: VisibilityState) -> None:
        node_type, node_id = node.split(":", 1)
        if node_type == "room":
            state.visible_rooms.add(node_id)
        elif node_type == "corridor":
            state.visible_corridors.add(node_id)
