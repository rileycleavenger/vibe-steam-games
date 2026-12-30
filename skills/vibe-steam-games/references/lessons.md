# Traps, by subject

Each cost somebody hours. Look here when something behaves strangely; add new ones to the project's own `docs/LESSONS.md`.

## Building
- Read the build's exit code before believing a test: after a failed build the tests happily run the last one.
- `LNK1104 cannot open ...dll`: something still holds it, often a leftover `UnrealEditor` or `CrashReportClientEditor`. Close it if it's yours. If it's a killed process that won't go, rename the DLL and its PDB and build again.
- The build tool doesn't notice a **new** header that `__has_include` looks for. Touch the file that includes it.
- Live Coding may report success and change nothing. New members, headers and constructors need a full build.
- Link errors for an engine function you can see in a header: its module is missing from `Build.cs` (`CoreOnline`, `NetCore`, `SlateCore` are common), or the class isn't exported.
- `Cannot replace existing object of a different class`: two subobjects with one name in one outer, such as an input action and a component both called `Hands`. Prefix input assets `IA_`.
- Compiler suddenly crashing or memory corruption nobody can explain: check the MSVC version against the engine's banned list.
- A cook that dies without a reason ran out of memory. Leave memory free with `-AdditionalCookerOptions=-ini:Editor:[CookSettings]:MemoryMinFreePhysical=12288`, and cook with the editor closed.

## Files and settings
- `//` in an `.ini` value starts a comment: quote URLs.
- A setting under the wrong `[section]` is ignored without a word. Look at the running value.
- The editor writes into `Config/DefaultEngine.ini` by itself; read the diff before committing. The AndroidFileServer plugin writes a **security token** there: turn the plugin off in the `.uproject`.
- Data files read through Unreal: stage as UFS (in the pak). Read with the C++ standard library: stage as NonUFS, plain files.
- Package into an empty folder: files from an older build otherwise ship. And only from a committed tree: otherwise nobody knows what's in it.
- Shipping with the launcher's engine has no `UE_LOG` and ignores a map on the command line: test behaviour in a Development package, and only starting and playing by hand in Shipping.
- Git Bash turns `/Game/Maps/X` into a Windows path. Put `MSYS_NO_PATHCONV=1` before the command, or use Python.
- Windows PowerShell 5 writes UTF-16 with `>`.
- Two copies of the game share one settings file unless each has `-userdir=`. A test's `-ini:` overrides can be saved into the player's own settings: put the file back afterwards.
- After a forced close the editor opens with a restore question that blocks scripts: `references/art.md`, *Editor Python*.

## While playing
- `BeginPlay` order between actors isn't promised, least of all on clients. Wait for what you need.
- The first frame on a client often has no PlayerState, and the pawn may arrive before or after its controller. Handle every order.
- `OnRep` doesn't run on a listen server. The host is a player too: test as host **and** as client.
- An `ensure` reports once per run and goes on. Treat it as an error: it's the crash players will get later.
- `SetActorLocation` on a simulating body needs `ETeleportType::TeleportPhysics`.

## The PC
- **A killed game can hang for good in the graphics driver.** It keeps its DLL, its port and its log until the PC restarts. Then: the next host listens on 7778 and nobody finds it, a build fails with `LNK1104`, a test can't write its log. The tools here step round all three (another port, another log name, `HasExited` ignored); don't hunt the process. Close games with `quit`, kill only what won't.
- Several editors at once use up memory, and then Windows closes **other** programs. Use packaged copies, and check the commit limit, not only free memory.
- A test that needs exact timing needs the PC to itself.
- Disk: a project's `Intermediate`, `Saved`, `DerivedDataCache` and `Packaged` can be deleted and made again. Look before deleting anything else.

## Working with Claude
- A Server RPC called from the editor's Python during Play runs on the client's side: test through the game's own `test.*` commands.
- Two agents or sessions never build, cook, run Blender or run the suite in one checkout at once.
- Ten small faults nobody sees in play cost more than one the player meets. Log them as [C], finish, go on.
- An asset's picture in Blender, a green test and "saved" are three claims. The game on the screen is the evidence.
- When an outside service or library surprises you, write the date and version beside the lesson: it may change.
- The common failure is believing a success message. The second is a "temporary" simpler version nobody mentions. Ask for evidence and for what was left out.
- A long task ends at a commit. A new session reads the roadmap, lessons and bugs, and loses nothing.
- Scripts over clicks: a script can be read, repeated and reviewed.
