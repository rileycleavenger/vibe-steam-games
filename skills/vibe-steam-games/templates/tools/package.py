"""Packages the game for Windows into Packaged/<name>/Windows. The editor closed; the first cook takes an hour or more.

  py tools/package.py                                     Development, "Dev": console, log and tests still in it
  py tools/package.py --config Shipping --name Ship       what players get, and what tools/steam/upload.py uploads

Only a committed tree gives a package that can be uploaded: its commit is compiled in and written in package.json beside it.
Its symbols go to build/symbols/<commit>-<name> (Sentry needs them, players mustn't get them).
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", choices=["Development", "Test", "Shipping"], default="Development")
    p.add_argument("--name", default="Dev")
    a = p.parse_args()
    if game.running("UnrealEditor"):
        print("Close the editor first")
        return 1
    commit, version = game.commit(), game.version()
    out = os.path.join(game.REPO, "Packaged", a.name)
    windows = os.path.join(out, "Windows")
    # (an old file left in the folder would be uploaded with the new ones; a game still running from it holds it)
    try:
        if os.path.isdir(out):
            shutil.rmtree(out)
    except OSError as e:
        print("FAIL can't empty %s: %s" % (out, e))
        return 1

    module = os.path.join(game.REPO, "Source", game.CFG["id"])
    info, reader = os.path.join(module, "BuildInfo.h"), os.path.join(module, game.CFG["id"] + ".cpp")
    try:
        with open(info, "w", encoding="utf-8") as f:
            f.write('#define GAME_BUILD_COMMIT TEXT("%s")\n' % commit)
        os.utime(reader)
        # (fewer shader workers and a cook that frees memory sooner: with the defaults 32 GB ran out)
        code = subprocess.run([
            game.batch("RunUAT.bat"), "BuildCookRun", "-project=" + game.UPROJECT, "-platform=Win64", "-target=" + game.CFG["game_target"],
            "-clientconfig=" + a.config, "-build", "-cook", "-stage", "-pak", "-iostore", "-archive", "-archivedirectory=" + out, "-noP4", "-utf8output", "-unattended",
            "-AdditionalCookerOptions=-ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=%d -ini:Editor:[CookSettings]:MemoryMinFreePhysical=8192" % max(3, (os.cpu_count() or 8) // 2),
        ]).returncode
    finally:
        if os.path.exists(info):
            os.remove(info)
        os.utime(reader)  # (the next editor build is "dev" again)
    if code or not os.path.isdir(windows):
        print("FAIL packaging, code %s: the first \"Error:\" above" % code)
        return 1

    symbols = os.path.join(game.REPO, "build", "symbols", "%s-%s" % (commit, a.name))
    shutil.rmtree(symbols, ignore_errors=True)
    os.makedirs(symbols)
    for folder, _, files in os.walk(windows):
        for f in files:
            if f.endswith(".pdb"):
                exe = os.path.join(folder, f[:-4] + ".exe")
                if os.path.exists(exe):
                    shutil.copy2(exe, symbols)
                shutil.move(os.path.join(folder, f), os.path.join(symbols, f))
    if a.config == "Shipping":
        # (Steam runs this once, before the first launch: the C++ runtime this compiler's code needs)
        os.makedirs(os.path.join(windows, "Prerequisites"), exist_ok=True)
        shutil.copy2(os.path.join(game.engine(), "Engine", "Extras", "Redist", "en-us", "vc_redist.x64.exe"), os.path.join(windows, "Prerequisites"))
        with open(os.path.join(game.REPO, "tools", "steam", "installscript.vdf"), encoding="utf-8") as f:
            script = f.read().replace("<APP_ID>", str(game.CFG["steam_app_id"]))
        with open(os.path.join(windows, "installscript.vdf"), "w", encoding="utf-8", newline="\n") as f:
            f.write(script)
    with open(os.path.join(out, "package.json"), "w", encoding="utf-8") as f:
        json.dump({"config": a.config, "version": version, "commit": commit, "app_id": game.CFG["steam_app_id"],
                   "made": datetime.datetime.now().isoformat(timespec="seconds")}, f, indent=2)
    print("Packaged %s %s %s: %s" % (version, commit, a.config, windows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
