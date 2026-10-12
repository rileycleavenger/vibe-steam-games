extends SceneTree
## Loads (and therefore compiles) every .gd script and .tscn scene under res://,
## so parse errors and broken scene references show up without running the game.
## Godot prints "Parse Error"/"ERROR:" lines for failures; tools/check.sh scans for them.
## Run: godot --headless --path . -s res://tools/parse_all.gd

const SKIP_DIRS: PackedStringArray = ["res://addons", "res://.godot", "res://shots", "res://build"]


func _init() -> void:
	var failures := 0
	var files := _walk("res://")
	for path in files:
		if load(path) == null:
			printerr("ERROR: failed to load %s" % path)
			failures += 1
	print("parse_all: %d files, %d failed to load" % [files.size(), failures])
	quit(1 if failures > 0 else 0)


func _walk(dir_path: String) -> PackedStringArray:
	var out: PackedStringArray = []
	if dir_path in SKIP_DIRS:
		return out
	var dir := DirAccess.open(dir_path)
	if dir == null:
		return out
	for file in dir.get_files():
		if file.ends_with(".gd") or file.ends_with(".tscn"):
			out.append(dir_path.path_join(file))
	for sub in dir.get_directories():
		out.append_array(_walk(dir_path.path_join(sub)))
	return out
