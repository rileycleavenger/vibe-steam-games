# Setup

Do what you can; the owner does sign-ups, payments and passwords. Give them one list, in order, with what to click.

## The PC
Windows 11, 16 GB of memory at least (32 GB is comfortable), about 100 GB free for the engine and 60 GB for a project's builds; 200+ GB more for a source build. An SSD.

| Install | Notes |
|---|---|
| **Unreal Engine** through Epic's launcher | tick *Editor symbols for debugging* if there's room: crash stacks become readable |
| **Visual Studio Build Tools** (or Community) | *Desktop development with C++*, a Windows 11 SDK, **the MSVC toolset this Unreal wants**, and a .NET Framework SDK 4.6 or newer (Unreal's build tool needs it) |
| **Git** and **Git LFS** | |
| **Python 3** (`py`) | the project's tools |
| **Node.js** LTS | the relay and Sentry's uploader |
| **Blender** on PATH | only for models from scripts |

**The compiler version matters.** Each Unreal release names its preferred and banned MSVC versions in `Engine/Config/Windows/Windows_SDK.json`. Unreal 5.9 prefers 14.50 and bans 14.51 because it miscompiles the engine into memory corruption. A newer Visual Studio installs the newest toolset, so add the wanted one by hand (*Individual components*), and lock it in both `Source/*.Target.cs` (`WindowsPlatform.CompilerVersion = "14.50.35717"`, say). With another Unreal version, read that file first.

**Smart App Control** (Windows Security → App & browser control) blocks freshly built, unsigned DLLs, at random moments. If the game's own DLL "was blocked", that's it. Turning it off can't be undone without reinstalling Windows, so it's the owner's decision.

## Accounts, all free
| Account | For | Notes |
|---|---|---|
| Git host | the code | Unreal projects need **Git LFS with locking** and room for it. **Azure DevOps** (free for 5 people) works well and has the board the relay files bug reports on. GitHub works too; check its LFS allowance first. Some hosts refuse one file over about 100 to 200 MB even in LFS |
| Steam | playing | one PC has one Steam account, and Steam never connects a player to themselves. A second free account on another PC or a VM is needed to test joining |
| Sentry (Developer plan) | crashes | no card |
| Cloudflare (Workers Free) | the relay | no card |
| Epic Games | the engine | |
| Steamworks | selling | later: $100 for each game, identity and tax forms, a 30-day wait |

Only the last costs anything. Until then the app id is 480, Valve's public test app: lobbies and invites work with it, uploads don't, and its lobby list is shared with the world.

## Git
```
git init -b main
git lfs install
git remote add origin <url>
```
- The template's `.gitattributes` puts binary files in LFS and marks `.uasset` and `.umap` lockable. A lockable file is **read-only until locked** (`git lfs lock <file>`), also for scripts. Unlock after pushing.
- Two people never edit one map at the same time: nobody can merge it. Use One File Per Actor for big levels.
- Keep the repository **private** if it holds Fab assets or engine code: their licences forbid publishing them.

## Secrets
A folder outside the repository, `Documents\<Game>-Secrets`, with one small text file each. The owner creates the files; scripts read them; nobody prints them. A free secrets manager (Bitwarden, say) is the backup.
