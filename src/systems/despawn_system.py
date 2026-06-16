from typing import Iterable

from src.domain.entities import Bullet, Enemy, Entity

class DespawnSystem:
    def despawn_entities(self, entities: list[Entity], entities_to_remove: Iterable[Entity]) -> list[Entity]:
        return [entity for entity in entities if not any(entity is removed for removed in entities_to_remove)]

    def despawn_enemies(self, enemies: list[tuple[str, Enemy]], enemies_to_remove: Iterable[Enemy]) -> list[tuple[str, Enemy]]:
        return [enemy_entry for enemy_entry in enemies if not any(enemy_entry[1] is removed for removed in enemies_to_remove)]
