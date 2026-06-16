from __future__ import annotations

import math
from typing import Literal

ActionLabel = Literal["idle", "move", "move_shoot", "shoot"]

def classify_action(
    move_vec: tuple[float, float],
    shot_this_frame: bool,
) -> ActionLabel:

    is_moving = move_vec[0] != 0.0 or move_vec[1] != 0.0
    if is_moving and shot_this_frame:
        return "move_shoot"
    if is_moving:
        return "move"
    if shot_this_frame:
        return "shoot"
    return "idle"

def shannon_entropy(counts: dict[str, int]) -> float:

    total = sum(counts.values())
    if total == 0:
        return 0.0
    entropy = 0.0
    for n in counts.values():
        if n > 0:
            p = n / total
            entropy -= p * math.log2(p)
    return entropy
