# Setup

The owner does sign-ups, sign-ins, terms, payments and passwords; you do the rest. Give them one list per step, in order, with what to click, and wait for "done".

## 1. The PC (owner installs)
Windows 11, 32 GB of memory (16 works, slowly), an SSD with about 200 GB free for the engine and a project's builds. 200+ GB more only for a source-built engine.

| Install | Notes |
|---|---|
| **Unreal Engine**, the version in `templates/game.json` | Epic's launcher. Tick *Editor symbols for debugging* if there's room: crash stacks become readable |
| **Visual Studio Build Tools** (or Community) | *Desktop development with C++* (with CMake), a Windows 11 SDK, a .NET Framework 4.6+ targeting pack, and **the MSVC toolset in `game.json`**, under *Individual components* |
| **Git**, **Git LFS** | |
| **Python 3** (`py`) | the project's tools use only its standard library |
| **Node.js** LTS, 22.13 or newer | the relay |
| **Blender**, its folder on PATH | models from scripts |
| **uv** | only for Blender's live tools (step 6) |
| **Claude Code**, with this plugin | |

`py tools/game.py check` in the new project says what's still missing.

**The compiler version matters.** Each Unreal names its preferred and banned compilers in `Engine/Config/Windows/Windows_SDK.json`. 5.9 prefers 14.50 and bans 14.51, which miscompiles the engine into memory corruption; Visual Studio installs the newest unless told. `game.json` and both `Source/*.Target.cs` name the toolset by its **folder** under `VC/Tools/MSVC`. A folder's name can be older than the compiler in it: if the build refuses `14.50.35717`, look at the folders there, put the right name in all three (the static check compares them). For another Unreal version read that file first.

**Smart App Control** (Windows Security → App & browser control) blocks freshly built, unsigned DLLs at random moments. If the game's own DLL "was blocked", that's it. Turning it off can't be undone without reinstalling Windows: the owner's decision.

## 2. Accounts (owner), each when it's needed
| When | Account | For |
|---|---|---|
| now | **Epic Games** | the engine |
| now | **Azure DevOps** (free for 5 people): an organization, a **private** project, process *Agile* (it has Bugs) | the code, with LFS and locks, and the board the relay files reports on |
| two PCs test | a second free **Steam** account | Steam never connects an account to itself |
| before friends play | **Sentry** (Developer plan), **Cloudflare** (Workers Free), no card for either | crashes; the relay and the site |
| it's fun | **Steamworks**: identity, bank and tax forms, $100 a game, a 30-day wait | selling |
| strangers compete | **Epic Developer Portal**: an EOS product | Easy Anti-Cheat |

Until the game has its own app, the id is 480, Valve's public test app: lobbies and invites work, uploads don't, and its lobby list is shared with the world.

Tell the owner to turn off model training for the AI tools they use here: Epic's terms forbid it for engine code, Lyra and MetaHumans.

## 3. The project
```
py <skill>/scaffold.py "<Title>" --out <folder>      (--id Name for a shorter name in code; --lyra: references/unreal.md)
cd <folder>
py tools/game.py check
```

## 4. The repository
The owner makes an empty repository in the Azure DevOps project and signs Git in when its window asks.
```
git init -b main
git lfs install
git add -A
git commit -m "The scaffold"
git remote add origin https://dev.azure.com/<org>/<project>/_git/<repo>
git push -u origin main
```
- `.gitattributes` puts binaries in LFS and marks `.uasset` and `.umap` lockable: **read-only until locked**, for scripts too, and from the moment they're committed. `git lfs lock <file>` before changing, or `bash tools/lfs_lock.sh <folder>`; unlock after the push.
- Two people never edit one map at once: nobody can merge it. One File Per Actor for big levels.
- One LFS file over about 100 to 200 MB may be refused (HTTP 413). Split it, or keep it out of git.
- Keep it **private**: Fab assets and engine code may not be published.
- GitHub works too; look at its LFS allowance first. The relay's board code is Azure's.

## 5. First build
```
py tools/suite.py quick                                    the first build takes several minutes
py tools/game.py python tools/unreal/make_test_room.py     the map every test plays in
py tools/test_online.py --alone                            starts the game, asks it what it sees, takes a picture
git add -A && git commit -m "The test room"
```
The first start compiles shaders: minutes, once.

## 6. Hands in the editor and in Blender
Scripts first: they can be read, repeated and reviewed. Live tools are for looking, and for small jobs.
- **Scripts in Unreal:** `py tools/game.py python <file>` with no editor open; `py tools/unreal/remote_py.py <file>` inside the open one.
- **Unreal's own MCP server** (plugins `ModelContextProtocol` and `AllToolsets`, on in the scaffold's project): open the editor, type `ModelContextProtocol.StartServer` in its console, restart Claude Code in the project so that `.mcp.json` connects, and check `/mcp`. Epic's Claude Code plugin `unreal-engine-skills-for-claude-code` teaches its use. Stop Play before editing; never send a request while it compiles; read a script before allowing it.
- **Blender:** headless scripts (`references/art.md`). `.mcp.json` also has the `blender` server (needs `uv`, and the BlenderMCP add-on enabled in an open Blender) for exploring a shape by hand; what's kept goes back into a script.

## 7. Secrets
A folder outside the repository (`secrets_dir` in `game.json`), one small text file each. The owner creates them; scripts read them where needed; nobody prints them. A password manager is the backup, and every one has its line, never its value, in `docs/SERVICES.md`.
