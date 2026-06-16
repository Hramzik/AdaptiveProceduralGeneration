from __future__ import annotations

from src.domain.metrics import RatedRoom

class RoomPool:

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._rooms: list[RatedRoom] = []
        self.last_added_room: RatedRoom | None = None

    def add(self, rated_room: RatedRoom) -> None:

        self.last_added_room = rated_room
        self._rooms.append(rated_room)

        self._rooms.sort(key=lambda r: r.interest, reverse=True)
        if len(self._rooms) > self._limit:
            self._rooms = self._rooms[: self._limit]

    def top_k(self, k: int) -> list[RatedRoom]:

        return self._rooms[:k]

    def all(self) -> list[RatedRoom]:

        return list(self._rooms)

    def __len__(self) -> int:
        return len(self._rooms)
