"""Exercise failure paths in temporary copies. The released files stay intact."""

import json
import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def reject(directory, command, failure, expected):
    env = {**os.environ, "PYTHON": sys.executable}
    result = subprocess.run(
        command, cwd=directory, env=env, capture_output=True, text=True, check=False
    )
    if result.returncode != 1 or expected not in result.stderr:
        raise RuntimeError(
            f"Unexpected result for {failure} (exit {result.returncode})\n"
            + result.stdout
            + result.stderr
        )
    print(f"PASS  Rejected {failure} (exit 1)", flush=True)


def protected_outputs(directory):
    files = [directory / "MANIFEST.sha256", *(directory / "data").glob("cert_*.json")]
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in files}


def main():
    with TemporaryDirectory(prefix=".controls-", dir=ROOT) as tmp:
        arb_dir = copytree(ROOT / "arb", Path(tmp) / "arb")
        clean_room = copytree(
            ROOT / "independent", Path(tmp) / "independent", ignore=lambda src, names: {"out"}
        )
        snapshot = protected_outputs(arb_dir)
        reject(
            arb_dir,
            [sys.executable, "-EsBO", "verify_gate3.py"],
            "disabled assertions",
            "assertions enabled",
        )
        for module in ("spectrum", "bounds", "atom_cert", "cert_i9", "cert_int3"):
            reject(
                arb_dir,
                [sys.executable, "-EsBO", "-c", f"import {module}"],
                f"disabled assertions on direct import of {module}",
                "assertions enabled",
            )
        # This artificial bracket has lower bound 1-2*theta, so its sign changes.
        example = (
            "from spectrum import arb, check_trace_bin\n"
            "a, z = arb(1), arb(0)\n"
            "check_trace_bin(a, a, a, (a,z,z,z), (z,z,10*a,z), z)"
        )
        reject(
            arb_dir,
            [sys.executable, "-EsB", "-c", example],
            "a changing trace sign",
            "AssertionError",
        )
        # A constant minorant of 1 and a unit weight give exactly -4.
        # A purported upper endpoint of -5 would be unsafe.
        too_low = (
            "from spectrum import arb, check_trace_bin\n"
            "a, z = arb(1), arb(0)\n"
            "check_trace_bin(a, a, a, (a,z,z,z), (z,z,z,z), -5*a)"
        )
        reject(
            arb_dir,
            [sys.executable, "-EsB", "-c", too_low],
            "an understated trace upper bound",
            "AssertionError",
        )
        trial = arb_dir / "data" / "trial.json"
        original = trial.read_bytes()
        first = str(json.loads(original)["integer_coefficients"][0]).encode("ascii")
        altered = original.replace(first, b"0", 1)
        trial.write_bytes(altered)
        reject(clean_room, ["sh", "run.sh"], "an altered independent input", "witness digest")
        reject(arb_dir, ["sh", "run.sh"], "an altered Arb input", "== WITNESS_HASH")
        # Even moving the digest to match the altered witness cannot supply a
        # valid variational energy. Check for the quotient assertion itself.
        source = arb_dir / "atom_cert.py"
        source.write_text(
            source.read_text(encoding="utf-8").replace(
                sha256(original).hexdigest(), sha256(altered).hexdigest()
            ),
            encoding="utf-8",
        )
        reject(
            arb_dir,
            ["sh", "run.sh"],
            "an altered input with its digest repinned",
            "assert gap > 0 and",
        )
        source.write_bytes((ROOT / "arb" / "atom_cert.py").read_bytes())
        trial.write_bytes(original)
        if protected_outputs(arb_dir) != snapshot:
            raise RuntimeError("Failed arithmetic touched a released certificate or manifest")
        manifest = arb_dir / "MANIFEST.sha256"
        manifest.write_bytes(manifest.read_bytes() + b"\n")
        damaged = protected_outputs(arb_dir)
        reject(
            arb_dir,
            ["sh", "run.sh"],
            "an altered reference manifest",
            "differs from the published manifest",
        )
        if protected_outputs(arb_dir) != damaged:
            raise RuntimeError("Manifest mismatch was overwritten")
        print("PASS  No failed replay replaced the certificates or manifest")


if __name__ == "__main__":
    main()
