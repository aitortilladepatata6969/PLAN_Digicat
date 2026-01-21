# -*- coding: utf-8 -*-
import numpy as np
import math
from typing import List, Tuple


def create_icosahedron():
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    verts = [
        (-1,  phi,  0), ( 1,  phi,  0), (-1, -phi,  0), ( 1, -phi,  0),
        ( 0, -1,  phi), ( 0,  1,  phi), ( 0, -1, -phi), ( 0,  1, -phi),
        ( phi,  0, -1), ( phi,  0,  1), (-phi,  0, -1), (-phi,  0,  1)
    ]
    faces = [
        (0, 11, 5), (0, 5, 1), (0,  1, 7), (0,  7, 10), (0, 10, 11),
        (1,  5, 9), (5, 11, 4), (11, 10, 2), (10,  7, 6), (7,  1, 8),
        (3,  9, 4), (3,  4, 2), (3,  2, 6), (3,  6, 8), (3,  8, 9),
        (4,  9, 5), (2,  4, 11), (6,  2, 10), (8,  6, 7), (9,  8, 1)
    ]
    verts = np.array(verts, dtype=np.float32)
    verts /= np.linalg.norm(verts, axis=1, keepdims=True)
    return verts, faces


def midpoint(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    m = (a + b) * 0.5
    return m / np.linalg.norm(m)


def subdivide(verts: np.ndarray, faces: List[Tuple[int, int, int]], level: int):
    for _ in range(level):
        new_faces: List[Tuple[int, int, int]] = []
        mid_cache = {}
        verts_list = verts.tolist()
        def mid_idx(i: int, j: int) -> int:
            key = (i, j) if i < j else (j, i)
            if key in mid_cache:
                return mid_cache[key]
            m = midpoint(verts[i], verts[j])
            verts_list.append(m.tolist())
            idx = len(verts_list) - 1
            mid_cache[key] = idx
            return idx
        for i0, i1, i2 in faces:
            a = mid_idx(i0, i1)
            b = mid_idx(i1, i2)
            c = mid_idx(i2, i0)
            new_faces += [
                (i0, a, c),
                (i1, b, a),
                (i2, c, b),
                (a, b, c)
            ]
        verts = np.array(verts_list, dtype=np.float32)
        faces = new_faces
    return verts, faces


def build_dual_polygons(verts_unit: np.ndarray, faces: List[Tuple[int,int,int]], radius: float, lines_offset: float=1.002):
    incident_faces = {i: [] for i in range(len(verts_unit))}
    for f_idx, (i0, i1, i2) in enumerate(faces):
        incident_faces[i0].append(f_idx)
        incident_faces[i1].append(f_idx)
        incident_faces[i2].append(f_idx)
    face_centers = []
    for (i0, i1, i2) in faces:
        c = (verts_unit[i0] + verts_unit[i1] + verts_unit[i2]) / 3.0
        c = c / np.linalg.norm(c) * radius
        face_centers.append(c.astype(np.float32))
    face_centers = np.array(face_centers, dtype=np.float32)
    polygons = []
    for vidx, face_ids in incident_faces.items():
        if len(face_ids) < 3:
            continue
        v = verts_unit[vidx]
        v_world = v / np.linalg.norm(v) * radius
        n = v / np.linalg.norm(v)
        ref = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        if abs(np.dot(n, ref)) > 0.95:
            ref = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        t1 = np.cross(n, ref); t1 = t1 / np.linalg.norm(t1)
        t2 = np.cross(n, t1)
        angles = []
        for f_id in face_ids:
            c = face_centers[f_id]
            p = c - v_world
            x = np.dot(p, t1)
            y = np.dot(p, t2)
            ang = math.atan2(y, x)
            angles.append((ang, c))
        angles.sort(key=lambda x: x[0])
        poly = np.array([c for _, c in angles], dtype=np.float32)
        poly *= lines_offset
        polygons.append(poly)
    return polygons


def build_wire_segments(polys: List[np.ndarray]) -> np.ndarray:
    segs = []
    for poly in polys:
        k = len(poly)
        for i in range(k):
            a = poly[i]
            b = poly[(i+1) % k]
            segs.append(a); segs.append(b)
    return np.array(segs, dtype=np.float32)
