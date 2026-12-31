"""The tests, in three tiers, each holding the ones before it:

  py tools/suite.py quick      every change, about 5 minutes: files, rules, relay, upload script, the C++ build
  py tools/suite.py full       a finished feature: and the game itself, driven by its console, alone and with two players
  py tools/suite.py release    before a build reaches players: and packaged, the package tested (from a clean, committed tree)

  --list  shows the plan      --only a,b   --skip a,b

One at a time: the graphics card and the ports are shared. A failure is run once more: passing then is FLAKY (reported, to be
looked into), except after a crash, which always fails. Don't edit the source while it runs. Report: build/suite/<time>/.

A new check: a command that exits 0 for good and says why when not, and a line in CHECKS. Prove it can fail before trusting it.
"""
import argparse
import csv
import datetime
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game  # noqa: E402

PY = sys.executable
TIERS = ["quick", "full", "release"]
CRASHED = 3  # (a check's exit code when the game crashed: never excused as flaky)


def tool(name, *args):
    return [PY, os.path.join(game.REPO, "tools", *name.split("/")), *args]


# name, tier, minutes, what it needs to have passed, command
CHECKS = [
    ("static", "quick", 0.2, [], tool("static_checks.py")),
    ("static-prove", "quick", 0.2, [], tool("static_checks.py", "--prove")),
    ("relay", "quick", 0.2, [], ["node", os.path.join(game.REPO, "tools", "relay", "test_relay.mjs")]),
    ("upload", "quick", 0.2, [], tool("steam/test_upload.py")),
    ("core", "quick", 0.2, [], tool("test_core.py")),
    ("build", "quick", 5, [], tool("game.py", "build")),
    ("boot", "full", 2, ["build"], tool("test_online.py", "--alone")),
    ("online", "full", 3, ["build"], tool("test_online.py")),
    ("ready", "release", 0.2, [], tool("static_checks.py", "--release")),
    ("package-dev", "release", 60, ["ready", "core"], tool("package.py", "--config", "Development", "--name", "Dev")),
    ("package-online", "release", 3, ["package-dev"], tool("test_online.py", "--package", "Dev")),
    ("package-ship", "release", 60, ["ready", "core"], tool("package.py", "--config", "Shipping", "--name", "Ship")),
    ("ship-boot", "release", 2, ["package-ship"], tool("test_online.py", "--shipping", "Ship")),
]
# A check that fails for a known reason, with an open line in docs/BUGS.md: run and reported, but it doesn't fail the tier.
QUARANTINE = {}  # {"online": "docs/BUGS.md 2027-01-05, the second player's door"}


def run(command, log):
    with open(log, "a", encoding="utf-8", errors="replace") as f:
        try:
            p = subprocess.Popen(command, cwd=game.REPO, stdout=f, stderr=subprocess.STDOUT)
        except OSError as e:
            f.write(str(e))
            return 1
        return p.wait()


def last_words(log):
    with open(log, encoding="utf-8", errors="replace") as f:
        lines = [l.strip() for l in f if l.strip()]
    telling = [l for l in lines if any(w in l for w in ("FAIL", "rror:", "error C", "Traceback", "Fatal"))]
    return (telling or lines or ["nothing printed"])[0 if telling else -1][:200].replace("|", "/")


def write_report(folder, tier, started, results, left):
    bad = [r for r in results if r[1] in ("FAIL", "SKIPPED")]
    verdict = "RUNNING" if left else "FAIL" if bad else "PASS"
    lines = ["# %s: %s" % (tier, verdict), "", "%s, commit %s, %d minutes%s" % (started, game.commit(), sum(r[2] for r in results) / 60,
             ", left: " + ", ".join(left) if left else ""), "", "| check | result | minutes | |", "|---|---|---|---|"]
    lines += ["| %s | %s | %.1f | %s |" % (n, r, s / 60, w) for n, r, s, w in results]
    with open(os.path.join(folder, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return verdict


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tier", choices=TIERS)
    p.add_argument("--list", action="store_true")
    p.add_argument("--only", default="")
    p.add_argument("--skip", default="")
    a = p.parse_args()
    only, skip = [set(filter(None, x.split(","))) for x in (a.only, a.skip)]
    unknown = (only | skip) - {c[0] for c in CHECKS}
    if unknown:
        print("no such check: " + ", ".join(sorted(unknown)))
        return 2
    plan = [c for c in CHECKS if TIERS.index(c[1]) <= TIERS.index(a.tier) and (not only or c[0] in only) and c[0] not in skip]
    if a.list:
        for name, tier, minutes, needs, _ in plan:
            print("%-15s %-8s %5.1f min%s" % (name, tier, minutes, "  after " + ", ".join(needs) if needs else ""))
        print("about %d minutes" % sum(c[2] for c in plan))
        return 0
    if any(c[0] in ("build", "boot", "online", "package-dev", "package-ship") for c in plan):
        names = ["UnrealEditor", "UnrealEditor-Cmd", game.CFG["game_target"], game.CFG["game_target"] + "-Win64-Shipping"]
        still = game.running(*names)
        if still:
            print("close these first: " + ", ".join(still))
            return 2
    started = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    folder = os.path.join(game.REPO, "build", "suite", started)
    os.makedirs(folder)
    results = []
    for i, (name, _, _, needs, command) in enumerate(plan):
        failed = {r[0] for r in results if r[1] in ("FAIL", "SKIPPED", "QUARANTINED")}
        t, why = time.time(), ""
        blocked = [n for n in needs if n in failed]
        if blocked:
            result, why = "SKIPPED", "needs " + ", ".join(blocked)
        else:
            log = os.path.join(folder, name + ".log")
            code = run(command, log)
            result = "PASS" if code == 0 else "FAIL"
            if code:
                why = last_words(log)
                if code != CRASHED and name not in ("build", "static", "ready", "package-dev", "package-ship") and run(command, log) == 0:
                    result = "FLAKY"
                elif name in QUARANTINE:
                    result, why = "QUARANTINED", QUARANTINE[name]
        results.append((name, result, time.time() - t, why))
        print("%-12s %-15s %5.1f min  %s" % (result, name, results[-1][2] / 60, why), flush=True)
        verdict = write_report(folder, a.tier, started, results, [c[0] for c in plan[i + 1:]])
    partly = " (only part of the tier: %s)" % ", ".join(c[0] for c in plan) if only or skip else ""
    print("%s: %s%s, %s" % (a.tier, verdict, partly, os.path.join(folder, "summary.md")))
    history = os.path.join(game.REPO, "build", "suite", "history.csv")
    new = not os.path.exists(history)
    with open(history, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["started", "commit", "tier", "check", "result", "minutes"])
        w.writerows([started, game.commit(), a.tier, n, r, "%.1f" % (s / 60)] for n, r, s, _ in results)
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
