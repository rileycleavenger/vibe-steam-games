#!/usr/bin/env bash
# Locks every committed .uasset and .umap in the folders given, so the editor can save them: they're read-only until locked.
#   bash tools/lfs_lock.sh Content/Models
#   bash tools/lfs_lock.sh --unlock Content/Models      after the push
set -euo pipefail
cd "$(dirname "$0")/.."
action=lock
if [ "${1:-}" = "--unlock" ]; then action=unlock; shift; fi
[ $# -gt 0 ] || { echo "usage: $0 [--unlock] <folder>..."; exit 2; }
failed=0
while IFS= read -r file; do
	git lfs "$action" "$file" || failed=1
done < <(git ls-files -- "$@" | grep -E '\.(uasset|umap)$')
exit $failed
