# <Game>: rules for Claude

An online game for Steam, up to <N> players. Unreal Engine <version>, C++. Follow the `vibe-steam-game-unreal` skill.

## Before anything
1. `git status` is clean, and `git lfs locks` shows nothing in the way.
2. Read `docs/DESIGN.md` (the source of truth), `docs/ROADMAP.md` (where we are), `docs/LESSONS.md` and the open items in `docs/BUGS.md`.
3. The `quick` suite passes.

## Rules of the game
- When a design rule and a shortcut conflict, stop and ask the owner. No features outside the design without asking.
- (This game's own rules that must never bend: few and short.)

## How we work
- Small steps the owner can run. After each, say exactly how to try it.
- **The host decides everything.** Clients send what they want to do; the host checks it, and the result replicates.
- Rules go in the engine-free core (`Source/<Game>/Core`, tested by `Tests/`), Unreal wraps them. Blueprints are for looks only.
- Numbers live in `Content/Data/*.csv`, never in code.
- Every networked feature is tested with several clients, one of them slow (200 ms).
- After each change: build, `quick`, play it, read the log, commit. Two failed fixes: roll back and think. Lessons go in `docs/LESSONS.md`.
- Bugs go in `docs/BUGS.md` with a class: **A** stops a release, **B** should be fixed, **C** can wait.
- Before starting several games or a VM, check free memory. Never stop a program you didn't start.
- Lock a `.uasset` or `.umap` before changing it (`git lfs lock <file>`), unlock after pushing.

## Privacy and money (docs/SERVICES.md)
- Free plans only; nothing is signed up for or paid without the owner.
- Nothing about a player's address or location is kept. Nothing leaves a player's PC without their consent.
- Secrets never go in git, a log or chat. They're in a folder outside the repo; a script reads one only where it needs it.
- Tests never reach a real service, unless the test exists to check it.
- The owner alone publishes, submits and releases on Steam.

## Commands
```
<the quick suite>
<the full suite>
<package, for tests and for players>
"<UE>/Engine/Build/BatchFiles/Build.bat" <Game>Editor Win64 Development -Project="<path>/<Game>.uproject" -WaitMutex
```
