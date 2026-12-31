"""upload.py's refusals and build scripts, on a stand-in package in a temporary folder. Every run is a dry run: nothing is sent."""
import contextlib
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upload  # noqa: E402

APP = 1234560
bad = 0


def check(what, good, detail=""):
    global bad
    bad += not good
    print("%s %s%s" % ("ok  " if good else "FAIL", what, "" if good else ": " + detail[:300]))


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = upload.main(list(args))
    return code, out.getvalue()


def put(folder, rel, text="x"):
    upload.write(os.path.join(folder, rel).replace("\\", "/"), text)


with tempfile.TemporaryDirectory() as tmp:
    root, version = os.path.join(tmp, "Windows"), upload.game.version()
    with open(os.path.join(os.path.dirname(upload.__file__), "installscript.vdf"), encoding="utf-8") as f:
        script = f.read()
    for rel in ("G.exe", "G/Content/Paks/a.pak", "G/Binaries/Win64/G.pdb", "G/Binaries/Win64/steam_appid.txt", "Manifest_UFSFiles_Win64.txt"):
        put(root, rel)
    put(root, "installscript.vdf", script.replace("<APP_ID>", str(APP)))
    notes, record = os.path.join(tmp, "notes.md"), os.path.join(tmp, "record.csv")
    put(tmp, "notes.md", "# Patch notes\n\n## %s (soon)\nThe first build.\n- One thing,\n  on two lines.\n- Another.\n\n## 0.0.0\nOld.\n" % version)
    base = ["--dry-run", "--root", root, "--notes", notes, "--record", record, "--out", os.path.join(tmp, "out")]

    code, out = run(*base, "--app-id", str(APP), "--branch", "playtest")
    check("a good package passes its dry run", code == 0 and "nothing sent" in out, out)
    made = os.path.join(tmp, "out", os.listdir(os.path.join(tmp, "out"))[0])
    text = {f: open(os.path.join(made, f), encoding="utf-8").read() for f in os.listdir(made)}
    check("the depot leaves out symbols, manifests and steam_appid.txt", text["files.txt"].split() == ["G.exe", "G/Content/Paks/a.pak", "installscript.vdf"], text["files.txt"])
    check("the app script: the depot, live on the test branch", '"%d"\t"' % (APP + 1) in text["app.vdf"] and '"SetLive"\t"playtest"' in text["app.vdf"], text["app.vdf"])
    check("the install script is marked for Steam", '"InstallScript"\t"installscript.vdf"' in text["depot.vdf"], text["depot.vdf"])
    check("the notes in Steam's form", "[*]One thing, on two lines.\n[*]Another." in text["patch_notes_steam.txt"] and "Old." not in text["patch_notes_steam.txt"], text["patch_notes_steam.txt"])

    for what, args, why in (("Valve's test app", ["--app-id", "480"], "480"), ("the public branch", ["--app-id", str(APP), "--branch", "default"], "by hand"),
                            ("another app's install script", ["--app-id", "777"], "install script")):
        code, out = run(*base, *args)
        check("refused: " + what, code == 1 and why in out, out)
    put(tmp, "record.csv", "uploaded,version,commit,app,branch\n1,%s,other123,1,none\n" % version)
    code, out = run(*base, "--app-id", str(APP))
    check("refused: a version uploaded from another commit", code == 1 and "already" in out, out)
    put(tmp, "record.csv", "uploaded,version,commit,app,branch\n1,99.10.0,other123,1,none\n1,99.9.0,other123,1,none\n")
    code, out = run(*base, "--app-id", str(APP))
    check("refused: a version lower than the highest", code == 1 and "99.10.0" in out, out)
    put(tmp, "notes.md", "# Patch notes\n\n## %s.1\nAnother version's.\n" % version)
    code, out = run(*base, "--app-id", str(APP))
    check("refused: no patch notes", code == 1 and "no patch notes" in out, out)
    code, out = run("--root", root, "--app-id", str(APP))
    check("refused: a stand-in without --dry-run", code == 1, out)
    for what, info, why in (("a Development package", {"config": "Development", "commit": "a", "version": version}, "not Shipping"),
                            ("uncommitted changes", {"config": "Shipping", "commit": "a-dirty", "version": version}, "weren't committed"),
                            ("a commit from elsewhere", {"config": "Shipping", "commit": "0" * 40, "version": version}, "history")):
        put(tmp, "package.json", json.dumps(info))
        try:
            upload.package_info(root)
            check("refused: " + what, False, "it passed")
        except upload.Refused as e:
            check("refused: " + what, why in str(e), str(e))
print("%d wrong" % bad)
sys.exit(1 if bad else 0)
