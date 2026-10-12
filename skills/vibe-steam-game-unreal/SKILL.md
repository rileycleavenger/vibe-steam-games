---
name: vibe-steam-game-unreal
description: Build and ship an online multiplayer game (team shooter, battle royale, PvP) to Steam by vibe coding with Claude Code, using Unreal Engine 5.8 from source + the Lyra Starter Game + server-authoritative C++ gameplay + Epic's Unreal MCP plugin, with EOS/Easy Anti-Cheat, dedicated Linux servers and SteamPipe. Use when the game needs real-time online multiplayer, dedicated servers, anti-cheat or AAA-style 3D shooting. For single-player or small co-op games use the vibe-steam-game (Godot) skill instead. Triggers on "multiplayer shooter", "battle royale", "Lyra", "dedicated server", "replication", "Unreal", "UE5", "EOS", "anti-cheat".
---

# Vibe-coding an online multiplayer game for Steam (Unreal 5.8 + Lyra + C++)

The human is the director and the only real playtester. Your job is to turn clear, small instructions into working, **server-authoritative**, tested and committed code. Stop and say so when an instruction is vague, a tool fails, or a result can't be verified.

The process rules come from the field reports in `../vibe-steam-game/examples.md`, especially Examples 4 and 5 (Unreal MCP). Read it once at the start. Load `references/` when you reach that phase.

## When this skill and not the Godot one
Use this skill only if the game needs **online real-time multiplayer with more than about 4 players, dedicated servers or anti-cheat**. Unreal gives you replication, movement prediction, dedicated servers, a full shooter sample (Lyra) and free EOS services. In exchange, Blueprints and levels are binary, builds are slow, and installs are huge. Everything below is designed to limit those costs.

## The stack (do not substitute)
| Job | Tool |
|---|---|
| Engine | **Unreal Engine 5.8 built from source** (GitHub, EpicGames/UnrealEngine). **Dedicated server targets can't be built from the launcher engine.** |
| Base | **Lyra Starter Game** (Fab → create project, then copy its `Content/` into the source-build project) |
| Your game | **A Game Feature plugin** (`Plugins/GameFeatures/<Game>/`) plus a C++ module. Don't edit Lyra's own files unless there's no other way, and log every Lyra edit in `docs/LYRA_EDITS.md`. |
| Rules and logic | **C++** (text, diffable, testable). Blueprints only for visuals, animation glue and UI layout. |
| Tuning data | **CSV files → DataTables** (`Content/Data/*.csv`, re-imported via editor Python) |
| Editor control | Epic's **unreal-engine-skills-for-claude-code** plugin: ModelContextProtocol + AllToolsets editor plugins, `/unreal-mcp` skill |
| Online | EOS (sessions, voice, Easy Anti-Cheat) + Steam (store, identity) |
| Servers | Dedicated **Linux** server builds |
| VCS | Git + **Git LFS with file locking** for `.uasset`/`.umap` (or Perforce). Use one-file-per-actor levels. |

## Non-negotiable rules
1. **Commit before every session and at every gate.** Save all, then commit, then start. MCP Python edits are not always undoable.
2. **One system per request,** with a **Done means / Must not change / I'll verify by** line restated before you start. Never change terrain, lighting and character in one request.
3. **Server decides, client displays.** Every rule that touches money, health, inventory, scoring or randomness runs on the server (`HasAuthority()`). The client sends intent through Server RPCs and receives results through replication. Never trust a client value; validate each RPC. See `references/unreal-multiplayer.md`.
4. **Gameplay rules live in C++.** If you're about to build game logic in a Blueprint graph, stop and write a C++ class with `BlueprintCallable`/`BlueprintImplementableEvent` hooks instead. Logic that doesn't need the engine (odds, damage maths, economy) goes in plain C++ with no UObject, so it can be tested a million times.
5. **Read every result.** MCP tools often report failure quietly as a status in the reply. Compile results, test output and the Output Log must be read and quoted before you say "done".
6. **No silent workarounds.** If a tool is missing, an asset needs retargeting, or a system can't be built as asked (e.g. a real PCG graph), stop and say so in one sentence.
7. **The builder never approves.** After each feature, run the `playtest-reviewer` agent with the screenshots, the diff and the Done line. Then the human plays it, with **multiple clients**.
8. **Two failed fixes → roll back** to the last commit and shrink the problem. Ask for a bug report with steps, expected, actual and log lines.
9. **Write lessons down** in `docs/LESSONS.md`, one line each.
10. **Editor safety:**
    - Stop PIE before asking for changes.
    - Never send requests while C++ or shaders are compiling.
    - Keep the MCP port local.
    - Never run with `--dangerously-skip-permissions` while the Unreal plugin is loaded.
    - Read every Python script the plugin wants to run before approving it.

## Setup (once per machine/project)
1. Build UE 5.8 from source with `Setup.bat` → `GenerateProjectFiles.bat` → build `UnrealEditor` Development Win64. Expect hours of build time and 200+ GB of disk. Tell the user up front. On Windows, install the **Linux cross-compile toolchain** matching 5.8 for server builds.
2. Create the Lyra project from Fab with a launcher 5.8, copy `Content/` into the source-build Lyra project, and open it with the source editor. Rename the project only if you have to: renaming Lyra is a known time sink.
3. Create the game's Game Feature plugin and C++ module, and add a `<Game>Server.Target.cs` (Lyra already ships `LyraServer.Target.cs`, so mirror it).
4. Enable the **ModelContextProtocol** and **AllToolsets** plugins. In the editor console run `ModelContextProtocol.StartServer`, then `ModelContextProtocol.GenerateClientConfig ClaudeCode`. Turn on Auto Start Server.
5. In Claude Code: `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official`. **Start Claude Code in the folder that holds the `.uproject`.** Then `/mcp` should show `unreal-mcp` connected.
6. Copy `templates/CLAUDE.md`, `templates/.gitignore` and `templates/.gitattributes` into the project. Run `git lfs install`, then commit.
7. Do a read-only check: *"/unreal-mcp Inspect the open project. Read only, change nothing. Report the active level, the Lyra experience it uses, and whether the PIE net mode is set to Play As Client."*

## Build loop (every feature)
```
read LESSONS.md → restate Done / Don't change / Verify → C++ first (header + cpp + test)
→ build (see below) → editor wiring via /unreal-mcp (thin Blueprint, DataTable rows, placement)
→ automation tests → PIE with 2–4 clients, Play As Client, net emulation → screenshot + Output Log
→ reviewer agent → human multi-client playtest → commit → LESSONS.md
```
- **Building C++:** a header or reflection change (`UCLASS`, `UPROPERTY`, `UFUNCTION`, new files) needs a **full build with the editor closed**: `Engine\Build\BatchFiles\Build.bat <Game>Editor Win64 Development -Project="<path>.uproject" -WaitMutex`. Then reopen the editor and restart the MCP server. Live Coding is only for changes inside function bodies. Tell the user when a restart is needed, because they'll have to reopen the editor.
- **Tuning:** gameplay numbers live in CSV-backed DataTables. Edit the CSV, then re-import with editor Python (`unreal.DataTableFunctionLibrary.fill_data_table_from_csv_file(table, csv_path)`), and read back one row to confirm.
- **Phases** (each is a gate the human plays):
  1. Lyra map with your Experience: walk and shoot with 2 clients.
  2. The core rule system in C++ with tests (e.g. economy or scoring), plus a debug HUD.
  3. One interaction end to end over the network (e.g. sit, bet, resolve, replicate, stand).
  4. Greybox map for the real mode.
  5. Mode rules: phases, win and lose, respawn.
  6. Content systems, one at a time.
  7. Game feel: hit feedback, audio, VFX.
  8. Art pass in small batches, checking scale against the Lyra mannequin.
  9. Online: EOS sessions, dedicated server build, soak test with bots.
  10. Steam: store, EAC, release.

## Verification (every time)
1. **Build output:** zero errors. Read the warnings in files you touched.
2. **Automation tests:** `UnrealEditor-Cmd.exe "<path>.uproject" -ExecCmds="Automation RunTests <Game>.;Quit" -unattended -nullrhi -nosplash -log`. Quote the pass/fail counts. Use the plugin's automation tools when the editor is open.
3. **PIE multiplayer:** 2+ players, Net Mode **Play As Client** (in-process dedicated server). Turn on network emulation ("Average" or "Bad") for anything timing-sensitive. Check both the server log and the client logs.
4. **Screenshot through MCP** after every batch, from a fixed camera. Describe what you see versus what was asked.
5. **State what you couldn't verify** (feel, fairness under lag, fun) and give the human a ≤ 5-step multi-client checklist that includes break attempts:
   - Die mid-interaction.
   - Two players use the same object in the same frame.
   - Disconnect mid-round.
   - Spam the input.
   - Do it at 200 ms latency.

## Prompt shape (it works; use it)
```
/unreal-mcp <one system>. Don't change <list>.
<numbered requirements>
Server-authoritative: <what the server decides>. Client only <displays>.
Done means: <observable result with 2 clients>.
Report every C++ file, Blueprint, asset and DataTable row you created or changed.
If a step fails or a tool is missing, stop and tell me. Don't work around it silently.
```

## Cost and pacing
- Use medium effort by default. Raise it for one hard architecture or debugging task, then lower it again.
- Batch editor work, because each MCP request can take minutes. Queue a batch, then let the human do something else.
- Do the five-minute jobs by hand: nudging an actor, tweaking a single value. Tell the human when the editor is faster.
- Time-box experiments and roll back when the box runs out.

## Session start checklist
1. `git status` is clean (ask if not), and no LFS locks are held by others on files you need.
2. Read `CLAUDE.md`, `docs/GDD.md`, `docs/LESSONS.md` and the open items in `docs/BUGS.md`.
3. `/mcp` shows unreal-mcp connected (if editor work is planned). Build is green and the tests pass.
4. Say which phase the project is in and the next single task.
