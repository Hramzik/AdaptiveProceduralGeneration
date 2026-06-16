from dataclasses import dataclass, field

from src.domain.enemy_types import EnemyType

@dataclass
class Entity:
    x_px: float
    y_px: float

@dataclass
class MortalEntity(Entity):
    health: int

@dataclass
class Player(MortalEntity):
    size_px: float
    speed_px: float
    last_direction: tuple[int, int] = (0, 0)

@dataclass
class Bullet(Entity):
    size_px: float
    dir_x: float
    dir_y: float
    speed_px: float

@dataclass
class Enemy(MortalEntity):
    size_px: float
    enemy_type: EnemyType = EnemyType.PASSIVE
    alert_timer: float = 0.0
    shoot_timer: float = 0.0
    contact_damage_timer: float = 0.0

@dataclass
class Fairy(Entity):
    size_px: float

@dataclass
class ExitPoint(Entity):
    size_px: float
