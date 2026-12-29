"""Provini Cycles con gli stessi materiali del gioco."""
import math as m
import bpy
from mathutils import Vector
from kit import to_blender


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def stage(sun=(35, -40), power=3.2, sky=(.42, .55, .75), strength=.9, samples=24, size=(1280, 720)):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.render.resolution_x, s.render.resolution_y = size
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    w = s.world or bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    b = w.node_tree.nodes['Background']
    b.inputs[0].default_value = (*sky, 1)
    b.inputs[1].default_value = strength
    l = bpy.data.lights.new('sun', 'SUN')
    l.energy, l.angle, l.color = power, .02, (1, .86, .68)
    o = bpy.data.objects.new('sun', l)
    s.collection.objects.link(o)
    a, h = m.radians(sun[1]), m.radians(sun[0])
    d = Vector(to_blender((m.sin(a) * m.cos(h), -m.sin(h), m.cos(a) * m.cos(h))))
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def shot(path, eye, target, fov=60):
    s = bpy.context.scene
    c = bpy.data.cameras.new('c')
    c.sensor_fit, c.angle = 'VERTICAL', m.radians(fov)
    c.clip_end, c.clip_start = 1500, .02
    o = bpy.data.objects.new('c', c)
    s.collection.objects.link(o)
    o.location = to_blender(eye)
    o.rotation_euler = (Vector(to_blender(target)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera = o
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def place(o, x, y, z, yaw=0):
    o.location = to_blender((x, y, z))
    o.rotation_euler = (0, 0, m.radians(-yaw))
