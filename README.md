# Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons

**Taylor Leach**  
Independent Researcher · [tee@bhfmgmt.com](mailto:tee@bhfmgmt.com)  
December 31, 2026 · Preprint and verification package 1.0.0

[Read the paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Build report](BUILD_REPORT.md) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff)

## In ten seconds

Nine fixed protons bind 14 electrons and 16 electrons, but have no ground state at 15. Twelve fixed protons give a second example at 19, 20 and 21.

One extra electron can escape to infinity. Two extra electrons can rearrange the charge across the sites and lower the energy together. Figure 1 shows the rearrangement. The proof also covers states in which electrons spread across many sites or move arbitrarily far away.

## Statements and scope

Let $E_n=\inf\sigma(H_n)$ for the nonrelativistic Coulomb Hamiltonian on the full antisymmetric spin-$1/2$ space. The protons are fixed, each has charge $+1$, and the electrons move in all of $\mathbb R^3$. Section 1 gives the operator and the energy convention.

| Configuration | First strict drop | Missing count | Next strict drop |
| :-- | :-- | :-- | :-- |
| I9, nine protons | $E_{14}<E_{13}$ | $E_{15}=E_{14}$ | $E_{16}<E_{14}$ |
| Int3, twelve protons | $E_{19}<E_{18}$ | $E_{20}=E_{19}$ | $E_{21}<E_{19}$ |

In each example, $\ker(H_N-E_N)=\{0\}$ at the missing count $N$. Both neighboring counts have normalized ground states. Equality of the infima alone would leave open the possibility of an eigenvector at threshold. Section 12 excludes it by proving strict form positivity on every nonzero vector. The result concerns fixed nuclear positions. It makes no prediction about the mechanical stability of a molecule with moving nuclei.

## Coordinates

The triples are exact integers in bohr. The first line of each list starts at site 0. The order matters for the bit masks in Figure 1 and for occupation strings in the certificates.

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

For I9 the five-, six- and seven-site point-charge minimizers have masks 31, 287 and 508. Mask 252 minimizes the conservative inner lower bound at 15. These optimizations answer different questions. Neither prescribes a 15-electron ground-state density.

## Certified reserves

The table gives exact integer numerators. Divide each column by its scale $S$ for Hartree, with the additional factor $1/T$ in the singleton row. Here $T$ is the largest electronic radius in bohr. The signed, shifted bounds appear in Table 5 of the paper.

| Quantity | I9 | Int3 |
| :-- | --: | --: |
| Units per Hartree $S$ | $10^{12}$ | $10^9$ |
| Prior binding | 9,901,791,494 | 8,698,971 |
| Inner comparison after the switch | 27,147,825 | 90,891 |
| Binding of the next pair | 46,891,293 | 91,445 |
| Coefficient of $1/T$ for one distant electron | 344,360,554,309 | 564,415,097 |
| Several distant electrons | 3,966,675,471 | 1,720,473 |

The pair binding reserves are approximately 1.275977 and 2.488345 meV. The inner comparisons of 0.738730 and 2.473270 meV apply only to the localized inner component. The singleton term tends to zero as $T$ grows, so the argument gives no uniform spectral gap at $N$.

## Reproduce the checks

Start in this directory in a writable copy. Use a POSIX shell. The tested versions are CPython 3.12.13, python-flint 0.9.0 with FLINT 3.6.0, mpmath 1.4.1, Lean 4.37.1 with Lake 5.0.0, and Tectonic 0.17.0. The first installation may download packages, a TeX bundle or a Lean toolchain. The verification programs use local inputs only.

### 1. Check the received files

```sh
shasum -a 256 -c SHA256SUMS
(cd verifiers/arb && shasum -a 256 -c MANIFEST.sha256)
```

On GNU systems use `sha256sum -c` in place of `shasum -a 256 -c`. The root manifest covers the released files except itself and the outer archive with its detached digest. The nested manifest covers the Arb source, input and outputs. If you have the ZIP and detached checksum, verify them before unpacking with `shasum -a 256 -c forbidden-fifteenth-electron-v1.0.0.zip.sha256` in the download directory.

### 2. Replay the interval proofs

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

The first comparison reads the [archived outputs](evidence/independent/). It checks consistency in seconds without rerunning the two suites. For a fresh verification, run both wrappers to completion before using `check_release.py` without a flag. The independent direct calculation defaults to eight workers. `PROCS=2 sh verifiers/independent/run.sh` uses less parallelism with the same grids. The first full independent run took about 24 minutes under concurrent load. An incomplete run cannot establish a pass.

* [Arb](verifiers/arb/) regenerates [the atomic certificate](verifiers/arb/data/cert_atom.json) and the [I9](verifiers/arb/data/cert_I9.json) and [Int3](verifiers/arb/data/cert_Int3.json) ledgers. It checks the supplied bytes before replacing any certificate. The trace bound uses 14,336 exact sign tests.
* [Independent verification](verifiers/independent/) starts from the same [integer witness](verifiers/arb/data/trial.json) and its own coordinates. It runs the scalar and molecular verifier, then the separate Appendix A program. JSON and CSV outputs go to `verifiers/independent/out/`. Runtime fields may vary.
* [The comparison program](check_release.py) checks scalar enclosures, transfers, occupation rows, minima, reserves, numerical tables in the TeX source and the point-charge illustration. [The rejection tests](verifiers/test_rejection.py) challenge the verifiers with deliberately invalid inputs in temporary copies. [Nine additional tests](test_release.py) check that changes to the manuscript, grids and records are detected.

Both suites enclose integrals with identities, explicit remainders or whole-bin bounds. No proof decision relies on an uncertified quadrature estimate, a finite simulation box or an extrapolated basis-set energy. See [the verification guide](verifiers/README.md) for the arithmetic and provenance.

### 3. Check the finite Lean proofs

```sh
export PATH="$HOME/.elan/bin:$PATH:/opt/homebrew/bin"
(cd lean && lake build)
(cd lean && lake env lean --run CheckInputs.lean)
(cd lean && sh replay.sh)
python -B lean/test_rejection.py
```

Only the first command in the Lean directory is needed to build the proofs. The next two compare the JSON data at runtime and replay the exported terms in six checkers. The optional Python test challenges the proofs and runtime reader on temporary copies. Use `lake clean` before `lake build` to force a fresh build.

Lean proves the integer geometry, reserve arithmetic and the deduction from the hypotheses in [AnalyticBridge](lean/ForbiddenFifteenth/Bridge.lean). The continuum argument and the interval evaluations remain external inputs to that deduction. All fourteen reported results are axiom-free. See [the scope statement](lean/README.md) and [the exact build transcript](lean/build_verify.log).

### 4. Compile the paper

```sh
(cd paper && SOURCE_DATE_EPOCH=1798718400 tectonic -X compile --keep-logs main.tex)
```

The source includes both vector figures and the bibliography. The command writes `paper/main.pdf` and `paper/main.log`. To keep the received files untouched, compile in a separate directory as follows.

```sh
mkdir -p build
cp paper/main.tex build/
(cd build && SOURCE_DATE_EPOCH=1798718400 tectonic -X compile --keep-logs main.tex)
```

For an optional PDF audit, install Poppler's `pdffonts` and use the environment from step 2. After the separate build above, run

```sh
python -m pip install -r paper/requirements-qa.txt
python -B paper/check_pdf.py --compare build
```

The comparison tests exact bytes, including the LaTeX log. A different TeX bundle or engine may produce different bytes. Omit `--compare build` to inspect the released PDF and its archived logs alone.

### 5. Recreate the ZIP from a checkout

This optional step uses only Python's standard library. Run it on the original release files, before overwriting any file with a local build. The [packaging script](repack.py) verifies the manifest, archives only the listed files and the manifest, and checks every extracted byte in memory. It leaves the received files unchanged.

```sh
python3.12 -B repack.py
(cd build && shasum -a 256 -c forbidden-fifteenth-electron-v1.0.0.zip.sha256)
```

The ZIP uses a fixed timestamp, file order and permissions. With CPython 3.12.13 and zlib 1.2.12 it reproduces the distributed archive byte for byte. Compression libraries may differ, so compare the file digests in `SHA256SUMS` on other platforms. Obtain the original manifest or detached checksum from a trusted source before running any code.

## Credit and reuse

Taylor Leach, *Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons* (2026), preprint and verification package, version 1.0.0. See [CITATION.cff](CITATION.cff) and [LICENSE](LICENSE) for attribution and the division between MIT and CC BY 4.0.

The manuscript was drafted with substantial AI assistance orchestrated in T3 Code, an agentic development environment. GPT-6.3 Astra and Claude Fable 5.2 assisted with the search, proof text and verification code. Gemini 4 Neon coordinated the work and assessed the results. A second model family audited the analytic argument line by line. The paper describes the scope of these checks. Independent human review is welcome, especially of Appendix A and the localization estimate in Section 12.
