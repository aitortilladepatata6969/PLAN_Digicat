# -*- coding: utf-8 -*-
import math

SQRT3 = math.sqrt(3.0)

def hex_count_from_level(level: int) -> int:
    f = 2 ** level
    return max(0, 10 * (f * f) - 10)

def level_from_hex_edge(R_km: float, a_km: float) -> float:
    if a_km <= 0:
        return 0.0
    area_sphere = 4.0 * math.pi * (R_km ** 2)
    area_hex = (3.0 * SQRT3 / 2.0) * (a_km ** 2)
    n_hex = area_sphere / area_hex
    f = math.sqrt(max(1e-9, n_hex / 10.0))
    L = math.log2(max(1.0, f))
    return L

def estimate_wire_vbo_mb(level: int) -> float:
    f2 = (2 ** level) ** 2
    edges = 30 * f2
    points = 2 * edges
    bytes_total = points * 3 * 4
    return bytes_total / (1024.0 * 1024.0)
