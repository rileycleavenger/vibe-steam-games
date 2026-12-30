# Testing

## The two tiers
| | When | What | Time |
|---|---|---|---|
| `quick` | after every change | rules read from the files, core tests, the upload's refusals, the build, the game starts | minutes, mostly the build |
| `full` | before a milestone, before any build reaches players | quick, the relay, a package, a full room online, crash and bug reports | half an hour or so |

`references/project-tools.md` lists the checks and what each proves.

**Rules for checks**
- **Prove it can fail.** Plant the fault once, see the check catch it, take the fault out. A check that has never failed proves nothing.
- Check **the result, not the reply**: where the thing is on every screen, not that the command said ok.
- Wait for **conditions, not times**. A fixed sleep is too short on a busy PC and too long on a quiet one.
- Read only the log lines written since the start of this run.
- Every run scans its logs for `ensure`, assertions, `Fatal` and the game's own errors, whatever else it checks.
- A check that plays the game and fails is run once more; if it then passes it's **flaky**, reported as such, and fixed soon. A crash is never flaky.
- One check at a time, and don't edit the source while the suite runs. Know which build a test played: rebuild first.
- Never weaken a check to make it pass without saying so.

## Several players on one PC
A script starts copies of the **packaged Development game** with no window (`-nullrhi`), sends each commands and reads its state back (`references/project-tools.md`, *Playing the game from a script*). A packaged copy takes about 1 GB; the editor's takes many times that.

One copy is slow: `-PktLag=100 -PktIncomingLagMin=100 -PktIncomingLagMax=100`, 200 ms there and back. Most multiplayer bugs show only there. For each feature ask:
- the slow player does it: does it show at once, and is it still true a second later?
- two do it at the same moment: one gets it, and every screen agrees?
- someone leaves in the middle, or with it in their hands?
- someone joins now: do they see it?
- a client asks for something impossible: refused?

`-nosteam` keeps Steam out. `-userdir=<folder>` gives each copy its own settings and saves.

## Over Steam itself
Before the first playtest, and after changing anything about joining: invite, join from the friends list, start the game from an invite, leave, lose the connection. Two PCs with two accounts, or this PC and a VM.

**Test VMs:** VirtualBox with Microsoft's free Windows 11 Enterprise evaluation.
- **One core each.** With more, VMs on a PC with Hyper-V or Memory Integrity freeze at random. Slow is fine: they run the game with `-nullrhi`.
- 4 GB of memory and about 40 GB of disk each. Check both first.
- The owner signs in to Steam by hand, once, with a second free account; then take a snapshot. Never type or store Steam passwords.
- A copied VM (`VBoxManage clonevm`) needs its own computer name and its own `MachineGuid` (`HKLM\SOFTWARE\Microsoft\Cryptography`), then `slmgr /ato`, or Steam and Windows treat both as one PC.
- Steam signs an account out where it's used elsewhere: one account per VM.
- Keep the VMs out of Downloads and other places that get tidied.
- Settings that work: `--ostype Windows11_64 --memory 4096 --cpus 1 --firmware efi64 --vram 128 --graphicscontroller vboxsvga --nic1 nat --audio-controller hda --audio-driver null`, an 80 GB disk on SATA, a shared folder for the game. `VBoxManage unattended install` with the additions installs Windows by itself.
- Inside, once: sign in automatically, never sleep, no automatic updates, the Visual C++ runtime, Steam.
- Drive it with `VBoxManage guestcontrol <vm> run --passwordfile <file>`, the file outside git. If it stops answering, power it off and on.

## Longer checks
- **Soak:** a full room for two hours, played by the script. Fail on any crash, any error line, and memory that keeps growing.
- **Performance:** fixed views, one run at a time, nothing else running, the same settings. Compare with the last release: 10% worse stops it. Measure on the slowest PC the store page promises.
- **By people:** what no script can judge. Is it fun, fair, readable, too loud? Write what they did, not only what they said.

## Bugs
`docs/BUGS.md`, each with a class: **A** stops a release (crash, lost progress, can't join, can't finish), **B** should be fixed, **C** can wait. A fix comes with the check that would have caught it. Two failed fixes: roll back and make the problem smaller.

## Before a release
The checklist in `unreal-ship-steam.md`, every line, on the exact build that ships, installed from a Steam branch on a PC that never had Unreal.
