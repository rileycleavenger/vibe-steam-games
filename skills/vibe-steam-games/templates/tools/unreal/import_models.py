"""Imports build/models/*.glb (tools/blender/build_models.py) into /Game/Models/<name>, new or again.

  py tools/game.py python tools/unreal/import_models.py [start of a name]

An asset already in git is read-only until locked: tools/lfs_lock.sh Content/Models first, or the save fails.
"""
import glob
import os
import sys

import unreal

SOURCE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "build", "models")
lib = unreal.EditorAssetLibrary
wanted = sys.argv[1] if len(sys.argv) > 1 else ""
files = sorted(glob.glob(os.path.join(SOURCE, wanted + "*.glb")))
if not files:
    raise RuntimeError("nothing to import: %s/%s*.glb" % (SOURCE, wanted))

for path in files:
    name = os.path.splitext(os.path.basename(path))[0]
    folder = "/Game/Models/" + name
    # (an import over an old one keeps the old materials as they were: start those fresh)
    for old in ("Materials", "Textures"):
        for sub in (folder + "/" + old, folder + "/" + name + "/" + old):
            if lib.does_directory_exist(sub) and not lib.delete_directory(sub):
                raise RuntimeError("couldn't delete %s: locked? tools/lfs_lock.sh Content/Models" % sub)
    task = unreal.AssetImportTask()
    task.filename = path
    task.destination_path = folder
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes = [a for a in (lib.load_asset(p) for p in task.imported_object_paths) if isinstance(a, unreal.StaticMesh)]
    if not meshes:
        raise RuntimeError("%s gave no static mesh: %s" % (path, list(task.imported_object_paths)))
    for mesh in meshes:
        size = mesh.get_bounding_box().max - mesh.get_bounding_box().min
        empty = [i for i, m in enumerate(mesh.static_materials) if not m.material_interface]
        if empty:
            raise RuntimeError("%s: no material in slots %s" % (mesh.get_path_name(), empty))
        # (a save that fails is only a False: look at it)
        if not lib.save_loaded_asset(mesh, only_if_is_dirty=False):
            raise RuntimeError("%s wasn't saved: tools/lfs_lock.sh Content/Models" % mesh.get_path_name())
        unreal.log("imported %s, %d x %d x %d cm" % (mesh.get_path_name(), size.x, size.y, size.z))
