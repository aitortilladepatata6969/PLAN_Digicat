# -*- coding: utf-8 -*-
import os
import numpy as np
import pyglet
import moderngl

from config import (
    EARTH_RADIUS, SEGMENTS_LAT, SEGMENTS_LON, LINE_SAMPLES, LINES_OFFSET,
    BG_COLOR, SPHERE_COLOR, COLOR_MERIDIAN, COLOR_PARALLEL, COLOR_HIGHLIGHT,
    WIRE_COLOR, LINE_WIDTH, TARGET_HEX_EDGE_KM, MAX_SUBDIV_LEVEL
)

from rendering.context import create_context
from rendering.camera import OrbitalCamera
from rendering.hud import Hud
from rendering.labels import init_labels, draw_labels
from rendering.draw_sphere import make_sphere_vao
from rendering.draw_lines import make_line_vao

from geometry.sphere_mesh import build_sphere
from geometry.grid import build_meridian_vertices, build_parallel_vertices
from geometry.dual_cache import IcoDualCache
from geometry.scale import level_from_hex_edge, estimate_wire_vbo_mb

from input.state import AppState
from input.controls import attach_handlers


def load_shader_program(ctx, name_base: str):
    here = os.path.dirname(__file__)
    with open(os.path.join(here, 'shaders', name_base + '.vert'), 'r', encoding='utf-8') as f:
        vs_src = f.read()
    with open(os.path.join(here, 'shaders', name_base + '.frag'), 'r', encoding='utf-8') as f:
        fs_src = f.read()
    return ctx.program(vertex_shader=vs_src, fragment_shader=fs_src)


def make_grid_vaos(ctx, prog_lines, meridian_step, parallel_step):
    meridian_vaos = []
    parallel_vaos = []
    highlight_vaos = []
    if meridian_step > 0:
        for lon_deg in np.arange(0, 360, meridian_step):
            verts = build_meridian_vertices(float(lon_deg), LINE_SAMPLES, EARTH_RADIUS)
            vao, cnt = make_line_vao(ctx, prog_lines, verts)
            meridian_vaos.append((lon_deg, vao, cnt))
    if parallel_step > 0:
        for lat_deg in np.arange(-90, 91, parallel_step):
            verts = build_parallel_vertices(float(lat_deg), LINE_SAMPLES, EARTH_RADIUS)
            vao, cnt = make_line_vao(ctx, prog_lines, verts)
            parallel_vaos.append((lat_deg, vao, cnt))
    vao_g, cnt_g = make_line_vao(ctx, prog_lines, build_meridian_vertices(0.0, LINE_SAMPLES, EARTH_RADIUS, offset=LINES_OFFSET*1.003))
    vao_e, cnt_e = make_line_vao(ctx, prog_lines, build_parallel_vertices(0.0, LINE_SAMPLES, EARTH_RADIUS, offset=LINES_OFFSET*1.003))
    highlight_vaos = [('G', vao_g, cnt_g), ('E', vao_e, cnt_e)]
    return meridian_vaos, parallel_vaos, highlight_vaos


def build_wire(ctx, prog_lines, subdiv_level):
    # Clamp para evitar crash por memoria
    level = max(1, min(MAX_SUBDIV_LEVEL, subdiv_level))
    est_mb = estimate_wire_vbo_mb(level)
    # Si el VBO estimado excede ~256MB, baja nivel automáticamente
    while est_mb > 256 and level > 1:
        level -= 1
        est_mb = estimate_wire_vbo_mb(level)
    wire_positions, hex_count, pent_count = wire_cache.get(level)
    vbo = ctx.buffer(wire_positions.astype('f4').tobytes())
    vao = ctx.vertex_array(prog_lines, [(vbo, '3f', 'in_pos')])
    return vao, hex_count, pent_count


def main():
    window = pyglet.window.Window(width=1024, height=768, resizable=True, caption="Esfera + grid + wireframe (GPU)")
    ctx = create_context()
    state = AppState()
    camera = OrbitalCamera()
    hud = Hud(window)

    # Cache de wireframe para acelerar niveles altos
    global wire_cache
    wire_cache = IcoDualCache(EARTH_RADIUS, LINES_OFFSET)

    # Ajuste automático del nivel de subdivisión según objetivo de lado del hex
    L_auto = level_from_hex_edge(EARTH_RADIUS, TARGET_HEX_EDGE_KM)
    state.subdiv_level = max(1, min(MAX_SUBDIV_LEVEL, int(round(L_auto))))

    prog_sphere = load_shader_program(ctx, 'sphere')
    prog_lines  = load_shader_program(ctx, 'lines')

    positions, normals, indices = build_sphere(EARTH_RADIUS * 0.999, SEGMENTS_LAT, SEGMENTS_LON)
    sphere_vao, sphere_count = make_sphere_vao(ctx, prog_sphere, positions, normals, indices)

    meridian_vaos, parallel_vaos, highlight_vaos = make_grid_vaos(ctx, prog_lines, state.meridian_step, state.parallel_step)
    labels = init_labels(state.meridian_step, state.parallel_step)

    wire_vao, hex_count, pent_count = build_wire(ctx, prog_lines, state.subdiv_level)

    def rebuild_grid():
        nonlocal meridian_vaos, parallel_vaos, highlight_vaos
        meridian_vaos, parallel_vaos, highlight_vaos = make_grid_vaos(ctx, prog_lines, state.meridian_step, state.parallel_step)

    def rebuild_hex():
        nonlocal wire_vao, hex_count, pent_count
        wire_vao, hex_count, pent_count = build_wire(ctx, prog_lines, state.subdiv_level)

    def init_labels_cb():
        nonlocal labels
        labels = init_labels(state.meridian_step, state.parallel_step)

    def update_hud():
        est_mb = estimate_wire_vbo_mb(state.subdiv_level)
        hud.update((f"Rot auto: {'ON' if state.auto_rotate else 'OFF'} vel: {state.rot_speed:.2f} rad/s "
                    f"Meridianos: {state.meridian_step}° Paralelos: {state.parallel_step}° "
                    f"Hex: {hex_count} Pent: {pent_count} Subdiv: {state.subdiv_level} (~{est_mb:.1f} MB) "
                    f"Objetivo lado hex: {TARGET_HEX_EDGE_KM:.0f} km (MAX L={MAX_SUBDIV_LEVEL}) "
                    f"Toggles: W/M/P/L/G/H Z/X/C/V [/] N/B"))

    attach_handlers(window, camera, state, {
        'rebuild_grid': rebuild_grid,
        'rebuild_hex': rebuild_hex,
        'init_labels': init_labels_cb,
        'update_hud': update_hud
    })

    @window.event
    def on_resize(width, height):
        ctx.viewport = (0, 0, width, height)

    @window.event
    def on_draw():
        window.clear()
        ctx.clear(BG_COLOR[0], BG_COLOR[1], BG_COLOR[2], BG_COLOR[3], depth=1.0)
        mvp, model, eye = camera.matrices(*window.get_size())
        try:
            ctx.line_width = LINE_WIDTH
        except Exception:
            pass
        if state.show_sphere:
            prog_sphere['mvp'].write(mvp.tobytes())
            prog_sphere['model'].write(model.tobytes())
            prog_sphere['base_color'].value = SPHERE_COLOR
            prog_sphere['light_dir'].value = (0.3, 0.4, 0.85)
            sphere_vao.render(moderngl.TRIANGLES, vertices=sphere_count)
        if state.show_meridians:
            prog_lines['mvp'].write(mvp.tobytes())
            prog_lines['color'].value = COLOR_MERIDIAN
            for _, vao, count in meridian_vaos:
                vao.render(mode=moderngl.LINE_STRIP, vertices=count)
        if state.show_parallels:
            prog_lines['mvp'].write(mvp.tobytes())
            prog_lines['color'].value = COLOR_PARALLEL
            for _, vao, count in parallel_vaos:
                vao.render(mode=moderngl.LINE_STRIP, vertices=count)
        if state.show_highlights:
            prog_lines['mvp'].write(mvp.tobytes())
            prog_lines['color'].value = COLOR_HIGHLIGHT
            for _, vao, count in highlight_vaos:
                vao.render(mode=moderngl.LINE_STRIP, vertices=count)
        if state.show_wire:
            prog_lines['mvp'].write(mvp.tobytes())
            prog_lines['color'].value = WIRE_COLOR
            wire_vao.render(mode=moderngl.LINES)
        if state.show_labels:
            w, h = window.get_size()
            draw_labels(labels, mvp, eye, w, h)
        update_hud()

    def tick(dt):
        if state.auto_rotate and state.rot_speed > 0.0:
            camera.yaw += state.rot_speed * dt

    pyglet.clock.schedule_interval(tick, 1/60.0)
    pyglet.app.run()


if __name__ == '__main__':
    main()
