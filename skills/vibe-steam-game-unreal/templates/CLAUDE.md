# <Game> — rules for Claude

An **Unreal Engine 5.8 (source build) + Lyra** online multiplayer game for Steam. Follow the `vibe-steam-game-unreal` skill.

## Before anything
1. Run `git status` (it must be clean) and `git lfs locks` (no conflicting locks).
2. Read `docs/GDD.md` (the source of truth), `docs/LESSONS.md` and the open items in `docs/BUGS.md`.
3. Make sure the build is green and the tests pass. If editor work is planned, check that `/mcp` shows `unreal-mcp` connected.

## How we work
- One system per task, with **Done means / Must not change / I'll verify by** restated before you start.
- **Server-authoritative always.** Clients send intent through Server RPCs on actors they own, the server validates and decides, and the results replicate.
- Gameplay rules go in C++ (`Source/<Game>/`) and the game's Game Feature plugin. Blueprints are only for visuals and wiring. Don't edit Lyra core files unless there's no other way, and log every edit you do make in `docs/LYRA_EDITS.md`.
- Numbers go in CSV-backed DataTables (`Content/Data/*.csv`). Edit the CSV, re-import it, and read a row back.
- After each change:
  1. Build.
  2. Run the automation tests.
  3. Play in the editor with 2+ clients (Play As Client, network emulation on).
  4. Take a screenshot and read the Output Log.
  5. Hand off to the `playtest-reviewer` agent, then the human plays.
  6. Commit.
- No silent workarounds. Two failed fixes → roll back. Write lessons in `docs/LESSONS.md`.
- Stop PIE before editing. Never send requests during compiles. Read any Python script before approving it.

## Commands
```
# full C++ build (editor closed) — needed after header/UPROPERTY/UFUNCTION changes
Engine\Build\BatchFiles\Build.bat <Game>Editor Win64 Development -Project="%CD%\<Game>.uproject" -WaitMutex
# automation tests
UnrealEditor-Cmd.exe "%CD%\<Game>.uproject" -ExecCmds="Automation RunTests <Game>.;Quit" -unattended -nullrhi -nosplash -log
# packaged client / dedicated Linux server — see the skill's references/unreal-ship-steam.md
```

## Project map
| Path | What |
|---|---|
| `Source/<Game>/` | C++ game module (rules, components, tests in `Tests/`) |
| `Plugins/GameFeatures/<Game>/` | Experience, ability sets, input, UI, maps for the mode |
| `Content/Data/*.csv` | Tuning data (source of truth for DataTables) |
| `tools/` | Offline sims and scripts |
| `docs/` | GDD and detail docs, LESSONS, BUGS, LYRA_EDITS, CREDITS |
