# Quantitative exclusion at both thresholds

This optional check imports both molecular proofs into a single Lean environment. The [joint statement](sources/MolecularResults.lean) is `Coulomb.molecular_results : Coulomb.Int3 ∧ Coulomb.I9`. The two original archives stand on their own. This supplement adds four source files and no assumptions.

For a normalized wave, let P(R) be the probability that **every electron** is within R bohr of the origin. It sums the integrals of the squared wave amplitude over every spin assignment. The [two estimates](sources/MolecularThreshold.lean) hold for all states in the full weak form domain. For normalized states and R ≥ 0 they give the following bounds.

| Fixed nuclei | Electrons | Lower bound on energy above the infimum |
| --- | ---: | --- |
| Twelve protons at `Coulomb.int3` | 20 | 0.564415097 P(R) / (R + 13000.00021) |
| Nine protons at `Coulomb.i9` | 15 | 0.344360554309 P(R) / (R + 22000.00016) |

Every normalized sequence approaching the infimum has P(R) tending to zero at each fixed R. In plain terms, the probability that at least one electron is outside any fixed ball tends to one. This statement does not single out an electron or specify how many leave.

[ThresholdMass](sources/ThresholdMass.lean) sums the local estimates over all spins before passing from smooth states to the form domain. The small offsets in the denominators account for smoothing the largest radius. In each molecule, [ThresholdSequence](sources/ThresholdSequence.lean) proves the existence of one normalized sequence with energy strictly above the infimum, within 1/(j+1) Hartree of it at step j, and vanishing inner mass for every fixed radius.

## Verification

Extract Int3-review.tar, I9-review.tar and Threshold-review.tar in the same parent directory. Verify the external archive digests first. From this directory run the following.

```sh
bash verify.sh manifest
bash verify.sh sources
export PACKAGES=/absolute/path/to/.lake/packages
JOBS=3 LEAN_NUM_THREADS=2 bash verify.sh proof
```

Use Lean 4.37.1 at commit `6be762c4573d467cf3159beda61a8e74cc269a36`, GNU Make and the same prebuilt Mathlib package tree as the molecular archives. If needed, set `LEAN_BIN` to the absolute toolchain bin directory. The commands require no package updates.

The script compares each of the 559 shared sources byte for byte. It then checks the [749 source digests](audit/sources.sha256) and uses an empty object directory for the combined build. It prints and compares [six signatures and their axiom lists](evidence/roots.txt), exports all six together and checks the [proof digest](evidence/proof.sha256). The `proof` mode invokes Lean's own kernel in a fresh process with the project import path unset. The `compare` mode stops after export verification. Scratch files are removed on exit.

The check can run for more than an hour because it repeats both finite calculations. The supplement ships only source, build instructions and evidence. The two primary archives carry the compressed individual proof exports.

## Reproduction evidence

The [independent object comparison](evidence/objects.txt) matched all 749 files, totaling 322,417,728 bytes, against the ordinary build. The combined build printed the same 46 warning headers in 19 shared modules as both individual builds. The four additional modules emitted no warnings. The [export size](evidence/size.txt) is 699,116,709 bytes.

A second build from the two review trees and the four supplemental files used two Make jobs and two Lean threads per job. Compilation, reader checks and export took 3,050.88 seconds. The result reproduced the original combined export digest.

The [fresh kernel](evidence/kernel.txt) accepted all six declarations together in 4,633.28 seconds. Its 699,116,709-byte export had SHA-256 `6d17c7b5d9a52a9f5edd9f4b8c9997159a098f9eec4a431d32942faa96eb08f8`. See the [clean reproduction log](evidence/rebuild.txt) for the separate comparison run. Both checks use the official Lean toolchain. The proof replay uses Lean's default kernel in a new process.
