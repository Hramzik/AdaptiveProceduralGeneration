from src.config import controls

class PlayerInputSystem:
    def movement_vector(self, pressed_keys: set[int]) -> tuple[float, float]:
        dx = 0.0
        dy = 0.0

        if any(key in pressed_keys for key in controls.MOVE_LEFT):
            dx -= 1.0
        if any(key in pressed_keys for key in controls.MOVE_RIGHT):
            dx += 1.0
        if any(key in pressed_keys for key in controls.MOVE_UP):
            dy += 1.0
        if any(key in pressed_keys for key in controls.MOVE_DOWN):
            dy -= 1.0

        if dx != 0.0 and dy != 0.0:
            norm = 2 ** 0.5
            return dx / norm, dy / norm
        return dx, dy

    def get_player_direction(self, pressed_keys: set[int], current_direction: tuple[int, int]) -> tuple[int, int]:
        if (movement_vector := self.movement_vector(pressed_keys)) != (0.0, 0.0):
            return movement_vector
        return current_direction
