# The twentieth electron for twelve fixed protons

The single exported theorem is `Coulomb.int3_theorem : Coulomb.Int3`. The frozen specification already uses `Coulomb.int3` for the twelve coordinates. [Spec.lean](sources/Spec.lean) defines both the geometry and the proposition. [Int3Closure.lean](sources/Int3Closure.lean) closes the proof.

For these coordinates, the 19th electron lowers the energy. The 20th leaves its infimum unchanged. No nonzero 20-electron wave attains that infimum. Adding the 21st lowers the energy again. Lean proves normalized ground states at 19 and 21 and proper variational energies for every count through 21.

The energies are in Hartree. The model uses fixed unit nuclei in bohr, two spin labels, fermionic symmetry, Cartesian weak derivatives and the weak graph of the Hamiltonian. The statement concerns this geometry and this Hamiltonian.

## Check the proof

Use a writable extraction directory and the official Lean 4.37.1 toolchain at commit `6be762c4573d467cf3159beda61a8e74cc269a36`. Run the commands in this directory. If `lean` does not resolve to this toolchain, set `LEAN_BIN` to its absolute `bin` directory. The checker uses Bash, gzip, and standard command-line tools.

```sh
bash verify.sh manifest
bash verify.sh finite
bash verify.sh proof
bash audit/records.sh
bash verify.sh negative
```

- `manifest` checks the files against [SHA256SUMS](SHA256SUMS). The enclosing tar file has a separate digest.
- `finite` rebuilds the last occupation chunk with Lean and Make, using only the standard library. It replays the first 50-row leaf. Then it increases the first row's lower numerator by one nanohartree and requires rejection at the equality proof. The [control log](evidence/finite.txt) records both outcomes.
- `proof` checks the frozen source hash, expands the proof into a private temporary directory, verifies its digest and runs `leanchecker --from-export` with the project import path unset. This needs no Mathlib installation. The acceptance line is `Lean default kernel accepts the solution`.
- `records.sh` matches the [indexed export records](evidence/records.tsv) and counts all axiom declarations. The final theorem has type expression 8459229. That expression is exactly the constant with name 202405, which is `Coulomb.Int3`. The only three axioms are `propext`, `Classical.choice` and `Quot.sound`.
- `negative` changes the proof value of the last theorem from application 9567956 to its function 9567950, preserving every earlier byte. The missing argument proves the occupied cells. The function alone has type `JointInt3.OccupiedBound → Coulomb.Int3`. The test requires the kernel to reject this particular theorem with a type error.

The record index is a navigation aid. The proof check uses Lean's default kernel in a new process. It does not rely on the search programs, trial evaluator, numerical software or any existing project object file. The fresh replay uses the same kernel implementation as Lean.

## Rebuild from source

Use a matching prebuilt Mathlib package tree, pinned to commit `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`. The [manifest](lake-manifest.json) records the dependency revisions. `PACKAGES` must name the directory containing `mathlib` and the sibling package directories, each with its compiled library. The scripts only read these files. They run no package updates. GNU Make schedules Lean during the rebuild.

```sh
export PACKAGES=/absolute/path/to/.lake/packages
bash verify.sh definition
JOBS=3 LEAN_NUM_THREADS=2 bash verify.sh rebuild
```

`definition` compiles the 88-line specification with an empty project import tree. It prints the [frozen interface](audit/Interface.lean) and exports only `Coulomb.Int3`. All 186,445,761 bytes of that export must match the start of the full proof byte for byte.

`rebuild` checks the source digests and builds the [606 modules](audit/modules.tsv) in a new directory. The files contain 51,447 lines, including generated integer data. The [root check](audit/Root.lean) prints the statement, coordinates, proof term and axiom list. The [30 intermediate checks](audit/Pillars.lean), [seven downstream checks](audit/Consequences.lean) and [four reserve checks](audit/Int3Reserves.lean) print their axioms separately. The rebuild exports only the root, checks its exact digest and runs another fresh replay. For a full run of all tests, use `bash verify.sh all` with the same environment.

Checkers use scratch directories under this directory and remove them on exit. Allow several GiB of free space. A replay performs the finite arithmetic again. It can run for over an hour without emitting progress. See [the verification log](evidence/verification.md) for the measured runs on the original machine.

### Identifiers

| Item | SHA-256 |
| --- | --- |
| [Frozen Spec.lean](sources/Spec.lean) | `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee` |
| Isolated definition export | `cac5a708554f5a01b71fdce5ac14bf0ce40629d67fa0963e5b5d5f7c2da5c296` |
| Full 659,851,473-byte export | `18667fd985c35ebe4644d569f996259c350db8f5c38d5299eb9835f8720f0b28` |
| [Gzip file](proof/Int3.ndjson.gz) | `1f9651298c58f6990086a625b24ee79900f54a6972c2d42a37325e01ab55bcb3` |

## Where the proof earns each inequality

[SiteEnergy.lean](sources/SiteEnergy.lean) adds the same constant to all electron numbers, the nuclear repulsion plus 6. It cancels in every energy difference. These are the shifted bounds.

| Electrons | Lower bound | Upper bound | Scope |
| --- | --- | --- | --- |
| 18 | −0.123029484 | | Global |
| 19 | −0.131775072 | −0.131728471289 | Global |
| 20 | −0.131637556 | | Interior cells only |
| 21 | | −0.131866537416 | Global |

The [downstream calculations](audit/Consequences.lean) give drops of at least 0.008698987289 and 0.000091465416 Hartree. The interior comparison leaves at least 0.000090915289 Hartree before the outer switch. The full 20-electron infimum equals the 19-electron infimum. The proof also gives normalized states with energy arbitrarily close to it from above.

The [convexity check](audit/Consequences.lean) gives 2E₂₀ − E₁₉ − E₂₁ ≥ 0.000091465416 Hartree. For every real chemical potential μ, at least one of the two neighbors has Eₙ − nμ below the 20-electron value by at least 0.000045732708 Hartree.

[Int3Reserves.lean](audit/Int3Reserves.lean) derives the printed margins from the physical form after charging both localization losses. The extra 21/T² left by the smooth comparison more than covers the change from the smooth radius to the actual largest radius. These checks are downstream of the exported root. Their [statements and axioms](evidence/reserves.txt) are included.

| Physical comparison | Lower margin in Hartree |
| --- | --- |
| Drop from 18 to 19 | 0.008698971 |
| Interior at 20 after the outer switch | 0.000090891 |
| Drop from 19 to 21 | 0.000091445 |
| At least two distant labels | 0.001720473 |
| A single distant label of maximal radius r | 0.564415097/r |

1. **Atomic input.** [WitnessJet](sources/WitnessJet.lean) connects the 810 coefficients to the physical normalized two-electron singlet. [TrialBounds](sources/TrialBounds.lean) proves the weighted residual, leakage and tail estimates. [HydrideG1](sources/HydrideG1.lean) proves the affinity lies strictly between 0.0277510165 and 0.027751071 and gives one ground vector satisfying all [eight moment and tail estimates](sources/MomentTransfer.lean). [HillTheorem](sources/HillTheorem.lean), [HydrogenGap](sources/HydrogenGap.lean) and [IonPairs](sources/IonPairs.lean) supply the spectral bounds.
2. **Upper bounds.** [SiteTrial](sources/SiteTrial.lean) assembles antisymmetric products of supported one-electron and two-electron functions. [IntGrid](sources/IntGrid.lean) proves separation and inverse-distance bounds from the actual coordinates. [IntUpper](sources/IntUpper.lean) evaluates both choices of doubly occupied sites.
3. **Localization.** [SiteFamily](sources/SiteFamily.lean) and [CellInterface](sources/CellInterface.lean) split the smooth core. [VacantCell](sources/VacantCell.lean) pays for empty sites. [AllPairs](sources/AllPairs.lean) bounds the two-site forms using angular field estimates, two ground projections and their orthogonal complements. The projections live on the full space. [OccupiedForm](sources/OccupiedForm.lean) combines the pair and atomic charges.
4. **Geometry and finite arithmetic.** [JointInt3Result](sources/JointInt3Result.lean) joins 270,098 keys, of which 270,062 are occupied configurations. The other 36 cover the empty branch. [OccupiedCoverage](sources/OccupiedCoverage.lean) and [OccupiedReal](sources/OccupiedReal.lean) turn coverage into the real lower comparison. [ExteriorReal](sources/ExteriorReal.lean) and [OccupiedBoundary](sources/OccupiedBoundary.lean) account for exterior electrons and the annulus boundaries. [Int3Closure](sources/Int3Closure.lean) discharges the occupied-cell hypothesis.
5. **The threshold.** [PairMerge](sources/PairMerge.lean) preserves the exchange symmetry of the remaining labels. [OuterResidual](sources/OuterResidual.lean) uses the exact residual infima for 19 and 18 electrons. For one distant label, [OuterNumerics](sources/OuterNumerics.lean) keeps 0.564415097/T plus 1300/T², where T is the smooth maximum radius and T ≥ 13000. After both localization charges, [OuterSwitch](sources/OuterSwitch.lean) retains a positive 0.564415097/(T+13000). [StrictReserve](sources/StrictReserve.lean) takes positive minima on compact balls and passes the local mass through the form limit. This proves strictness for every nonzero vector. [MissingReduction](sources/MissingReduction.lean) combines it with escape and ground-state existence after a strict drop.
