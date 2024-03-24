#!/usr/bin/env bash
set -euo pipefail
python3 src/statusboard.py "$1" --format "$2" ${3:+--output "$3"}
