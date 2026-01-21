# -*- coding: utf-8 -*-
import numpy as np
import math
from config import LINES_OFFSET, EARTH_RADIUS


def build_meridian_vertices(lon_deg, samples, radius, offset=LINES_OFFSET):
    lon = math.radians(lon_deg)
    lat = np.linspace(-math.pi/2, math.pi/2, samples, dtype=np.float32)
    r = radius * offset
    x = r * np.cos(lat) * math.cos(lon)
    y = r * np.cos(lat) * math.sin(lon)
    z = r * np.sin(lat)
    return np.stack([x, y, z], axis=-1).astype('f4')


def build_parallel_vertices(lat_deg, samples, radius, offset=LINES_OFFSET):
    lat = math.radians(lat_deg)
    theta = np.linspace(0.0, 2.0 * math.pi, samples, dtype=np.float32)
    r = radius * offset
    x = r * math.cos(lat) * np.cos(theta)
    y = r * math.cos(lat) * np.sin(theta)
    z = r * math.sin(lat) * np.ones_like(theta)
    return np.stack([x, y, z], axis=-1).astype('f4')
