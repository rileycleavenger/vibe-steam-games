# Examples and best approaches

This file collects what has actually worked (and failed) for people building games with Claude Opus 5.5 and other AI agents, and explains how each lesson maps onto this skill's single stack: **Godot 4.7 + typed GDScript + GodotSteam, with Blender for asset prep**.

It starts with five field reports the skill was seeded from. After those come the research findings, the stack decision, and worked prompt examples.

---

## Part 1 — Field reports (seed material)

### 1. Blender scene building via MCP (@rewind02)
- Setup: Blender + the official Blender MCP server, Opus 5.5 on high effort, then `/mcp` to confirm the connection. BlenderKit (140k+ free models, materials and HDRIs) is installed as a Blender add-on.
- A test query comes before any building ("can you see the BlenderKit library?").
- Prompting style: paste a reference image and talk to it like a junior 3D designer. Ask for the rig in the same prompt as the character.
- Render a 480p preview first, and check each animation step by step before the final render.
- Division of labour: the library supplies props, Opus writes code, places assets, lights, rigs and animates, Blender renders, and the human fixes the small stuff.
- **Rule:** *never let Opus build a chair from scratch.* It burns tokens and still looks fake. Pull the asset and let Opus arrange it.

### 2. Cozy fishing game: Tripo + Blender + Unity 6
- Each tool gets one job. Tripo generates every model, Opus in Blender handles scale, pivots, materials, clean export and animation (walk, cast, rod, boat), and the engine builds the world and the systems.
- Systems go in one at a time (walking → fishing → bait → time of day), with a playtest after every step and one fix at a time.

### 3. Fishing game with a brief-first workflow (Blender + Unity 6)
- One big brief comes before any code: world, mechanics, UI, mood and reference images. It sits alongside a `CLAUDE.md` with rules and design docs that act as the **single source of truth**, so the model never guesses.
- Work is split across subagents (design, modelling, textures) plus **one reviewer that only looks and approves**.
- The build starts as a greybox, then gets played, fixed and repeated. Mechanics are added one layer at a time.
- Human feedback always comes with a reason: "too dark at dusk", "cut the water stripes".
- **Rules:** *the agent that builds is never the one that approves*; *every fix gets written into a file so the next project starts smarter.*
- Start small. A fishing game is a good first project.

### 4. Unreal Engine 5 via the live editor MCP
- The Third Person template gives movement from minute one. The setup enables Unreal MCP + AllToolsets and installs Epic's Claude Code plugin, and **Opus reads the project before changing anything**.
- One prompt builds a playable base level. The route is tested with the default mannequin before any custom art, then the rigged character is swapped in, then assets are placed and refined in small batches.
- **Rule:** *a successful tool call doesn't mean the level is right.* Check after every batch, and never change terrain, lighting and character in one prompt.

### 5. Unreal 5.8 course (four builds plus a hardware lab's sober test)
What worked:
- A Souls-like prototype (patrol/chase/attack AI, health bars, lock-on, combo, dodge) built **one feature per prompt, tested after each**, with only one manual fix.
- Clear, bounded instructions like "a hallway with six lit rooms" came back in about 5 minutes and matched closely.

What failed:
- Puget Systems asked it to change the player controls, and the game became unplayable. The repair attempt didn't fix it either. After a vague "it still doesn't work", the model spent 15 more minutes and **claimed a fix while nothing had changed**.
- A procedural city request was **silently swapped** for hand-placed meshes.
- On a boss fight, the first 3D model was unusable and the build took half a day of waiting. The ragdoll glitched badly once the boss died ("don't skip the unglamorous endings").
- A three-animation combo took about an hour. A human could have written it in 15–20 minutes.

Habits that separated the good results from the bad ones:
1. One system per prompt.
2. Say what "done" means ("I can walk from Player Start to the tower without getting stuck").
3. Say what must not change.
4. Ask for a report of everything created or changed.
5. Forbid silent workarounds ("if you can't, stop and say so").
6. Ask it to read the compile/tool result before moving on, because many tools fail quietly.

Process:
- Commit before every session and at every gate.
- Use small builds in this order: greybox → rules → enemy/combat → look.
- Bug reports cover **steps / expected / actual**, plus "find the cause before changing anything".
- **Two failed fixes → roll back**, then ask again with a smaller piece or one effort level higher.
- Testing has four layers: tool result → screenshot/log → the human plays → automated tests.
- The final pass checks camera clipping, foot sliding, getting stuck or leaving the map, win/lose/restart in any order, frame rate in the busiest spot, and a clean log after a full run.

Cost:
- Medium effort by default. One review measured the same task at ~$0.55 on low, $1.34 on medium and $5.98 on max.
- A 36-hour multiplayer build used an entire weekly limit on the top plan (≈$2,400 at API prices).
- Time-box experiments, and do five-minute jobs by hand.
- Puget's verdict: *use it to speed up work you understand, not to fill a gap in what you know.*

---

## Part 2 — What the research added

### The engines' AI integrations as of October 2026
| Engine | Agent integration | Practical notes |
|---|---|---|
| Unreal 5.8 | Official, but labelled **Experimental**: the ModelContextProtocol + AllToolsets editor plugins, plus Epic's `unreal-engine-skills-for-claude-code` plugin in the official marketplace. It has hundreds of tools across 30+ toolsets. | Very capable inside a running editor. Blueprints and levels are binary assets, so Claude can't read them in git, and you can't review its changes as a diff. Tool calls can fail quietly, and Python edits aren't always undoable. Installs run to tens of GB. |
| Unity 6 | The official MCP is part of `com.unity.ai.assistant` and is **beta and subscription-gated**. Community servers exist (CoplayDev MCP for Unity under MIT, IvanMurzak Unity-MCP under Apache-2.0). | Some users report "Connection revoked" errors with Claude Code. Scenes and prefabs are YAML text but full of GUIDs and fileIDs that are hard to hand-edit safely. |
| Godot 4.7 | **No official MCP.** Several community servers exist: godot-mcp variants that run scenes, check script errors, take screenshots and run GUT. | It doesn't need a bridge to be productive. `.tscn`/`.tres`/`.gd`/`project.godot` are all readable text, and the engine runs headless from the CLI for imports, parse checks, tests and exports. |

### Why the single stack is Godot
1. **Claude can see the entire project as text.** The biggest failure in the field reports is *"a tool call succeeded but the result is wrong"*. In Godot, Claude reads the scene file it just wrote, the human reviews a real diff, and `git revert` actually reverts.
2. **Verification runs without an editor.** `godot --headless` imports, parses (with typed warnings set to errors) and runs GUT tests. A rendered run under `xvfb-run` captures screenshots, and Movie Maker mode records frame sequences. The build → check → look loop runs in seconds, compared with the 5–15 minutes per editor round-trip reported for Unreal.
3. **Shipping to Steam is well trodden.** GodotSteam (GDExtension, MIT) tracks current Steamworks SDKs and Godot releases (e.g. 4.18.1/4.9.1 for Godot 4.6.2), and it plugs into official export templates. Linux exports run natively on Steam Deck. Plenty of commercial Steam hits have been built with Godot (e.g. Brotato, Dome Keeper, Cassette Beasts, Buckshot Roulette).
4. **Costs are low.** It's MIT licensed with no royalties or seat fees, the install is about 100 MB, and it runs in a cloud container (Claude Code on the web can run the checks itself).
5. **It fits indie scope.** Vibe-coded Steam games succeed when they're small: 2D, or stylised low-poly 3D. Godot 4.7's renderer (with Jolt physics by default since 4.6, plus HDR output and AreaLight3D in 4.7) covers that range comfortably.

**The honest weakness:** models know GDScript worse than C#/C++. Much of the online material is Godot 3, so they mix up the APIs. One Show HN author who built Claude skills for complete Godot games found it necessary to write a GDScript spec and an engine-quirks list by hand. Other commenters reported good results from just a `CLAUDE.md`, the project itself, and plan mode before each change. This skill answers that weakness with `references/godot4-gotchas.md`, warnings-as-errors and a parse check after every edit.

**When to pick something else (outside this skill):** a photoreal open-world 3D game (Unreal), or a team already fluent in Unity/C# with an existing codebase. Don't switch engines mid-project.

### Steam facts that change the plan
- **Steam Direct:** $100 per app, recouped after $1,000 in revenue. There is a **30-day wait** between paying and being able to release.
- **Coming Soon page:** it must be live **≥ 2 weeks** before release. Once the release date is within 14 days, you can't change it without contacting Valve.
- **Reviews:** the store page review is "typically 3–5 business days", and Valve advises submitting ≥ 7 business days ahead. The build must be reviewed after the store page. Both checklists must be approved.
- **AI disclosure (Jan 2026 revision):** AI used as a dev tool (code assistants like Claude Code) is exempt. AI-generated **content that ships or is used in marketing** (art, audio, text, store assets) must be disclosed, and so must AI that generates content live during play. The developer is responsible for any AI content players see.
- **Steam Deck:** Valve tests every game for full controller support, readable text and correct glyphs at 1280×800, Proton/Linux compatibility, and display handling. You can't apply for it, so build for it from day one.

### Process patterns that recur across sources
- **Brief first and the GDD as source of truth.** These cut "guessing" more than a higher effort level does.
- **An orchestrator + a forked executor.** One planning context hands each task to a fresh context, so errors and state from one task don't pile up in the next (Show HN Godot skills).
- **A reviewer agent with no write access**, which looks only at screenshots, logs and the diff against the "done means" line.
- **A lessons file** that grows across sessions and projects.
- **Greybox with primitives → mechanics → game feel → art.** Art is the most expensive thing to redo, so it comes last.
- **Typed GDScript, Godot 4 APIs only, snake_case file names** (from a 2026 vibe-jam Godot guide).

---

## Part 3 — Worked prompts for this stack

All five reports showed the same prompt shape working: *read first, one system, a done line, a don't-change list, a report, and no silent workarounds*.

### Read-only orientation
```
Read CLAUDE.md, docs/GDD.md and docs/LESSONS.md, then inspect the project.
Read only, change nothing. Tell me: the main scene, the autoloads, the
input actions, which GDD systems exist vs. are missing, and whether
tools/check.sh passes.
```

### Build 1 — greybox
```
Build a greybox level in scenes/levels/level_01.tscn using CSG/primitive
meshes and plain StandardMaterial3D colours only. Layout: start clearing,
a ~150 m winding path (≥ 4 m wide, no obstacles), a walled village with
one tall tower visible from the start. Add a DirectionalLight3D, a
WorldEnvironment with a ProceduralSkyMaterial, and the existing player
at the start.
Done means: I run the project and walk from the start to the tower
without getting stuck.
Verify: tools/check.sh, then a 1280x800 capture from the start looking
at the tower — look at it and tell me what you see.
Report every file you created or changed. If anything fails, stop and
tell me; don't work around it silently.
```

### Build 2 — rules
```
Add the rules. Don't move the path, the village or the player start.
1. Three glowing orbs along the path (Area3D); touching one collects it.
2. HUD label "Orbs 0/3".
3. The tower gate opens only at 3/3; reaching it after that shows
   "You made it" and ends the run.
4. The "restart" action (R / gamepad Start) reloads the level.
Put the orb count and win logic in a GameState autoload with a GUT test
for: collect in any order, win only at 3, restart resets to 0.
Done means: collect 3, reach tower, see message, restart, play again.
Give me a 5-step play checklist including two "try to break it" steps.
```

### Build 3 — one enemy (one prompt per feature: AI → health → attack → lock-on/dodge)
```
Add one enemy near the gate: patrol between two Marker3D points,
chase when the player is within 12 m and in line of sight, attack in
2 m range. Use a small state machine (enum + match) in enemy.gd and a
NavigationRegion3D baked over the level — tell me what you added.
Don't change the player or GameState.
Done means: it patrols, notices me, chases and swings. Judge behaviour,
not polish.
```

### Art swap (only after the greybox game works)
```
Replace the village walls and tower with the pieces in
assets/models/village_kit/*.glb. Keep the positions and the gate's
width. Before placing them, report each model's AABB height vs. the
player's (1.8 m) and fix the scale in the import settings, not with a
node scale. Capture before/after screenshots from the same camera.
```

### Bug report
```
Bug: after the enemy dies, restart does nothing.
Steps: run, kill the enemy, press R.
Expected: level reloads. Actual: nothing; no log output.
Read the log and game_state.gd / enemy.gd first and tell me the cause.
Then fix only that, add a GUT test that reproduces it, and show the diff.
```

### Steam hookup
```
Add a SteamService autoload wrapping GodotSteam: init with
steamInitEx, run callbacks each frame, and expose unlock(achievement_id)
plus is_available(). It must no-op with a single warning when Steam
isn't running, so tests and CI still pass. Wire ACH_FIRST_ORB and
ACH_WIN. Don't touch gameplay scripts except to call SteamService.unlock.
```

---

## Sources
- Epic Games, *Unreal Engine Skills for Claude Code* plugin — https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin · https://claude.com/plugins/unreal-engine-skills-for-claude-code
- Unity, *Unity MCP get started* (AI Assistant 2.0) — https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.0/manual/unity-mcp-get-started.html · GameDev.net on the Unity AI open beta — https://gamedev.net/news/4376-unity-ai-open-beta-how-to-get-started-with-mcp/ · Unity forum thread — https://discussions.unity.com/t/unity-ai-s-open-beta-now-live-for-unity-6/1718560?page=6
- Godot community MCP servers — https://glama.ai/mcp/servers/@struktured-labs/godot-mcp · https://glama.ai/mcp/servers/@LeeSinLiang/godot-mcp/blob/8731290490fd120acfe86a0ff35f1ac5a097588e/README.md
- Godot releases (4.6 Jan 2026, 4.7 Jun 2026, 4.8 dev) — https://forum.godotengine.org/tag/release/52 · https://app.cinevva.com/news/2026-01-10-godot-4-6-preview
- GodotSteam — https://github.com/GodotSteam/GodotSteam · https://godotsteam.com/changelog/gdextension · https://godotsteam.com/blog/category/sdk
- Show HN: Claude Code skills that build complete Godot games — https://news.ycombinator.com/item?id=47400868 · https://github.com/alexmeckes/godot-claude-skills
- Claude Code and Godot vibe-jam guide — https://gamesbyai.win/guides/godot-with-ai-agents/
- Godot headless testing (GUT / gdUnit4) — https://skills.sh/randroids-dojo/skills/godot
- Steamworks: Releasing — https://partner.steamgames.com/doc/store/releasing · Coming Soon — https://partner.steamgames.com/doc/store/coming_soon · Review process — https://partner.steamgames.com/doc/store/review_process
- Steam AI disclosure update (Jan 2026) — https://gigazine.net/gsc_news/en/20260120-steam-updates-ai-disclosure-guidelines · https://www.notebookcheck.net/Steam-updates-AI-disclosure-form-requiring-developers-to-report-visible-and-in-game-AI-but-not-background-tools.1206103.0.html
- Steam Deck verification overview (third-party) — https://bugnet.io/blog/steam-deck-verification-how-to-get-the-green-check
- Official Blender MCP comparison — https://www.strayspark.studio/blog/official-blender-mcp-server-comparison-2026
- CI to Steam — https://github.com/marketplace/actions/steam-deploy?version=v3.0.4 · https://github.com/Reneator/github-godot-ci-test
- Vibe coding for games (scope caveats) — https://sorceress.games/blog/claude-vibe-coding-for-games-you-need-more-than-code
