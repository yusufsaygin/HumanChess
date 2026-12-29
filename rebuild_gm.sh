#!/usr/bin/env bash
# Run with the archive prefixes in the supplied directory (see gm_sources.sha256).
set -euo pipefail
root=$(pwd)
dir=${1:-..}
(cd "$dir" && sha256sum -c "$root/gm_sources.sha256")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -std=c++17 -O3 -I.. tactics.cpp -o "$tmp/tactics"
while read -r hash file; do
  python gm_sample.py "$dir/$file" "$tmp/tactics"
done <gm_sources.sha256 | python verify_lines.py >"$tmp/verified"
python gm_rates.py <"$tmp/verified"
