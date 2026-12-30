---
name: vibe-steam-games
description: Start, build, test and ship a new Steam game with one proven stack that AI agents can run - Unreal Engine C++ (Lyra optional), Blender models made by script, player-hosted online play over Steam, a Cloudflare Worker + D1 relay for bug reports and play metrics, Sentry for crashes, Azure DevOps for git LFS with locks and the bug board, Cloudflare Pages for the site, and a tiered Python and CMake test suite. Has a scaffold script, working project templates, the setup order with what only the human can do, and the lessons from a finished game. Use when the user wants to start or plan a new game for Steam, asks for "the same stack", or works in a project made with this skill (game.json and tools/suite.py at its root). Also for its parts in such a project - setup, replication, lobbies, anti-cheat, driving several copies of the game in tests, crash and bug reports, packaging, SteamPipe upload, store page, pricing and release.
---

# A new Steam game, on a stack that has built one

The person you work with is the **owner**: they decide what the game is, they're the real playtester, and they alone sign up, sign in, accept terms, pay, publish and release. You do everything else.

**First action.** Look at the current folder:
- It has `game.json` and `tools/suite.py`: the game exists. Go to *Start of a session*.
- It hasn't: *Start a new game*, step 1.

`<skill>` below is this file's own folder.

## Start a new game
Do them in order; finish one before the next. Steps marked **owner** need them: give one list, in order, with what to click.

1. **Ask four things**, no more: the game in a sentence; how many play together; the title, if there is one; a folder. Then use the table *Choose*.
2. **Owner: installs and accounts** needed now (`references/setup.md`, steps 1 and 2): Unreal, Visual Studio's C++ tools, Git LFS, Python, Node, Blender; an Azure DevOps project. Steam, Sentry and Cloudflare can wait for steps 8 to 10.
3. **Scaffold:** `py <skill>/scaffold.py "<Title>" --out <folder>`, then in the folder `py tools/game.py check` until nothing but the repository is MISSING (that's step 4).
4. **Git:** the first commit, LFS and locks (`references/setup.md`, step 4).
5. **First playable:** `py tools/suite.py quick` (it builds), `py tools/game.py python tools/unreal/make_test_room.py`, `py tools/test_online.py --alone`. Open the screenshot it names and look at it. Commit.
6. **Design:** fill `docs/GDD.md` with the owner, section 1 (rules that never bend) first, then `docs/ROADMAP.md`: small steps, riskiest first, each ending in something they can play.
7. **Two players:** `py tools/suite.py full`. Then a package, early: `py tools/package.py`, `py tools/test_online.py --package Dev`. Some things only break in a package.
8. **Over Steam:** write the lobby and invites (the scaffold has only the connection), then two PCs, two accounts, app id 480 (`references/online.md`).
9. **The riskiest system, then one whole round** in grey boxes. This is go or no-go: is it fun?
10. **Before friends play:** crash reports, bug reports and the relay (`references/services.md`).
11. **When it's fun:** the owner pays Steam's $100 (a 30-day wait starts). App id in with `py tools/game.py app-id <number>`, first upload to a test branch (`references/ship.md`).
12. Content, polish, store page, release (`references/ship.md`, `docs/RELEASE.md`).

## Choose
| | Default | Only if |
|---|---|---|
| Hosting | **A player hosts**, over Steam's free relays | strangers compete for something, or more than about 16 play: dedicated servers, a monthly bill and a source-built engine |
| Base | **Plain** C++ (what the scaffold makes) | a shooter with abilities, teams and many weapons: Lyra saves months and costs its own learning (`references/unreal.md`) |
| Engine | the version in `templates/game.json` | the owner says otherwise: `--unreal`, `--msvc` |
| Anti-cheat | **None** among friends | strangers compete: Easy Anti-Cheat, late (`references/online.md`) |
| Matchmaking, bots, host migration | **None**: a friend hosts, a lost host ends the session | the game can't work without; each is weeks |

Single-player is the same stack with nobody joining. Everything not chosen is work saved: don't add from the right column "to be safe".

## References: read one when you reach its subject
| File | For |
|---|---|
| `references/setup.md` | the PC, accounts, repository, editor and Blender tools, secrets |
| `references/unreal.md` | before any networked code; Lyra |
| `references/online.md` | Steam lobbies and connections, a host leaving, anti-cheat, dedicated servers |
| `references/testing.md` | the suite, driving the game from a script, several players, VMs, performance |
| `references/services.md` | relay, Sentry, Azure DevOps, the site, privacy |
| `references/art.md` | style, Blender by script, importing, sound |
| `references/licensing.md` | before the first download, and before the first sale |
| `references/ship.md` | packaging, Steam upload, store page, price, marketing |
| `references/lessons.md` | when something behaves strangely |

## Rules that don't bend
1. **The host decides, clients show.** A client sends what it wants; the host checks it and replicates the result. A client may show its own action at once, and takes it back when the host says no.
2. **Rules in engine-free C++** (`Source/<Game>/Core`, with tests), wrapped by Unreal. Blueprints only for looks. Numbers in `Content/Data/*.csv`.
3. **One system per task.** Restate first: *Done means / Must not change / I'll check by*.
4. **Believe results, not messages.** Exit code, then the log, then the state on every screen, then the picture itself. Where a number and a picture disagree, believe the picture.
5. **Console first.** Every feature gets a `test.*` command that goes the way a player's press does, and a place in `test.state`, before it gets an interface. That's how you play the game yourself.
6. **No silent workarounds.** Can't be built as asked: say so in one sentence and stop there. Two failed fixes: back to the last commit, and a smaller problem.
7. **The builder doesn't approve.** Hand a feature to the `playtest-reviewer` agent, then the owner plays it.
8. **Commit after each working step.** Lock a `.uasset` or `.umap` before changing it. Package and upload only from a committed tree.
9. **Tests never reach a real service.**
10. **Nothing leaves a player's PC without a yes,** and nothing about where they are is ever kept.
11. **Secrets** never go in git, a log, a command line or the chat. The owner types passwords themselves.
12. **Free by default.** What costs, needs terms accepted or is public is the owner's to do or approve.
13. **Never stop a program you didn't start.** Check free memory before starting several games.

## The loop, for every change
```
restate the task → the rule in Core and its test → the Unreal side → a test.* command and test.state
→ py tools/suite.py quick → play it by script, with a slow second player → look at the picture, read the log
→ playtest-reviewer → the owner plays → commit → LESSONS, BUGS, ROADMAP
```
- Headers, `UPROPERTY`, `UFUNCTION` and new files need a full build with the editor closed (`py tools/game.py build`).
- Editor work goes in a Python script under `tools/unreal`, models in one under `tools/blender`: read, repeated and reviewed.
- Tell the owner how to try it in at most five steps, with things to break: twice fast, leave in the middle, both grab the same thing.
- A small fault nobody sees while playing: log it as [C] and go on.

## Start of a session
1. `git status` clean, `git lfs locks` clear.
2. Read `CLAUDE.md`, `docs/ROADMAP.md`, `docs/LESSONS.md`, the open items in `docs/BUGS.md`.
3. `py tools/suite.py quick`.
4. Say where the game is and the next single step.
