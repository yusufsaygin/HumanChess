#!/usr/bin/env bash
# Supply the exact historical Kaggle CSV outside the web root.
set -euo pipefail
csv=$(realpath "$1")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -O3 -std=c++17 -I.. tactics.cpp -o "$tmp/tactics"
g++ -O3 -std=c++17 -I.. forcing.cpp -o "$tmp/forcing"
root=$PWD
cd "$tmp"
python "$root/chesscom_data.py" extract "$csv" "$tmp/tactics"
python "$root/measure.py" measure 12000
python "$root/chesscom_data.py" multi "$csv" "$tmp/forcing"
python "$root/verify_lines.py" <multi.local >verified.local
python "$root/chesscom_data.py" publish
cp chesscom.json "$root/"
