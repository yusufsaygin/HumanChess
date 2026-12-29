#!/usr/bin/env bash
set -euo pipefail
python expand.py "$1" "$2" | awk -F'|' '($3=="rapid" && $2>=2300) || ($3=="classical" && $2>=1700) || ($3=="bullet" && $2>=2300 && $1==4)' | python verify_lines.py
