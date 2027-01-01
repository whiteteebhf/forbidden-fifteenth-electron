#!/bin/sh
# Optional replay of the same exported declarations by the bundled checkers.
# Run after lake build. No runtime outputs enter a proof.
set -eu
cd "$(dirname "$0")"
bin=$(lean --print-prefix)/bin
work=$(mktemp -d .lake/terms.XXXXXXXX)
trap 'rm -f "$work/terms.ndjson" "$work/nanoda.json"; rmdir "$work"' EXIT
trap 'exit 1' HUP INT TERM
export LEAN_ABORT_ON_PANIC=1
lake env leanexport ForbiddenFifteenth -- \
  ForbiddenFifteenth.geometrySizes \
  ForbiddenFifteenth.i9GeometryValid ForbiddenFifteenth.int3GeometryValid \
  ForbiddenFifteenth.i9Prepared ForbiddenFifteenth.int3Prepared \
  ForbiddenFifteenth.i9Reserves ForbiddenFifteenth.int3Reserves \
  ForbiddenFifteenth.i9Values ForbiddenFifteenth.int3Values \
  ForbiddenFifteenth.AnalyticBridge.formDichotomy \
  ForbiddenFifteenth.AnalyticBridge.strictForm \
  ForbiddenFifteenth.AnalyticBridge.conclude \
  ForbiddenFifteenth.i9Theorem ForbiddenFifteenth.int3Theorem \
  > "$work/terms.ndjson"
cat > "$work/nanoda.json" <<CONFIG
{
  "use_stdin": false,
  "export_file_path": "$work/terms.ndjson",
  "permitted_axioms": [],
  "unpermitted_axiom_hard_error": true,
  "num_threads": 2,
  "nat_extension": true,
  "string_extension": true
}
CONFIG
for checker in leanchecker leanchecker-paranoid lean4lean nanoda_bin con-leche con-ron
do
  case "$checker" in
    leanchecker|leanchecker-paranoid) "$bin/$checker" --from-export "$work/terms.ndjson" ;;
    lean4lean) "$bin/$checker" --import "$work/terms.ndjson" ;;
    nanoda_bin) "$bin/$checker" "$work/nanoda.json" ;;
    *) "$bin/$checker" "$work/terms.ndjson" ;;
  esac
  printf '%s accepted the export.\n' "$checker"
done
