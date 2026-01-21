# -*- coding: utf-8 -*-
import pyglet

class Hud:
    def __init__(self, window):
        self.label = pyglet.text.Label(
            "", font_name='Arial', font_size=12,
            x=10, y=window.height - 10, anchor_x='left', anchor_y='top',
            color=(240, 240, 240, 255)
        )
        self.window = window

    def update(self, text: str):
        self.label.text = text
        self.label.y = self.window.height - 10
        self.label.draw()
