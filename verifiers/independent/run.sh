#!/bin/sh
# Use the original clean-room programs without editing their historical defaults.
set -eu
cd "$(dirname "$0")"
python=${PYTHON:-python3}
witness=../arb/data/trial.json
mkdir -p out
"$python" -E -s -B - "$witness" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
if sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != (
    "9caf03a96d23214344f2fa84ba8c614b10e2a94363096c55c065243d648a6dfd"
):
    raise ValueError("The witness digest differs from the published value")
PY
"$python" -E -s -B verify_independent.py --witness "$witness" --out out
"$python" -E -s -B check_appendix_a.py --per-s 512 4096 16384 --per-d 64 \
  --procs "${PROCS:-8}" --wide --out out/appendix_a_check.json
printf '%s\n' 'PASS  Independent atomic, molecular and Appendix A checks'
