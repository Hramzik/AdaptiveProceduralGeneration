from __future__ import annotations

import math

import arcade

from src.config.game_config import GameConfig

_BG_COLOR = (10, 10, 18, 210)
_TITLE_COLOR = (200, 200, 240)
_SUBTITLE_COLOR = (140, 140, 180)
_BAR_BG_COLOR = (40, 40, 60)
_BAR_FG_COLOR = (80, 160, 255)
_TITLE_FONT = 28
_SUBTITLE_FONT = 14
_BAR_W = 300
_BAR_H = 16

class LoadingScreenRenderer:

    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self._elapsed: float = 0.0

    def update(self, dt: float) -> None:

        self._elapsed += dt

    def reset(self) -> None:

        self._elapsed = 0.0

    def draw(self, width: float, height: float) -> None:

        cx = width / 2
        cy = height / 2

        arcade.draw_rect_filled(
            arcade.rect.LBWH(0, 0, width, height),
            _BG_COLOR,
        )

        arcade.draw_text(
            "Generating Level...",
            x=cx,
            y=cy + 60,
            color=_TITLE_COLOR,
            font_size=_TITLE_FONT,
            bold=True,
            anchor_x="center",
            anchor_y="center",
        )

        arcade.draw_text(
            "Evolving room layouts based on your play style",
            x=cx,
            y=cy + 20,
            color=_SUBTITLE_COLOR,
            font_size=_SUBTITLE_FONT,
            anchor_x="center",
            anchor_y="center",
        )

        bar_x = cx - _BAR_W / 2
        bar_y = cy - 20

        arcade.draw_rect_filled(
            arcade.rect.LBWH(bar_x, bar_y, _BAR_W, _BAR_H),
            _BAR_BG_COLOR,
        )

        t = self._elapsed * 1.5
        glow_center = bar_x + (_BAR_W * (0.5 + 0.5 * math.sin(t)))
        glow_w = _BAR_W * 0.35
        glow_left = max(bar_x, glow_center - glow_w / 2)
        glow_right = min(bar_x + _BAR_W, glow_center + glow_w / 2)
        if glow_right > glow_left:
            arcade.draw_rect_filled(
                arcade.rect.LBWH(glow_left, bar_y, glow_right - glow_left, _BAR_H),
                _BAR_FG_COLOR,
            )

        arcade.draw_rect_outline(
            arcade.rect.LBWH(bar_x, bar_y, _BAR_W, _BAR_H),
            _SUBTITLE_COLOR,
            1,
        )

        dots = "." * (int(self._elapsed * 2) % 4)
        arcade.draw_text(
            f"Please wait{dots}",
            x=cx,
            y=cy - 55,
            color=_SUBTITLE_COLOR,
            font_size=_SUBTITLE_FONT,
            anchor_x="center",
            anchor_y="center",
        )
