# -*- coding: utf-8 -*-
import numpy as np
import math

def build_sphere(radius, seg_lat, seg_lon):
    phi = np.linspace(0.0, math.pi, seg_lat + 1)
    theta = np.linspace(0.0, 2.0 * math.pi, seg_lon + 1)
    phi_grid, theta_grid = np.meshgrid(phi, theta, indexing="ij")
    x = radius * np.sin(phi_grid) * np.cos(theta_grid)
    y = radius * np.sin(phi_grid) * np.sin(theta_grid)
    z = radius * np.cos(phi_grid)
    positions = np.stack([x, y, z], axis=-1).astype('f4')
    normals = positions.copy()
    norms = np.linalg.norm(normals, axis=-1, keepdims=True)
    normals = normals / np.clip(norms, 1e-8, None)
    idx = []
    cols = seg_lon + 1
    for i in range(seg_lat):
        for j in range(seg_lon):
            a = i * cols + j
            b = a + 1
            c = (i + 1) * cols + j
            d = c + 1
            idx += [a, c, b, b, c, d]
    indices = np.array(idx, dtype=np.uint32)
    return positions.reshape(-1, 3), normals.reshape(-1, 3), indices
