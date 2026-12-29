#!/usr/bin/env bash
# Run in repo root with ../jan.zst from README and ../chess.hpp.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -std=c++17 -O3 -I.. tactics.cpp -o "$tmp/tactics"
for m in 02 03 04 05; do
  curl -fL -r 0-104857599 "https://database.lichess.org/standard/lichess_db_standard_rated_2024-$m.pgn.zst" -o "$tmp/$m.zst"
done
(cd "$tmp" && sha256sum -c -) <<'SUM'
8821b23f9e5bb3d4c416b57131bbff96a9b274a90022c6f3fd9f0fa2bec93b23  02.zst
544eab085cd2593702b78bae52c9e227713c12672dc8e359a37de7cec9794600  03.zst
1b2cd9ac533c7ba6aaeb9ca182040af42526f3f51f4c3e6ab187c53dbf6c5650  04.zst
b1c0a1272d27a3448058e2764c40829e87ad9739af8228b99ba9256e54464291  05.zst
SUM
{
  python extract_mates.py ../jan.zst "$tmp/tactics"
  for m in 02 03 04; do
    python supplement.py "$tmp/$m.zst" "$tmp/tactics" | awk -F'|' '$2<900'
  done
  for m in 02 03 04; do
    python supplement.py "$tmp/$m.zst" "$tmp/tactics" high | awk -F'|' '$2>=900 && $1>1'
  done
  python supplement.py "$tmp/05.zst" "$tmp/tactics" high | awk -F'|' '$1==4'
} | python verify_lines.py >"$tmp/verified"
for m in 06 07 08 09; do
  curl -fL -r 0-209715199 "https://database.lichess.org/standard/lichess_db_standard_rated_2024-$m.pgn.zst" -o "$tmp/$m.zst"
done
(cd "$tmp" && sha256sum -c -) <<'SUM'
24e5b4682e3a6ed65bcf1c08cd2e10e0a40c25897f6e9ecdc64afb0cfc90fe0a  06.zst
93eb3196d3ebcc8a73dda1f2508908abd88d874cfb7b5b44b56959faeabef5ae  07.zst
3607005364a94f35bd50ffc812ca03df57f784bfdc584591a90cb6934d4ffc69  08.zst
74ecf9d2e97aaa48693be6f481fcabe55948126fd541f7de80cc07a30d6759b0  09.zst
SUM
for m in 06 07 08 09; do
  bash upper.sh "$tmp/$m.zst" "$tmp/tactics" >> "$tmp/verified"
done
python fit_mates.py <"$tmp/verified"
