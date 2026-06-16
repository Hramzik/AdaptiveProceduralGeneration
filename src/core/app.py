import dataclasses

import arcade

from src.config.game_config import GameConfig
from src.core.scene_manager import SceneManager
from src.data.repositories.evolutionary_level_repository import EvolutionaryLevelRepository
from src.domain.room_pool import RoomPool
from src.scenes.game_scene import GameScene

class GameApp:
    def __init__(self, config: GameConfig) -> None:
        self.config = config

    def run(self) -> None:

        window = arcade.Window(
            width=self.config.window_width,
            height=self.config.window_height,
            title=self.config.window_title,
            fullscreen=True,
        )
        window.background_color = (0, 0, 0)

        logical_w, logical_h = window.width, window.height
        config = dataclasses.replace(
            self.config,
            game_field_width_px=logical_w // 2,
            window_height=logical_h,
        )
        self.config = config

        manager = SceneManager(window)

        repository = EvolutionaryLevelRepository()
        room_pool = RoomPool(config.history_pool_limit)

        manager.show(GameScene(
            config=config,
            scene_manager=manager,
            level_repository=repository,
            room_pool=room_pool,
        ))
        arcade.run()
