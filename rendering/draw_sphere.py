# -*- coding: utf-8 -*-
import numpy as np

def make_sphere_vao(ctx, prog_sphere, positions, normals, indices):
    vbo_pos = ctx.buffer(positions.astype('f4').tobytes())
    vbo_nrm = ctx.buffer(normals.astype('f4').tobytes())
    ibo = ctx.buffer(indices.astype(np.uint32).tobytes())
    vao = ctx.vertex_array(prog_sphere, [(vbo_pos,'3f','in_pos'), (vbo_nrm,'3f','in_norm')], ibo)
    return vao, len(indices)
