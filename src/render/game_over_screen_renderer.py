import arcade

from src.config.game_config import GameConfig

class GameOverScreenRenderer:
    def __init__(self, config: GameConfig) -> None:
        self.config = config

    def draw(self) -> None:
        self.draw_message()

    def draw_message(self) -> None:
        arcade.draw_text(
            "You died!",
            self.config.window_width / 2,
            self.config.window_height / 2 + 20,
            self.config.text_color,
            font_size=36,
            anchor_x="center",
            anchor_y="center",
        )
        arcade.draw_text(
            "Press space to respawn",
            self.config.window_width / 2,
            self.config.window_height / 2 - 20,
            self.config.text_color,
            font_size=18,
            anchor_x="center",
            anchor_y="center",
        )
