"""Uploads the Shipping package to Steam with Valve's steamcmd, and sets it live on a test branch at most.

  py tools/steam/upload.py --dry-run                     every check, the build scripts and the file list; nothing sent
  py tools/steam/upload.py --user <build account>        uploaded, live nowhere: set it live in Steamworks, after a look
  py tools/steam/upload.py --user <...> --branch playtest

Refuses: app 480; the public branch; a package that isn't Shipping, was built from uncommitted changes, from a commit not in
this branch's history, or before the game last changed; a version with no entry in docs/PATCH_NOTES.md; a version already
uploaded from another commit, or lower than the highest one (docs/steam_uploads.csv, commit it after each upload).

steamcmd asks for the account's password and Steam Guard code in its own window and keeps the sign-in: this script never sees
them. Put steamcmd.exe in tools/steam/steamcmd (https://developer.valvesoftware.com/wiki/SteamCMD) or set STEAMCMD. With
Sentry set up in game.json, the package's symbols go to it first.
"""
import argparse
import datetime
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import game  # noqa: E402

NOTES = os.path.join(game.REPO, "docs", "PATCH_NOTES.md")
RECORD = os.path.join(game.REPO, "docs", "steam_uploads.csv")
# (what changes the game: a later commit to any of these means package again)
GAME_FILES = ["Source", "Content", "Config", "Plugins", game.CFG["uproject"], "tools/steam/installscript.vdf", "game.json"]
# (matched against the file's whole path in the depot, * across folders, as SteamPipe does. steam_appid.txt would make every
# player's game think it's another app)
LEAVE_OUT = ["*Manifest_*.txt", "*.pdb", "*steam_appid.txt"]


class Refused(Exception):
    pass


def package_info(root):
    """The package's package.json, once it's fit to upload."""
    try:
        with open(os.path.join(os.path.dirname(root), "package.json"), encoding="utf-8") as f:
            info = json.load(f)
    except OSError:
        raise Refused("no package at %s: py tools/package.py --config Shipping --name Ship" % root)
    commit = info["commit"]
    if info["config"] != "Shipping":
        raise Refused("it's a %s package, not Shipping" % info["config"])
    if commit.endswith("-dirty"):
        raise Refused("it was built from changes that weren't committed (%s): commit, package again" % commit)
    if info["version"] != game.version():
        raise Refused("it's version %s, the project's is %s now: package again" % (info["version"], game.version()))
    if subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=game.REPO, capture_output=True).returncode:
        raise Refused("its commit %s isn't in this branch's history" % commit)
    since = game.git("diff", "--name-only", commit, "--", *GAME_FILES) + game.git("ls-files", "--others", "--exclude-standard", "--", *GAME_FILES)
    if since:
        raise Refused("the game changed since it was built (%s): package again" % since.splitlines()[0])
    return info


def check_install_script(root, app_id):
    try:
        with open(os.path.join(root, "installscript.vdf"), encoding="utf-8") as f:
            ids = set(re.findall(r"Steam\\\\Apps\\\\([^\\]+)\\\\", f.read()))
    except OSError:
        raise Refused("no installscript.vdf in the package")
    if ids != {str(app_id)}:
        raise Refused("the install script is for app %s, not %d: package again" % (", ".join(sorted(ids)) or "none", app_id))


def patch_notes(version, text):
    """The lines under "## <version>" up to the next "## "."""
    m = re.search(r"^## %s\b(?!\.)[^\n]*\n(.*?)(?=^## |\Z)" % re.escape(version), text, re.M | re.S)
    if not m or not m.group(1).strip():
        raise Refused("no patch notes for %s: write \"## %s\" and what changed for players in docs/PATCH_NOTES.md, commit, package" % (version, version))
    return m.group(1).strip()


def bbcode(version, notes):
    """The notes for Steam's event editor: paragraphs, and "- " lines as a list (an indented line goes on with its item)."""
    out, items = ["[h2]Version %s[/h2]" % version], []
    for line in notes.splitlines() + [""]:
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif items and line.startswith("  ") and line.strip():
            items[-1] += " " + line.strip()
        else:
            if items:
                out.append("[list]\n%s\n[/list]" % "\n".join("[*]" + i for i in items))
                items = []
            if line.strip():
                out.append(line.strip())
    return "\n".join(out) + "\n"


def number(version):
    return [int(n) for n in re.findall(r"\d+", version)]


def check_record(record, version, commit):
    if not os.path.exists(record):
        return
    with open(record, encoding="utf-8") as f:
        rows = [l.split(",") for l in f.read().splitlines()[1:] if l]
    for row in rows:
        if row[1] == version and row[2] != commit:
            raise Refused("%s was uploaded already, from %s: a new build needs a higher ProjectVersion" % (version, row[2]))
    highest = max((r[1] for r in rows), key=number, default=version)
    if number(version) < number(highest):
        raise Refused("%s is lower than %s, uploaded already" % (version, highest))


def vdf(key, body, depth=0):
    tab = "\t" * depth
    lines = ['%s"%s"' % (tab, key), tab + "{"]
    for k, v in body:
        lines.append(vdf(k, v, depth + 1) if isinstance(v, list) else '%s\t"%s"\t"%s"' % (tab, k, v))
    return "\n".join(lines + [tab + "}"])


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def upload_symbols(commit, name):
    org, project = game.CFG["sentry_org"], game.CFG["sentry_project"]
    if not org or not project:
        print("no Sentry in game.json: the symbols stay in build/symbols")
        return
    cli, token = shutil.which("sentry-cli"), game.secret("sentry_token.txt")
    if not cli or not token:
        raise Refused("Sentry needs %s" % ("sentry-cli on PATH" if not cli else "its token in %s/sentry_token.txt" % game.CFG["secrets_dir"]))
    r = subprocess.run([cli, "debug-files", "upload", "--org", org, "--project", project, "--wait", os.path.join(game.REPO, "build", "symbols", "%s-%s" % (commit, name))],
                       env=dict(os.environ, SENTRY_AUTH_TOKEN=token), capture_output=True, text=True)
    print((r.stdout + r.stderr).replace(token, "<token>")[-1500:])
    if r.returncode:
        raise Refused("the symbols didn't upload")


def run(a):
    app_id = a.app_id or game.CFG["steam_app_id"]
    if app_id == game.TEST_APP:
        raise Refused("480 is Valve's test app: the game's own goes in with py tools/game.py app-id <number>")
    if a.branch == "default":
        raise Refused("the public branch is set live by hand in Steamworks, after a look")
    root = os.path.abspath(a.root or os.path.join(game.REPO, "Packaged", a.name, "Windows"))
    if a.root:  # (the test's stand-in)
        info, notes = {"version": game.version(), "commit": "abc12345"}, open(a.notes, encoding="utf-8").read()
    else:
        info = package_info(root)
        notes = game.git("show", "%s:docs/PATCH_NOTES.md" % info["commit"])
    version, commit = info["version"], info["commit"]
    check_install_script(root, app_id)
    entry = patch_notes(version, notes)
    check_record(a.record or RECORD, version, commit)

    files = [os.path.relpath(os.path.join(folder, f), root).replace("\\", "/") for folder, _, names in os.walk(root) for f in names]
    kept = [f for f in files if not any(fnmatch.fnmatch(f, x) for x in LEAVE_OUT)]
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    out = os.path.abspath(os.path.join(a.out or os.path.join(game.REPO, "build", "steam"), "%s-%s" % (stamp, commit))).replace("\\", "/")
    depot = a.depot_id or app_id + 1
    content = root.replace("\\", "/")
    write(out + "/depot.vdf", vdf("DepotBuildConfig", [
        ("DepotID", depot), ("ContentRoot", content), ("FileMapping", [("LocalPath", "*"), ("DepotPath", "."), ("recursive", "1")]),
        ("InstallScript", "installscript.vdf")] + [("FileExclusion", x) for x in LEAVE_OUT]) + "\n")
    write(out + "/app.vdf", vdf("AppBuild", [
        ("AppID", app_id), ("Desc", "v%s (%s) %s" % (version, commit, stamp)), ("BuildOutput", out + "/output"), ("ContentRoot", content),
        ("Depots", [(str(depot), out + "/depot.vdf")])] + ([("SetLive", a.branch)] if a.branch != "none" else [])) + "\n")
    write(out + "/patch_notes_steam.txt", bbcode(version, entry))
    write(out + "/files.txt", "\n".join(sorted(kept)) + "\n")
    print("v%s (%s): app %d, depot %d, %d files, %.2f GB, %d left out; live on %s" % (
        version, commit, app_id, depot, len(kept), sum(os.path.getsize(os.path.join(root, f)) for f in kept) / 1e9, len(files) - len(kept),
        "nothing" if a.branch == "none" else "the branch " + a.branch))
    print("scripts, file list and patch notes: " + out)
    if a.dry_run:
        print("dry run: nothing sent")
        return 0
    if not os.path.exists(a.steamcmd):
        raise Refused("no steamcmd at %s" % a.steamcmd)
    if not a.user:
        raise Refused("which build account? --user <name>")
    upload_symbols(commit, a.name)
    if subprocess.run([a.steamcmd, "+login", a.user, "+run_app_build", out + "/app.vdf", "+quit"]).returncode:
        raise Refused("steamcmd failed: its log is in %s/output" % out)
    new = not os.path.exists(RECORD)
    with open(RECORD, "a", encoding="utf-8", newline="\n") as f:
        f.write(("uploaded,version,commit,app,branch\n" if new else "") + "%s,%s,%s,%d,%s\n" % (stamp, version, commit, app_id, a.branch))
    print("uploaded. Commit docs/steam_uploads.csv; the notes for its event: patch_notes_steam.txt")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--user", default=os.environ.get("STEAM_BUILD_USER", ""))
    p.add_argument("--branch", default="none")
    p.add_argument("--name", default="Ship", help="the package's (default Ship)")
    p.add_argument("--app-id", type=int, help="default: game.json's")
    p.add_argument("--depot-id", type=int, help="default: the app id + 1, Steamworks' first")
    p.add_argument("--steamcmd", default=os.environ.get("STEAMCMD", os.path.join(os.path.dirname(os.path.abspath(__file__)), "steamcmd", "steamcmd.exe")))
    for hidden in ("--root", "--notes", "--record", "--out"):  # (test_upload.py's stand-ins)
        p.add_argument(hidden, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    try:
        if (a.root or a.notes or a.record) and not a.dry_run:
            raise Refused("--root, --notes and --record are the test's, with --dry-run only")
        return run(a)
    except Refused as e:
        print("REFUSED: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
