# -*- coding: utf-8 -*-

def make_line_vao(ctx, prog_lines, vertices_np):
    vbo = ctx.buffer(vertices_np.astype('f4').tobytes())
    vao = ctx.vertex_array(prog_lines, [(vbo, '3f', 'in_pos')])
    return vao, len(vertices_np)

def draw_line_strip(vao, count, moderngl):
    vao.render(mode=moderngl.LINE_STRIP, vertices=count)

def draw_lines(vao, moderngl):
    vao.render(mode=moderngl.LINES)
