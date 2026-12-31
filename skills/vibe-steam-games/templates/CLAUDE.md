# {{NAME}}: rules for Claude

An online game for Steam. Unreal Engine (the version is in `game.json`), C++. Follow the `vibe-steam-games` skill: its references say how each part of this project works.

## Before anything
1. `git status` is clean, and `git lfs locks` shows nothing in the way.
2. Read `docs/GDD.md` (the source of truth), `docs/ROADMAP.md` (where we are), `docs/LESSONS.md` and the open items in `docs/BUGS.md`.
3. `py tools/suite.py quick` passes.

## Rules of the game
- When a design rule and a shortcut conflict, stop and ask the owner. No features outside the design without asking.
- (This game's own rules that must never bend: few and short.)

## How we work
- One system per task, *Done means / Must not change / I'll check by* said first. Small steps the owner can play; after each, say exactly how to try it.
- **The host decides everything.** Clients send what they want to do; the host checks it, and the result replicates.
- Rules go in the engine-free core (`Source/{{GAME}}/Core`, tested by `Tests/`), Unreal wraps them. Blueprints are for looks only. Numbers live in `Content/Data/*.csv`, never in code.
- Every feature gets a `test.*` console command and a place in `test.state` (`Source/{{GAME}}/TestDriver.cpp`), and is tested as host and as guest, one of them slow.
- After each change: build, `quick`, play it by script, look at the picture, read the log, `playtest-reviewer`, the owner plays, commit. Two failed fixes: roll back and think.
- Lock a `.uasset` or `.umap` before changing it (`git lfs lock <file>`, `bash tools/lfs_lock.sh <folder>`), unlock after pushing.
- Before starting several games or a VM, check free memory. Never stop a program you didn't start. No source edits while the suite runs.

## Privacy and money (docs/SERVICES.md)
- Free plans only; nothing is signed up for or paid without the owner.
- Nothing about a player's address or location is kept. Nothing leaves a player's PC without their consent.
- Secrets never go in git, a log or chat. They're in the folder `game.json` names; a script reads one only where it needs it.
- Tests never reach a real service.
- The owner alone publishes, submits, sets prices and releases.

## Commands
```
py tools/game.py check | build | editor | python <file.py>     this PC, the C++, the editor, an editor script
py tools/suite.py quick | full | release                        the tests (--list, --only, --skip)
py tools/test_online.py [--alone] [--package Dev]               the game, played by script
py tools/package.py [--config Shipping --name Ship]             a package
py tools/steam/upload.py --dry-run                              the upload, rehearsed
```

## Map
| Path | What |
|---|---|
| `game.json` | names, engine and compiler versions, Steam app id: their one place |
| `Source/{{GAME}}/Core/`, `Tests/` | the rules in plain C++, and their tests |
| `Source/{{GAME}}/` | the Unreal side; `TestDriver.*` lets a script play |
| `Content/Data/*.csv` | numbers to tune |
| `tools/` | tests, packaging, `steam/`, `relay/` (bug reports and run summaries), `unreal/`, `blender/` |
| `docs/` | GDD, ROADMAP, BUGS, LESSONS, SERVICES, CREDITS, PATCH_NOTES, RELEASE, OWNER (what waits on the owner) |
| `build/`, `Packaged/` | made things, not in git |
