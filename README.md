# vibe-steam-games

A Claude Code plugin for **vibe-coding small games you can actually release on Steam**.

It commits to two fixed stacks, chosen by one question: **do people play it together online, in 3D?**

| | Skill | Stack |
|---|---|---|
| No (single-player, 2D, small and local) | `vibe-steam-game` | **Godot 4.7 + typed GDScript + GodotSteam**, Blender MCP for assets, SteamPipe |
| Yes (co-op, party games, PvP, shooters) | `vibe-steam-game-unreal` | **Unreal 5.9 + host-authoritative C++**, hosted by a player over Steam at no cost. With Lyra, dedicated servers and anti-cheat when the game truly needs them |

**Why Godot by default:** every Godot scene, resource and script is plain text, and the engine runs headless from the command line. Claude can read and write the whole project, verify its own work (parse check, GUT tests, a boot run, screenshots) in seconds, and every change is a reviewable, revertible git diff. Field reports from Unreal and Unity show that live editor bridges succeed at tool calls while leaving the game wrong, binary assets can't be reviewed, and each round-trip takes 5–15 minutes. The full reasoning and sources are in [`skills/vibe-steam-game/examples.md`](skills/vibe-steam-game/examples.md). **Why Unreal for playing online:** replication, movement prediction and Steam's free relays are worth the slower loop; the Unreal skill limits the cost by keeping rules in text C++ that's tested without the engine, numbers in CSV, and several copies of the game played by a script.

## What's inside
```
.claude-plugin/          plugin + marketplace manifests
agents/
  playtest-reviewer.md   read-only reviewer: "the agent that builds never approves"
skills/vibe-steam-game-unreal/
  SKILL.md               the workflow: choices, rules, build loop, roadmap
  references/            setup, project tools, multiplayer, Steam online, testing, reports and
                         privacy, assets, licensing, shipping and marketing, traps by subject
  templates/             CLAUDE.md, .gitignore, .gitattributes (LFS + locking)
skills/vibe-steam-game/
  SKILL.md               the workflow: rules, phases, build loop, verification
  examples.md            field reports, research and worked prompts, with sources
  references/
    godot4-gotchas.md    Godot 3 → 4 API traps that models fall into
    assets-pipeline.md   asset sources, Blender MCP cleanup, Godot import
    steam-release.md     Steamworks timeline, GodotSteam, Deck, exports, SteamPipe
  templates/             drop-in project files (tested on Godot 4.7.1)
    project.godot        input actions (KB+gamepad), autoloads, typed-warning settings
    CLAUDE.md            per-game rules for Claude
    docs/                GDD, LESSONS, BUGS, CREDITS (incl. AI-disclosure list)
    tools/               check.sh, parse_all.gd, capture.gd (screenshot autoload)
    scripts/             steam_service.gd (GodotSteam wrapper, safe without Steam)
    tests/               example GUT test
    steam/               SteamPipe app/depot VDFs
    .github/workflows/   tag → check → export → upload to a Steam beta branch
```

## Install
```
/plugin marketplace add <your-github-user>/vibe-steam-games
/plugin install vibe-steam-games@vibe-steam-games
```
Or, for local development: `claude --plugin-dir /path/to/vibe-steam-games`.

## Use
In an empty folder, start Claude Code and say something like:
> Let's make a game. Use the vibe-steam-game skill. It's a cozy fishing game on a small island; help me write the GDD first.

For a game to play with friends online, name the other one:
> Use the vibe-steam-game-unreal skill. It's a co-op game for four about moving pianos; help me choose and write the design first.

The skill takes it from there. It writes a one-page design with you, bootstraps the project from the templates, then builds one system at a time (greybox → core loop → rules → content → feel → art → shell → Steam → release). Each step is verified and reviewed before you play it and commit.

**Model and effort:** use the newest Opus (`/model opus`). Medium effort is the default for the build loop. Switch to `/effort high` for planning the GDD and architecture, or for one stubborn bug, then switch back down.

**You need**, for Unreal: Windows 11, about 100 GB free, Visual Studio's C++ tools, and free accounts (`references/setup.md` lists them). The only cost is Steam's $100 fee for each game, when it's time to release.

## What's been verified
### Unreal
The Unreal skill is guides, not code. These designs were built and tested on Unreal 5.9 and Windows while writing it:
- several packaged copies playing together, one with 200 ms of lag: joining, a full room, grabbing shown at once, leaving and coming back
- crash reports, run summaries and bug reports, with consent and without, against stand-ins
- the relay on a local Cloudflare runtime, against stand-ins for Azure DevOps, Sentry and Steam
- the upload's refusals, on a stand-in package

**Not verified** in that round: joining between two real Steam accounts, a Shipping package from start to finish, a real upload and release, dedicated servers, Easy Anti-Cheat. Prices, limits and Steam's rules were gathered in late 2026 and change.

### Godot
The templates were run against **Godot 4.7.1** + GUT on Linux:
- `tools/check.sh` passes on a clean project. It **fails** on Godot 3 syntax (`export var`, `yield`) and on runtime null-deref errors, even though Godot exits 0 in both cases.
- The `Capture` autoload writes correct 1280×800 PNGs under `xvfb-run`, and Movie Maker frame capture works.
- `project.godot` input actions were generated by Godot itself, not hand-written.

**Not verified** (no Steam account or App ID available here):
- `SteamService` against a live GodotSteam install. Check the `steamInitEx` signature for your GodotSteam version.
- The SteamPipe VDFs and the `game-ci/steam-deploy` upload.
