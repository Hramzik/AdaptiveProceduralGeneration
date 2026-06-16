from src.domain.entities import Bullet

class SpawnSystem:
    def spawn_bullets(self, bullets: list[Bullet], new_bullets: list[Bullet]) -> None:
        bullets.extend(new_bullets)
