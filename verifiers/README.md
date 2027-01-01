# Replaying the interval certificates

Both suites start from the same 810 integer coefficients and the two lists of proton coordinates. The fitted energy in the witness metadata plays no role. The programs use analytic identities, exact arithmetic and enclosures over whole intervals. No decision depends on an uncertified quadrature estimate or a floating-point sign.

In simple terms, the programs bound the energy for every way the electrons can share the sites. They also check the cost of sending one electron or several far away. The paper explains why those bounds cover every quantum state, including states spread over many sites.

## Run from this directory

Use a writable copy, a POSIX shell and CPython 3.12. These commands install the two pinned dependencies in a local environment.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
(cd arb && shasum -a 256 -c MANIFEST.sha256)
sh arb/run.sh
sh independent/run.sh
python -B test_rejection.py
```

On systems with GNU coreutils, `sha256sum -c MANIFEST.sha256` performs the same integrity check. The runners use `python3` on the active path. Set `PYTHON` to the absolute path of a different environment's interpreter if needed. With the dependencies installed, all computations are local. The shell wrappers turn off Python environment options, user site imports and bytecode writes. Use the wrappers so the original clean-room files receive the correct witness and the full grid settings.

For separate installations, use `arb/requirements.txt` for Arb and `independent/requirements.txt` for the independent programs. The independent suite uses the standard library and mpmath only. Its direct check defaults to eight workers. For example, `PROCS=2 sh independent/run.sh` reduces parallelism without changing the grid. The full run can take several minutes. Use the exit status of the entire wrapper, since the independent runner executes two programs in sequence.

## What gets checked

* **Atomic witness.** `arb/atom_cert.py` uses FLINT integer and rational polynomials and 640-bit Arb enclosures. It verifies the two differential constructions and the integrals of all 55 unordered block pairs. `arb/data/cert_atom.json` contains the exact quotient, the two sets of integral bounds, the moment transfers and the spectral calculation.
* **Geometry and energies.** `arb/bounds.py`, `arb/cert_i9.py` and `arb/cert_int3.py` use 224-bit Arb inputs and exact integer comparisons. `arb/data/cert_I9.json` contains 10,659 occupied-site cases and 27 empty-site bounds. `arb/data/cert_Int3.json` contains 270,062 cases, 36 empty-site bounds and 155 group summaries. The case fields are the excess electron count `k = n - M`, the exterior count, the near flag, the site populations in coordinate order and the lower energy integer. The unit is `10^-12` Hartree for I9 and `10^-9` Hartree for Int3.
* **Hydride count.** `arb/spectrum.py` uses 192-bit Arb and exact rational endpoint tests. It encloses the factored sums over 14,336 bins and checks the original kernels over 1,606,528 ordered bin pairs on a second grid. Both methods include the analytic tails and must pass.
* **Independent arithmetic.** `independent/verify_independent.py` computes the atomic integrals from rational recurrences and enclosed series. It also tests 58 scalar inequalities and reconstructs the molecular bounds using its own 384-bit integer intervals and 256-bit `mpmath.iv`. The two versions must agree on the I9 rows and on the Int3 integer tables used in the enumeration.
* **Independent spectral calculation.** `independent/check_appendix_a.py` uses 256-bit `mpmath.iv` and exact rational endpoint comparisons. It bounds the diagonal triangles separately, checks the original kernels on a second grid and repeats the separated calculation over a wider window. The most refined main grid contains 458,752 bins. This independent check supplies 20 tests.

### Reading the trace bound

The exchange trace in Appendix A has a negative prefactor. To bound it from above, the code first bounds the bracket from below on each bin. For an offset fraction $\vartheta$ between 0 and 1, every inner column lies in its prior interval sum plus $\vartheta$ times its width-weighted range on this bin. The endpoints are affine in $\vartheta$. The function `check_trace_bin` uses the exact midpoint and radius of each Arb ball to form rational endpoints. It checks nonnegativity of the factors and evaluates the lower bound at both ends. The values must both be nonnegative or both be nonpositive.

This sign permits the same adverse endpoint of the outer weight throughout the bin. The mean of the two affine endpoint values gives its exact average. The code checks that the corresponding rational upper bound is at most the upper endpoint of the factored Arb contribution. It reports `spectral_complement.trace_sign_checks` and `trace_on_square_upper`. Only an upper bound on the factored trace is certified or serialized. The bracket in the squared-norm calculation integrates a square and already has a fixed nonnegative sign.

## Reproducibility and failure tests

The Arb verifier stages all three JSON files, checks a JSON round trip and builds a SHA-256 manifest of 12 files. It compares the newly generated manifest with the received copy and checks every existing certificate byte for byte before replacing any file. The final step rechecks all digests on disk. Missing generated files can be rebuilt. If the manifest is absent the program announces a fresh build, which cannot attest agreement with a published manifest. Check the received hashes before running code.

The exact witness SHA-256 is `9caf03a96d23214344f2fa84ba8c614b10e2a94363096c55c065243d648a6dfd`. The independent wrapper checks it before starting. Its results appear in the ignored directory `independent/out/` as `independent_certificate.json`, `i9_rows.csv`, `int3_groups.csv` and `appendix_a_check.json`. The independent JSON records include timing and runtime details. Compare their mathematical entries across machines.

The optional `test_rejection.py` runs twelve negative controls in temporary copies. It tests disabled assertions in the driver and in direct imports of all five calculation modules, a bin whose affine bound changes sign, an understated trace upper endpoint, a damaged witness in each suite, the damaged witness with its Arb digest updated, and a modified reference manifest. It also checks that failed Arb runs leave the certificates and reference manifest intact. These checks test the software. The spectral proof and its scope are in the manuscript.

## Provenance

The Arb suite adapts the Gate 2 construction by GPT-6.3 Astra. Its per-bin check implements the sign criterion from the adversarial audit by Claude Fable 5.2. The two clean-room Python files are byte-for-byte copies of that second family's independent programs. Their original comments and command defaults describe the earlier workspace. The wrapper supplies the public paths and does not import any Arb module.

* `verify_independent.py` has SHA-256 `65dd50a6da94a696a4b135b6b9946f92adeab0e4462b18aee2f563a3a32e5f86`.
* `check_appendix_a.py` has SHA-256 `c127935956c0e5fe98908e150499a6e572ec26c9339cba10414b59e6affd5fb8`.

## Test run

On arm64 macOS with CPython 3.12.13, python-flint 0.9.0, FLINT 3.6.0 and mpmath 1.4.1, both the clean Arb regeneration and the replay matched all 12 manifest entries byte for byte. All twelve negative controls stopped with exit code 1. See the [build report](../BUILD_REPORT.md) for the timings and logs.

The independent suite passed 58 of 58 scalar checks in 104.5 seconds and 20 of 20 spectral checks in 1,306.3 seconds. Its entire shell run took 1,411.25 seconds under concurrent load. The upper bounds on the required norm plus trace were 0.847152 on the finest grid, 0.919347 by direct evaluation and 0.858121 on the wider window. All are rounded upward. Timings vary with machine load and do not affect any comparison.

The Lean project in `../lean/` separately checks the declared integer geometry, reserve comparisons and conditional deduction. The continuum estimates and their application remain mathematical arguments in the paper.
