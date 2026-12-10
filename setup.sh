#!/usr/bin/env bash
# Usage: ./setup.sh <year> <days>
# Creates <year>/day1.py..day<days>.py and <year>/inputs/day1.txt..day<days>.txt.
# Existing files are never overwritten, so re-running with a higher day count
# only adds the missing days.
set -euo pipefail

if [ $# -ne 2 ]; then
  echo "Usage: $0 <year> <days>" >&2
  exit 1
fi

year="$1"
days="$2"

if ! [[ "$year" =~ ^[0-9]{4}$ && "$days" =~ ^[0-9]+$ && "$days" -ge 1 ]]; then
  echo "Error: year must be 4 digits and days a positive integer" >&2
  exit 1
fi

root="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$root/$year/inputs"

for ((i = 1; i <= days; i++)); do
  for f in "$root/$year/day$i.py" "$root/$year/inputs/day$i.txt"; do
    if [ -e "$f" ]; then
      echo "exists:  ${f#$root/}"
    else
      touch "$f"
      echo "created: ${f#$root/}"
    fi
  done
done
