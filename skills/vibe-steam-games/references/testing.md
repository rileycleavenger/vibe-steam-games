# Testing

```
py tools/suite.py quick       after every change            about 5 minutes, mostly the C++ build
py tools/suite.py full        a finished feature            and the game itself, played by script
py tools/suite.py release     before a build reaches players    and packaged, the packages tested
```
`--list` shows the plan, `--only a,b` and `--skip a,b` parts of it. Reports: `build/suite/<time>/summary.md` with each check's whole output beside it, and `history.csv`.

| Check | Tier | Proves |
|---|---|---|
| `static`, `static-prove` | quick | settings, ids and versions agree, no secret in git, every bug has a class; and that each of these can fail |
| `relay`, `upload` | quick | the relay's and the upload script's whole behaviour, against stand-ins |
| `core` | quick | the rules, without Unreal, in seconds |
| `build` | quick | the C++ builds |
| `boot`, `online` | full | the game starts with a player in it; host and guest see each other; the logs are clean |
| `ready` | release | everything committed, no open [A] |
| `package-*`, `ship-boot` | release | it packages; the **package** plays, not only the editor's build |

## Rules for checks
- **Prove it can fail.** Plant the fault, see it caught, take it out. A check that never failed proves nothing.
- Check **the result, not the reply**: where the thing is on every screen, not that a command said ok.
- Wait for **conditions, not times**: a fixed sleep is too short on a busy PC and too long on a quiet one.
- Every run's log is searched for ensures, assertions and crashes, whatever else it checks. An `ensure` prints **once per run** and goes on: treat it as an error.
- A failure that passes the second time is **FLAKY**: reported and looked into, since it can be a real race or crash. A crash is never flaky.
- A known failure goes in `QUARANTINE` with its line in `docs/BUGS.md`, never quietly out of the list. Never weaken a check without saying so.
- One tier at a time, no source edits while it runs: it would test a mixture. Know which build a test played: after a failed build the old one is still there and tests happily.
- Test what must **not** happen, too: the client that asks for something impossible is refused.

**Keep it quick,** or it stops being run. Most rules belong in `core` (milliseconds). Turn a slow whole-game check into a core test where it judges a rule. A check that judges no picture can run with `-nullrhi`, much lighter. Two or three such games at once are fine if each has its own port, log, commands and `-userdir=`; benchmarks, soaks and bandwidth run alone.

## Playing the game from a script
`Source/<Game>/TestDriver.*` exists only when the game is started with `-testdir=<folder>`, never in Shipping. It runs each command file that appears there as a console command. `tools/local_game.py` is the other end: it starts copies, sends commands, waits for conditions on `test.state`'s JSON, takes pictures, and closes only what it started. `tools/test_online.py` is the pattern to copy.

For every feature:
1. A `test.<what>` command that goes **the way a player's press does**: on a guest through the same Server RPC, not straight into the host's state.
2. What it changes, in `test.state`.
3. A check that does it as host **and** as guest, and reads both sides.
4. `screenshot(...)`, and look at the picture.

One copy slow: `args=["-PktLag=100", "-PktIncomingLagMin=100", "-PktIncomingLagMax=100"]`, 200 ms there and back. Most multiplayer bugs show only there. Ask:
- the slow player does it: does it show at once, and is it still true a second later?
- two do it at the same moment: one gets it, and every screen agrees?
- someone leaves in the middle, or with it in their hands?
- someone joins now: do they see it?

A copy from the editor's build takes up to 10 GB of memory, a packaged one about 1 GB: `--package Dev` for three or more. Give every outside address in the game an option (`-relay=<url>`), so that tests can point it at nothing.

## Pictures
- Look at each at playing distance **and** close, and film what moves (a row of frames). A model that's right in Blender can be wrong in the game.
- `shot showui` has the interface in it; `HighResShot` leaves it out. On an HDR screen pictures come out as `.exr` unless HDR is off.
- The same fixed views before and after an art change.

## Over Steam itself
`-nosteam` tests say nothing about Steam. Before the first playtest, and after changing anything about joining: invite, join from the friends list, start the game from an invite, leave, lose the connection. Two PCs with two accounts, or this PC and a VM.

**Test VMs:** VirtualBox with Microsoft's free Windows 11 Enterprise evaluation.
- **One core each**: with more, VMs on a PC with Hyper-V or Memory Integrity freeze at random. Slow is fine: the game runs with `-nullrhi`. 4 GB of memory, an 80 GB disk that grows to about 40.
- `--ostype Windows11_64 --memory 4096 --cpus 1 --firmware efi64 --vram 128 --graphicscontroller vboxsvga --nic1 nat --audio-controller hda --audio-driver null`, the disk on SATA, a shared folder for the game. `VBoxManage unattended install` with the additions installs Windows by itself.
- Inside, once: sign in automatically, never sleep, no automatic updates, the Visual C++ runtime, Steam. The owner signs in to Steam by hand with the second account; then take a snapshot. Never type or store Steam passwords.
- A copied VM needs its own computer name and `MachineGuid` (`HKLM\SOFTWARE\Microsoft\Cryptography`), or Steam takes both as one PC. One account per VM.
- Drive it with `VBoxManage guestcontrol <vm> run --passwordfile <file>`, the file outside git. Easy Anti-Cheat refuses to run in it.

## Longer checks, when the game is that far
- **Soak:** a full room for two hours, played by the script. Fail on a crash, an error line, or memory that keeps growing.
- **Performance:** fixed views in a package, one run at a time, nothing else running. Compare with the last release: 10% worse stops it. Measure on the slowest PC the store page promises. `stat unit` says which of game thread, render thread and GPU is the limit; work on that one only.
- **By people:** is it fun, fair, readable, too loud? Write down what they did, not only what they said.

## Bugs
`docs/BUGS.md`: `- [ ] [A] what happens, how to make it happen (date, version)`. **[A]** stops a release (crash, lost progress, can't join, can't finish), **[B]** should be fixed, **[C]** can wait. A fix comes with the check that would have caught it.
