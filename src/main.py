from src.config.game_config import GameConfig
from src.core.app import GameApp

def main() -> None:

    GameApp(config=GameConfig()).run()

if __name__ == "__main__":
    main()
