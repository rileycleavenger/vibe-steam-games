# Godot 4 gotchas (read before writing GDScript)

Models mix Godot 3 and Godot 4 APIs. Any left-column usage is a bug.

## Renamed / removed APIs
| Godot 3 (wrong) | Godot 4.x (right) |
|---|---|
| `export var x = 1` | `@export var x: int = 1` |
| `onready var n = $N` | `@onready var n: Node3D = $N` |
| `tool` | `@tool` |
| `yield(obj, "sig")` | `await obj.sig` |
| `yield(get_tree().create_timer(1), "timeout")` | `await get_tree().create_timer(1.0).timeout` |
| `connect("pressed", self, "_on_pressed")` | `pressed.connect(_on_pressed)` |
| `emit_signal("hit", 5)` | `hit.emit(5)` |
| `scene.instance()` | `scene.instantiate()` |
| `KinematicBody` / `KinematicBody2D` | `CharacterBody3D` / `CharacterBody2D` |
| `move_and_slide(velocity, Vector3.UP)` | set `velocity`, then `move_and_slide()` (no args) |
| `Spatial` | `Node3D` |
| `rand_range(a, b)` / `randi() % n` | `randf_range(a, b)` / `randi_range(0, n - 1)` |
| `get_tree().change_scene("res://x.tscn")` | `get_tree().change_scene_to_file("res://x.tscn")` |
| `Tween` node + `interpolate_property` | `var t := create_tween(); t.tween_property(node, "position", target, 0.3)` |
| `File.new()` / `Directory.new()` | `FileAccess.open(path, FileAccess.WRITE)` / `DirAccess.open(path)` |
| `OS.get_ticks_msec()` | `Time.get_ticks_msec()` |
| `PoolStringArray` etc. | `PackedStringArray` etc. |
| `to_json` / `parse_json` | `JSON.stringify(v)` / `JSON.parse_string(s)` |
| `deg2rad` / `rad2deg` | `deg_to_rad` / `rad_to_deg` |
| `stepify` | `snapped` |
| `BUTTON_LEFT` | `MOUSE_BUTTON_LEFT` |
| `KEY_*` scancode | `KEY_*` keycode; `event.keycode` / `event.physical_keycode` |
| `setget` | `var x: int: set = _set_x, get = _get_x` (or inline `set(v):`) |
| `.xform()` | `transform * v` |
| `Position3D` / `Position2D` | `Marker3D` / `Marker2D` |
| `VisibilityNotifier` | `VisibleOnScreenNotifier3D` |
| `Navigation` node | `NavigationRegion3D` + `NavigationAgent3D` |
| `Particles` | `GPUParticles3D` / `CPUParticles3D` |
| `rect_size`, `rect_position` | `size`, `position` (Control) |
| `update()` (CanvasItem redraw) | `queue_redraw()` |
| `get_world()` | `get_world_3d()` |
| `ClippedCamera` | `SpringArm3D` + `Camera3D` |
| `get_node("/root/Global")` for autoloads | the autoload's name directly: `Global.foo` |

## Behaviour that trips agents
- **Typed arrays:** use `Array[Enemy]`. Assigning an untyped array to it fails at runtime.
- **`:=` inference:** it fails when the right-hand side is a Variant (e.g. `dict["k"]`, `get_node()`). Annotate the type explicitly in those cases.
- **`@onready` + `@export` on the same var:** this is a warning (an error under our settings). Pick one.
- **Physics:** move bodies in `_physics_process`, not `_process`. Jolt is the default 3D physics since 4.6, so check any code that relies on GodotPhysics-specific behaviour.
- **Collisions:** layers and masks are 1-based in the inspector (`set_collision_layer_value(1, true)`) but bitmasks in code (`collision_layer = 1 << 0`). Name the layers in Project Settings and keep a table in CLAUDE.md.
- **Area signals:** `body_entered` only fires if the area's **mask** includes the body's **layer** and `monitoring` is true.
- **Freeing nodes:** use `queue_free()` and check `is_instance_valid(n)` before using a reference that might be freed. Freeing during physics callbacks → `call_deferred`/`set_deferred` (e.g. `set_deferred("disabled", true)` on a CollisionShape).
- **Scene reload:** `get_tree().reload_current_scene()`. Autoload state survives a reload, so reset it explicitly.
- **Pausing:** `get_tree().paused = true` stops every node whose `process_mode` is inherited. Set pause menus and the HUD to `PROCESS_MODE_ALWAYS` (or `WHEN_PAUSED`).
- **Input:** use actions only (`Input.is_action_pressed("jump")`), never raw keys in gameplay code. Every action needs a keyboard/mouse **and** a joypad binding.
- **UIDs:** Godot 4.4+ writes `.uid` sidecar files for scripts and shaders. Commit them. Don't invent `uid://` strings in `.tscn`. Use `path=` only and let the editor or `--import` add them.
- **`.import` files and `.godot/`:** commit `*.import`, but never commit the `.godot/` directory (it's a cache).
- **Hand-writing `.tscn`:** the header is `[gd_scene load_steps=N format=3]`. Every `ext_resource` needs `type`, `path` and a unique `id`. Sub-resources come before nodes. Parent paths are relative to the root (`parent="."`, `parent="Body/Arm"`). After writing one, run `tools/check.sh`. A malformed scene makes the parse check fail loudly.
- **Headless:** `--headless` uses a dummy renderer, so viewport textures are empty. Screenshots need a real (or xvfb) display.
- **Exports:** `res://` is read-only in exported builds. Saves go to `user://`. Files loaded by path at runtime (JSON, etc.) must be included through the export preset's include filter.
- **Integer division:** `5 / 2 == 2` and raises a warning, so use `5 / 2.0` or `int(5 / 2.0)`.
- **String formatting:** `"%d/%d" % [a, b]` or `"{0}/{1}".format([a, b])`. f-strings don't exist.
- **Lambdas:** `func(x): return x * 2` works, but lambdas can't reassign captured locals. Use an Array/Dictionary or a member variable instead.

## Patterns to prefer
```gdscript
class_name Player
extends CharacterBody3D

signal died

@export var move_speed: float = 6.0
@export var jump_velocity: float = 5.5
@export var stats: PlayerStats  # Resource (.tres) — tuning lives here

@onready var _camera_pivot: Node3D = $CameraPivot

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= _gravity * delta
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = jump_velocity
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var dir := (_camera_pivot.global_basis * Vector3(input.x, 0.0, input.y))
	dir.y = 0.0
	dir = dir.normalized() * input.length()
	velocity.x = dir.x * move_speed
	velocity.z = dir.z * move_speed
	move_and_slide()
```
- State machines: an `enum State { IDLE, PATROL, CHASE, ATTACK }` with a `match` in `_physics_process` is enough for most indie AI. Don't build a node-based FSM framework unless the GDD asks for many complex agents.
- Communication: signals go up, method calls go down, and autoloads (`GameState`, `SteamService`, `Audio`, `Save`) handle cross-cutting concerns. Keep the autoload count small.
- Data: `class_name EnemyData extends Resource` with `@export` fields, instanced as `.tres` per enemy type.
- Saves: `FileAccess.open("user://save.json", FileAccess.WRITE)` + `JSON.stringify`. Include a `version` field and write to a temp file, then rename (`DirAccess.rename_absolute`) so a crash can't corrupt the save.
