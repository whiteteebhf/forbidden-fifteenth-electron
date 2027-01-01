# Finite certificates in Lean 4

Lean checks the integer inputs and the final logical deduction for two fixed arrangements of protons. Both results are **conditional on the analytic and interval inputs** from the paper.

Run these commands from this directory with Lean 4.37.1 and Lake. The pinned toolchain has no Mathlib or other package dependencies.

```sh
lake build
lake env lean --run CheckInputs.lean
```

The first command checks the proofs and reports their axiom dependencies. Run `lake clean` first to force a fresh proof check. The second command is a separate read-only comparison against the two JSON ledgers under `../verifiers/arb/data/`. Only that optional comparison needs the sibling directory.

After building, run `sh replay.sh` to export the fourteen named results and their dependencies. This optional test passes the exported proof terms to the six checkers bundled with the tested Lean distribution. These are Lean's default kernel, the paranoid kernel, lean4lean, nanoda, con-leche and con-ron. The script stops on the first error. It removes its temporary export when it exits. All six checkers see the same proof terms.

## What the kernel proves

- [Data.lean](ForbiddenFifteenth/Data.lean) records both lists of integer triples, the geometry parameters, and the signed energy numerators. Site numbering starts at zero. The base electron count is $N-2$.
- [Finite.lean](ForbiddenFifteenth/Finite.lean) proves the distance and radius inequalities at every index. The minimum squared distances are 7,033 at sites 2 and 5 of I9 and 21,329 at sites 1 and 7 of Int3. Each minimum is attained. There are 36 and 66 unordered pairs. The spacing comparisons use tenths of a bohr. Both the site balls and the trial balls are disjoint in each geometry.
- The same file checks the shell and screening fractions, the order of the affinity endpoints with denominator $10^{10}$, and every signed comparison underlying the five reserves below. The inner reserve includes the switch debit. The multiple reserve subtracts the multiple-electron cost from the prior reserve.
- From the supplied ceiling of $SK$, the kernel checks integer inequalities at both endpoints of the enclosure for $SK$. With $a_{\mathrm{o}} = 3/10$ and $b_{\mathrm{o}} = 9/20$, the manuscript's constant satisfies $K = (36 + 481N)\pi^2/72$. Cross multiplication checks the singleton floor, the multiple-electron ceiling and the switch ceiling. The interval verifiers supply the ceiling of $SK$.

| Integer numerator | I9 | Int3 |
| :-- | --: | --: |
| Units per Hartree $S$ | 1,000,000,000,000 | 1,000,000,000 |
| Prior binding | 9,901,791,494 | 8,698,971 |
| Inner comparison after the switch | 27,147,825 | 90,891 |
| Pair binding | 46,891,293 | 91,445 |
| Singleton coefficient | 344,360,554,309 | 564,415,097 |
| Multiple distant electrons | 3,966,675,471 | 1,720,473 |

Divide by $S$ to obtain Hartree. The singleton contribution has the additional factor $1/T$.

## From estimates to the two claims

[Bridge.lean](ForbiddenFifteenth/Bridge.lean) defines `AnalyticBridge`. It uses an abstract ordered scalar type and a family of types with a zero at each electron number. In the paper these are real energies and the fermionic form domains. The map `unit z s` represents $z/s$, and `offset` removes the common shift. The analytic inputs are passed as arguments to each theorem.

1. The adjacent systems obey the upper and lower estimates attached to the ledger. Escape gives $E_N \le E_{N-1}$. A strict drop gives a ground eigenvector by the fixed-nuclei threshold theorem.
2. The form excess at energy $z$ is $q_N[v]-z\lVert v\rVert^2$. A nonnegative form gives a lower bound on the spectral bottom. A vector in the corresponding kernel has zero excess. The kernel predicate includes the operator domain.
3. The localization estimate bounds the excess at $E_{N-1}$ below by the sum of three weighted contributions. The weights are nonnegative and vanish simultaneously only at the zero vector. The singleton weight includes $1/T$ inside the integral.

`AnalyticBridge.formDichotomy` proves nonnegativity and shows that every vector is zero or has strictly positive excess. `AnalyticBridge.strictForm` extracts positivity for nonzero vectors. `AnalyticBridge.conclude` combines the form estimate with escape to prove threshold equality and excludes a nonzero vector in the threshold kernel. It also derives strict binding on both sides. There is no uniform positive lower bound on the singleton weight.

The two public theorems in [ForbiddenFifteenth.lean](ForbiddenFifteenth.lean) are `ForbiddenFifteenth.i9Theorem` and `ForbiddenFifteenth.int3Theorem`. Their result is `MissingBinding` at $N=15$ and $N=20$, respectively. This includes both strict energy comparisons, threshold equality, a pointwise characterization of the kernel as the singleton zero, and existence of nonzero ground eigenvectors at both adjacent counts.

## Scope of the checks

The [build log](build_verify.log) records the clean build and all fourteen `#print axioms` reports. None of the reported theorems depends on any axiom. This answers a question about proof terms. Lean does not prove that the hypotheses of `AnalyticBridge` can be satisfied or construct an instance for the Coulomb Hamiltonian. The construction of the operators, the analytic lemmas, the occupation bounds and the interval calculations remain outside the kernel proof.

[CheckInputs.lean](CheckInputs.lean) is an executable transcription check. It compares the site order, scale, minimum squared distance, switch and tail entries, signed summary and reserves. It checks unique row keys, valid occupations, electron counts, enumeration totals and the six minima before the switch, including the listed minimizing occupations. It compares 10,659 I9 cases and 27 hole rows, then 270,062 Int3 cases and 36 hole rows. The program reads the supplied row energies. The independent interval engines recompute them. No proof imports the executable, its JSON parser or a runtime decision.

## Negative controls

Run `python3.12 -B test_rejection.py` here for optional tests in a temporary copy. The tests require only Python's standard library and the pinned Lean toolchain. They check rejection of bad geometry, a non-strict reserve, and an off-by-one error in the singleton floor. After restoring the original data and rebuilding, they supply a duplicate row, a row below the certified minimum and an altered reserve to the runtime reader. The public sources and ledgers stay unchanged.
