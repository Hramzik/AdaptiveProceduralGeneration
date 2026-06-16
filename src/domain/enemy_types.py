from enum import StrEnum
from dataclasses import dataclass

class EnemyType(StrEnum):
    PASSIVE = "passive"
    SHOOTER = "shooter"

@dataclass(frozen=True)
class EnemySpawn:
    tx: int
    ty: int
    type: EnemyType
