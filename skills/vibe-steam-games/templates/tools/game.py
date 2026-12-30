"""What every tool here shares: game.json, where Unreal is, git, the secrets folder. And the everyday commands:

  py tools/game.py check                 what this PC still needs, in plain words
  py tools/game.py build [--target T]    the editor's C++ (close the editor first); T: a game target, Win64 Development
  py tools/game.py editor                opens the project
  py tools/game.py python <file.py>      runs an editor script without the editor's window
  py tools/game.py app-id <number>       the game's Steam app id, everywhere it's written
"""
import json
import os
import re
import shutil
import subprocess
import sys
import winreg

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(REPO, "game.json")
with open(CONFIG, encoding="utf-8") as _f:
    CFG = json.load(_f)
UPROJECT = os.path.join(REPO, CFG["uproject"])
PROJECT = os.path.splitext(CFG["uproject"])[0]  # (the folder's name inside a package)
TEST_APP = 480  # (Valve's Spacewar, anyone's to test with)


def engine():
    """The folder of game.json's Unreal: UE_ROOT, or where the launcher or the registry says it is."""
    places = [os.environ.get("UE_ROOT", "")]
    record = os.path.join(os.environ.get("PROGRAMDATA", r"C:\ProgramData"), "Epic", "UnrealEngineLauncher", "LauncherInstalled.dat")
    try:
        with open(record, encoding="utf-8") as f:
            places += [a["InstallLocation"] for a in json.load(f)["InstallationList"] if a.get("AppName") == "UE_" + CFG["unreal"]]
    except (OSError, ValueError, KeyError):
        pass
    # (an engine installed or built another way is registered here, for each user or for the PC)
    for root, key, value in ((winreg.HKEY_CURRENT_USER, r"SOFTWARE\Epic Games\Unreal Engine\Builds", CFG["unreal"]),
                             (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\EpicGames\Unreal Engine" + "\\" + CFG["unreal"], "InstalledDirectory")):
        try:
            with winreg.OpenKey(root, key) as k:
                places.append(winreg.QueryValueEx(k, value)[0])
        except OSError:
            pass
    for place in places:
        if place and os.path.exists(os.path.join(place, "Engine", "Binaries", "Win64", "UnrealEditor.exe")):
            return place
    raise SystemExit("Unreal %s isn't on this PC (Epic's launcher, Library), or set UE_ROOT to its folder" % CFG["unreal"])


def editor(cmd=False):
    return os.path.join(engine(), "Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe" if cmd else "UnrealEditor.exe")


def batch(name):
    return os.path.join(engine(), "Engine", "Build", "BatchFiles", name)


def visual_studio():
    """Visual Studio's (or its Build Tools') folder, or None."""
    vswhere = os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "Microsoft Visual Studio", "Installer", "vswhere.exe")
    if not os.path.exists(vswhere):
        return None
    out = subprocess.run([vswhere, "-products", "*", "-latest", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"], capture_output=True, text=True).stdout.strip()
    return out or None


def cmake():
    found = shutil.which("cmake")
    if found:
        return found
    inside = os.path.join(visual_studio() or "", "Common7", "IDE", "CommonExtensions", "Microsoft", "CMake", "CMake", "bin", "cmake.exe")
    return inside if os.path.exists(inside) else None


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()


def commit():
    """This commit's short name, with "-dirty" if a tracked file isn't committed."""
    return (git("rev-parse", "--short=8", "HEAD") or "nocommit") + ("-dirty" if git("status", "--porcelain", "-uno") else "")


def version():
    ini = os.path.join(REPO, "Config", "DefaultGame.ini")
    with open(ini, encoding="utf-8-sig") as f:
        m = re.search(r"^ProjectVersion=(\S+)", f.read(), re.M)
    if not m:
        raise SystemExit("no ProjectVersion in Config/DefaultGame.ini, [/Script/EngineSettings.GeneralProjectSettings]")
    return m.group(1)


def secret(name):
    """A secret's text from the folder outside the repository, or "". Never print one."""
    try:
        with open(os.path.join(os.path.expanduser(CFG["secrets_dir"]), name), encoding="utf-8-sig") as f:
            return f.read().strip()
    except OSError:
        return ""


def running(*names):
    """Which of these programs are open now. (A killed game that hangs in the graphics driver stays listed until the PC
    restarts, with HasExited true: that one doesn't count.)"""
    wanted = ",".join("'%s'" % n for n in names)
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-Process -Name %s -ErrorAction SilentlyContinue | Where-Object { -not $_.HasExited } | ForEach-Object { $_.ProcessName }" % wanted],
                         capture_output=True, text=True).stdout
    return sorted(set(out.split()))


def build(target, config="Development"):
    return subprocess.run([batch("Build.bat"), target, "Win64", config, "-Project=" + UPROJECT, "-WaitMutex", "-NoHotReloadFromIDE"]).returncode


def run_python(script, *args):
    """An editor script as a commandlet: no window, exit code 0 only if it raised nothing."""
    # (one string: the engine wants the quotes after -script=, where a list would put them round the whole argument)
    return subprocess.run('"%s" "%s" -run=pythonscript -script="%s" -unattended -nosplash -stdout' % (
        editor(cmd=True), UPROJECT, " ".join([script.replace("\\", "/"), *args]))).returncode


def set_app_id(number):
    if number <= 0:
        raise SystemExit("not an app id")
    for path, old, new in ((CONFIG, r'("steam_app_id":\s*)\d+', r"\g<1>%d" % number),
                           (os.path.join(REPO, "Config", "DefaultEngine.ini"), r"(?m)^(SteamDevAppId=)\d+", r"\g<1>%d" % number)):
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        text, count = re.subn(old, new, text)
        if count != 1:
            raise SystemExit("%s: expected the app id once, found it %d times" % (path, count))
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print("app id %d in game.json and Config/DefaultEngine.ini. Also: deploy the relay again (npm run deploy)" % number)
    return 0


def check():
    """What's on this PC. Exit code 1 if something the first build needs is missing."""
    missing = 0

    def line(have, what, why, needed=True):
        nonlocal missing
        missing += needed and not have
        print("%-8s %s%s" % ("ok" if have else "MISSING" if needed else "later", what, "" if have else ": " + why))

    try:
        engine_dir = engine()
    except SystemExit as e:
        engine_dir = ""
        line(False, "Unreal " + CFG["unreal"], str(e))
    if engine_dir:
        line(True, "Unreal %s (%s)" % (CFG["unreal"], engine_dir), "")
    vs = visual_studio()
    tools = os.path.join(vs or "", "VC", "Tools", "MSVC")
    have = os.listdir(tools) if vs and os.path.isdir(tools) else []
    line(CFG["msvc"] in have, "MSVC " + CFG["msvc"], "the skill's references/setup.md, step 1. Here: %s" % (", ".join(have) or "none"))
    line(cmake(), "CMake", "Visual Studio Installer, \"C++ CMake tools for Windows\"")
    line(not subprocess.run(["git", "lfs", "version"], capture_output=True).returncode, "Git LFS", "https://git-lfs.com, then git lfs install")
    line(os.path.isdir(os.path.join(REPO, ".git")), "a git repository here", "the skill's references/setup.md, step 4")
    line(shutil.which("node"), "Node", "https://nodejs.org (the relay)", False)
    line(shutil.which("blender"), "Blender on PATH", "https://www.blender.org, then add its folder to PATH", False)
    line(CFG["steam_app_id"] != TEST_APP, "the game's own Steam app id", "480 (Valve's test app) does until Steamworks gives one", False)
    line(os.path.isdir(os.path.expanduser(CFG["secrets_dir"])), "the secrets folder", CFG["secrets_dir"] + ", outside git", False)
    return 1 if missing else 0


def main(argv):
    if argv == ["check"]:
        return check()
    if argv[:1] == ["build"]:
        if running("UnrealEditor"):
            print("Close the editor first: it holds the code it would replace")
            return 1
        return build(argv[2] if argv[1:2] == ["--target"] and len(argv) == 3 else CFG["editor_target"])
    if argv == ["editor"]:
        subprocess.Popen([editor(), UPROJECT])
        return 0
    if argv[:1] == ["python"] and len(argv) > 1:
        return run_python(os.path.abspath(argv[1]), *argv[2:])
    if argv[:1] == ["app-id"] and len(argv) == 2 and argv[1].isdigit():
        return set_app_id(int(argv[1]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
