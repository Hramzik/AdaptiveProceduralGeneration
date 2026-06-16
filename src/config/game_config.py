from dataclasses import dataclass, field

@dataclass(frozen=True)
class GameConfig:

    game_field_width_px: int = 1100
    window_height: int = 800
    window_title: str = "Prototype: Rooms and Corridors"

    sidebar_width_px: int = field(init=False)
    window_width: int = field(init=False)

    hud_margin_x: int = 15
    hud_margin_y: int = 30
    hud_font_size: int = 14

    tile_size_px: int = field(init=False)
    room_size_tiles: int = 10
    corridor_width_tiles: int = 3
    room_gap_tiles: int = 4
    world_margin_tiles: int = 2

    level_grid_cols: int = 3
    level_grid_rows: int = 2

    player_max_health: int = 3

    player_speed_px: float = 170.0
    bullet_speed_px: float = 360.0
    enemy_bullet_speed_px: float = 150.0
    player_size_ratio: float = 0.7
    enemy_size_ratio: float = 0.7
    bullet_size_ratio: float = 0.4
    enemy_alert_delay_seconds: float = 0.0
    enemy_shot_interval_seconds: float = 1.2
    enemy_contact_damage_interval_seconds: float = 1.0

    floor_color: tuple[int, int, int] = (35, 35, 35)
    wall_color: tuple[int, int, int] = (120, 120, 120)
    closure_wall_color: tuple[int, int, int] = (70, 70, 70)
    shooter_enemy_color: tuple[int, int, int] = (220, 120, 50)
    passive_enemy_color: tuple[int, int, int] = (220, 70, 70)
    player_color: tuple[int, int, int] = (40, 180, 255)
    enemy_color: tuple[int, int, int] = (220, 70, 70)
    exit_color: tuple[int, int, int] = (80, 220, 120)
    fairy_color: tuple[int, int, int] = (120, 200, 255)
    text_color: tuple[int, int, int] = (240, 240, 240)

    target_time_s: float = 15.0
    target_damage: float = 1.0
    target_deaths: float = 0.0

    w_time: float = -0.5
    w_damage: float = -1.0
    w_deaths: float = -2.0
    w_entropy: float = 1.0

    top_k: int = 24
    history_pool_limit: int = 200

    evolution_mutation_rate: float = 0.2
    evolution_population_size: int = 20
    evolution_generations: int = 10
    evolution_tournament_size: int = 3

    def __post_init__(self) -> None:

        object.__setattr__(self, "sidebar_width_px", self.game_field_width_px)
        object.__setattr__(self, "window_width", self.game_field_width_px * 2)

        level_w_tiles = (
            2 * self.world_margin_tiles
            + self.level_grid_cols * self.room_size_tiles
            + (self.level_grid_cols - 1) * self.room_gap_tiles
        )
        level_h_tiles = (
            2 * self.world_margin_tiles
            + self.level_grid_rows * self.room_size_tiles
            + (self.level_grid_rows - 1) * self.room_gap_tiles
        )
        tile_by_width = self.game_field_width_px / level_w_tiles
        tile_by_height = self.window_height / level_h_tiles

        tile_size = max(1, int(min(tile_by_width, tile_by_height)))
        object.__setattr__(self, "tile_size_px", tile_size)
