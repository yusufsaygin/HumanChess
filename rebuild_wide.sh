#!/usr/bin/env bash
# Usage: bash rebuild_wide.sh club_games_data.csv larger.zip 2025-01.zst
set -euo pipefail
root=$PWD
old=$(realpath "$1")
new=$(realpath "$2")
jan=$(realpath "$3")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for name in scan tactics forcing; do
  g++ -std=c++17 -O3 -I.. "$name.cpp" -o "$tmp/$name"
done
cd "$tmp"
mkdir base supplemental lichess
(
 cd base
 python "$root/chesscom_data.py" extract "$old" "$tmp/tactics"
 python "$root/measure.py" measure "$(wc -l <tasks.local)"
 python "$root/chesscom_data.py" multi "$old" "$tmp/forcing"
 python "$root/verify_lines.py" <multi.local >verified.local
)
python "$root/expand_cc.py" "$new" "$old" "$tmp/tactics"
python "$root/book_cc.py" "$old" book.local
python "$root/select_decisions.py" <sample.local >supplemental/tasks.local
(cd supplemental && python "$root/measure.py" measure "$(wc -l <tasks.local)")
python "$root/extra_lines.py" "$tmp/forcing" <lines.local | python "$root/verify_lines.py" >extra_verified.local
python "$root/encode_mates.py" base/ccmates.local m1.local >ones.local
python "$root/publish_wide.py" mate_models base
python "$root/publish_wide.py" chesscom base
python "$root/low_lichess.py" "$jan" "$tmp/scan" >lichess/tasks.local
(cd lichess && python "$root/measure.py" measure "$(wc -l <tasks.local)")
python "$root/publish_wide.py" lichess "$root"
cp chesscom.json human_stats.json decisions.jsonl "$root/"
