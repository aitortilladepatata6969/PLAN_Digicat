# -*- coding: utf-8 -*-
from pyglet.window import key, mouse
import math

def attach_handlers(window, camera, state, callbacks):
    @window.event
    def on_mouse_drag(x, y, dx, dy, buttons, modifiers):
        if buttons & mouse.LEFT:
            camera.yaw += dx * 0.005
            camera.pitch += dy * 0.005
            camera.clamp_pitch()

    @window.event
    def on_mouse_scroll(x, y, scroll_x, scroll_y):
        camera.dist *= (1.0 - scroll_y * 0.1)
        from config import EARTH_RADIUS
        camera.dist = max(EARTH_RADIUS * 1.2, min(EARTH_RADIUS * 10.0, camera.dist))

    @window.event
    def on_key_press(symbol, modifiers):
        if symbol == key.R:
            camera.yaw = -60.0 * math.pi / 180.0
            camera.pitch = 20.0 * math.pi / 180.0
            from config import EARTH_RADIUS
            camera.dist = EARTH_RADIUS * 3.0
        elif symbol == key.W:
            state.show_sphere = not state.show_sphere
        elif symbol == key.M:
            state.show_meridians = not state.show_meridians
        elif symbol == key.P:
            state.show_parallels = not state.show_parallels
        elif symbol == key.L:
            state.show_labels = not state.show_labels
        elif symbol == key.G:
            state.show_highlights = not state.show_highlights
        elif symbol == key.H:
            state.show_wire = not state.show_wire
        elif symbol == key.SPACE:
            state.auto_rotate = not state.auto_rotate
        elif symbol == key.BRACKETLEFT:
            state.rot_speed = max(0.0, state.rot_speed - 0.2)
        elif symbol == key.BRACKETRIGHT:
            state.rot_speed = min(4.0, state.rot_speed + 0.2)
        elif symbol == key.Z:
            state.meridian_step = max(1, state.meridian_step - 1)
            callbacks['rebuild_grid']()
            callbacks['init_labels']()
        elif symbol == key.X:
            state.meridian_step = max(1, state.meridian_step + 1)
            callbacks['rebuild_grid']()
            callbacks['init_labels']()
        elif symbol == key.C:
            state.parallel_step = max(1, state.parallel_step - 1)
            callbacks['rebuild_grid']()
            callbacks['init_labels']()
        elif symbol == key.V:
            state.parallel_step = max(1, state.parallel_step + 1)
            callbacks['rebuild_grid']()
            callbacks['init_labels']()
        elif symbol == key.N:
            state.subdiv_level = max(1, state.subdiv_level - 1)
            callbacks['rebuild_hex']()
        elif symbol == key.B:
            state.subdiv_level = min(8, state.subdiv_level + 1)
            callbacks['rebuild_hex']()
        callbacks['update_hud']()
