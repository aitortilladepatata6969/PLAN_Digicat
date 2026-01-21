# -*- coding: utf-8 -*-
import moderngl

def create_context():
    ctx = moderngl.create_context()
    ctx.enable(moderngl.DEPTH_TEST)
    ctx.enable(moderngl.CULL_FACE)
    ctx.front_face = 'ccw'
    ctx.cull_face = 'back'
    return ctx
