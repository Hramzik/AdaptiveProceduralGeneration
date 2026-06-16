from src.config.game_config import GameConfig
from src.domain.enemy_types import EnemySpawn
from src.domain.geometry import TileRect
from src.domain.level_model import CorridorDefinition, LevelDefinition, RoomDefinition

def room_origin_tiles(room: RoomDefinition, config: GameConfig) -> tuple[int, int]:
    step = config.room_size_tiles + config.room_gap_tiles
    ox = config.world_margin_tiles + room.grid_x * step
    oy = config.world_margin_tiles + room.grid_y * step
    return ox, oy

def room_floor_rect(room: RoomDefinition, config: GameConfig) -> TileRect:
    ox, oy = room_origin_tiles(room, config)
    return TileRect(x=ox, y=oy, w=config.room_size_tiles, h=config.room_size_tiles)

def room_walls_global(room: RoomDefinition, config: GameConfig) -> list[TileRect]:
    ox, oy = room_origin_tiles(room, config)
    return [TileRect(x=ox + w.x, y=oy + w.y, w=w.w, h=w.h) for w in room.walls_local]

def room_enemies_global(room: RoomDefinition, config: GameConfig) -> list[EnemySpawn]:
    ox, oy = room_origin_tiles(room, config)
    return [EnemySpawn(tx=ox + s.tx, ty=oy + s.ty, type=s.type) for s in room.enemies_local]

def room_fairies_global(room: RoomDefinition, config: GameConfig) -> list[tuple[int, int]]:
    ox, oy = room_origin_tiles(room, config)
    return [(ox + fx, oy + fy) for fx, fy in room.fairies_local]

def room_adjacent_corridor_ids(level: LevelDefinition, room_id: str) -> list[str]:
    return [corridor_id for corridor_id, corridor in level.corridors.items() if corridor.room_a == room_id or corridor.room_b == room_id]

def room_corridor_entrance_walls(room: RoomDefinition, room_id: str, level: LevelDefinition, config: GameConfig) -> list[TileRect]:
    walls: list[TileRect] = []
    room_ox, room_oy = room_origin_tiles(room, config)
    for corridor_id in room_adjacent_corridor_ids(level, room_id):
        corridor = level.corridors[corridor_id]
        if corridor.rect.w > corridor.rect.h:
            if room_ox < corridor.rect.x:
                x = corridor.rect.x
            else:
                x = corridor.rect.x + corridor.rect.w - 1
            walls.append(TileRect(x=x, y=corridor.rect.y, w=1, h=corridor.rect.h))
        else:
            if room_oy < corridor.rect.y:
                y = corridor.rect.y
            else:
                y = corridor.rect.y + corridor.rect.h - 1
            walls.append(TileRect(x=corridor.rect.x, y=y, w=corridor.rect.w, h=1))
    return walls

def build_corridor(
    corridor_id: str,
    room_a: RoomDefinition,
    room_b: RoomDefinition,
    config: GameConfig,
) -> CorridorDefinition:
    aox, aoy = room_origin_tiles(room_a, config)
    box, boy = room_origin_tiles(room_b, config)

    if room_a.grid_y == room_b.grid_y and abs(room_a.grid_x - room_b.grid_x) == 1:
        left_x = min(aox, box) + config.room_size_tiles
        y = aoy + (config.room_size_tiles - config.corridor_width_tiles) // 2
        rect = TileRect(
            x=left_x,
            y=y,
            w=config.room_gap_tiles,
            h=config.corridor_width_tiles,
        )
    elif room_a.grid_x == room_b.grid_x and abs(room_a.grid_y - room_b.grid_y) == 1:
        bottom_y = min(aoy, boy) + config.room_size_tiles
        x = aox + (config.room_size_tiles - config.corridor_width_tiles) // 2
        rect = TileRect(
            x=x,
            y=bottom_y,
            w=config.corridor_width_tiles,
            h=config.room_gap_tiles,
        )
    else:
        raise ValueError(
            f"Corridor '{corridor_id}' must connect direct grid-neighbors. Got {room_a.room_id} and {room_b.room_id}."
        )

    return CorridorDefinition(
        corridor_id=corridor_id,
        room_a=room_a.room_id,
        room_b=room_b.room_id,
        rect=rect,
    )

def build_adjacency(level: LevelDefinition) -> dict[str, set[str]]:
    adjacency: dict[str, set[str]] = {}
    for room_id in level.rooms:
        adjacency[level.room_node(room_id)] = set()
    for corridor_id, corridor in level.corridors.items():
        c_node = level.corridor_node(corridor_id)
        a_node = level.room_node(corridor.room_a)
        b_node = level.room_node(corridor.room_b)
        adjacency.setdefault(c_node, set()).update({a_node, b_node})
        adjacency[a_node].add(c_node)
        adjacency[b_node].add(c_node)
    return adjacency

def validate_level_connectivity(level: LevelDefinition) -> None:
    adjacency = build_adjacency(level)
    room_nodes = {level.room_node(room_id) for room_id in level.rooms}

    start_node = level.room_node(level.start_room_id)
    if start_node not in adjacency:
        raise ValueError(f"Unknown start room: {level.start_room_id}")

    visited: set[str] = set()
    stack = [start_node]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        stack.extend(adjacency.get(node, set()) - visited)

    if not room_nodes.issubset(visited):
        missing = sorted(room_nodes - visited)
        raise ValueError(f"Disconnected rooms: {missing}")
