from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:

    from src.domain.room_genotype import RoomGenotype

@dataclass
class RoomVisitRecord:

    room_id: str
    time_s: float = 0.0
    damage_taken: int = 0
    deaths: int = 0
    action_counts: dict[str, int] = field(
        default_factory=lambda: {"idle": 0, "move": 0, "move_shoot": 0, "shoot": 0}
    )

@dataclass
class RoomAggregatedMetrics:

    room_id: str
    time_total: float = 0.0
    damage_total: int = 0
    deaths_total: int = 0
    entropy: float = 0.0

    @classmethod
    def from_visits(cls, room_id: str, visits: list[RoomVisitRecord]) -> "RoomAggregatedMetrics":

        from src.domain.action_classifier import shannon_entropy

        total_time = sum(v.time_s for v in visits)
        total_damage = sum(v.damage_taken for v in visits)
        total_deaths = sum(v.deaths for v in visits)

        combined_counts: dict[str, int] = {"idle": 0, "move": 0, "move_shoot": 0, "shoot": 0}
        for v in visits:
            for label, cnt in v.action_counts.items():
                combined_counts[label] = combined_counts.get(label, 0) + cnt

        return cls(
            room_id=room_id,
            time_total=total_time,
            damage_total=total_damage,
            deaths_total=total_deaths,
            entropy=shannon_entropy(combined_counts),
        )

@dataclass
class RatedRoom:

    genotype: "RoomGenotype"
    aggregated_metrics: RoomAggregatedMetrics
    interest: float
