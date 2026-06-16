from __future__ import annotations

from src.domain.action_classifier import classify_action
from src.domain.metrics import RoomAggregatedMetrics, RoomVisitRecord

class MetricsSystem:
    def __init__(self) -> None:

        self._completed_visits: dict[str, list[RoomVisitRecord]] = {}

        self._current_visit: RoomVisitRecord | None = None

    def on_tick(
        self,
        current_room_id: str | None,
        move_vec: tuple[float, float],
        shot_fired: bool,
        dt: float,
        room_active: bool,
    ) -> None:

        if self._current_visit is None or not room_active:
            return
        if self._current_visit.room_id != current_room_id:
            return

        self._current_visit.time_s += dt
        label = classify_action(move_vec, shot_fired)
        self._current_visit.action_counts[label] = (
            self._current_visit.action_counts.get(label, 0) + 1
        )

    def on_player_damaged(self, amount: int) -> None:

        if self._current_visit is not None:
            self._current_visit.damage_taken += amount

    def on_player_died(self) -> None:

        if self._current_visit is not None:
            self._current_visit.deaths += 1
            self._close_current_visit()

    def on_room_changed(self, new_room_id: str | None) -> None:

        self._close_current_visit()
        if new_room_id is not None:
            self._current_visit = RoomVisitRecord(room_id=new_room_id)

    def on_room_cleared(self, room_id: str) -> None:

        pass

    def get_completed_visits(self, room_id: str) -> list[RoomVisitRecord]:

        return list(self._completed_visits.get(room_id, []))

    def get_all_visits_snapshot(self, room_id: str) -> list[RoomVisitRecord]:

        visits = list(self._completed_visits.get(room_id, []))
        if self._current_visit is not None and self._current_visit.room_id == room_id:
            visits.append(self._current_visit)
        return visits

    def finalize_level(self) -> list[RoomAggregatedMetrics]:

        self._close_current_visit()

        result: list[RoomAggregatedMetrics] = []
        for room_id, visits in self._completed_visits.items():
            if visits:
                result.append(RoomAggregatedMetrics.from_visits(room_id, visits))

        self._completed_visits.clear()
        self._current_visit = None
        return result

    def reset(self) -> None:

        self._completed_visits.clear()
        self._current_visit = None

    def _close_current_visit(self) -> None:

        if self._current_visit is None:
            return
        room_id = self._current_visit.room_id
        self._completed_visits.setdefault(room_id, []).append(self._current_visit)
        self._current_visit = None
