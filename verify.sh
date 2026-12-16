#!/bin/bash
# Checks hashes, reruns the pilot in a temporary folder and compares every row.
set -eu; cd "$(dirname "$0")"; sha256sum --quiet -c SHA256SUMS; echo "file hashes match"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cp -r engine run_pilot.py "$T"; export PYTHONDONTWRITEBYTECODE=1
python3 "$T/run_pilot.py" > /dev/null; cmp raw/pilot_rows.jsonl "$T/raw/pilot_rows.jsonl"; cmp raw/pilot_summary.json "$T/raw/pilot_summary.json"; echo "all $(wc -l < raw/pilot_rows.jsonl) rows match"; echo "ALL CHECKS PASSED"
