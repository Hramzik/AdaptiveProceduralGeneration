from src.config.game_config import GameConfig
from src.domain.enemy_types import EnemySpawn, EnemyType
from src.domain.geometry import TileRect
from src.domain.level_builder import build_corridor
from src.domain.level_model import LevelDefinition, RoomDefinition

def build_level_01(config: GameConfig) -> LevelDefinition:
    rooms = {
        "r1": RoomDefinition(
            room_id="r1",
            grid_x=0,
            grid_y=0,

            walls_local=[TileRect(2, 2, 2, 1)],
            enemies_local=[EnemySpawn(7, 2, EnemyType.PASSIVE)],
            fairies_local=[(4, 4)],
        ),
        "r2": RoomDefinition(
            room_id="r2",
            grid_x=1,
            grid_y=0,

            walls_local=[TileRect(4, 2, 1, 3), TileRect(6, 6, 2, 1)],
            enemies_local=[EnemySpawn(7, 7, EnemyType.PASSIVE), EnemySpawn(2, 2, EnemyType.SHOOTER)],
        ),
        "r3": RoomDefinition(
            room_id="r3",
            grid_x=2,
            grid_y=0,
            walls_local=[TileRect(2, 3, 2, 2), TileRect(7, 1, 2, 2)],
            enemies_local=[
                EnemySpawn(1, 1, EnemyType.SHOOTER),
                EnemySpawn(8, 8, EnemyType.PASSIVE),
                EnemySpawn(2, 7, EnemyType.PASSIVE),
            ],
            fairies_local=[(4, 7)],
        ),
        "r4": RoomDefinition(
            room_id="r4",
            grid_x=0,
            grid_y=1,

            walls_local=[TileRect(6, 3, 1, 4), TileRect(4, 7, 2, 1)],
            enemies_local=[
                EnemySpawn(1, 8, EnemyType.PASSIVE),
                EnemySpawn(8, 2, EnemyType.PASSIVE),
                EnemySpawn(2, 2, EnemyType.SHOOTER),
                EnemySpawn(7, 7, EnemyType.SHOOTER),
            ],
        ),
        "r5": RoomDefinition(
            room_id="r5",
            grid_x=1,
            grid_y=1,

            walls_local=[TileRect(2, 2, 1, 3), TileRect(5, 1, 2, 1), TileRect(6, 5, 1, 3), TileRect(2, 7, 3, 1)],
            enemies_local=[
                EnemySpawn(2, 1, EnemyType.PASSIVE),
                EnemySpawn(8, 6, EnemyType.SHOOTER),
                EnemySpawn(1, 7, EnemyType.PASSIVE),
                EnemySpawn(7, 2, EnemyType.SHOOTER),
                EnemySpawn(4, 5, EnemyType.PASSIVE),
            ],
            fairies_local=[(5, 3)],
        ),
        "r6": RoomDefinition(
            room_id="r6",
            grid_x=2,
            grid_y=1,

            walls_local=[],
            enemies_local=[
                EnemySpawn(2, 8, EnemyType.PASSIVE),
                EnemySpawn(7, 3, EnemyType.SHOOTER),
                EnemySpawn(1, 1, EnemyType.SHOOTER),
                EnemySpawn(1, 7, EnemyType.PASSIVE),
                EnemySpawn(4, 4, EnemyType.SHOOTER),
                EnemySpawn(8, 5, EnemyType.SHOOTER),
            ],
        ),
    }

    corridor_pairs = [
        ("c1", "r1", "r2"),
        ("c2", "r2", "r3"),
        ("c3", "r1", "r4"),
        ("c4", "r2", "r5"),
        ("c5", "r3", "r6"),
        ("c6", "r4", "r5"),
    ]

    corridors = {
        corridor_id: build_corridor(corridor_id, rooms[a], rooms[b], config)
        for corridor_id, a, b in corridor_pairs
    }

    return LevelDefinition(
        level_id="level_01",
        rooms=rooms,
        corridors=corridors,
        start_room_id="r1",
        start_local_tile=(1, 1),
        exit_room_id="r6",
        exit_local_tile=(8, 8),
    )
