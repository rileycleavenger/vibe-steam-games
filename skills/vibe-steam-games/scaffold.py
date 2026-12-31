"""Starts a new game: copies templates/ into a folder and fills in its names.

  py scaffold.py "Piano Movers" --out C:/Games/PianoMovers              a plain C++ Unreal project
  py scaffold.py "Piano Movers" --out C:/Games/PianoMovers --lyra       into a Lyra project already made there

  --id       the name in code (default: the title without spaces)
  --unreal   the engine version (default: the one in templates/game.json, this plugin's one place for it)
  --msvc     the compiler's folder name under VC/Tools/MSVC (default: likewise)

It never writes over a file that's there: it says which it left alone. Placeholders are {{GAME}}, {{NAME}}, {{SLUG}}, {{API}},
{{UNREAL}} and {{MSVC}}, in file names too. "FILL_IN_..." marks what only the owner's accounts can answer; the relay's deploy
refuses to run while one is left.
"""
import argparse
import json
import os
import re
import sys

TEMPLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
# (what a Lyra project already has: its own project file, targets, settings and game mode)
NOT_FOR_LYRA = re.compile(r"^(Config/|[^/]+\.uproject$|Source/[^/]+\.Target\.cs$|Source/.*GameMode\.(h|cpp)$|tools/unreal/make_test_room\.py$)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name", help="the game's title")
    p.add_argument("--out", required=True)
    p.add_argument("--id")
    p.add_argument("--unreal")
    p.add_argument("--msvc")
    p.add_argument("--lyra", action="store_true")
    a = p.parse_args()

    game = a.id or re.sub(r"[^A-Za-z0-9]", "", a.name.title() if a.name.islower() else a.name)
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{1,19}", game):
        print("The name in code must be 2 to 20 letters and digits, a letter first (Unreal's limit): pass --id. Got %r" % game)
        return 2
    if '"' in a.name or "\\" in a.name:
        print('The title can\'t hold " or \\')
        return 2
    out = os.path.abspath(a.out)
    with open(os.path.join(TEMPLATES, "game.json"), encoding="utf-8") as f:
        defaults = json.load(f)
    fill = {"GAME": game, "NAME": a.name, "SLUG": re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-") or game.lower(),
            "API": game.upper() + "_API", "UNREAL": a.unreal or defaults["unreal"], "MSVC": a.msvc or defaults["msvc"]}

    uproject = game + ".uproject"
    if a.lyra:
        found = [f for f in (os.listdir(out) if os.path.isdir(out) else []) if f.endswith(".uproject")]
        if len(found) != 1:
            print("--lyra: make the Lyra project in %s first (one .uproject there; found %d)" % (out, len(found)))
            return 2
        uproject = found[0]

    def filled(text):
        return re.sub(r"\{\{(GAME|NAME|SLUG|API|UNREAL|MSVC)\}\}", lambda m: fill[m.group(1)], text)

    made, kept = [], []
    for folder, dirs, files in os.walk(TEMPLATES):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "node_modules", ".wrangler")]
        for f in sorted(files):
            source = os.path.join(folder, f)
            rel = filled(os.path.relpath(source, TEMPLATES).replace("\\", "/"))
            if a.lyra and NOT_FOR_LYRA.match(rel):
                continue
            rel = re.sub(r"(^|/)dot_", r"\1.", rel)
            target = os.path.join(out, rel)
            if os.path.exists(target):
                kept.append(rel)
                continue
            with open(source, encoding="utf-8") as t:
                text = filled(t.read())
            if rel == "game.json":
                cfg = json.loads(text)
                cfg.update(unreal=fill["UNREAL"], msvc=fill["MSVC"], uproject=uproject)
                if a.lyra:
                    cfg.update(game_target="LyraGame", editor_target="LyraEditor", test_map="FILL_IN_TEST_MAP")
                text = json.dumps(cfg, indent=2) + "\n"
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="\n") as t:
                t.write(text)
            made.append(rel)
    print("%d files in %s" % (len(made), out))
    if kept:
        print("Already there, left alone (merge by hand): %s" % ", ".join(kept))
    if a.lyra:
        print("Lyra: the edits left to do by hand are in references/unreal.md, \"Starting from Lyra\"")
    print("Next: references/setup.md, step 4")
    return 0


if __name__ == "__main__":
    sys.exit(main())
