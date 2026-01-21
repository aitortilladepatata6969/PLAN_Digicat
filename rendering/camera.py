# -*- coding: utf-8 -*-
import numpy as np
import math
from config import EARTH_RADIUS

class OrbitalCamera:
    def __init__(self):
        self.yaw = -60.0 * math.pi / 180.0
        self.pitch = 20.0 * math.pi / 180.0
        self.dist = EARTH_RADIUS * 3.0
        self.fov = 45.0 * math.pi / 180.0
        self.near = EARTH_RADIUS * 0.1
        self.far  = EARTH_RADIUS * 10.0

    def clamp_pitch(self):
        self.pitch = max(-math.pi/2 + 0.01, min(math.pi/2 - 0.01, self.pitch))

    def matrices(self, width: int, height: int):
        aspect = max(1e-6, width / float(height))
        f = 1.0 / math.tan(self.fov / 2.0)
        proj = np.array([[f/aspect,0,0,0],[0,f,0,0],[0,0,(self.far+self.near)/(self.near-self.far),(2*self.far*self.near)/(self.near-self.far)],[0,0,-1,0]], dtype=np.float32)
        cx = self.dist * math.cos(self.pitch) * math.cos(self.yaw)
        cy = self.dist * math.cos(self.pitch) * math.sin(self.yaw)
        cz = self.dist * math.sin(self.pitch)
        eye = np.array([cx, cy, cz], dtype=np.float32)
        target = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        up = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        fwd = (target - eye); fwd = fwd / np.linalg.norm(fwd)
        side = np.cross(fwd, up); side = side / np.linalg.norm(side)
        upn = np.cross(side, fwd)
        view = np.identity(4, dtype=np.float32)
        view[0,:3] = side
        view[1,:3] = upn
        view[2,:3] = -fwd
        trans = np.identity(4, dtype=np.float32)
        trans[:3,3] = -eye
        view = view @ trans
        model = np.identity(4, dtype=np.float32)
        mvp = proj @ view @ model
        return mvp.T, model.T, eye
