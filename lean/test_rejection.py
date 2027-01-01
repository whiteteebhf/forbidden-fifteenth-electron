"""Negative controls for the Lean proofs and the separate ledger reader.

Requires Python 3.12 and the pinned Lean toolchain on PATH. The tests change
only a private copy under the release root. No result is imported by Lean.
"""

import json
from pathlib import Path
from shutil import copytree, ignore_patterns
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent


def invoke(directory, *args):
    return run(args, check=False, cwd=directory, stdout=PIPE, stderr=STDOUT, text=True)


def exercise(work):
    lean = copytree(ROOT / "lean", work / "lean", ignore=ignore_patterns(".lake", "__pycache__"))
    data = lean / "ForbiddenFifteenth/Data.lean"
    source = data.read_text(encoding="utf-8")
    changes = (
        ("⟨-212, 53, 0⟩", "⟨-212, 54, 0⟩", "an I9 pair below the minimum"),
        ("trialR := 60", "trialR := 73", "an Int3 trial diameter equal to the spacing bound"),
        ("rawInner := -131637556", "rawInner := -131728447", "a zero Int3 inner reserve"),
        (
            "single := 344360554309",
            "single := 344360554310",
            "a one-unit overstatement of the I9 singleton floor",
        ),
    )
    for old, new, description in changes:
        if source.count(old) != 1:
            raise ValueError(f"Expected one occurrence of {old}")
        data.write_text(source.replace(old, new), encoding="utf-8")
        result = invoke(lean, "lake", "build")
        if result.returncode == 0 or not all(
            token in result.stdout for token in ("Finite.lean", "error:", "decide")
        ):
            raise RuntimeError(f"Unexpected build result for {description}\n{result.stdout}")
        print("PASS  Kernel rejected", description, flush=True)
    data.write_text(source, encoding="utf-8")
    restored = invoke(lean, "lake", "build")
    if restored.returncode or restored.stdout.count("does not depend on any axioms") != 14:
        raise RuntimeError(f"Restored build failed\n{restored.stdout}")
    print("PASS  Restored sources rebuilt, all fourteen named proofs axiom-free", flush=True)

    folder = Path("verifiers/arb/data")
    (work / folder).mkdir(parents=True)
    original = (ROOT / folder / "cert_I9.json").read_bytes()

    def reject(doc, message):
        (work / folder / "cert_I9.json").write_text(json.dumps(doc), encoding="utf-8")
        result = invoke(lean, "lake", "env", "lean", "--run", "CheckInputs.lean")
        if result.returncode == 0 or message not in result.stdout:
            raise RuntimeError(f"Expected {message}\n{result.stdout}")
        print("PASS  Reader reported", message, flush=True)

    doc = json.loads(original)
    doc["cases"][1] = doc["cases"][0]
    reject(doc, "duplicate cases key")
    doc = json.loads(original)
    doc["cases"][0][-1] = -(10**15)
    reject(doc, "below certified minimum")
    doc = json.loads(original)
    doc["summary"]["reserves"]["inner"] += 1
    reject(doc, "reserves.inner")


if __name__ == "__main__":
    with TemporaryDirectory(prefix=".lean-controls-", dir=ROOT) as path:
        exercise(Path(path))
