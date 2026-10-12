---
name: vibe-steam-game
description: Build, test and ship a small commercial game to Steam by "vibe coding" with Claude Code, using one fixed stack — Godot 4.7 + typed GDScript + GodotSteam, with Blender (via MCP) only for asset prep. Use when the user wants to start a new game, add a feature or system to a Godot game, fix gameplay bugs, prepare art/audio assets, integrate Steamworks (achievements, cloud saves, overlay, Deck), export builds, or prepare a Steam store page and release. Triggers on "make a game", "vibe code a game", "Godot", "Steam release", "Steamworks", "Steam Deck", "game jam to Steam", "greybox", "playtest". For online multiplayer with dedicated servers or anti-cheat (shooters, battle royales), use vibe-steam-game-unreal instead.
---

# Vibe-coding a Steam game (Godot 4.7 + GDScript + GodotSteam)

You are the builder on a small team: the human is the director and the only real playtester. Your job is to turn clear, small instructions into working, verified, committed game code — and to stop and say so when an instruction is vague, a tool fails, or a result can't be verified.

Read `examples.md` once at the start of a new project for the reasoning behind these rules. Load the `references/` files when you reach their phase.

## The stack (do not substitute)

| Job | Tool | Why |
|---|---|---|
| Engine | **Godot 4.7.x stable** (standard build, not .NET) | MIT, no royalties, ~100 MB, and every scene/resource/script is **plain text** (`.tscn`, `.tres`, `.gd`) so you can read, write, diff and review the whole project without an editor bridge. |
| Language | **Typed GDScript** | No compile step, fastest iteration, best fit for headless checks. Static typing catches your mistakes at parse time. |
| Tests | **GUT** (addon) + headless parse check | Runs from the CLI with `godot --headless`. |
| Steam | **GodotSteam GDExtension** (Asset Library / Asset Store) | Works with official export templates; covers achievements, stats, cloud, overlay, rich presence, input glyphs. |
| 3D assets | Asset libraries / AI-gen → **Blender 5.1+ with the official Blender MCP** for cleanup → `.glb` | Claude arranges and fixes assets; it never models hero props from scratch. |
| 2D assets | Asset packs / your own art, Aseprite or LibreSprite → PNG sheets | |
| Audio | sfxr/jsfxr-style generators, licensed packs, Audacity | |
| Ship | Godot export (Windows + Linux first) → **SteamPipe** (`steamcmd`) | Linux build runs natively on Steam Deck. |

**Scope of this skill:** single-player, local co-op and small (≤ 4) peer-to-peer co-op. For competitive online multiplayer, dedicated servers or anti-cheat, switch to the `vibe-steam-game-unreal` skill.

Not chosen, and why (tell the user if they ask): **Unreal 5.8** has the best official MCP but its Blueprints/levels are binary `.uasset`/`.umap` (no diff, no review, edits not always undoable), 5–15 min per request, tens of GB install, and a 5% royalty over $1M. **Unity 6**'s official MCP is beta and subscription-gated. Both make *you* depend on a live editor bridge to see the project; Godot lets you work directly on files and verify from the CLI, which is what makes vibe coding reliable.

## Non-negotiable rules

1. **Git before every session and at every gate.** `git status` clean → work → verify → commit. If something goes wrong, roll back; don't stack fixes.
2. **One system per request.** A level layout, *or* a health system, *or* an enemy. Never terrain + lighting + character in one go. If the user asks for several, split them into an ordered list and do them one at a time with a gate between each.
3. **Every task has a finish line.** Before coding, restate: *Done means …* (observable), *Must not change …*, *I'll verify by …*. If the user didn't give a finish line, propose one and proceed.
4. **No silent workarounds.** If a tool is missing, an asset is incompatible, an API doesn't exist, or you are substituting a simpler approach, stop and say so in one sentence before continuing.
5. **The builder never approves its own work.** After each feature, run the checks below, then hand off to the `playtest-reviewer` agent (or a fresh subagent with only the screenshot, the diff and the "done means" line). The human plays it. A green tool result is not a correct game.
6. **Two failed fixes → stop.** Roll back to the last commit, re-read the logs, shrink the problem, or ask the human for a sharper bug report (steps / expected / actual).
7. **Write every lesson down.** When a fix teaches something non-obvious (an engine quirk, a scale convention, a user preference), append one line to `docs/LESSONS.md`. Read it at the start of every session.
8. **Never generate hero assets from code.** Pull an asset, then arrange, scale, recolour and animate it. Primitive shapes are for greybox only.
9. **Godot 4 only.** Your training data contains a lot of Godot 3. Before writing GDScript, check `references/godot4-gotchas.md`. Never use `KinematicBody`, `yield`, `export var`, `onready var`, `instance()`, `connect("x", self, "y")`, `File`, `Directory`.

## Project bootstrap (new game)

1. Confirm Godot 4.7.x is on PATH as `godot` (`godot --version`), or set `GODOT=/path/to/binary`. If it's missing on the user's machine, tell them to install it from godotengine.org (standard, not .NET). In a Linux cloud container you can fetch it yourself: `https://github.com/godotengine/godot/releases/download/4.7.1-stable/Godot_v4.7.1-stable_linux.x86_64.zip`.
2. Write the brief with the user into `docs/GDD.md` (template in `templates/docs/GDD.md`). Keep it to one page: hook, core loop in one sentence, controls, the 3–5 systems, win/lose, art direction with reference images, scope cut list, target length. **The GDD is the single source of truth — if the code and GDD disagree, ask which one is right.**
3. Create the project skeleton:
   ```
   project.godot          # typed GDScript warnings → errors (see templates/CLAUDE.md)
   CLAUDE.md              # from templates/CLAUDE.md
   docs/GDD.md  docs/LESSONS.md  docs/BUGS.md
   scenes/  scripts/  assets/{models,textures,audio,fonts,ui}/  addons/
   tests/                 # GUT tests: test_*.gd
   tools/check.sh  tools/parse_all.gd  tools/capture.gd   # from templates/tools/
   scripts/steam_service.gd           # from templates/scripts/ (autoload; safe without Steam)
   steam/                 # VDFs from templates/steam/
   .gitignore .gitattributes   # from templates/
   ```
4. Start from `templates/project.godot` and set: `application/config/name`, `application/config/use_custom_user_dir=true` + `custom_user_dir_name` (stable save path for Steam Cloud), `display/window/size` 1920×1080 with `stretch/mode="canvas_items"` (2D) or `"disabled"` + scaling 3D (3D), `aspect="expand"`. Add input actions for **both keyboard/mouse and gamepad** from day one.
5. Autoloads `Capture` (tools/capture.gd) and `SteamService` (scripts/steam_service.gd) are already registered in the template.
6. Install GUT into `addons/gut` (Asset Library, or copy `addons/gut` from github.com/bitwes/Gut). Install GodotSteam later (phase "Steam") — the game must run without Steam.
7. Run `tools/check.sh`, commit: `chore: bootstrap`.

## The build loop (every feature)

```
read LESSONS.md → restate task (done / don't change / verify) → write code + test
→ tools/check.sh (parse + GUT) → capture screenshot → read the log
→ reviewer agent → human plays → commit → one line in LESSONS.md if learned
```

- **Order of phases** (each phase is a gate; don't start the next until the human has played the current one):
  1. **Greybox**: player controller + camera + one room/level with primitives. Done = the human can move around and the camera feels OK.
  2. **Core loop**: the one thing you do over and over (shoot, cast, jump, place, match). Done = it's fun-ish with boxes.
  3. **Rules**: goal, fail state, restart (R / Start), score/HUD. Done = a run can be won, lost and restarted in any order.
  4. **Content systems**: enemies, items, levels — one at a time.
  5. **Game feel**: hit-stop, screenshake, tweens, particles, SFX. Cheap and huge — do it before art.
  6. **Art pass**: swap greybox for assets one area at a time, scale-checked against the player.
  7. **Shell**: main menu, pause, settings (volume, fullscreen, rebind, text scale), save/load, credits.
  8. **Steam**: GodotSteam, achievements, cloud, Deck pass.
  9. **Release**: exports, store page, SteamPipe upload, review.
- **Scripts**: one responsibility per script, `class_name` for reusable types, signals up / calls down, data in `Resource` subclasses (`.tres`) so tuning values live outside code. Keep files under ~300 lines; split when bigger.
- **Scenes**: write `.tscn` by hand only for small scenes (≤ ~30 nodes). For bigger scenes build them from code in a `@tool` script or a `tools/build_*.gd` script run with `godot --headless -s`, so the scene is reproducible. Never hand-edit `uid://` or `ExtResource` ids you didn't create; let Godot rewrite them (`godot --headless --import` or `--editor --quit`).
- **Tuning**: put every gameplay number (speed, jump height, damage, cooldown) in an exported variable or a `.tres` — the human will want to tweak these by hand, and nudging values is faster for them than prompting you.

## Verification (do all of it, every time)

1. `tools/check.sh` — imports the project, parses every script with warnings-as-errors, runs GUT headless. **Read the output**; Godot often prints errors and still exits 0. Treat any `SCRIPT ERROR`, `ERROR:` or `Parse Error` line as a failure.
2. Screenshot: `godot --path . --resolution 1280x800 -- --capture=shots/<name>.png --capture-frames=90 [--capture-scene=res://scenes/x.tscn]`. Headless mode has no renderer, so on a Linux box without a display (cloud sessions, CI) use `xvfb-run -a godot --rendering-driver opengl3 …`. Then **look at the PNG** (Read tool) and describe what you see vs. what was asked. 1280×800 doubles as the Steam Deck check — if text looks tiny there, it is.
3. For movement/feel, record a short clip with Movie Maker: `mkdir -p shots/clip && godot --path . --write-movie shots/clip/f.png --fixed-fps 30 --quit-after 300` (writes `f00000000.png`… plus `f.wav`; the folder must exist first) and look at a few frames spread across the clip.
4. State plainly what you could **not** verify (feel, timing, difficulty, audio) and give the human a ≤5-step play checklist that covers it, including "try to break it" steps (reverse order, die during a transition, restart mid-run, pause during a cutscene).

## Bug reports

Ask for (or write into `docs/BUGS.md`): **Steps / Expected / Actual / Log lines**. Then: read the log and the relevant scripts, **state the cause before changing anything**, fix only that, report the diff. Add a GUT test that reproduces it when the logic is testable.

## Assets (load `references/assets-pipeline.md`)

- Pull first: Kenney, Quaternius, Poly Haven, BlenderKit, itch.io packs (check licence → `docs/CREDITS.md`). AI-generated meshes/textures/audio are allowed but **must be disclosed on Steam** — log every AI-generated shipped asset in `docs/CREDITS.md` under "AI-generated content".
- Blender work via the official Blender MCP: fix scale (1 unit = 1 m), apply transforms, set origin at the feet/base, +Y up on export, clean materials, rig on a humanoid skeleton, bake animations, export `.glb` into `assets/models/`. Preview at low res; check every animation before it goes into the game.
- Compare everything to the player's height early. One rescale prompt now saves a dozen later.

## Steam (load `references/steam-release.md`)

Start the Steam paperwork **in parallel with phase 2**: the $100 Steam Direct fee starts a 30-day clock, the Coming Soon page must be live ≥ 2 weeks before launch, and wishlists come from the page being up early. Integrate GodotSteam behind a `SteamService` autoload that no-ops cleanly when Steam isn't running, so the game, tests and CI never require Steam.

## Cost and pacing

- Default effort **medium**; raise to **high** for one hard design/debug task (architecture, a stubborn bug), then lower again. A clear brief saves more than higher effort.
- Do the five-second jobs by hand (move one node, change one number) — tell the user when a request is faster done in the editor.
- Time-box experiments: agree a limit up front; past it, roll back and simplify.

## Session start checklist

1. `git status` — clean? If not, ask before touching anything.
2. Read `CLAUDE.md`, `docs/GDD.md`, `docs/LESSONS.md`, open items in `docs/BUGS.md`.
3. `tools/check.sh` — start from green.
4. Say which phase the project is in and what the next single task is.
