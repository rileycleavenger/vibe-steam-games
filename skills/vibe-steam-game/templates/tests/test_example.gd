extends GutTest
## Example GUT test. Name files tests/test_*.gd; one file per system.
## Test rules and state (GameState, inventory, damage math), not visuals.


func test_restart_resets_score() -> void:
	var state: Node = load("res://scripts/game_state.gd").new()
	add_child_autofree(state)
	state.collect_orb()
	state.collect_orb()
	assert_eq(state.orbs, 2)
	state.reset()
	assert_eq(state.orbs, 0, "reset() should clear collected orbs")


func test_win_only_at_three() -> void:
	var state: Node = load("res://scripts/game_state.gd").new()
	add_child_autofree(state)
	watch_signals(state)
	state.collect_orb()
	state.collect_orb()
	assert_signal_not_emitted(state, "all_orbs_collected")
	state.collect_orb()
	assert_signal_emitted(state, "all_orbs_collected")
