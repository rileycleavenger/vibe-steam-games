# <Game name> — rules for Claude

This is a **Godot 4.7 / typed GDScript** game that will ship on Steam. Follow the `vibe-steam-game` skill.

## Before anything
1. `git status` must be clean. Commit or ask before starting.
2. Read `docs/GDD.md` (the source of truth), `docs/LESSONS.md` (past mistakes) and open items in `docs/BUGS.md`.
3. Run `tools/check.sh`. Start from green.

## How we work
- One system per task. Restate **Done means / Must not change / I'll verify by** before coding.
- After every change, run `tools/check.sh`, take a screenshot with `Capture` (1280×800), **look at it**, then hand off to the `playtest-reviewer` agent. The human plays and approves. Commit at each gate.
- No silent workarounds. If a tool, API or asset doesn't work, stop and say so.
- After two failed fixes, roll back and shrink the problem.
- Write every non-obvious lesson as one line in `docs/LESSONS.md`.

## Code conventions
- Godot 4 APIs only (check the skill's `references/godot4-gotchas.md`). Static types everywhere, because untyped declarations are errors in this project.
- snake_case files, PascalCase `class_name`, one responsibility per script, ≤ ~300 lines.
- Signals go up, calls go down. Autoloads: `GameState`, `SteamService`, `Capture` (add more only with a reason).
- Gameplay numbers live in `@export` vars or `.tres` resources, never as magic numbers.
- Input goes through actions only, and every action has keyboard **and** gamepad bindings.
- Saves go to `user://` as JSON with a `version` field, written atomically.

## Project map
| Path | What |
|---|---|
| `scenes/` | `.tscn` scenes: `main.tscn`, `levels/`, `actors/`, `ui/` |
| `scripts/` | `.gd` scripts mirroring `scenes/` |
| `assets/` | imported art/audio (sources live in `art_src/`, LFS) |
| `tests/` | GUT tests `test_*.gd` |
| `tools/` | `check.sh`, `parse_all.gd`, `capture.gd` |
| `steam/` | SteamPipe VDFs |
| `docs/` | GDD, LESSONS, BUGS, CREDITS |

## Physics layers
| # | Name |
|---|---|
| 1 | world |
| 2 | player |
| 3 | enemies |
| 4 | pickups |
| 5 | triggers |

## Scale and orientation
- 1 unit = 1 m. Player capsule is 1.8 m tall and 0.4 m in radius. Forward is −Z.

## Commands
```
tools/check.sh                                          # import + parse + tests + boot
godot --path . --resolution 1280x800 -- --capture=shots/x.png [--capture-scene=res://...]
xvfb-run -a godot --rendering-driver opengl3 ...        # same, on a machine without a display
godot --headless --export-release "Linux" build/linux/<game>.x86_64
```
