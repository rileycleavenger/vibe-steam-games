# vibe-steam-games

A Claude Code plugin for **starting your next Steam game today**, on one stack that has already built a whole online game.

| Part | With |
|---|---|
| Game | Unreal Engine C++, rules in plain C++ with fast tests; Lyra if it's a shooter |
| Models | Blender, by script (and live through MCP) |
| Playing online | a player hosts, over Steam's free relays; Easy Anti-Cheat if strangers compete |
| Bug reports and play metrics | a small Cloudflare Worker + D1 relay |
| Crashes | Sentry |
| Code, assets, bug board | Azure DevOps: git LFS with locks, work items |
| Site and privacy policy | Cloudflare Pages |
| Tests | Python and CMake: a quick, a full and a release tier; copies of the game played by a script |

Everything runs on free plans. Steam's $100 for each game comes when it's fun.

## Install
```
/plugin marketplace add <github-user>/vibe-steam-games
/plugin install vibe-steam-games@vibe-steam-games
```
For local development: `claude --plugin-dir /path/to/vibe-steam-games`.

## Use
Start Claude Code in an empty folder:
> Use the vibe-steam-games skill. My next game is a co-op game for four about moving pianos.

It asks a few questions, tells you what to install and sign up for, scaffolds the project, gets a first room playing and tested, writes the design with you, then builds one system at a time. You decide, play, and do what only a person may: accounts, passwords, terms, payments, publishing.

By hand, without Claude: `py skills/vibe-steam-games/scaffold.py "Piano Movers" --out C:/Games/PianoMovers`.

**You need** Windows 11, about 200 GB free, and what `skills/vibe-steam-games/references/setup.md` lists. The Unreal and compiler versions have one place: `skills/vibe-steam-games/templates/game.json`.

## What's inside
```
agents/playtest-reviewer.md     read-only reviewer: whoever builds never approves
skills/vibe-steam-games/
  SKILL.md                      the first action, the steps for a new game, the rules, the loop
  scaffold.py                   copies the templates and fills in the names
  references/                   setup, Unreal multiplayer and Lyra, Steam online, testing, services,
                                art, licensing, shipping and marketing, lessons
  templates/                    the new project: C++ game with a test driver, engine-free core and
                                tests, settings, docs, test suite, packaging, Steam upload, relay
```

## What's been verified
On Windows, with nothing sent to any service: the scaffold; the static checks, each shown a fault it must catch; the relay's 15 tests; the upload script's refusals and build scripts on a stand-in package; the game driver, against a stand-in game; that the Python, JavaScript and shell scripts parse.

**Not yet run:** the scaffold's C++ hasn't been compiled, and the scripts that need Unreal or Blender (test room, game tests, packaging, models) haven't been run in this form. They're rewritten from ones that ran throughout a finished game. Nor has this form of the relay run on Cloudflare itself. The first new game proves them: `py tools/suite.py quick`, then `full`. Lyra was used on Unreal 5.8, not on 5.9. Prices, limits and Steam's rules were gathered in late 2026 and change.

Version 0.3.0 also had a Godot skill for single-player games: it's in the git history, at commit `834c15d`.
