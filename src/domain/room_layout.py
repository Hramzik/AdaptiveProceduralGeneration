from collections import deque

from src.config.game_config import GameConfig
from src.domain.geometry import TileRect
from src.domain.level_model import LevelDefinition, RoomDefinition

def room_border_tiles(config: GameConfig) -> frozenset[tuple[int, int]]:

    s = config.room_size_tiles
    tiles: set[tuple[int, int]] = set()
    for i in range(s):
        tiles.add((0, i))
        tiles.add((s - 1, i))
        tiles.add((i, 0))
        tiles.add((i, s - 1))
    return frozenset(tiles)

def room_corridor_entrance_tiles_local(
    room: RoomDefinition,
    level: LevelDefinition,
    config: GameConfig,
) -> frozenset[tuple[int, int]]:

    s = config.room_size_tiles
    cw = config.corridor_width_tiles
    start = (s - cw) // 2
    entrance_range = range(start, start + cw)

    tiles: set[tuple[int, int]] = set()

    for corridor in level.corridors.values():
        if corridor.room_a != room.room_id and corridor.room_b != room.room_id:
            continue

        from src.domain.level_builder import room_origin_tiles
        room_ox, room_oy = room_origin_tiles(room, config)

        if corridor.rect.w > corridor.rect.h:

            if room_ox < corridor.rect.x:

                bx = s - 1
            else:

                bx = 0
            for dy in entrance_range:
                tiles.add((bx, dy))
        else:

            if room_oy < corridor.rect.y:

                by = s - 1
            else:

                by = 0
            for dx in entrance_range:
                tiles.add((dx, by))

    return frozenset(tiles)

def room_walls_forbidden_tiles_local(
    room: RoomDefinition,
    level: LevelDefinition,
    config: GameConfig,
) -> frozenset[tuple[int, int]]:

    return room_border_tiles(config) | room_corridor_entrance_tiles_local(room, level, config)

def room_blocked_tiles(
    room: RoomDefinition,
    config: GameConfig,
) -> frozenset[tuple[int, int]]:

    blocked: set[tuple[int, int]] = set(room_border_tiles(config))
    for wall in room.walls_local:
        for dy in range(wall.h):
            for dx in range(wall.w):
                blocked.add((wall.x + dx, wall.y + dy))
    return frozenset(blocked)

def room_free_tiles_local(
    room: RoomDefinition,
    config: GameConfig,
) -> frozenset[tuple[int, int]]:

    s = config.room_size_tiles
    blocked = room_blocked_tiles(room, config)
    return frozenset(
        (x, y)
        for x in range(s)
        for y in range(s)
        if (x, y) not in blocked
    )

def room_reachable_tiles_local(
    room: RoomDefinition,
    config: GameConfig,
) -> frozenset[tuple[int, int]]:

    s = config.room_size_tiles
    free = room_free_tiles_local(room, config)
    seed = (s // 2, s // 2)
    if seed not in free:
        return frozenset()

    visited: set[tuple[int, int]] = set()
    queue: deque[tuple[int, int]] = deque([seed])
    while queue:
        tx, ty = queue.popleft()
        if (tx, ty) in visited:
            continue
        visited.add((tx, ty))
        for nx, ny in ((tx - 1, ty), (tx + 1, ty), (tx, ty - 1), (tx, ty + 1)):
            if (nx, ny) in free and (nx, ny) not in visited:
                queue.append((nx, ny))

    return frozenset(visited)

def room_walls_are_valid(
    walls_local: list[TileRect],
    room: RoomDefinition,
    level: LevelDefinition,
    config: GameConfig,
) -> bool:

    forbidden = room_walls_forbidden_tiles_local(room, level, config)
    for wall in walls_local:
        for dy in range(wall.h):
            for dx in range(wall.w):
                if (wall.x + dx, wall.y + dy) in forbidden:
                    return False

    candidate = RoomDefinition(
        room_id=room.room_id,
        grid_x=room.grid_x,
        grid_y=room.grid_y,
        walls_local=list(walls_local),
        enemies_local=[],
        fairies_local=[],
    )
    reachable = room_reachable_tiles_local(candidate, config)
    if not reachable:
        return False

    s = config.room_size_tiles
    entrance_tiles = room_corridor_entrance_tiles_local(room, level, config)
    required_by_side: dict[str, set[tuple[int, int]]] = {}
    for x, y in entrance_tiles:
        if x == 0:
            required_by_side.setdefault("left", set()).add((1, y))
        elif x == s - 1:
            required_by_side.setdefault("right", set()).add((s - 2, y))
        elif y == 0:
            required_by_side.setdefault("bottom", set()).add((x, 1))
        elif y == s - 1:
            required_by_side.setdefault("top", set()).add((x, s - 2))

    return all(reachable & side_tiles for side_tiles in required_by_side.values())
