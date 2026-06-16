from __future__ import annotations

import random

from src.config.game_config import GameConfig
from src.data.levels.level_01_manual import build_level_01
from src.data.repositories.level_repository import LevelGenerationContext
from src.domain.evolution import evolve_rooms
from src.domain.level_assembler import assemble_level
from src.domain.level_builder import validate_level_connectivity
from src.domain.level_model import LevelDefinition

_MIN_POOL_SIZE = 3

_N_ROOMS = 6

class EvolutionaryLevelRepository:

    def __init__(self, seed: int | None = None) -> None:
        self._rng = random.Random(seed)
        self._level_counter = 0

    def initial_level(self, config: GameConfig) -> LevelDefinition:

        level = build_level_01(config)
        validate_level_connectivity(level)
        return level

    def next_level(
        self,
        config: GameConfig,
        context: LevelGenerationContext,
    ) -> LevelDefinition | None:

        self._level_counter += 1
        pool = context.room_pool

        if pool is not None and len(pool) >= _MIN_POOL_SIZE:

            print(
                f"\n[EvolutionaryLevelRepository] "
                f"Evolving level {self._level_counter} "
                f"(pool size={len(pool)})..."
            )
            genotypes = evolve_rooms(
                pool=pool,
                config=config,
                rng=self._rng,
                n_rooms=_N_ROOMS,
            )
        else:

            pool_size = len(pool) if pool is not None else 0
            print(
                f"\n[EvolutionaryLevelRepository] "
                f"Fallback random level {self._level_counter} "
                f"(pool size={pool_size} < {_MIN_POOL_SIZE})"
            )
            from src.domain.evolution import _random_genotype
            genotypes = [_random_genotype(config, self._rng) for _ in range(_N_ROOMS)]

        level = assemble_level(
            genotypes=genotypes,
            config=config,
            rng=self._rng,
            level_number=self._level_counter + 1,
        )

        try:
            validate_level_connectivity(level)
        except Exception as e:

            print(f"[EvolutionaryLevelRepository] Generated level invalid: {e}. Falling back to level_01.")
            return build_level_01(config)

        return level
