from __future__ import annotations

import random
from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.geometry import TileRect
from src.domain.level_builder import build_corridor
from src.domain.level_model import LevelDefinition, RoomDefinition
from src.domain.room_genotype import RoomGenotype
from src.domain.room_layout import room_walls_are_valid

if TYPE_CHECKING:
    from src.config.game_config import GameConfig
    from src.domain.room_pool import RoomPool

_MAX_WALL_TILES = 8
_MAX_ENEMY_COUNT = 8
_ROOM_SIZE = 10

@dataclass
class Individual:

    genotype: RoomGenotype
    fitness: float = 0.0

    def clone(self) -> "Individual":
        return Individual(
            genotype=RoomGenotype(
                enemy_count=self.genotype.enemy_count,
                shooter_ratio=self.genotype.shooter_ratio,
                walls=[TileRect(w.x, w.y, w.w, w.h) for w in self.genotype.walls],
            ),
            fitness=self.fitness,
        )

def evolve_rooms(
    pool: "RoomPool",
    config: "GameConfig",
    rng: random.Random,
    n_rooms: int = 6,
) -> list[RoomGenotype]:

    mu = config.evolution_population_size
    t_size = config.evolution_tournament_size

    population = _init_population(pool, config, rng, mu)
    if len(population) < 2:
        return [_random_genotype(config, rng) for _ in range(n_rooms)]

    validation_room, validation_level = _build_validation_context(config)
    offspring: list[Individual] = []
    while len(offspring) < n_rooms:
        p1 = _tournament_select(population, t_size, rng)
        p2 = _tournament_select(population, t_size, rng)
        c1, c2 = _crossover(p1, p2, rng)

        if rng.random() < config.evolution_mutation_rate:
            _mutate(c1, config, rng)
        if rng.random() < config.evolution_mutation_rate:
            _mutate(c2, config, rng)

        for child in (c1, c2):
            _repair_if_invalid(child, validation_room, validation_level, config)
            if len(offspring) < n_rooms:
                offspring.append(child)

    return [ind.genotype for ind in offspring]

def _init_population(
    pool: "RoomPool",
    config: "GameConfig",
    rng: random.Random,
    pop_size: int,
) -> list[Individual]:

    population: list[Individual] = []

    top = pool.top_k(pop_size)
    for rated in top:
        population.append(Individual(
            genotype=RoomGenotype(
                enemy_count=rated.genotype.enemy_count,
                shooter_ratio=rated.genotype.shooter_ratio,
                walls=[TileRect(w.x, w.y, w.w, w.h) for w in rated.genotype.walls],
            ),
            fitness=rated.interest,
        ))

    return population

def _random_genotype(config: "GameConfig", rng: random.Random) -> RoomGenotype:

    s = config.room_size_tiles
    enemy_count = rng.randint(0, min(_MAX_ENEMY_COUNT, 4))
    shooter_ratio = rng.random()

    n_walls = rng.randint(0, 4)
    walls: list[TileRect] = []
    inner = [(x, y) for x in range(1, s - 1) for y in range(1, s - 1)]
    rng.shuffle(inner)
    for tx, ty in inner[:n_walls]:
        walls.append(TileRect(tx, ty, 1, 1))

    return RoomGenotype(
        enemy_count=enemy_count,
        shooter_ratio=shooter_ratio,
        walls=walls,
    )

def _evaluate_all(population: list[Individual], pool: "RoomPool") -> None:

    all_rated = pool.all()
    for ind in population:
        if ind.fitness != 0.0:
            continue
        ind.fitness = _surrogate_fitness(ind.genotype, all_rated)

def _surrogate_fitness(
    genotype: RoomGenotype,
    rated_rooms: list,
) -> float:

    if not rated_rooms:
        return 0.0

    best_dist = float("inf")
    best_interest = 0.0
    for rated in rated_rooms:
        d = (
            (genotype.enemy_count - rated.genotype.enemy_count) ** 2
            + (genotype.shooter_ratio - rated.genotype.shooter_ratio) ** 2
        ) ** 0.5
        if d < best_dist:
            best_dist = d
            best_interest = rated.interest

    return best_interest

def _tournament_select(
    population: list[Individual],
    t_size: int,
    rng: random.Random,
) -> Individual:

    contestants = rng.sample(population, min(t_size, len(population)))
    return max(contestants, key=lambda ind: ind.fitness)

def _crossover(
    p1: Individual,
    p2: Individual,
    rng: random.Random,
) -> tuple[Individual, Individual]:

    g1 = p1.genotype
    g2 = p2.genotype

    combined_walls = list(g1.walls) + list(g2.walls)
    rng.shuffle(combined_walls)
    mid = len(combined_walls) // 2
    walls_c1 = combined_walls[:mid]
    walls_c2 = combined_walls[mid:]

    walls_c1 = _deduplicate_walls(walls_c1)[:_MAX_WALL_TILES]
    walls_c2 = _deduplicate_walls(walls_c2)[:_MAX_WALL_TILES]

    ec_c1 = rng.choice([g1.enemy_count, g2.enemy_count])
    ec_c2 = rng.choice([g1.enemy_count, g2.enemy_count])

    sr_avg = (g1.shooter_ratio + g2.shooter_ratio) / 2.0
    sr_c1 = max(0.0, min(1.0, sr_avg))
    sr_c2 = max(0.0, min(1.0, sr_avg))

    c1 = Individual(RoomGenotype(ec_c1, sr_c1, walls_c1))
    c2 = Individual(RoomGenotype(ec_c2, sr_c2, walls_c2))
    return c1, c2

def _deduplicate_walls(walls: list[TileRect]) -> list[TileRect]:

    seen: set[tuple[int, int, int, int]] = set()
    result: list[TileRect] = []
    for w in walls:
        key = (w.x, w.y, w.w, w.h)
        if key not in seen:
            seen.add(key)
            result.append(w)
    return result

def _mutate(
    ind: Individual,
    config: "GameConfig",
    rng: random.Random,
) -> None:

    g = ind.genotype
    s = config.room_size_tiles
    op = rng.random()

    if op < 0.33:

        wall_op = rng.random()
        if wall_op < 1 / 3 and len(g.walls) < _MAX_WALL_TILES:

            inner = [(x, y) for x in range(1, s - 1) for y in range(1, s - 1)]
            occupied = {(w.x, w.y) for w in g.walls}
            free = [(x, y) for x, y in inner if (x, y) not in occupied]
            if free:
                tx, ty = rng.choice(free)
                g.walls.append(TileRect(tx, ty, 1, 1))
        elif wall_op < 2 / 3 and g.walls:

            idx = rng.randrange(len(g.walls))
            g.walls.pop(idx)
        elif g.walls:

            idx = rng.randrange(len(g.walls))
            w = g.walls[idx]
            dx = rng.choice([-1, 0, 1])
            dy = rng.choice([-1, 0, 1])
            nx = max(1, min(s - 2, w.x + dx))
            ny = max(1, min(s - 2, w.y + dy))
            g.walls[idx] = TileRect(nx, ny, w.w, w.h)
            g.walls = _deduplicate_walls(g.walls)

    elif op < 0.66:

        delta = rng.choice([-1, 1])
        g.enemy_count = max(0, min(_MAX_ENEMY_COUNT, g.enemy_count + delta))

    else:

        jitter = rng.uniform(-0.15, 0.15)
        g.shooter_ratio = max(0.0, min(1.0, g.shooter_ratio + jitter))

    ind.fitness = 0.0

def _repair_if_invalid(
    ind: Individual,
    room: RoomDefinition,
    level: LevelDefinition,
    config: "GameConfig",
) -> None:

    g = ind.genotype
    g.walls = _deduplicate_walls(g.walls)[:_MAX_WALL_TILES]
    while g.walls and not room_walls_are_valid(g.walls, room, level, config):
        g.walls.pop()

def _build_validation_context(config: "GameConfig") -> tuple[RoomDefinition, LevelDefinition]:

    rooms = {
        "r": RoomDefinition("r", 1, 1, [], [], []),
        "left": RoomDefinition("left", 0, 1, [], [], []),
        "right": RoomDefinition("right", 2, 1, [], [], []),
        "bottom": RoomDefinition("bottom", 1, 0, [], [], []),
        "top": RoomDefinition("top", 1, 2, [], [], []),
    }
    corridor_pairs = {
        "c_left": ("r", "left"),
        "c_right": ("r", "right"),
        "c_bottom": ("r", "bottom"),
        "c_top": ("r", "top"),
    }
    corridors = {
        cid: build_corridor(cid, rooms[a], rooms[b], config)
        for cid, (a, b) in corridor_pairs.items()
    }
    level = LevelDefinition(
        level_id="evolution_validation",
        rooms=rooms,
        corridors=corridors,
        start_room_id="r",
        start_local_tile=(1, 1),
        exit_room_id="r",
        exit_local_tile=(config.room_size_tiles - 2, config.room_size_tiles - 2),
    )
    return rooms["r"], level
