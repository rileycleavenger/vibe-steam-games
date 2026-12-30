# The project's own tools and pages

Every game gets these. Write each one when the roadmap reaches it, small, and fitted to the game. Python with only its standard library; paths found, never one PC's own.

## Layout
| Path | What |
|---|---|
| `Source/<Game>/Core/` | the rules in plain C++ with no Unreal types |
| `Tests/`, `CMakeLists.txt` | their tests: CMake builds Core and Tests alone, with the same compiler as the game, warnings as errors |
| `Source/<Game>/` | the Unreal side |
| `Content/Data/*.csv` | numbers to tune (`key,value,note`), and `Credits.txt` |
| `tools/` | everything below |
| `docs/` | the pages below |
| `steam.env` | `STEAM_APP_ID=480`, its one place |
| `build/`, `Packaged/` | made things, git-ignored |

## Pages in docs/
| Page | Holds |
|---|---|
| `DESIGN.md` | the source of truth. Section 1: the locked rules. Then pitch, loop, systems, look and sound, out of scope, open questions. For each system: what players see, the rule, what the host decides, what happens to someone who joins late, lags or leaves |
| `ROADMAP.md` | one line saying where we are; numbered steps, each with *Done means* |
| `BUGS.md` | open and fixed, `- [A] what happens, how to make it happen (date, version)`. **A** stops a release (crash, lost progress, can't join, can't finish), **B** should be fixed, **C** can wait |
| `LESSONS.md` | what cost time and would again: what, why, what to do instead |
| `CREDITS.md` | a row for every asset and library: what, where in the repo, from, licence, changed, the exact line needed in the game's credits |
| `SERVICES.md` | each outside service: what for, what it's sent, its limit, what happens when it's down. What leaves a player's PC, when, how long it's kept. Each secret: where it is, when it runs out, never its value |
| `PATCH_NOTES.md` | `## 0.2.0`, written for players, committed with the build |
| `RELEASE.md` | the checklist in `unreal-ship-steam.md` |

## Finding the engine
`UE_ROOT` if set; else the entry `UE_<version>` in `C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat`; else the registry (`HKLM\SOFTWARE\EpicGames\Unreal Engine\<version>`, and `HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds` for source builds). CMake comes with Visual Studio: ask `vswhere.exe -all -products * -find **/cmake.exe`.

## The suite: one command, two tiers
A list of checks: id, a plain sentence for what it proves, command, tier, time limit. Each run writes a folder with a summary and every check's whole output. `--only a,b` for parts. Stop after a failed build or package: what follows would test the last one.

| Check | Tier | Proves |
|---|---|---|
| static | quick | see below; takes a second |
| core | quick | the rules, without Unreal |
| build | quick | the whole C++ build |
| boot | quick | the game starts with `-game -nullrhi -nosteam -unattended`, puts a player in the room, and its log has no error |
| upload | quick | the Steam upload refuses what it should, on a stand-in package |
| relay | full | the report relay, on this PC with stand-ins |
| package | full | the packaged Development game |
| online | full | a full room of packaged games, one of them slow |
| reports | full | crash and bug reports, with consent and without |

**Static checks** worth having: the compiler is locked in both `Target.cs`; `Core/` uses nothing of Unreal; no file looks like it holds a secret; binary files are in LFS and none is over 100 MB; every tuning key the code asks for is in the table, and none is unused; no unquoted URL in `Config/*.ini`; the Steam app id agrees everywhere; every bug has a class, and none is an open A for a release; every credit `CREDITS.md` demands is in the game's `Credits.txt`.

## Playing the game from a script
A world subsystem that exists only when the game is started with `-testdir=<folder>`, and is compiled out of Shipping. It follows a text file in that folder, a command a line (`walk 1 0 0.6`, `lookat item X`, `use`, `quit`), and answers `state 7` with one line of JSON in the log: the role, my id, ping, every player and object with position and holder. The Python side starts copies, writes commands, waits for conditions on states, and stops only its own processes.

In a test run: no sound, no pages, `-userdir=` for each copy, and no address of a real service.

## Packaging
`RunUAT BuildCookRun -platform=Win64 -clientconfig=<Development|Shipping> -build -cook -stage -pak -archive`, into an **emptied** folder, with the errors picked out of the log. A Shipping package also:
1. writes the commit into a git-ignored header the version line shows (`0.2.0 (abc1234)`, `-dirty` if not committed), and touches the file that includes it;
2. moves the `.pdb` files out into `build/symbols/<commit>` and sends them to Sentry;
3. adds `Prerequisites/vc_redist.x64.exe` (the engine has one in `Engine/Extras/Redist/en-us`) and Steam's install script;
4. adds the licence texts (`licensing.md`);
5. writes beside itself which commit and version it is, for the upload to check.

## Uploading to Steam
A script around `steamcmd +login <account> +run_app_build <vdf>`; `--dry-run` does all but the upload. It **refuses**:
- app 480; the public `default` branch;
- a package that isn't Shipping, was made with changes not committed, or is older than a change to the game;
- an install script with another app's id, or its placeholder;
- a version with no patch notes at that commit;
- a version number used by another build, or lower than one uploaded (`docs/steam_uploads.csv`, committed after each).

It leaves `*Manifest_*.txt`, `*.pdb` and `*steam_appid.txt` out of the depot, marks the install script, sets the build live on a password-protected test branch, and writes the notes as Steam's BBCode for the news post.

Steam's install script, each step with its own `HasRunKey` (or it runs at every start):
```
"InstallScript"
{
	"Run Process"
	{
		"Visual C++ x64 runtime"
		{
			"HasRunKey"	"HKEY_LOCAL_MACHINE\\Software\\Valve\\Steam\\Apps\\<APP_ID>\\VCRedist"
			"Process 1"	"%INSTALLDIR%\\Prerequisites\\vc_redist.x64.exe"
			"Command 1"	"/install /quiet /norestart"
			"NoCleanUp"	"1"
		}
	}
}
```

## Editor work
A Python script for each map or batch of assets, so it can be read, repeated and reviewed: `UnrealEditor-Cmd <project> -run=pythonscript -script=<file> -nullrhi -unattended -abslog=<log>`. It logs a line when done; the caller looks for that line, not the exit code. The first: a lit grey room with a start for each player and a few objects.
