"""Helpers for models made by script. 1 unit is 1 m; Z is up; a model stands on the ground, its pivot where the game holds or
places it; its front is Blender's -Y, which Unreal sees as +Y."""
import math

import bpy


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


def material(name, color, metallic=0.0, roughness=0.5, glow=0.0):
    """A plain Principled material, one per name. `color` is linear RGB."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*color, 1.0)
    node.inputs["Metallic"].default_value = metallic
    node.inputs["Roughness"].default_value = roughness
    if glow:
        node.inputs["Emission Color"].default_value = (*color, 1.0)
        node.inputs["Emission Strength"].default_value = glow
    return mat


def _done(mat, bevel, smooth):
    obj = bpy.context.active_object
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 3, "ANGLE"
        mod.harden_normals = True
    for polygon in obj.data.polygons:
        polygon.use_smooth = smooth or bool(bevel)
    return obj


def box(size, at, mat, bevel=0.003, turn=(0, 0, 0)):
    """Real things have no perfectly sharp edge: the bevel is what catches the light."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=at, rotation=[math.radians(a) for a in turn])
    bpy.context.active_object.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _done(mat, bevel, False)


def cylinder(radius, height, at, mat, bevel=0.003, turn=(0, 0, 0), sides=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=height, location=at, rotation=[math.radians(a) for a in turn])
    return _done(mat, bevel, True)


def join(parts, name):
    """One mesh of the parts, its pivot at the world's origin."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        for mod in list(obj.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = obj.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj
