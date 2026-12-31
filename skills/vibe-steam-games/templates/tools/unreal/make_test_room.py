"""Makes /Game/Maps/L_Test, the plain lit room every test plays in: a floor, four walls, a sun and sky, four starts.

  py tools/game.py python tools/unreal/make_test_room.py

Your own maps are built the same way at first, from a script: it can be run again, and a review sees what changed.
"""
import unreal

MAP = "/Game/Maps/L_Test"
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cube = unreal.load_asset("/Engine/BasicShapes/Cube")

if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    raise RuntimeError(MAP + " is there already: delete it first to make it again")
if not levels.new_level(MAP):
    raise RuntimeError("couldn't make " + MAP)


def spawn(kind, at, label, rotation=(0, 0, 0)):
    actor = actors.spawn_actor_from_class(kind, unreal.Vector(*at), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    actor.set_actor_label(label)
    return actor


def block(at, size, label):
    """A box of `size` cm centred on `at`."""
    actor = spawn(unreal.StaticMeshActor, at, label)
    actor.static_mesh_component.set_static_mesh(cube)
    actor.set_actor_scale3d(unreal.Vector(*[s / 100 for s in size]))


block((0, 0, -10), (4000, 4000, 20), "Floor")
for i, (x, y) in enumerate([(1, 0), (-1, 0), (0, 1), (0, -1)]):
    block((x * 2000, y * 2000, 200), (20 if x else 4000, 20 if y else 4000, 400), "Wall_%d" % i)
sun = spawn(unreal.DirectionalLight, (0, 0, 1000), "Sun", (0, -50, 30))
sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
sky = spawn(unreal.SkyLight, (0, 0, 1000), "SkyLight")
sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property("real_time_capture", True)
spawn(unreal.SkyAtmosphere, (0, 0, 0), "Sky")
for i, (x, y) in enumerate([(-600, -600), (600, -600), (-600, 600), (600, 600)]):
    spawn(unreal.PlayerStart, (x, y, 100), "Start_%d" % i)

if not levels.save_current_level():
    raise RuntimeError("the level wasn't saved")
unreal.log("made " + MAP)
