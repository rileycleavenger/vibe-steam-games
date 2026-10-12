extends Node
## Autoload "Capture": saves a screenshot after N frames, then quits.
## Only active when --capture is passed after `--`, so normal runs are unaffected.
##
##   godot --path . --resolution 1280x800 -- --capture=shots/start.png \
##         [--capture-frames=90] [--capture-scene=res://scenes/levels/level_01.tscn]
##
## Needs a real display (or `xvfb-run -a godot ...`); --headless renders nothing.

var _path := ""
var _frames_left := 90


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var scene := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture="):
			_path = arg.trim_prefix("--capture=")
		elif arg.begins_with("--capture-frames="):
			_frames_left = arg.trim_prefix("--capture-frames=").to_int()
		elif arg.begins_with("--capture-scene="):
			scene = arg.trim_prefix("--capture-scene=")
	if _path.is_empty():
		set_process(false)
		return
	if not scene.is_empty():
		get_tree().change_scene_to_file.call_deferred(scene)


func _process(_delta: float) -> void:
	_frames_left -= 1
	if _frames_left > 0:
		return
	set_process(false)
	_save.call_deferred()


func _save() -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	var out_path := _path
	if not out_path.is_absolute_path():
		out_path = ProjectSettings.globalize_path("res://").path_join(out_path)
	DirAccess.make_dir_recursive_absolute(out_path.get_base_dir())
	var err := image.save_png(out_path)
	if err != OK:
		printerr("ERROR: Capture failed to write %s (%s)" % [out_path, error_string(err)])
	else:
		print("Capture: saved %s (%dx%d)" % [out_path, image.get_width(), image.get_height()])
	get_tree().quit()
