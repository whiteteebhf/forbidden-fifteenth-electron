"""Rebuild the atomic and molecular certificates, then check their exact bytes."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import atom_cert
import cert_i9
import cert_int3
import flint

ROOT = Path(__file__).resolve().parent
SOURCES = (
    "atom_cert.py",
    "bounds.py",
    "cert_i9.py",
    "cert_int3.py",
    "data/trial.json",
    "requirements.txt",
    "run.sh",
    "spectrum.py",
    "verify_gate3.py",
)
EVALUATORS = {"atom": atom_cert.certify, "I9": cert_i9.certify, "Int3": cert_int3.certify}
OUTPUTS = {label: f"data/cert_{label}.json" for label in EVALUATORS}
MANIFEST = ROOT / "MANIFEST.sha256"


def manifest(output_dir):
    """Use the same SHA-256 format as shasum and sha256sum."""
    files = {name: ROOT / name for name in SOURCES}
    files.update({name: output_dir / name for name in OUTPUTS.values()})
    return "".join(
        f"{sha256(path.read_bytes()).hexdigest()}  {name}\n" for name, path in sorted(files.items())
    ).encode("ascii")


def emit(target, certificate):
    """One array per ledger row. Preserve exact integers and Arb strings."""
    with target.open("w", encoding="ascii", newline="\n") as out:
        out.write("{\n")
        for index, (key, value) in enumerate(certificate.items()):
            if index:
                out.write(",\n")
            out.write("  " + json.dumps(key) + ": ")
            if key in ("cases", "groups", "holes", "block_pairs"):
                out.write("[\n")
                for i, row in enumerate(value):
                    if i:
                        out.write(",\n")
                    out.write("    " + json.dumps(row, separators=(",", ":"), allow_nan=False))
                out.write("\n  ]")
            else:
                out.write(json.dumps(value, indent=2, allow_nan=False).replace("\n", "\n  "))
        out.write("\n}\n")
    assert json.loads(target.read_bytes()) == json.loads(json.dumps(certificate, allow_nan=False))


def report(label, cert):
    if label == "atom":
        spectral = cert["spectral_complement"]
        print(
            "Appendix A:",
            spectral["trace_sign_checks"],
            "affine sign checks.",
            "Upper bound on norm + exchange:",
            spectral["sum_upper_bound"],
            flush=True,
        )
        result = cert["B_divergence_poles"]
        print(
            "Atom: 55 block pairs, both paths passed. J =",
            result["weighted"],
            "leakage <=",
            result["leakage_upper"],
            flush=True,
        )
    else:
        print(
            label,
            len(cert["cases"]),
            "cases and",
            len(cert["holes"]),
            "hole bounds. Units per Ha",
            cert["scale"],
            cert["summary"]["reserves"],
            flush=True,
        )
        print("Rounded display", cert["rounded_display"], flush=True)


def build():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    start = monotonic()
    print(
        "Python",
        sys.version.split()[0],
        "python-flint",
        flint.__version__,
        "FLINT",
        flint.__FLINT_VERSION__,
        flush=True,
    )
    reference = MANIFEST.read_bytes() if MANIFEST.exists() else None
    if reference is None:
        print("No published manifest present. Building from sources and witness.", flush=True)
    # A failed computation or byte comparison leaves the published files in place.
    with TemporaryDirectory(prefix=".replay-", dir=ROOT) as path:
        stage = Path(path)
        (stage / "data").mkdir()
        for label, evaluate in EVALUATORS.items():
            now = monotonic()
            certificate = evaluate()
            emit(stage / OUTPUTS[label], certificate)
            report(label, certificate)
            print(f"{OUTPUTS[label]} verified in {monotonic() - now:.2f} s", flush=True)

        regenerated = manifest(stage)
        if reference is not None and regenerated != reference:
            raise ValueError("Regenerated SHA-256 manifest differs from the published manifest")
        for name in OUTPUTS.values():
            old = ROOT / name
            if old.exists() and old.read_bytes() != (stage / name).read_bytes():
                raise ValueError(f"{name} differs from the recomputed bytes")

        (stage / MANIFEST.name).write_bytes(regenerated)
        for name in OUTPUTS.values():
            (stage / name).replace(ROOT / name)
        (stage / MANIFEST.name).replace(MANIFEST)
        if manifest(ROOT) != MANIFEST.read_bytes():
            raise ValueError("SHA-256 read-back failed")

    mode = "matched the reference byte for byte" if reference is not None else "generated"
    print(
        f"PASS  {len(SOURCES) + len(OUTPUTS)} SHA-256 entries {mode} "
        f"in {monotonic() - start:.2f} s.",
        flush=True,
    )


if __name__ == "__main__":
    build()
