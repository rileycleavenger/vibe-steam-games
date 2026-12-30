# Traps, by subject

Each cost somebody hours. Look here when something behaves strangely; add new ones to the project's own `docs/LESSONS.md`.

## Building
- Read the build's exit code before believing a test: after a failed build the tests happily run the last one.
- `LNK1104 cannot open ...dll`: something still holds it, often a leftover `UnrealEditor` or `CrashReportClientEditor`. Close it if it's yours.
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
- Package into an empty folder: files from an older build otherwise ship.
- Git Bash turns `/Game/Maps/X` into a Windows path. Put `MSYS_NO_PATHCONV=1` before the command, or use Python.
- Windows PowerShell 5 writes UTF-16 with `>`.
- Two copies of the game share one settings file unless each has `-userdir=`.

## While playing
- `BeginPlay` order between actors isn't promised, least of all on clients. Wait for what you need.
- The first frame on a client often has no PlayerState, and the pawn may arrive before or after its controller. Handle every order.
- `OnRep` doesn't run on a listen server. The host is a player too: test as host **and** as client.
- An `ensure` reports once per run and goes on. Treat it as an error: it's the crash players will get later.
- `SetActorLocation` on a simulating body needs `ETeleportType::TeleportPhysics`.

## The PC
- Several editors at once use up memory, and then Windows closes **other** programs. Use packaged copies, and check the commit limit, not only free memory.
- A test that needs exact timing needs the PC to itself.
- Disk: a project's `Intermediate`, `Saved`, `DerivedDataCache` and `Packaged` can be deleted and made again. Look before deleting anything else.

## Working with Claude
- The common failure is believing a success message. The second is a "temporary" simpler version nobody mentions. Ask for evidence and for what was left out.
- A long task ends at a commit. A new session reads the roadmap, lessons and bugs, and loses nothing.
- Scripts over clicks: a script can be read, repeated and reviewed.
