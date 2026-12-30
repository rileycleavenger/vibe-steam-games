"""The game's models: one function each, named after its asset, returning the parts (tools/blender/build_models.py joins them)."""
from common import box, cylinder, material


def SM_Crate():
    wood = material("M_CrateWood", (0.28, 0.15, 0.07), roughness=0.75)
    iron = material("M_CrateIron", (0.08, 0.08, 0.09), metallic=1.0, roughness=0.45)
    parts = [box((0.76, 0.76, 0.76), (0, 0, 0.4), wood)]
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(box((0.08, 0.08, 0.8), (x * 0.37, y * 0.37, 0.4), iron, bevel=0.006))
        parts.append(cylinder(0.02, 0.2, (x * 0.4, 0, 0.55), iron, turn=(90, 0, 0), sides=24))
    return parts


MODELS = [SM_Crate]
