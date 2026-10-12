extends Node
## Autoload "SteamService": the only place that talks to GodotSteam.
## Reaches the addon through Engine.get_singleton, so the project still parses,
## tests and runs when GodotSteam isn't installed or the Steam client isn't running.

signal overlay_toggled(active: bool)

## Replace with your App ID. 480 = Valve's Spacewar test app.
const APP_ID: int = 480

var _steam: Object = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not Engine.has_singleton("Steam"):
		push_warning("SteamService: GodotSteam not installed; Steam features disabled.")
		return
	var steam: Object = Engine.get_singleton("Steam")
	# steamInitEx's arguments have changed between GodotSteam releases. Check
	# https://godotsteam.com/functions/main/ for the installed version.
	var result: Dictionary = steam.steamInitEx(APP_ID, false)
	if int(result.get("status", -1)) != 0:
		push_warning("SteamService: init failed (%s); Steam features disabled." % result.get("verbal", "unknown"))
		return
	_steam = steam
	_steam.connect("overlay_toggled", _on_overlay_toggled)


func _process(_delta: float) -> void:
	if _steam:
		_steam.run_callbacks()


func is_available() -> bool:
	return _steam != null


func is_on_deck() -> bool:
	return _steam != null and _steam.isSteamRunningOnSteamDeck()


func unlock(achievement_id: String) -> void:
	if _steam == null:
		return
	var status: Dictionary = _steam.getAchievement(achievement_id)
	if status.get("achieved", false):
		return
	_steam.setAchievement(achievement_id)
	_steam.storeStats()


func set_stat_int(stat_name: String, value: int) -> void:
	if _steam == null:
		return
	_steam.setStatInt(stat_name, value)
	_steam.storeStats()


func _on_overlay_toggled(active: bool, _user_initiated: bool = false, _app_id: int = 0) -> void:
	overlay_toggled.emit(active)
