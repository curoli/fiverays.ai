#!/usr/bin/env bash
# Build only; no AWS credentials, host access, deployment or Caddy reload.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo 'Usage: build-release.sh /absolute/path/to/ryllis /absolute/path/to/new-output-directory' >&2
    exit 2
fi
ryllis=$1
output=$2
[[ "$ryllis" = /* && -x "$ryllis" && "$output" = /* && ! -e "$output" && ! -L "$output" ]]
cd -- "$(dirname -- "$0")/.."
if [[ -n $(git status --porcelain --untracked-files=normal) ]]; then
    echo "Build a clean committed source tree for an exact release revision." >&2
    exit 1
fi
mkdir -- "$output"
"$ryllis" --config src/ryllis.toml check
"$ryllis" --config src/ryllis.toml build --output "$output/site"
"$ryllis" --config src/ryllis.toml routes > "$output/routes.json"
python3 deploy/redirects-to-caddy.py < "$output/routes.json" > "$output/redirects.caddy"
python3 deploy/verify-release.py "$output/site" "$output/routes.json"
python3 deploy/verify-content.py "$output/site" src
git rev-parse HEAD > "$output/revision.txt"
echo "Dry run complete; nothing deployed. Revision $(cat "$output/revision.txt")"
