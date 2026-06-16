from __future__ import annotations

from src.config.game_config import GameConfig
from src.domain.metrics import RoomAggregatedMetrics

def compute_interest(agg: RoomAggregatedMetrics, config: GameConfig) -> float:

    return (
        config.w_time    * abs(agg.time_total   - config.target_time_s)
        + config.w_damage  * abs(agg.damage_total  - config.target_damage)
        + config.w_deaths  * abs(agg.deaths_total  - config.target_deaths)
        + config.w_entropy * agg.entropy
    )
