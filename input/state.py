# -*- coding: utf-8 -*-
from dataclasses import dataclass
from config import MERIDIAN_STEP_INIT, PARALLEL_STEP_INIT, SUBDIV_INIT

@dataclass
class AppState:
    auto_rotate: bool = True
    rot_speed: float = 0.6
    show_sphere: bool = True
    show_meridians: bool = True
    show_parallels: bool = True
    show_highlights: bool = True
    show_wire: bool = True
    show_labels: bool = True
    meridian_step: int = MERIDIAN_STEP_INIT
    parallel_step: int = PARALLEL_STEP_INIT
    subdiv_level: int = SUBDIV_INIT
