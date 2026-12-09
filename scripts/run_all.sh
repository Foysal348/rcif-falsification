#!/bin/bash
# Run every (environment, seed) job, 8 in parallel; finished jobs are skipped, so it can resume.
# Usage: PY13=/path/to/python-with-gurobipy-13.0.4  PY14=/path/to/python-with-gurobipy-14.0.0  bash scripts/run_all.sh
set -u
cd "$(dirname "$0")/.."
mkdir -p results/raw results/logs
: "${PY13:?set PY13}"; : "${PY14:?set PY14}"
for s in $(seq 0 199); do for e in E13 E14; do echo "$e $s"; done; done | \
  xargs -P 8 -L 1 bash -c 'e=$0; s=$1; [ -f results/raw/${e}_${s}.csv ] && exit 0
    if [ "$e" = E13 ]; then py="$PY13"; else py="$PY14"; fi
    "$py" scripts/run_seed.py "$e" "$s" > results/logs/${e}_${s}.log 2>&1 || echo "FAIL $e $s"'
echo "All jobs finished. Next: python scripts/analyze.py && python scripts/check_shipped.py"
