"""The game started and played by itself: two players see each other. The pattern for every feature's own test.

  py tools/test_online.py                    a host and a guest, the editor's build
  py tools/test_online.py --alone            one player only
  py tools/test_online.py --package Dev      a Development package (py tools/package.py) instead
  py tools/test_online.py --shipping Ship    a Shipping package: it has no console and no log, so only that it starts and stays up
"""
import argparse
import glob
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game  # noqa: E402
import local_game  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--alone", action="store_true")
p.add_argument("--package", default="")
p.add_argument("--shipping", default="")
a = p.parse_args()


def alone():
    with local_game.Session(a.package) as s:
        host = s.start("host", listen=True)
        host.wait(lambda st: len(st["players"]) == 1 and "at" in st["players"][0], 30, "one player, with a body")
        host.screenshot("alone")


def together():
    with local_game.Session(a.package) as s:
        host = s.start("host", listen=True)
        guest = s.start("guest", join=host)
        for g, role in ((host, "host"), (guest, "client")):
            g.wait(lambda st: st["role"] == role and len(st["players"]) == 2 and all("at" in x for x in st["players"]), 60, "it sees both players")
        guest.screenshot("together")
        guest.stop()
        host.wait(lambda st: len(st["players"]) == 1, 60, "the guest left, the host plays on")


def shipping():
    exe = local_game.package_exe(a.shipping, shipping=True)
    if not os.path.exists(exe):
        raise local_game.Failed("no " + exe)
    crashes = os.path.join(os.environ["LOCALAPPDATA"], game.PROJECT, "Saved", "Crashes", "*")
    before = set(glob.glob(crashes))
    process = subprocess.Popen([exe, "-windowed", "-ResX=1280", "-ResY=720", "-nosteam", "-NoSound", "-relay=" + local_game.NOWHERE])
    try:
        time.sleep(60)
        if process.poll() is not None or set(glob.glob(crashes)) - before:
            raise local_game.Crashed("the Shipping game didn't stay up for a minute (code %s; %s)" % (process.poll(), os.path.dirname(crashes)))
        print("ok   up for a minute")
    finally:
        if process.poll() is None:
            process.kill()


sys.exit(local_game.main(shipping if a.shipping else alone if a.alone else together))
