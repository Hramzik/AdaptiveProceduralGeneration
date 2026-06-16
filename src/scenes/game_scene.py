from src.config import controls
from src.config.game_config import GameConfig
from src.core.scene_manager import SceneManager
from src.data.repositories.level_repository import LevelGenerationContext, LevelRepository
from src.domain.entities import Bullet, ExitPoint, Fairy, Player
from src.domain.geometry import TileRect
from src.domain.interest import compute_interest
from src.domain.level_builder import (
    room_floor_rect,
    room_origin_tiles,
    room_walls_global,
)
from src.domain.level_model import LevelDefinition
from src.domain.metrics import RatedRoom
from src.domain.player_location import PlayerLocationTracker
from src.domain.room_genotype import RoomGenotype
from src.domain.room_pool import RoomPool
from src.render.game_over_screen_renderer import GameOverScreenRenderer
from src.render.loading_screen_renderer import LoadingScreenRenderer
from src.render.renderer import GameRenderer
from src.render.sidebar_renderer import SidebarRenderer
from src.scenes.base_scene import BaseScene
from src.systems.bullet_system import BulletSystem
from src.systems.collision_system import CollisionSystem
from src.systems.despawn_system import DespawnSystem
from src.systems.enemy_system import EnemySystem
from src.systems.fairy_system import FairySystem
from src.systems.input_system import PlayerInputSystem
from src.systems.metrics_system import MetricsSystem
from src.systems.room_closure_system import RoomClosureEvents, RoomClosureSystem
from src.systems.movement_system import MovementSystem
from src.systems.objective_system import ObjectiveSystem
from src.systems.spawn_system import SpawnSystem
from src.systems.visibility_system import VisibilityState, VisibilitySystem
from src.domain.enemy_behavior import ShooterEnemyBehavior

class GameScene(BaseScene):
    def __init__(
        self,
        config: GameConfig,
        scene_manager: SceneManager,
        level_repository: LevelRepository,
        room_pool: RoomPool | None = None,
    ) -> None:
        super().__init__()
        self.config = config
        self.scene_manager = scene_manager
        self.level_repository = level_repository
        self.room_pool: RoomPool = room_pool if room_pool is not None else RoomPool(config.history_pool_limit)
        self.level_number = 0

        self.renderer = GameRenderer(config)
        self.sidebar_renderer = SidebarRenderer(config)
        self.loading_renderer = LoadingScreenRenderer(config)
        self.input_system = PlayerInputSystem()
        self.movement_system = MovementSystem()
        self.bullet_system = BulletSystem(tile_size_px=config.tile_size_px)
        self.despawn_system = DespawnSystem()
        self.enemy_behavior = ShooterEnemyBehavior(config=config)
        self.enemy_system = EnemySystem(config=config, bullet_system=self.bullet_system, enemy_behavior=self.enemy_behavior)
        self.spawn_system = SpawnSystem()
        self.metrics_system = MetricsSystem()
        self.pressed_keys: set[int] = set()
        self._shot_this_frame: bool = False

        self._generating: bool = False
        self._pending_context: LevelGenerationContext | None = None

        self.level: LevelDefinition | None = None
        self.player: Player | None = None
        self.enemies = []
        self.fairies: list[tuple[str, Fairy]] = []
        self.fairy_total: int = 0
        self.bullets: list[Bullet] = []
        self.floor_rects = []
        self.wall_rects = []
        self.exit_point: ExitPoint | None = None
        self.respawn_pos: tuple[float, float] = (0.0, 0.0)
        self.is_player_dead = False

        self.visibility_system: VisibilitySystem | None = None
        self.visibility_state: VisibilityState | None = None
        self.show_full_level: bool = False
        self.collision_system = CollisionSystem(tile_size_px=config.tile_size_px)
        self.room_closure_system = RoomClosureSystem(config=config)
        self.fairy_system = FairySystem(config=config)
        self.game_over_renderer = GameOverScreenRenderer(config=config)
        self.objective_system: ObjectiveSystem | None = None
        self.player_location_tracker = PlayerLocationTracker()

        initial_level = level_repository.initial_level(config)
        self._load_level(initial_level)

    def _load_level(self, level: LevelDefinition) -> None:
        self.level = level

        room = self.level.rooms[self.level.start_room_id]
        ox, oy = room_origin_tiles(room, self.config)
        sx, sy = self.level.start_local_tile

        respawn_x = (ox + sx + 0.5) * self.config.tile_size_px
        respawn_y = (oy + sy + 0.5) * self.config.tile_size_px
        self.player = Player(
            x_px=respawn_x,
            y_px=respawn_y,
            health=self.config.player_max_health,
            size_px=self.config.tile_size_px * self.config.player_size_ratio,
            speed_px=self.config.player_speed_px,
        )
        self.respawn_pos = (respawn_x, respawn_y)
        self.is_player_dead = False

        self.floor_rects = [room_floor_rect(r, self.config) for r in self.level.rooms.values()]
        self.floor_rects.extend(c.rect for c in self.level.corridors.values())

        self.wall_rects = []
        for room_def in self.level.rooms.values():
            self.wall_rects.extend(room_walls_global(room_def, self.config))

        self.enemies = self.renderer.build_enemies(self.level)
        self.fairies = self.renderer.build_fairies(self.level)
        self.fairy_total = len(self.fairies)
        self.bullets = []
        self.room_closure_system.reset()
        self.player_location_tracker.reset()
        self.metrics_system.reset()

        self.room_pool.last_added_room = None

        self.objective_system = ObjectiveSystem(self.config, self.level)
        ex, ey = self.objective_system.exit_center_px()
        self.exit_point = ExitPoint(
            x_px=ex,
            y_px=ey,
            size_px=self.config.tile_size_px * 0.8,
        )

        self.show_full_level = False
        self.visibility_system = VisibilitySystem(self.config, self.level)
        self.visibility_state = self.visibility_system.initialize()

        self.player_location_tracker.update(self.player, self.visibility_system, self.visibility_state)
        self.player_location_tracker.reset()

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if self.is_player_dead:
            if symbol in controls.RESPAWN:
                self.respawn_player()
            return

        if symbol in controls.TOGGLE_FULL_LEVEL_VIEW:
            self.show_full_level = not self.show_full_level
            return

        self.pressed_keys.add(symbol)
        if symbol in controls.SHOOT and self.player is not None:
            dx, dy = self.player.last_direction
            if dx == 0 and dy == 0:
                return
            bullet = self.bullet_system.spawn_bullet(
                player=self.player,
                speed_px=self.config.bullet_speed_px,
                size_px=self.config.tile_size_px * self.config.bullet_size_ratio,
                offset=10.0,
            )
            self.spawn_system.spawn_bullets(self.bullets, [bullet])
            self._shot_this_frame = True

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        self.pressed_keys.discard(symbol)

    def on_update(self, delta_time: float) -> None:

        if self._generating:
            self.loading_renderer.update(delta_time)

            if self._pending_context is not None:
                next_level = self.level_repository.next_level(self.config, self._pending_context)
                self._pending_context = None
                self._generating = False
                if next_level is not None:
                    self.level_number += 1
                    self._load_level(next_level)
                else:
                    print("All levels completed.")
            return

        if self.is_player_dead:
            return

        self.player.last_direction = self.input_system.get_player_direction(self.pressed_keys, self.player.last_direction)

        combined_walls = self.wall_rects + self.room_closure_system.closure_wall_rects
        move_vec = self.input_system.movement_vector(self.pressed_keys)
        target_x, target_y = self.movement_system.move_player(self.player, move_vec, delta_time)
        new_x, new_y = self.collision_system.resolve_player_move(
            self.player,
            target_x,
            target_y,
            self.floor_rects,
            combined_walls,
        )
        self.player.x_px = new_x
        self.player.y_px = new_y

        new_enemy_bullets = self.enemy_system.update(self.enemies, self.player, combined_walls, self.floor_rects, self.visibility_state, delta_time)
        self.spawn_system.spawn_bullets(self.bullets, new_enemy_bullets)

        self.bullet_system.move_bullets(self.bullets, delta_time)
        result = self.bullet_system.resolve_bullet_collisions(
            self.bullets,
            self.player,
            [entity for _, entity in self.enemies],
            self.floor_rects,
            combined_walls,
        )
        self.bullets = self.despawn_system.despawn_entities(self.bullets, result.bullets_to_despawn)
        self.enemies = self.despawn_system.despawn_enemies(self.enemies, result.enemies_to_despawn)

        if result.player_damage_taken > 0:
            self.player.health -= result.player_damage_taken
            self.metrics_system.on_player_damaged(result.player_damage_taken)

        contact_damage = self.enemy_system.check_contact_damage(
            self.enemies, self.player, delta_time
        )
        if contact_damage > 0:
            self.player.health -= contact_damage
            self.metrics_system.on_player_damaged(contact_damage)

        collected_fairies = self.fairy_system.collect_fairies(self.player, self.fairies)
        if collected_fairies:
            self.fairies = [fairy for fairy in self.fairies if fairy not in collected_fairies]

        if self.player.health <= 0:
            self.metrics_system.on_player_died()
            self.is_player_dead = True
            self.bullets = []
            self.room_closure_system.reset()
            self._shot_this_frame = False
            return

        location = self.player_location_tracker.update(
            self.player, self.visibility_system, self.visibility_state
        )

        if location.entered_room is not None:
            self.metrics_system.on_room_changed(location.entered_room)
        elif location.left_room is not None and location.current_room_id is None:

            self.metrics_system.on_room_changed(None)

        closure_events: RoomClosureEvents = self.room_closure_system.update(
            location.current_room_id, self.player, self.enemies, self.level
        )
        if closure_events.just_cleared:
            self.player.health = self.config.player_max_health
            for room_id in closure_events.just_cleared:
                self.metrics_system.on_room_cleared(room_id)

                self._push_room_to_pool(room_id)

        room_active = (
            location.current_room_id is not None
            and self._room_has_active_enemies(location.current_room_id)
        )
        self.metrics_system.on_tick(
            current_room_id=location.current_room_id,
            move_vec=move_vec,
            shot_fired=self._shot_this_frame,
            dt=delta_time,
            room_active=room_active,
        )
        self._shot_this_frame = False

        if self.objective_system.is_level_complete(self.player) and len(self.fairies) == 0:

            aggregated = self.metrics_system.finalize_level()
            print(f"\n=== Level {self.level_number} metrics ===")
            for agg in aggregated:
                print(
                    f"  room={agg.room_id:4s}  "
                    f"time={agg.time_total:6.1f}s  "
                    f"dmg={agg.damage_total}  "
                    f"deaths={agg.deaths_total}  "
                    f"entropy={agg.entropy:.3f}"
                )
            print(f"  RoomPool size: {len(self.room_pool)}")

            context = LevelGenerationContext(room_pool=self.room_pool)
            self._pending_context = context
            self._generating = True
            self.loading_renderer.reset()

    def respawn_player(self) -> None:
        self.player.x_px, self.player.y_px = self.respawn_pos
        self.player.health = self.config.player_max_health
        self.is_player_dead = False
        self.room_closure_system.reset()
        self.player_location_tracker.reset()
        self._shot_this_frame = False

    def _room_has_active_enemies(self, room_id: str) -> bool:
        return any(room_id == enemy_room_id and enemy.health > 0 for enemy_room_id, enemy in self.enemies)

    def _push_room_to_pool(self, room_id: str) -> None:

        if self.level is None:
            return
        room_def = self.level.rooms.get(room_id)
        if room_def is None:
            return

        visits = self.metrics_system.get_all_visits_snapshot(room_id)
        if not visits:
            return
        from src.domain.metrics import RoomAggregatedMetrics
        agg = RoomAggregatedMetrics.from_visits(room_id, visits)
        genotype = RoomGenotype.from_room_definition(room_def)
        interest = compute_interest(agg, self.config)
        self.room_pool.add(RatedRoom(
            genotype=genotype,
            aggregated_metrics=agg,
            interest=interest,
        ))

    def _current_draw_visibility(self) -> VisibilityState:
        if self.show_full_level and self.level is not None:
            return VisibilityState(
                visible_rooms=set(self.level.rooms.keys()),
                visible_corridors=set(self.level.corridors.keys()),
            )
        return self.visibility_state

    def on_draw(self) -> None:
        self.clear()

        if self.is_player_dead:
            self.game_over_renderer.draw()
            return

        if self._generating:

            self.loading_renderer.draw(
                width=self.config.window_width,
                height=self.config.window_height,
            )
            return

        draw_visibility = self._current_draw_visibility()
        self.renderer.draw_world(self.level, draw_visibility)
        self.renderer.draw_exit(self.level.exit_room_id, self.exit_point, draw_visibility)
        self.renderer.draw_closure_walls(self.room_closure_system.closure_wall_rects)
        self.renderer.draw_fairies(self.fairies, draw_visibility)
        self.renderer.draw_enemies(self.enemies, draw_visibility)
        self.renderer.draw_bullets(self.bullets)
        self.renderer.draw_player(self.player)
        self.renderer.draw_hud(
            self.level_number,
            fairy_collected=self.fairy_total - len(self.fairies),
            fairy_total=self.fairy_total,
            player_health=self.player.health,
            player_max_health=self.config.player_max_health,
        )

        game_field_width = self.config.game_field_width_px
        self.sidebar_renderer.draw(
            top_rooms=self.room_pool.top_k(self.config.top_k),
            origin_x=game_field_width,
            width=self.config.sidebar_width_px,
            height=self.config.window_height,
            highlight_room=self.room_pool.last_added_room,
        )
