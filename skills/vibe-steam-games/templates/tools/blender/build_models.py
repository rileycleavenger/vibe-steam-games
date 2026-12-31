"""Builds the models of models.py without Blender's window: build/models/<name>.glb, and pictures of it to look at.

  blender -b --factory-startup --python-exit-code 1 -P tools/blender/build_models.py -- [start of a name]

One at a time: two Blenders building at once overwrite each other's files. Pictures: build/models/previews/<name>_<view>.png,
from in front, behind and above. Look at every one before importing; what a script says it made isn't what it made.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import models  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "build", "models"))
VIEWS = {"front": (-0.7, -1.0, 0.5), "back": (0.7, 1.0, 0.5), "top": (0.2, -0.4, 1.0)}


def pictures(obj, name):
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    middle = sum(corners, Vector()) / 8
    reach = max((c - middle).length for c in corners)
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = 900
    world = scene.world = bpy.data.worlds.new("Room")
    world.use_nodes = True
    next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.35, 0.37, 0.4, 1)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.0, 0.1
    sun.rotation_euler = (math.radians(45), 0, math.radians(-35))
    scene.collection.objects.link(sun)
    camera = scene.camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.clip_start = reach / 100
    scene.collection.objects.link(camera)
    for view, toward in VIEWS.items():
        away = Vector(toward).normalized()
        camera.location = middle + away * reach * 3.4
        camera.rotation_euler = away.to_track_quat("Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "previews", "%s_%s.png" % (name, view))
        bpy.ops.render.render(write_still=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    wanted = args[0] if args else ""
    chosen = [m for m in models.MODELS if m.__name__.startswith(wanted)]
    if not chosen:
        raise SystemExit("no model starts with %r" % wanted)
    os.makedirs(os.path.join(OUT, "previews"), exist_ok=True)
    for make in chosen:
        common.reset()
        name = make.__name__
        obj = common.join(make(), name)
        obj.data.calc_loop_triangles()
        if any(not slot.material for slot in obj.material_slots):
            raise SystemExit("%s: a material slot is empty" % name)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True)
        print("%s: %d triangles, %s m, %d materials" % (name, len(obj.data.loop_triangles), " x ".join("%.2f" % d for d in obj.dimensions), len(obj.material_slots)))
        pictures(obj, name)


main()
