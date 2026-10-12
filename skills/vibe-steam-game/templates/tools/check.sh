#!/usr/bin/env bash
# Project health check: import, parse every script, run GUT, boot the main scene.
# Godot often prints errors and still exits 0, so we scan the output too.
# Usage: tools/check.sh            (from the project root)
set -uo pipefail

GODOT="${GODOT:-godot}"
LOG_DIR="shots/logs"
mkdir -p "$LOG_DIR"
fail=0

scan() { # $1 = log file, $2 = step name
	if grep -E "SCRIPT ERROR|Parse Error|^ERROR:|Failed to load script|Invalid call|Cannot call method" "$1" >/dev/null; then
		echo "✗ $2 — errors found:"
		grep -nE "SCRIPT ERROR|Parse Error|^ERROR:|Failed to load script|Invalid call|Cannot call method" -A2 "$1" | head -40
		fail=1
	else
		echo "✓ $2"
	fi
}

echo "== import"
"$GODOT" --headless --path . --import >"$LOG_DIR/import.log" 2>&1
scan "$LOG_DIR/import.log" "import"

echo "== parse all scripts"
"$GODOT" --headless --path . -s res://tools/parse_all.gd >"$LOG_DIR/parse.log" 2>&1
scan "$LOG_DIR/parse.log" "parse"

if [ -d addons/gut ]; then
	echo "== GUT tests"
	"$GODOT" --headless --path . -s res://addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit >"$LOG_DIR/gut.log" 2>&1
	gut_rc=$?
	grep -E "Passing|Failing|Pending|Asserts|---- " "$LOG_DIR/gut.log" | tail -8
	if [ $gut_rc -ne 0 ] || grep -qE "Failing +[1-9]|FAILED" "$LOG_DIR/gut.log"; then
		echo "✗ GUT — failures (see $LOG_DIR/gut.log)"; fail=1
	else
		echo "✓ GUT"
	fi
else
	echo "- GUT not installed (addons/gut); skipping tests"
fi

echo "== boot main scene (240 frames, headless)"
"$GODOT" --headless --path . --quit-after 240 >"$LOG_DIR/boot.log" 2>&1
scan "$LOG_DIR/boot.log" "boot"

if [ $fail -ne 0 ]; then echo "CHECK FAILED"; exit 1; fi
echo "CHECK PASSED"
