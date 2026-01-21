# -*- coding: utf-8 -*-
import math
import numpy as np
import pyglet
from config import EARTH_RADIUS


def deg_label_lon(lon_deg):
    d = int(round(lon_deg)) % 360
    if d == 0: return "0°"
    if d < 180: return f"{d}°E"
    if d == 180: return "180°W"
    return f"{360 - d}°W"


def deg_label_lat(lat_deg):
    d = int(round(lat_deg))
    if d == 0: return "0°"
    return f"{abs(d)}°{'N' if d > 0 else 'S'}"


def init_labels(meridian_step, parallel_step):
    labels = []
    if meridian_step > 0:
        for lon_deg in np.arange(0, 360, meridian_step):
            lon = math.radians(float(lon_deg))
            lat = 0.0
            r = EARTH_RADIUS * 1.02
            x = r * math.cos(lat) * math.cos(lon)
            y = r * math.cos(lat) * math.sin(lon)
            z = r * math.sin(lat)
            label = pyglet.text.Label(
                deg_label_lon(lon_deg),
                font_name='Arial', font_size=12,
                color=(50, 180, 255, 255), x=0, y=0,
                anchor_x='center', anchor_y='center'
            )
            labels.append((np.array([x, y, z], dtype='f4'), label))
    if parallel_step > 0:
        for lat_deg in np.arange(-90, 91, parallel_step):
            lat = math.radians(float(lat_deg))
            lon = 0.0
            r = EARTH_RADIUS * 1.02
            x = r * math.cos(lat) * math.cos(lon)
            y = r * math.cos(lat) * math.sin(lon)
            z = r * math.sin(lat)
            label = pyglet.text.Label(
                deg_label_lat(lat_deg),
                font_name='Arial', font_size=12,
                color=(0, 220, 120, 255), x=0, y=0,
                anchor_x='center', anchor_y='center'
            )
            labels.append((np.array([x, y, z], dtype='f4'), label))
    return labels


def project_to_screen(p_world, mvp, width, height):
    v = np.array([p_world[0], p_world[1], p_world[2], 1.0], dtype='f4')
    clip = mvp @ v
    w = clip[3]
    if abs(w) < 1e-6:
        return False, 0, 0, 0
    ndc = clip[:3] / w
    if ndc[2] < -1.0 or ndc[2] > 1.0:
        return False, 0, 0, ndc[2]
    x = (ndc[0] * 0.5 + 0.5) * width
    y = (ndc[1] * 0.5 + 0.5) * height
    return True, int(x), int(y), ndc[2]


def facing_camera(p_world, eye):
    n = p_world / np.linalg.norm(p_world)
    vdir = (eye - p_world); vdir = vdir / np.linalg.norm(vdir)
    return np.dot(n, vdir) > 0.0


def draw_labels(labels, mvp, eye, width, height):
    for pos, label in labels:
        if not facing_camera(pos, eye):
            label.opacity = 0
            continue
        ok, sx, sy, _ = project_to_screen(pos, mvp, width, height)
        if ok:
            label.x, label.y = sx, sy
            label.opacity = 255
            label.draw()
        else:
            label.opacity = 0
