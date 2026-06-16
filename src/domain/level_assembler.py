from __future__ import annotations

import random
from collections import deque
from typing import TYPE_CHECKING

from src.domain.level_builder import build_corridor
from src.domain.level_model import LevelDefinition, RoomDefinition

if TYPE_CHECKING:
    from src.config.game_config import GameConfig
    from src.domain.room_genotype import RoomGenotype

_ROOM_GRID: list[tuple[str, int, int]] = [
    ("r1", 0, 0),
    ("r2", 1, 0),
    ("r3", 2, 0),
    ("r4", 0, 1),
    ("r5", 1, 1),
    ("r6", 2, 1),
]

_CORRIDOR_PAIRS: list[tuple[str, str, str]] = [
    ("c1", "r1", "r2"),
    ("c2", "r2", "r3"),
    ("c3", "r1", "r4"),
    ("c4", "r2", "r5"),
    ("c5", "r3", "r6"),
    ("c6", "r4", "r5"),
]

_START_ROOM = "r1"
_START_LOCAL_TILE = (1, 1)
_EXIT_LOCAL_TILE = (8, 8)

_FAIRY_COUNT = 3

def assemble_level(
    genotypes: list["RoomGenotype"],
    config: "GameConfig",
    rng: random.Random,
    level_number: int = 1,
) -> LevelDefinition:

    from src.domain.evolution import _random_genotype

    while len(genotypes) < len(_ROOM_GRID):
        genotypes.append(_random_genotype(config, rng))

    skeleton_rooms: dict[str, RoomDefinition] = {}
    for i, (room_id, gx, gy) in enumerate(_ROOM_GRID):
        skeleton_rooms[room_id] = RoomDefinition(
            room_id=room_id,
            grid_x=gx,
            grid_y=gy,
            walls_local=[],
            enemies_local=[],
            fairies_local=[],
        )

    skeleton_corridors = {
        cid: build_corridor(cid, skeleton_rooms[a], skeleton_rooms[b], config)
        for cid, a, b in _CORRIDOR_PAIRS
    }

    skeleton_level = LevelDefinition(
        level_id=f"level_{level_number:02d}_skeleton",
        rooms=skeleton_rooms,
        corridors=skeleton_corridors,
        start_room_id=_START_ROOM,
        start_local_tile=_START_LOCAL_TILE,
        exit_room_id="r6",
        exit_local_tile=_EXIT_LOCAL_TILE,
    )

    non_start_ids = [rid for rid, _, _ in _ROOM_GRID if rid != _START_ROOM]
    exit_room_id = rng.choice(non_start_ids)

    distances = _bfs_distances(_START_ROOM)

    sorted_by_dist = sorted(
        non_start_ids,
        key=lambda rid: distances.get(rid, 0),
        reverse=True,
    )
    fairy_rooms: set[str] = set(sorted_by_dist[:_FAIRY_COUNT])

    final_rooms: dict[str, RoomDefinition] = {}
    for i, (room_id, gx, gy) in enumerate(_ROOM_GRID):
        genotype = genotypes[i]
        room_def = genotype.to_room_definition(
            room_id=room_id,
            grid_x=gx,
            grid_y=gy,
            level=skeleton_level,
            config=config,
            rng=rng,
        )

        if room_id in fairy_rooms and not room_def.fairies_local:
            from src.domain.room_layout import room_reachable_tiles_local
            reachable = list(room_reachable_tiles_local(room_def, config))
            occupied = {(e.tx, e.ty) for e in room_def.enemies_local}
            free = [t for t in reachable if t not in occupied]
            if free:
                rng.shuffle(free)
                room_def = RoomDefinition(
                    room_id=room_def.room_id,
                    grid_x=room_def.grid_x,
                    grid_y=room_def.grid_y,
                    walls_local=room_def.walls_local,
                    enemies_local=room_def.enemies_local,
                    fairies_local=[free[0]],
                )
        final_rooms[room_id] = room_def

    final_corridors = {
        cid: build_corridor(cid, final_rooms[a], final_rooms[b], config)
        for cid, a, b in _CORRIDOR_PAIRS
    }

    exit_tile = _find_exit_tile(final_rooms[exit_room_id], config, rng)

    return LevelDefinition(
        level_id=f"level_{level_number:02d}",
        rooms=final_rooms,
        corridors=final_corridors,
        start_room_id=_START_ROOM,
        start_local_tile=_START_LOCAL_TILE,
        exit_room_id=exit_room_id,
        exit_local_tile=exit_tile,
    )

def _bfs_distances(start: str) -> dict[str, int]:

    adjacency: dict[str, list[str]] = {rid: [] for rid, _, _ in _ROOM_GRID}
    for _, a, b in _CORRIDOR_PAIRS:
        adjacency[a].append(b)
        adjacency[b].append(a)

    dist: dict[str, int] = {start: 0}
    queue: deque[str] = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in adjacency[node]:
            if neighbor not in dist:
                dist[neighbor] = dist[node] + 1
                queue.append(neighbor)
    return dist

def _find_exit_tile(
    room: RoomDefinition,
    config: "GameConfig",
    rng: random.Random,
) -> tuple[int, int]:

    from src.domain.room_layout import room_reachable_tiles_local

    preferred = [(8, 8), (8, 1), (1, 8), (1, 1)]
    reachable = room_reachable_tiles_local(room, config)
    occupied = {(e.tx, e.ty) for e in room.enemies_local}
    occupied.update(room.fairies_local)

    for tile in preferred:
        if tile in reachable and tile not in occupied:
            return tile

    free = [t for t in reachable if t not in occupied]
    if free:
        return rng.choice(free)

    return (8, 8)
