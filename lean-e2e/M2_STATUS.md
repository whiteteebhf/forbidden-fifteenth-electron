# Milestone 2 status

**Milestone 2 is complete. Both molecular statements passed fresh-kernel replay.** The [88-line specification](work/Spec.lean) has SHA-256 `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee`. It already assigns the names `Coulomb.int3` and `Coulomb.i9` to the sites, so the proofs use the suffix `_theorem`.

| Closed theorem | Modules | Lines | First replay | Proof guide |
| --- | ---: | ---: | ---: | --- |
| [Coulomb.int3_theorem](work/Int3Closure.lean) of type `Coulomb.Int3` | 606 | 51,447 | [5,212.30 s](Int3-review/evidence/kernel.txt) | [Twelve protons](Int3-review/REVIEW.md) |
| [Coulomb.i9_theorem](work/I9Closure.lean) of type `Coulomb.I9` | 698 | 48,563 | [1,629.30 s](I9-review/evidence/kernel.txt) | [Nine coplanar protons](I9-review/REVIEW.md) |

In each case the missing electron leaves the energy infimum unchanged, and only the zero wave solves the threshold equation. Lean also proves the strict neighboring drops, normalized ground states on both sides and proper variational energies through the higher neighbor. The [Int3 margins](work/Int3Reserves.lean) and [I9 margins](work/I9Reserves.lean) passed separate replays.

Both roots have only `propext`, `Classical.choice` and `Quot.sound`. Complete exports of each proposition from the isolated specification matched the corresponding proof prefixes byte for byte. Clean rebuilds reproduced every object and both exports. In both geometries the kernel rejected a one-unit change in an occupation calculation and the deletion of the final proof argument. Each replay uses a new process running Lean 4.37.1's own default kernel.

## Review files

- [Int3 archive](Int3-review.tar) and [digest](Int3-review.tar.sha256) passed the extraction and control checks. A third [standalone replay](logs/int3-standalone.log) passed in 4,575.66 s. See the [diagnostic correction](Int3-review.NOTES.md) for the count of 46 compiler warnings in 19 shared modules.
- The [I9 archive](I9-review.tar) and [digest](I9-review.tar.sha256) are ready. The [portable rebuild and repeat replay](I9-review/evidence/verification.md) passed in 2,326.59 s. The fresh extraction passed all 733 file checks, the isolated definition comparison and the numerical control. A third [standalone replay](logs/i9-standalone.log) passed in 1,125.21 s.
- The optional [threshold supplement](Threshold-review.tar) and [digest](Threshold-review.tar.sha256) add four Lean modules. The [joint proof](Threshold-review/REVIEW.md) shows that for any fixed radius, the probability that every electron remains inside tends to zero along any normalized minimizing sequence. The 749-module rebuild reproduced every object and the combined export digest. The [joint replay](Threshold-review/evidence/kernel.txt) passed in 4,633.28 s.

The [combined extraction test](logs/final-archive-set.log) passed all three archive digests and 1,390 manifest entries. Both molecular archives include their own compressed proof. The optional supplement reuses their sources. The [progress log](PROGRESS.md) records the milestones, hashes and times. The [verification plan](GAME-PLAN.md) lists reproduction commands. The package cache was shared read-only. All raw export files were removed.
