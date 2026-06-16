from src.domain.entities import Player

class MovementSystem:
    def move_player(
        self,
        player: Player,
        move_vec: tuple[float, float],
        dt: float,
    ) -> tuple[float, float]:
        return (
            player.x_px + move_vec[0] * player.speed_px * dt,
            player.y_px + move_vec[1] * player.speed_px * dt,
        )
