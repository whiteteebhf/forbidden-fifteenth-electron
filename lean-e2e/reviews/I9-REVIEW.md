# The missing fifteenth electron for nine fixed protons

The exported theorem is `Coulomb.i9_theorem : Coulomb.I9`. The [frozen specification](sources/Spec.lean) uses `Coulomb.i9` for the nine coplanar sites. [I9Closure](sources/I9Closure.lean) proves the proposition at exactly those coordinates.

Adding the 14th electron lowers the energy. At 15 electrons the infimum equals the 14-electron energy, and no nonzero wave attains it. Adding the 16th electron lowers the energy again. The theorem includes normalized ground states at 14 and 16 and well-defined variational energies for every count through 16.

The model uses fixed unit nuclei in bohr and energies in Hartree. Its wave functions have two spin labels per electron, fermionic symmetry and Cartesian weak derivatives. The specification defines an eigenvector through the weak graph of the Hamiltonian. The result concerns this particular geometry and Hamiltonian.

## Check the proof

Use a writable extraction directory and Lean 4.37.1 at commit `6be762c4573d467cf3159beda61a8e74cc269a36`. Run these commands from the extracted I9-review directory. Set `LEAN_BIN` to the absolute toolchain bin directory if the default Lean points elsewhere. The scripts use Bash, gzip and standard command-line tools. The finite test also needs GNU Make.

```sh
bash verify.sh manifest
bash verify.sh finite
bash verify.sh proof
bash audit/records.sh
bash verify.sh negative
```

- `manifest` checks the extracted files against [SHA256SUMS](SHA256SUMS). The tar file comes with a separate digest.
- `finite` uses only Lean's standard library to rebuild the last occupation chunk. It replays a [16-row leaf](sources/JointI9At9600.lean), increases the first row's lower numerator by one picohartree, and requires rejection at the equality proof. The [control log](evidence/finite.txt) records both outcomes.
- `proof` checks the frozen source digest, expands the proof, verifies its digest and invokes `leanchecker --from-export` with the project import path unset. It needs no Mathlib installation. The acceptance line is `Lean default kernel accepts the solution`.
- `records.sh` checks the [25 indexed records](evidence/records.tsv) against the proof stream and counts all axiom declarations. The last theorem has name 386562, which resolves to `Coulomb.i9_theorem`. Its type expression 8457996 is the constant with name 202396, which is `Coulomb.I9`. The only three axioms are `propext`, `Classical.choice` and `Quot.sound`.
- `negative` removes the final argument, preserving every record before the last. It replaces proof expression 9360276 by its function 9360270. That function has type `JointI9.OccupiedBound → Coulomb.I9`. The kernel must reject the altered theorem with a type error.

The record index helps the reader locate important declarations. The kernel checks the entire exported proof in a fresh process. It uses Lean's own kernel implementation. The replay requires no project objects, trial evaluator, certificate generator or numerical library.

## Rebuild from source

Use existing package objects for the [pinned dependencies](lake-manifest.json), including Mathlib at commit `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`. The package directory contains mathlib and its sibling packages, each with its built library. The scripts read these files and run no package updates.

```sh
export PACKAGES=/absolute/path/to/.lake/packages
bash verify.sh definition
JOBS=3 LEAN_NUM_THREADS=2 bash verify.sh rebuild
```

`definition` compiles the 88-line specification with an empty project import path. It prints the [interface](audit/Interface.lean) and exports only `Coulomb.I9`. All 186,439,153 bytes must match the beginning of the complete proof.

`rebuild` checks the source manifest and builds [698 modules](audit/modules.tsv) with GNU Make in a fresh directory. They contain 48,563 lines, including generated integer data. The [root check](audit/Root.lean) prints the type, coordinates, proof term and transitive axioms. The script compares the outputs for [45 intermediate results](audit/Pillars.lean), [seven consequences](audit/Consequences.lean) and [four proofs of the physical margins](audit/I9Reserves.lean) with the supplied reports. It exports the root again, checks its exact digest and runs a fresh replay.

Run `bash verify.sh all` with the same environment for all checks. Allow several GiB of free space. Scratch directories are private to each invocation and removed on exit. The kernel repeats the finite arithmetic and may be silent for a long time. See [verification](evidence/verification.md) for measured times.

| Item | SHA-256 |
| --- | --- |
| [Frozen Spec.lean](sources/Spec.lean) | `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee` |
| Isolated definition export | `dac7f1abc46c4da6d51a03776b6479c4e11e371e80feebeb158dd7c742fa2a91` |
| Full 585,326,537-byte export | `9e4284b7028ce90833b4752c44633597fe82e0f2975b25cfb7d8b2d205b1116b` |
| [Gzip file](proof/I9.ndjson.gz) | `72be37530e65296fca98a97d1c865e6a1e9238469de8f074e5072d7bae5e3f41` |

## Where each bound enters

[SiteEnergy](sources/SiteEnergy.lean) adds the nuclear repulsion plus 9/2 to every electronic energy. This common shift cancels in the energy differences. The table gives the shifted bounds. The 15-electron lower bound applies only to the interior cells. A global lower bound of that size would contradict the threshold equality.

| Electrons | Lower bound | Upper bound | Scope |
| --- | --- | --- | --- |
| 13 | −0.092325779448 | | Global |
| 14 | −0.102246234014 | −0.102228437223 | Global |
| 15 | −0.102200412921 | | Interior cells only |
| 16 | | −0.102293991583 | Global |

The [consequences](audit/Consequences.lean) give energy drops of at least 0.009902657775 and 0.000047757569 Hartree. The interior comparison leaves at least 0.000028024302 Hartree before the outer switch. The 15-electron form is strictly above the threshold on every normalized state, yet there are normalized states arbitrarily close to it.

The same file proves 2E₁₅ − E₁₄ − E₁₆ ≥ 0.000047757569 Hartree. For every real chemical potential μ, at least one neighbor has Eₙ − nμ below the 15-electron value by at least 0.0000238787845 Hartree.

[I9Reserves](audit/I9Reserves.lean) recovers the following margins from the physical comparisons. The one-label bound uses the actual largest electron radius r. The [statements and axioms](evidence/reserves.txt) are downstream of the exported root.

| Comparison | Lower margin in Hartree |
| --- | --- |
| Drop from 13 to 14 | 0.009901791494 |
| Interior at 15 after the outer switch | 0.000027147825 |
| Drop from 14 to 16 | 0.000046891293 |
| At least two distant labels | 0.003966675471 |
| A single distant label at maximal radius r | 0.344360554309/r |

## Proof map

1. **The hydrogen anion.** [WitnessJet](sources/WitnessJet.lean) realizes the 810 coefficients as a normalized two-electron singlet. [TrialBounds](sources/TrialBounds.lean) checks the residual and tails. [HydrideG1](sources/HydrideG1.lean) puts the affinity strictly between 0.0277510165 and 0.027751071. It bounds the leakage by 0.000002 and supplies a single ground vector satisfying [eight moment and tail inequalities](sources/MomentTransfer.lean). [HillTheorem](sources/HillTheorem.lean), [HydrogenGap](sources/HydrogenGap.lean) and [IonPairs](sources/IonPairs.lean) give the spectral comparisons.
2. **Trial upper bounds.** [YNineGrid](sources/YNineGrid.lean) proves separation of at least 83.8 bohr using the coordinates. [YCluster41](sources/YCluster41.lean) uses disjoint supported atomic states. [YNineUpper](sources/YNineUpper.lean) doubles sites 0 through 4 at 14 electrons and sites 2 through 8 at 16 electrons, with zero-based indexing.
3. **Interior localization.** [CellInterface](sources/CellInterface.lean) reduces the form bound to localized cells. [YVacantCell](sources/YVacantCell.lean) handles any vacancy and separates the remaining premise. [YShellForm](sources/YShellForm.lean) and [YShellProject](sources/YShellProject.lean) save a shell charge for the excited two-electron component and control the alternating spin sum at more crowded sites.
4. **Dipole cancellation.** [YHarmonicOrth](sources/YHarmonicOrth.lean) removes the cross term of the linear field and the higher angular part. [YClippedMoments](sources/YClippedMoments.lean) and [YShiftSpectrum](sources/YShiftSpectrum.lean) bound the two parts by moments of the same physical state. The proof sums the signed dipole vectors before taking the norm in [YPlanarTotal](sources/YPlanarTotal.lean). [YCombinedField](sources/YCombinedField.lean) includes the displacement of the spectator charges.
5. **Pairs.** [YRateCorner](sources/YRateCorner.lean) proves the two-site geometry bounds. [YMeanKernel](sources/YMeanKernel.lean) averages opposite displacements in the inverse-square kernel. [YMixedEstimate](sources/YMixedEstimate.lean) integrates the resulting fourth-order bound. [YCoupledField](sources/YCoupledField.lean) obtains a coefficient at most 0.81. [YAllPairs](sources/YAllPairs.lean) pays the cross terms between the ground and excited components. The matching charges cancel in [YOccupiedForm](sources/YOccupiedForm.lean).
6. **Finite coverage.** [JointI9Result](sources/JointI9Result.lean) joins 10,686 keys, including 10,659 occupied cases and 27 vacancy keys. [YOccupiedCoverage](sources/YOccupiedCoverage.lean) connects the integer checks to real lower bounds. [YExteriorReal](sources/YExteriorReal.lean) and [YOccupiedBoundary](sources/YOccupiedBoundary.lean) account for the exterior electrons and annulus boundaries. [I9Closure](sources/I9Closure.lean) proves the occupied-cell premise without hypotheses.
7. **The exact threshold.** [YOuterResidual](sources/YOuterResidual.lean) uses the actual 14-electron or 13-electron residual infimum. At smooth maximum radius T ≥ 11000, [YOuterNumerics](sources/YOuterNumerics.lean) keeps 0.344360554309/T plus 980/T². [YOuterSwitch](sources/YOuterSwitch.lean) and [YOuterConclusion](sources/YOuterConclusion.lean) retain a positive 0.344360554309/(T+22000) after localization. [StrictReserve](sources/StrictReserve.lean) transfers strictness through the form limit using positive minima on compact balls. [MissingReduction](sources/MissingReduction.lean) combines it with the escape upper bound and existence after each strict drop. [YFromCells](sources/YFromCells.lean) assembles the three cell bounds.
