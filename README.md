# Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons

**Taylor Leach**  
Independent Researcher · [tee@bhfmgmt.com](mailto:tee@bhfmgmt.com) · [ORCID 0009-0007-2475-6573](https://orcid.org/0009-0007-2475-6573)  
January 2, 2027 · Preprint and End-to-End Lean 4 Verification Package `2.0.0`

[88-line Lean 4 Spec](lean-e2e/Spec.lean) · [End-to-End Lean 4 Guide](lean-e2e/README.md) · [Dual-Checker Certification](lean-e2e/M2_CERT_REPORT.md) · [Read the paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff)

## In ten seconds

For nine fixed unit point charges (protons) at explicit integer coordinates (`I9`), the 14th electron lowers the ground energy, the 15th does not, and the 16th lowers it again. There is **no 15-electron normalized ground state** (`E 15 = E 14` and `ker(H_15 - E_15) = {0}`), while normalized ground states exist at 14 and 16 electrons. Twelve fixed protons (`Int3`) give a second explicit example at 19, 20 and 21 electrons.

**New in `v2.0.0`:** Every theorem in the 34-page paper (`Theorem 1: I9`, `Theorem 2: Int3`, `Appendix A: Hill 1977`, the certified clamped-nucleus `H-` affinity interval `0.0277510165 < A < 0.027751071 Ha`, and quantitative minimizing-sequence escape at both thresholds) is now **proved end-to-end in Lean 4.37.1 + Mathlib** against one frozen **88-line specification** ([lean-e2e/Spec.lean](lean-e2e/Spec.lean), SHA-256 `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee`). There are no analytic hypotheses, no custom axioms (only Lean's three standard axioms: `propext`, `Classical.choice`, `Quot.sound`), zero `sorry`, zero `native_decide`, and zero `Float`. An independent second-family referee rebuilt all **749 molecular modules (61,165 lines)** from source byte for byte and checked every proof in **both** the Lean 4.37.1 C++ kernel and the independent Rust type checker `nanoda 0.4.31`.

## Start here: 10-minute Lean 4 audit (`v2.0.0`)

A skeptic does not need to read 34 pages of AI-assisted prose or 61,165 lines of Lean proof scripts. The proof checkers verify the proofs; a human referee only needs to read the statement definitions:

1. Read [lean-e2e/Spec.lean](lean-e2e/Spec.lean) (88 lines, Mathlib imports only).
2. Read [lean-e2e/SPEC_READER_NOTE.md](lean-e2e/SPEC_READER_NOTE.md) (explains the 6-line spectrum definition in [lean-e2e/Resolvent.lean](lean-e2e/Resolvent.lean) and three Lean conventions).
3. Inspect the independent referee's unfolded restatements ([lean-e2e/cert/M2Cert.lean](lean-e2e/cert/M2Cert.lean)), certification reports ([lean-e2e/M2_CERT_REPORT.md](lean-e2e/M2_CERT_REPORT.md), [lean-e2e/CERT_REPORT.md](lean-e2e/CERT_REPORT.md)), and wording scope checklist ([lean-e2e/PUBLIC_CLAIMS_CHECKLIST.md](lean-e2e/PUBLIC_CLAIMS_CHECKLIST.md)).
4. Download the four sealed `.tar` archives from the **`v2.0.0`** GitHub Release or Zenodo record (`I9-review.tar`, `Int3-review.tar`, `Threshold-review.tar`, `Hill-review.tar`), check [lean-e2e/ARCHIVES.sha256](lean-e2e/ARCHIVES.sha256), and run `bash verify.sh proof` (see [lean-e2e/README.md](lean-e2e/README.md)).

| Target | Lean Root | Modules / Lines | Lean 4.37.1 Kernel | Rust `nanoda 0.4.31` |
|---|---|---:|---|---|
| **Theorem 1 (`I9`, $N=15$)** | `Coulomb.i9_theorem : Coulomb.I9` | 698 / 48,563 | Accepted (`1,394.24 s`) | Accepted (`445.16 s`, 73,426 decls) |
| **Theorem 2 (`Int3`, $N=20$)** | `Coulomb.int3_theorem : Coulomb.Int3` | 606 / 51,447 | Accepted (`5,925.16 s`) | Accepted (`1,611.67 s`, 92,133 decls) |
| **Joint + Escape (`Threshold`)** | `molecular_results` + `both_escape` | 749 / 61,165 | Accepted (`5,432.05 s`) | Accepted (`1,566.46 s`, 96,582 decls) |
| **Hydride Atomic Core** | `Coulomb.Hydride.g1` | Shared | Accepted (`1,267.99 s`) | Accepted (`496.43 s`, 66,696 decls) |
| **Appendix A (`Hill 1977`) + 7 Foundations** | `Coulomb.hill`, `hill_spectrum` | 156 / 16,460 | Accepted (`86.54 s`) | Accepted (`18.31 s`, 60,299 decls) |

All molecular builds emit **46 nonblocking style linter warnings** in 19 shared modules (0 errors, 0 `sorry`; see [lean-e2e/Int3-review.NOTES.md](lean-e2e/Int3-review.NOTES.md)).

## Statements and scope

Let $E_n=\inf\sigma(H_n)$ for the nonrelativistic 3D Coulomb Hamiltonian on the full antisymmetric spin-$1/2$ space (`Coulomb.energy_eq_inf_spectrum` proves that the form infimum `E X n` in `Spec.lean` equals $\inf\sigma(H_n)$, and `Coulomb.dom_iff` proves that `Dom X n` is full antisymmetric $H^1$). The protons are fixed point charges of charge $+1$, nuclear repulsion is an omitted additive constant, and the electrons move in all of $\mathbb R^3$.

| Configuration | First strict drop | Missing count | Next strict drop |
| :-- | :-- | :-- | :-- |
| `I9`, nine fixed protons | $E_{14}<E_{13}$ | $E_{15}=E_{14}$ | $E_{16}<E_{14}$ |
| `Int3`, twelve fixed protons | $E_{19}<E_{18}$ | $E_{20}=E_{19}$ | $E_{21}<E_{19}$ |

In each explicit example, $\ker(H_N-E_N)=\{0\}$ at the missing count $N$, so there is no normalized ground state at $N$. Both neighboring counts ($14, 16$ for `I9` and $19, 21$ for `Int3`) have normalized ground states, and the ground energy is not convex in electron number ($E_{14}+E_{16} < 2E_{15}$ and $E_{19}+E_{21} < 2E_{20}$). Furthermore, along any sequence of normalized $N$-electron states whose energies approach $E_N$, the probability that all electrons stay within any fixed ball of radius $R$ tends to $0$ (`Threshold-review.tar`). The clamped-nucleus nonrelativistic electron affinity of `H-` is certified strictly between `0.0277510165` and `0.027751071` Hartree (seven decimal places, width `5.45e-8` Hartree), together with eight upper bounds on tails and clipped moments of the exact `H-` ground state. The result concerns fixed nuclear positions and makes no prediction about moving nuclei or mechanical stability of a physical molecule.

## Coordinates

The triples are exact integers in bohr, matching `Coulomb.i9` and `Coulomb.int3` in [lean-e2e/Spec.lean](lean-e2e/Spec.lean) in the exact same order.

**I9** has $d_{\min}^2=7033$ and all $z$ coordinates zero.

```text
(-93, 0, 0)    (93, 0, 0)    (-224, 136, 0)    (224, 136, 0)
(0, -235, 0)   (-212, 53, 0) (212, 53, 0)      (0, 69, 0)
(0, -133, 0)
```

**Int3** has $d_{\min}^2=21329$.

```text
(0, -146, -13)    (174, 9, 18)    (-174, 9, 18)    (331, -110, -35)
(-331, -110, -35) (449, 4, -64)   (-449, 4, -64)   (145, -133, 0)
(-145, -133, 0)   (318, 33, -6)   (-318, 33, -6)   (0, 0, 0)
```

For `I9` the five-, six- and seven-site point-charge minimizers have masks 31, 287 and 508. Mask 252 minimizes the conservative inner lower bound at 15. These optimizations answer different questions. Neither prescribes a 15-electron ground-state density.

## Certified reserves

The table gives exact integer lower-bound numerators. Divide each column by its scale $S$ for Hartree, with the additional factor $1/T$ in the singleton row (where $T$ is the largest electronic radius in bohr). The first and third rows are ground-energy binding margins (`I9Reserves.drops`, `Int3Reserves.drops`); the other three rows are reserves inside the localization argument.

| Quantity | I9 | Int3 |
| :-- | --: | --: |
| Units per Hartree $S$ | $10^{12}$ | $10^9$ |
| Prior binding (at least) | 9,901,791,494 | 8,698,971 |
| Inner comparison after the switch (at least) | 27,147,825 | 90,891 |
| Binding of the next pair (at least) | 46,891,293 | 91,445 |
| Coefficient of $1/T$ for one distant electron (at least) | 344,360,554,309 | 564,415,097 |
| Several distant electrons (at least) | 3,966,675,471 | 1,720,473 |

The pair binding margins are at least `1.275977` meV (`I9`) and `2.488345` meV (`Int3`). The inner comparisons of at least `0.738730` and `2.473270` meV apply only to the localized inner component. The singleton term vanishes as $T$ grows, so the argument gives no uniform spectral gap at $N$.

## Reproduce the checks

### 1. Replay the `v2.0.0` End-to-End Lean 4 Proofs (Primary Verification)

See [lean-e2e/README.md](lean-e2e/README.md) for the exact SHA-256 verification, standalone kernel replay (`leanchecker --from-export`, no Mathlib install required), negative controls, and full 749-module from-source rebuild commands.

### 2. Check the repository manifest (`SHA256SUMS`)

```sh
shasum -a 256 -c SHA256SUMS
(cd verifiers/arb && shasum -a 256 -c MANIFEST.sha256)
```

On GNU systems use `sha256sum -c` in place of `shasum -a 256 -c`.

### 3. Replay the `v1.0.0` Interval Verifiers (Independent Python/Arb Cross-Check)

The `v2.0.0` end-to-end Lean 4 proofs do not depend on these Python or Arb programs; they remain in the repository as an independent numerical cross-check from `v1.0.0`.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r verifiers/requirements.txt
python -B check_release.py --recorded
sh verifiers/arb/run.sh
sh verifiers/independent/run.sh
python -B check_release.py
python -B verifiers/test_rejection.py
python -B test_release.py
```

* [Arb](verifiers/arb/) regenerates [the atomic certificate](verifiers/arb/data/cert_atom.json) and the [I9](verifiers/arb/data/cert_I9.json) and [Int3](verifiers/arb/data/cert_Int3.json) ledgers.
* [Independent verification](verifiers/independent/) starts from the same [integer witness](verifiers/arb/data/trial.json) and runs a separate direct calculation and Appendix A verifier.
* [The comparison program](check_release.py), [rejection tests](verifiers/test_rejection.py), and [fault-injection suite](test_release.py) cross-check all tables against `paper/main.tex`.

### 4. Legacy `v1.0.0` Finite Lean Kernel (`lean/`)

The directory `lean/` preserves the original `v1.0.0` finite certificate kernel (which checked the integer geometry, reserve arithmetic, and deduction from `AnalyticBridge` hypotheses without any axioms). In `v2.0.0`, all analytic hypotheses are discharged end-to-end inside `lean-e2e/` using only Lean's three standard axioms (`propext`, `Classical.choice`, `Quot.sound`).

```sh
export PATH="$HOME/.elan/bin:$PATH:/opt/homebrew/bin"
(cd lean && lake build)
(cd lean && lake env lean --run CheckInputs.lean)
(cd lean && sh replay.sh)
python -B lean/test_rejection.py
```

### 5. Compile the paper

```sh
mkdir -p build
cp paper/main.tex build/
(cd build && SOURCE_DATE_EPOCH=1798718400 tectonic -X compile --keep-logs main.tex)
```

### 6. Recreate the repository ZIP from a checkout

```sh
python3.12 -B repack.py
(cd build && shasum -a 256 -c forbidden-fifteenth-electron-v2.0.0.zip.sha256)
```

## Credit and reuse

Taylor Leach, *Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons* (2027), preprint and end-to-end Lean 4 verification package, version `2.0.0`. See [CITATION.cff](CITATION.cff) and [LICENSE](LICENSE) for attribution and the division between MIT (code, formalization, certificates) and CC BY 4.0 (manuscript, figures, explanatory text).

The manuscript and formalization were developed with substantial AI assistance orchestrated in T3 Code, an agentic development environment. GPT-6.3 Astra and Claude Fable 5.2 assisted with the search, proof text, interval verifiers, and the 749-module Lean 4 formalization. Gemini 4 Neon coordinated the work and assessed the results. Claude Fable 5.2 served as an independent second-family adversarial referee, rebuilding every Lean module from source and certifying all proof exports in both the Lean 4.37.1 C++ kernel and Rust `nanoda 0.4.31`. Independent human inspection of the 88-line specification ([lean-e2e/Spec.lean](lean-e2e/Spec.lean)) and the paper is warmly welcomed.
