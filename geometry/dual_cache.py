# -*- coding: utf-8 -*-
import numpy as np
from typing import List
from .polyhedra import create_icosahedron, subdivide


def _face_centers_unit(verts_unit: np.ndarray, faces: List[tuple]) -> np.ndarray:
    F = np.asarray(faces, dtype=np.int32)
    tri = verts_unit[F]
    centers = tri.mean(axis=1)
    centers /= np.linalg.norm(centers, axis=1, keepdims=True)
    return centers.astype(np.float32)


def _incident_faces(faces: List[tuple], vcount: int) -> List[List[int]]:
    inc = [[] for _ in range(vcount)]
    for f_idx, (i0, i1, i2) in enumerate(faces):
        inc[i0].append(f_idx)
        inc[i1].append(f_idx)
        inc[i2].append(f_idx)
    return inc


def _dual_polygons_fast(verts_unit: np.ndarray, faces: List[tuple], radius: float, lines_offset: float) -> List[np.ndarray]:
    centers = _face_centers_unit(verts_unit, faces) * radius
    inc = _incident_faces(faces, len(verts_unit))
    polys: List[np.ndarray] = []
    ref_z = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    ref_x = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    for vidx, face_ids in enumerate(inc):
        if len(face_ids) < 3:
            continue
        v = verts_unit[vidx]
        v_world = v / np.linalg.norm(v) * radius
        n = v / np.linalg.norm(v)
        ref = ref_z if abs(float(np.dot(n, ref_z))) <= 0.95 else ref_x
        t1 = np.cross(n, ref); t1 = t1 / np.linalg.norm(t1)
        t2 = np.cross(n, t1)
        c_sel = centers[face_ids]
        p = c_sel - v_world
        x = p @ t1
        y = p @ t2
        ang = np.arctan2(y, x)
        order = np.argsort(ang)
        poly = c_sel[order] * lines_offset
        polys.append(poly.astype(np.float32))
    return polys


def _wire_segments(polys: List[np.ndarray]) -> np.ndarray:
    segs = []
    for poly in polys:
        k = len(poly)
        a = poly
        b = np.roll(poly, -1, axis=0)
        ab = np.empty((k*2, 3), dtype=np.float32)
        ab[0::2] = a
        ab[1::2] = b
        segs.append(ab)
    if not segs:
        return np.zeros((0,3), dtype=np.float32)
    return np.vstack(segs)


class IcoDualCache:
    def __init__(self, radius: float, lines_offset: float):
        self.radius = radius
        self.lines_offset = lines_offset
        self.base_verts, self.base_faces = create_icosahedron()
        self.cache = {}

    def get(self, level: int):
        if level in self.cache:
            return self.cache[level]
        verts_unit, faces = subdivide(self.base_verts, self.base_faces, level)
        polys = _dual_polygons_fast(verts_unit, faces, self.radius, self.lines_offset)
        counts = [len(p) for p in polys]
        hex_count = sum(1 for k in counts if k == 6)
        pent_count = sum(1 for k in counts if k == 5)
        wire_positions = _wire_segments(polys)
        self.cache[level] = (wire_positions, hex_count, pent_count)
        return self.cache[level]
