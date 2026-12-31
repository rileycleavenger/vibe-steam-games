"""What a look at the files can catch, in seconds.

  py tools/static_checks.py             every check (the suite's "static")
  py tools/static_checks.py --release   and: nothing uncommitted, no open [A] in docs/BUGS.md
  py tools/static_checks.py --prove     each check shown its own fault in a temporary folder, to prove that it can fail
"""
import json
import os
import re
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = (".ini", ".json", ".md", ".py", ".cs", ".h", ".cpp", ".csv", ".txt", ".toml", ".js", ".mjs", ".sql", ".vdf", ".uproject", ".sh", ".ps1")


def read(root, rel):
    try:
        with open(os.path.join(root, rel), encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def texts(root, files):
    for rel in files:
        if rel.endswith(TEXT):
            yield rel, read(root, rel)


def ini_slashes(root, files):
    """In an ini, // starts a comment: a URL without quotes is cut short without a word."""
    for rel, text in texts(root, files):
        if rel.endswith(".ini"):
            for i, line in enumerate(text.splitlines(), 1):
                if re.match(r'^\s*[^;#\s\[][^=]*=\s*(?!")\S*//', line):
                    yield "%s:%d: put the value in quotes, // cuts it off: %s" % (rel, i, line.strip()[:80])


def secrets(root, files):
    """No key or token in git."""
    shapes = r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bsntrys_[A-Za-z0-9_+/=]{20,}|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}|\bAZDO[A-Za-z0-9]{4,}|\b[A-Za-z0-9]{76}AZDO[A-Za-z0-9]{4}\b"
    for rel in files:
        if re.search(r"(^|/)(\.env|\.dev\.vars|config\.vdf|ssfn\d+)$|\.(key|pem|pfx|env)$", rel):
            yield "%s: looks like a secret's file" % rel
    for rel, text in texts(root, files):
        if re.search(shapes, text):
            yield "%s: something in it looks like a key or token" % rel


def one_place(root, files):
    """game.json is the one place for the versions and ids that other files must repeat."""
    cfg = json.loads(read(root, "game.json") or "{}")
    for rel, text in texts(root, files):
        if rel == cfg.get("uproject"):
            engine = json.loads(text).get("EngineAssociation")
            if engine != cfg["unreal"]:
                yield "%s is for Unreal %s, game.json says %s" % (rel, engine, cfg["unreal"])
        if rel.endswith(".Target.cs"):
            for found in re.findall(r'CompilerVersion\s*=\s*"([^"]+)"', text):
                if found != cfg["msvc"]:
                    yield "%s builds with MSVC %s, game.json says %s" % (rel, found, cfg["msvc"])
        if re.fullmatch(r"Config/Default\w+\.ini", rel):
            for found in re.findall(r"^SteamDevAppId=(\d+)", text, re.M):
                if int(found) != cfg["steam_app_id"]:
                    yield "%s has Steam app %s, game.json %s: py tools/game.py app-id <number>" % (rel, found, cfg["steam_app_id"])


def leftovers(root, files):
    """Nothing the scaffold should have filled in, no merge marks."""
    for rel, text in texts(root, files):
        if re.search(r"\{\{[A-Z_]+\}\}", text) or "{{" in rel:
            yield "%s: one of the scaffold's placeholders is left" % rel
        if re.search(r"^(<{7} |>{7} )", text, re.M):
            yield "%s: a merge's marks are left" % rel


def bugs(root, files):
    """Each open bug has its class: [A] blocks a release, [B] should be fixed, [C] small."""
    for i, line in enumerate(read(root, "docs/BUGS.md").splitlines(), 1):
        if re.match(r"- \[ \] ", line) and not re.match(r"- \[ \] \[[ABC]\] ", line):
            yield "docs/BUGS.md:%d: an open bug starts \"- [ ] [A]\", [B] or [C]: %s" % (i, line[:80])


def big_files(root, files):
    """Anything over 5 MB goes through Git LFS: git keeps every version of it for good."""
    big = [f for f in files if os.path.exists(os.path.join(root, f)) and os.path.getsize(os.path.join(root, f)) > 5e6]
    if big:
        out = subprocess.run(["git", "check-attr", "--stdin", "filter"], input="\n".join(big), cwd=root, capture_output=True, text=True).stdout
        for line in out.splitlines():
            if not line.endswith(": lfs"):
                yield "%s: over 5 MB and not in Git LFS (.gitattributes)" % line.split(": filter")[0]


def open_a(root, files):
    for i, line in enumerate(read(root, "docs/BUGS.md").splitlines(), 1):
        if line.startswith("- [ ] [A]"):
            yield "docs/BUGS.md:%d: an open [A]: %s" % (i, line[:80])


def uncommitted(root, files):
    out = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True).stdout
    for line in out.splitlines()[:5]:
        yield "not committed: " + line


CHECKS = [ini_slashes, secrets, one_place, leftovers, bugs, big_files]
RELEASE = [open_a, uncommitted]
_CFG = json.dumps({"unreal": "5.9", "msvc": "1.2", "steam_app_id": 480, "uproject": "G.uproject"})
# (a fault for each: files that check must complain about)
FAULTS = {
    ini_slashes: {"Config/DefaultGame.ini": "[A]\nUrl=https://example.com/a\n"},
    secrets: {"notes.md": "sntrys" + "_" + "a" * 30},
    one_place: {"game.json": _CFG, "G.uproject": '{"EngineAssociation": "5.8"}', "Config/DefaultEngine.ini": "SteamDevAppId=5\n", "Source/G.Target.cs": 'CompilerVersion = "9"'},
    leftovers: {"a.md": "{" + "{GAME}}"},
    bugs: {"docs/BUGS.md": "- [ ] the door sticks\n"},
    big_files: {"big.bin": "x" * 5000001},
    open_a: {"docs/BUGS.md": "- [ ] [A] it crashes\n"},
    uncommitted: {"new.txt": "x"},
}


def prove():
    bad = 0
    for check in CHECKS + RELEASE:
        with tempfile.TemporaryDirectory() as root:
            subprocess.run(["git", "init", "-q"], cwd=root)
            for rel, text in FAULTS[check].items():
                os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
                with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
                    f.write(text)
            found = list(check(root, list(FAULTS[check])))
        print("%s %s: %d found" % ("ok  " if found else "FAIL", check.__name__, len(found)))
        bad += not found
    return 1 if bad else 0


def main(argv):
    if "--prove" in argv:
        return prove()
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        print("FAIL not a git repository: git init first")
        return 1
    files = [f for f in out.stdout.split("\0") if f]
    bad = 0
    for check in CHECKS + (RELEASE if "--release" in argv else []):
        found = list(check(REPO, files))
        print("%s %s" % ("FAIL" if found else "ok  ", check.__name__))
        for f in found:
            print("     " + f)
        bad += len(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
