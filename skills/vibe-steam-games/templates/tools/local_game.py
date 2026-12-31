"""Copies of the game on this PC, played by a script through their console (Source/*/TestDriver.h). No Steam, no real services.

  with Session(package="") as s:                  # "" the editor's build; or a Development package's name, "Dev"
      host = s.start("host", listen=True)
      guest = s.start("guest", join=host)
      guest.command("test.jump")
      state = host.state()                        # test.state's JSON: what this copy of the game sees
      host.wait(lambda st: len(st["players"]) == 2, 60, "both are in")
      guest.screenshot("in_the_room")             # build/test/shots/guest_in_the_room.png, interface and all: look at it

Leaving the `with` closes the games it started, and only those, and fails if a log holds an ensure, an assertion or a crash.
Always judge both sides: what the guest sees, too, not only the host.
"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game  # noqa: E402

OUT = os.path.join(game.REPO, "build", "test")
NOWHERE = "http://127.0.0.1:9"  # (a closed port: give every service's address in the game an option like -relay=<url>)
FAULTS = re.compile(r"Fatal error|Assertion failed|Ensure condition failed|=== Critical error|appError called")
# (engine noise you've looked at and judged harmless, one regular expression each, with why)
KNOWN = []


class Failed(Exception):
    pass


class Crashed(Failed):
    pass


def free_port():
    """7777, or another if something holds it: a killed game stuck in the graphics driver keeps its port until a restart, the
    next host listens one higher without a word, and nobody finds it."""
    for port in (7777, 7787, 7797, 7807):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.bind(("0.0.0.0", port))
                return port
            except OSError:
                print("port %d is taken" % port)
    raise Failed("no free port for the test's games")


def package_exe(name, shipping=False):
    exe = game.CFG["game_target"] + ("-Win64-Shipping.exe" if shipping else ".exe")
    return os.path.join(game.REPO, "Packaged", name, "Windows", game.PROJECT, "Binaries", "Win64", exe)


def command_line(parts):
    """One string: Unreal wants a path with spaces as -log="C:/a b", where a list would quote the whole of it."""
    quoted = []
    for part in parts:
        name, equals, value = part.partition("=")
        quoted.append(part if " " not in part else '%s="%s"' % (name, value) if equals and name.startswith("-") else '"%s"' % part)
    return " ".join(quoted)


class Session:
    def __init__(self, package=""):
        self.package, self.port, self.games = package, free_port(), []
        os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)

    def start(self, name, listen=False, join=None, map=None, args=()):
        g = Game(self, name, listen, join, map or game.CFG["test_map"], list(args))
        self.games.append(g)
        g.wait_log(r"\[test\] ready on", 300, "it starts")
        return g

    def watch(self):
        """Every wait looks at every game: one that closed by itself crashed, whichever is being asked."""
        for g in self.games:
            if not g.stopping and g.process.poll() is not None:
                raise Crashed("%s closed by itself (code %s). %s" % (g.name, g.process.returncode, g.log))

    def __enter__(self):
        return self

    def __exit__(self, kind, error, trace):
        for g in reversed(self.games):
            g.stop()
        if kind is None:
            for g in self.games:
                g.check_log()


class Game:
    def __init__(self, session, name, listen, join, map, args):
        self.session, self.name, self.count, self.stopping = session, name, 0, False
        # (a stuck process may still hold the last run's log: then another name)
        self.log = os.path.join(OUT, name + ".log")
        try:
            if os.path.exists(self.log):
                os.remove(self.log)
        except OSError:
            self.log = os.path.join(OUT, "%s_%d.log" % (name, time.time()))
        self.dir = os.path.join(OUT, name + "_commands")
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir, exist_ok=True)
        url = "127.0.0.1:%d" % session.port if join else map + ("?listen" if listen else "")
        start = [package_exe(session.package), url] if session.package else [game.editor(), game.UPROJECT, url, "-game"]
        if not os.path.exists(start[0]):
            raise Failed("no %s" % start[0])
        self.process = subprocess.Popen(command_line([
            *start, "-windowed", "-ResX=1280", "-ResY=720", "-nosteam", "-NoSound", "-unattended", "-nosplash", "-abslog=" + self.log,
            "-testdir=" + self.dir, "-relay=" + NOWHERE, "-ini:Engine:[URL]:Port=%d" % session.port, *args]))

    def text(self):
        try:
            with open(self.log, encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError:
            return ""

    def wait_log(self, pattern, seconds, what):
        """The first match in the log, waiting for it."""
        end = time.time() + seconds
        while time.time() < end:
            text = self.text()
            found = re.search(pattern, text)
            if found:
                return found
            self.session.watch()
            time.sleep(0.3)
        raise Failed("%s: not in %d s: %s. %s" % (self.name, seconds, what, self.log))

    def command(self, text):
        """One console command, run by the game in its next fifth of a second, after those before it."""
        self.count += 1
        path = os.path.join(self.dir, "%05d" % self.count)
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            f.write(text)
        os.rename(path + ".tmp", path + ".cmd")  # (whole when the game sees it)

    def state(self):
        self.command("test.state %d" % (self.count + 1))
        found = self.wait_log(r"\[state %d\] (\{.*\})" % self.count, 30, "an answer to test.state")
        return json.loads(found.group(1))

    def wait(self, true_of, seconds, what):
        """Until true_of(state): never a fixed sleep, a slow PC fails it and a fast one waits for nothing."""
        end = time.time() + seconds
        while True:
            state = self.state()
            if true_of(state):
                print("ok   %s: %s" % (self.name, what), flush=True)
                return state
            if time.time() > end:
                raise Failed("%s: not in %d s: %s. It sees %s" % (self.name, seconds, what, json.dumps(state)))
            time.sleep(0.3)

    def screenshot(self, name, seconds=60):
        path = os.path.join(OUT, "shots", "%s_%s.png" % (self.name, name))
        if os.path.exists(path):
            os.remove(path)
        self.command("r.HDR.EnableHDROutput 0")  # (on an HDR screen it would be an .exr)
        self.command('shot showui -nosuffix filename="%s"' % path.replace("\\", "/"))
        end = time.time() + seconds
        while time.time() < end:
            if os.path.exists(path) and os.path.getsize(path):
                print("shot " + path, flush=True)
                return path
            time.sleep(0.3)
        raise Failed("%s: no screenshot %s" % (self.name, path))

    def stop(self):
        self.stopping = True
        if self.process.poll() is None:
            self.command("quit")
            try:
                self.process.wait(30)
            except subprocess.TimeoutExpired:
                self.process.kill()

    def check_log(self):
        for line in self.text().splitlines():
            if FAULTS.search(line) and not any(re.search(k, line) for k in KNOWN):
                raise Crashed("%s's log: %s. %s" % (self.name, line.strip()[:200], self.log))


def main(test):
    """Runs test(); the exit code the suite reads: 0, 1 failed, 3 crashed."""
    try:
        test()
    except Failed as e:
        print("FAIL %s" % e)
        return 3 if isinstance(e, Crashed) else 1
    print("PASS")
    return 0
