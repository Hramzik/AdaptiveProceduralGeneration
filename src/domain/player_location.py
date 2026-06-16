from dataclasses import dataclass

from src.domain.entities import Player
from src.systems.visibility_system import VisibilitySystem, VisibilityState

@dataclass
class PlayerLocationEvents:
    entered_room: str | None
    left_room: str | None
    current_room_id: str | None

class PlayerLocationTracker:

    def __init__(self) -> None:
        self._previous_room_id: str | None = None

    def update(
        self,
        player: Player,
        visibility_system: VisibilitySystem,
        visibility_state: VisibilityState,
    ) -> PlayerLocationEvents:

        node = visibility_system.resolve_node_at_position(player.x_px, player.y_px)
        visibility_system.reveal_from_node(node, visibility_state)

        current_room_id: str | None = None
        if node is not None and node.startswith("room:"):
            current_room_id = node.split(":", 1)[1]

        prev = self._previous_room_id
        changed = current_room_id != prev

        entered_room = current_room_id if (changed and current_room_id is not None) else None
        left_room = prev if (changed and prev is not None) else None

        self._previous_room_id = current_room_id
        return PlayerLocationEvents(
            entered_room=entered_room,
            left_room=left_room,
            current_room_id=current_room_id,
        )

    def reset(self) -> None:

        self._previous_room_id = None
