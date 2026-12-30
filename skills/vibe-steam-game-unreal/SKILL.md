---
name: vibe-steam-game-unreal
description: Build, test and ship an online multiplayer game on Steam by vibe coding with Claude Code, using Unreal Engine 5.9 and host-authoritative C++. Guides for the whole way: setup, Steam lobbies, replication, testing with several clients and test VMs, crash and bug reports with consent, a free relay, assets, licensing, packaging, SteamPipe upload, store page, pricing and marketing. Covers player-hosted co-op and party games, and dedicated servers with Lyra and anti-cheat for shooters. For a single-player or 2D game use the vibe-steam-game (Godot) skill instead. Triggers on "multiplayer game", "co-op game", "play with friends", "Unreal", "UE5", "Lyra", "listen server", "dedicated server", "replication", "Steam lobby", "battle royale", "EOS", "anti-cheat".
---

# Vibe-coding an online game for Steam (Unreal + C++)

The person you work with is the **owner**: they decide what the game is, and they're the real playtester. Your job is to turn small, clear instructions into working, **host-authoritative**, tested and committed code. Say so when an instruction is vague, a tool fails, or a result can't be checked.

Read a reference when you reach its subject, not before.

| Reference | When |
|---|---|
| `references/setup.md` | first day: accounts, installs, compiler, git |
| `references/project-tools.md` | the project's layout, pages, test suite, packaging and upload tools |
| `references/unreal-multiplayer.md` | before any networked code |
| `references/steam-online.md` | lobbies, invites, connections, versions, host leaving |
| `references/testing.md` | tests, several clients, test VMs, soak, release gates |
| `references/reports-and-privacy.md` | crash reports, bug reports, the relay, consent, secrets |
| `references/assets.md` | models, sound, pictures, Blender, importing |
| `references/licensing.md` | before the first download, and before the first sale |
| `references/unreal-ship-steam.md` | packaging, upload, store page, survey, price, launch, marketing |
| `references/lessons.md` | when something behaves strangely: traps by subject |

## Choose first, once
Ask the owner only what the pitch doesn't answer, recommend, and write the answers in `docs/DESIGN.md`.

| Question | Default | Choose the other when |
|---|---|---|
| Who runs the match? | **One of the players** (listen server) over Steam's relays: free, no servers to rent, no addresses shown | strangers compete for ranks, or more than about 16 play: dedicated servers, which cost money every month |
| Plain Unreal or Lyra? | **Plain** C++ | it's a shooter with abilities, teams and many weapons: Lyra saves months, and costs its own learning |
| Engine | **Epic's launcher build** | dedicated servers: only a source build makes them (200+ GB, hours) |
| Anti-cheat | **None** for friends playing together | strangers compete: Easy Anti-Cheat, late, after everything else works |
| Matchmaking, bots, host migration | **None**: a friend hosts, others join, a lost host ends the session | the game can't work without; each is weeks of work |

Everything left out is work saved. Don't add an item from the right column "to be safe".

## Start a new game
1. `references/setup.md`: what the owner installs and signs up for.
2. An empty C++ project in the wanted Unreal version, with the compiler locked. Copy `templates/CLAUDE.md`, `.gitignore` and `.gitattributes` in and fill them out. `git lfs install`, commit.
3. Write `docs/DESIGN.md` with the owner, section 1 (the rules that never bend) first. Then `docs/ROADMAP.md`: small steps, the riskiest first, each ending in something they can play.
4. The layout and the `quick` suite from `references/project-tools.md`: static checks, core tests, build, boot. Green before any feature.
5. A grey room one player can walk in. Commit, push. Now build the roadmap.

With Lyra: the same pages, suite and `Core/`, and the game in a Game Feature plugin (`references/unreal-multiplayer.md`, Lyra).

## Rules that don't bend
1. **The host decides, clients show.** Clients send what they want to do; the host checks it and replicates the result. A client may show its own action at once, and must take it back when the host says no.
2. **Rules in engine-free C++, wrapped by Unreal.** Blueprints only for looks. Numbers in CSV, never in code.
3. **One system per task.** Before starting, restate: *Done means / Must not change / I'll check by*.
4. **Read every result.** Exit code first, then the log. A tool that says "success" isn't evidence; the thing on screen or in the state is.
5. **No silent workarounds.** If it can't be built as asked, say so in one sentence and stop there.
6. **Two failed fixes: roll back** to the last commit and make the problem smaller.
7. **The builder doesn't approve.** For a feature, run the `playtest-reviewer` agent if the owner uses it; the owner plays it either way.
8. **Commit after each working step.** Lock a `.uasset` or `.umap` before changing it.
9. **Nothing leaves a player's PC without a yes,** and nothing about where they are is kept.
10. **Secrets** never go in git, a log, a command line or the chat. The owner types passwords themselves.
11. **Free by default.** Anything that costs, any sign-up and anything public (a store page, a release, a post) is the owner's to do or to approve.
12. **Tests never reach a real service.**
13. Never stop a program you didn't start, and check free memory before starting several games.

## The loop, for every change
```
read LESSONS → restate Done / Must not change / Check by → the rule in Core + its test → the Unreal side
→ quick → play it with several clients, one slow → read the log → owner plays → commit → LESSONS, BUGS, ROADMAP
```
- **Building:** headers, `UPROPERTY`, `UFUNCTION` and new files need a full build with the editor closed. Live Coding is for function bodies only, and can report success without changing anything.
- **A new networked feature** gets commands for the test script and a check in the online test (`references/project-tools.md`): used by a slow player, by two at once, by someone who leaves in the middle, seen by someone who joins late.
- **Editor work** goes in a Python script, so it can be read, repeated and reviewed. With the editor open, Epic's `unreal-engine-skills-for-claude-code` plugin can do small jobs; read its scripts before allowing them, and stop Play first.
- **Say how to try it,** in at most five steps, with things to break: do it twice fast, leave in the middle, both grab the same thing.

## Roadmap shape
1. Setup, `quick` green. 2. A full room online, then two PCs over Steam. 3. **The riskiest system, for the slow player too: go or no-go.** 4. One whole round in grey boxes. 5. Reports live. 6. The systems, one step each. 7. Friends play an evening on a password-protected Steam branch. 8. Store page up. 9. Content. 10. Polish. 11. Release.

Package early (step 2): some things only break in a package. Pay Steam's $100 fee when the loop is fun: a 30-day wait starts then.

## At the start of a session
1. `git status` clean, `git lfs locks` clear.
2. Read `CLAUDE.md`, `docs/ROADMAP.md`, `docs/LESSONS.md`, the open items in `docs/BUGS.md`.
3. Run the `quick` suite.
4. Say where the project is and the next single step.
