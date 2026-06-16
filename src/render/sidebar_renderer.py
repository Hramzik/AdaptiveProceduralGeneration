from __future__ import annotations

import arcade

from src.config.game_config import GameConfig
from src.domain.metrics import RatedRoom

_GRID_COLS = 6
_GRID_ROWS = 4
_PADDING   = 10
_GAP       = 6
_LABEL_H   = 16
_LABEL_TO_MINI_GAP = 16

_BG_COLOR        = (18, 18, 26)
_DIVIDER_COLOR   = (55, 55, 68)
_TITLE_COLOR     = (200, 200, 220)
_LABEL_COLOR     = (230, 230, 230)
_EMPTY_COLOR     = (45, 45, 58)
_FLOOR_COLOR     = (48, 48, 60)
_WALL_COLOR      = (135, 135, 152)
_ENEMY_COLOR     = (220, 75, 75)
_SHOOTER_COLOR   = (220, 130, 45)
_INTEREST_GOOD   = (75, 215, 115)
_INTEREST_BAD    = (215, 75, 75)
_HIGHLIGHT_BG    = (45, 55, 80)
_HIGHLIGHT_BORDER = (100, 180, 255)

class SidebarRenderer:

    def __init__(self, config: GameConfig) -> None:
        self.config = config

    def draw(
        self,
        top_rooms: list[RatedRoom],
        origin_x: float,
        width: float,
        height: float,
        highlight_room: RatedRoom | None = None,
    ) -> None:

        arcade.draw_rect_filled(
            arcade.rect.LBWH(origin_x, 0, width, height),
            _BG_COLOR,
        )

        arcade.draw_line(origin_x, 0, origin_x, height, _DIVIDER_COLOR, 2)

        title_font = 14
        title_y = height - _PADDING
        arcade.draw_text(
            "Top Rooms",
            x=origin_x + _PADDING,
            y=title_y - title_font,
            color=_TITLE_COLOR,
            font_size=title_font,
            bold=True,
        )
        header_bottom = title_y - title_font - _PADDING // 2
        arcade.draw_line(
            origin_x + _PADDING, header_bottom,
            origin_x + width - _PADDING, header_bottom,
            _DIVIDER_COLOR, 1,
        )
        grid_top = header_bottom - _GAP

        usable_w = width - 2 * _PADDING - (_GRID_COLS - 1) * _GAP
        cell_w = usable_w / _GRID_COLS

        usable_h = grid_top - _PADDING - (_GRID_ROWS - 1) * _GAP
        cell_h = usable_h / _GRID_ROWS

        mini_px = int(min(cell_w, cell_h - _LABEL_H - _LABEL_TO_MINI_GAP))
        mini_tile_px = mini_px / self.config.room_size_tiles

        for idx in range(_GRID_COLS * _GRID_ROWS):
            col = idx % _GRID_COLS
            row = idx // _GRID_COLS

            cell_x = origin_x + _PADDING + col * (cell_w + _GAP)

            cell_y_top = grid_top - row * (cell_h + _GAP)

            room = top_rooms[idx] if idx < len(top_rooms) else None
            is_highlighted = (room is not None and room is highlight_room)
            self._draw_cell(room, cell_x, cell_y_top, cell_w, cell_h, mini_px, mini_tile_px, is_highlighted)

    def _draw_cell(
        self,
        room: RatedRoom | None,
        x: float,
        y_top: float,
        cell_w: float,
        cell_h: float,
        mini_px: int,
        mini_tile_px: float,
        highlighted: bool = False,
    ) -> None:

        if room is None:
            bg = _EMPTY_COLOR
        elif highlighted:
            bg = _HIGHLIGHT_BG
        else:
            bg = (28, 28, 40)

        arcade.draw_rect_filled(
            arcade.rect.LBWH(x, y_top - cell_h, cell_w, cell_h),
            bg,
        )

        border_color = _HIGHLIGHT_BORDER if highlighted else _DIVIDER_COLOR
        border_thick = 2 if highlighted else 1
        arcade.draw_rect_outline(
            arcade.rect.LBWH(x, y_top - cell_h, cell_w, cell_h),
            border_color, border_thick,
        )

        if room is None:
            return

        agg = room.aggregated_metrics
        g   = room.genotype

        mini_x = x + (cell_w - mini_px) / 2
        mini_y = y_top - mini_px

        self._draw_miniature(g, mini_x, mini_y, mini_px, mini_tile_px)

        label_font = max(8, int(mini_tile_px * 0.9))
        interest_color = self._interest_color(room.interest)
        label = f"room {agg.room_id}, interest {room.interest:.1f}"
        arcade.draw_text(
            label,
            x=x + 3,
            y=y_top - mini_px - _LABEL_H - _LABEL_TO_MINI_GAP + 7,
            color=interest_color,
            font_size=label_font,
            bold=True,
            width=int(cell_w) - 4,
        )

    def _draw_miniature(
        self,
        genotype: "RoomGenotype",
        x0: float,
        y_bottom: float,
        mini_px: int,
        mini_tile_px: float,
    ) -> None:

        n = self.config.room_size_tiles

        arcade.draw_rect_filled(
            arcade.rect.LBWH(x0, y_bottom, mini_px, mini_px),
            _FLOOR_COLOR,
        )

        border = max(1, int(mini_tile_px * 0.45))
        arcade.draw_rect_outline(
            arcade.rect.LBWH(x0, y_bottom, mini_px, mini_px),
            _WALL_COLOR, border,
        )

        for w in genotype.walls:
            wx, wy = w.x, w.y
            if 0 <= wx < n and 0 <= wy < n:
                px = x0 + wx * mini_tile_px
                py = y_bottom + wy * mini_tile_px
                ww = max(1.0, w.w * mini_tile_px - 1)
                wh = max(1.0, w.h * mini_tile_px - 1)
                arcade.draw_rect_filled(
                    arcade.rect.LBWH(px, py, ww, wh),
                    _WALL_COLOR,
                )

        dot_r = max(1.0, mini_tile_px * 0.3)
        from src.domain.enemy_types import EnemyType
        for spawn in genotype.enemy_spawns:
            ex, ey = spawn.tx, spawn.ty
            if 0 <= ex < n and 0 <= ey < n:
                color = _SHOOTER_COLOR if spawn.type == EnemyType.SHOOTER else _ENEMY_COLOR
                arcade.draw_circle_filled(
                    x0 + (ex + 0.5) * mini_tile_px,
                    y_bottom + (ey + 0.5) * mini_tile_px,
                    dot_r, color,
                )

    @staticmethod
    def _interest_color(interest: float) -> tuple[int, int, int]:

        t = max(0.0, min(1.0, 1.0 + interest / 5.0))
        r = int(_INTEREST_BAD[0] * (1 - t) + _INTEREST_GOOD[0] * t)
        g = int(_INTEREST_BAD[1] * (1 - t) + _INTEREST_GOOD[1] * t)
        b = int(_INTEREST_BAD[2] * (1 - t) + _INTEREST_GOOD[2] * t)
        return (r, g, b)
