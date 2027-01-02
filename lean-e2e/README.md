# End-to-End Lean 4 Formalization (`v2.0.0`)

**Bottom line:** Every main theorem in the paper (`Theorem 1: I9`, `Theorem 2: Int3`, `Appendix A: Hill 1977`, the certified `H-` atomic witness `Hydride.g1`, and quantitative minimizing-sequence escape at both thresholds) is proved end-to-end in **Lean 4.37.1 + Mathlib** against one frozen **88-line specification** ([Spec.lean](Spec.lean), SHA-256 `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee`).

- **No analytic hypotheses and no custom axioms.** Every theorem depends only on Lean's three standard axioms (`propext`, `Classical.choice`, `Quot.sound`).
- **Zero external numerical trust.** Zero `sorry`, zero `admit`, zero `native_decide`, zero `Float`, zero Python/Arb runtime dependence. Finite certificates are checked inside the kernel (`decide +kernel`).
- **Independently dual-checked.** An independent referee rebuilt all 749 molecular modules (61,165 source lines; 40,910 project declarations) from source byte for byte and replayed every proof in **both** the Lean 4.37.1 C++ kernel and the independent Rust type checker `nanoda 0.4.31`, plus 41 negative sabotage controls (all rejected).

## The Ten-Minute Audit Path

You do not need to read 61,165 lines of Lean to verify what was proved. The proof checkers verify the proof terms; you only need to inspect the definitions:

1. Read the frozen 88-line specification: [Spec.lean](Spec.lean) (Mathlib imports only).
2. Read the companion reader note: [SPEC_READER_NOTE.md](SPEC_READER_NOTE.md) (documents the 6-line operator-spectrum definition in [Resolvent.lean](Resolvent.lean) and three Lean conventions).
3. Inspect the independent referee's unfolded restatements (`42` `rfl` checks against `Spec.lean`): [cert/M2Cert.lean](cert/M2Cert.lean).
4. Read the independent dual-checker certification reports:
   - Molecular Grand Slam (`I9`, `Int3`, `Threshold`, `Hydride.g1`): [M2_CERT_REPORT.md](M2_CERT_REPORT.md)
   - Atomic & 7-Theorem Foundation (`Hill`, `hill_spectrum`, Hydrogen, Sphere Poincare, `proton_plateau`, Rellich, `drop_ground`): [CERT_REPORT.md](CERT_REPORT.md)
   - Scope & wording precision checklist: [PUBLIC_CLAIMS_CHECKLIST.md](PUBLIC_CLAIMS_CHECKLIST.md)

## Sealed Verification Archives (GitHub Release `v2.0.0` & Zenodo)

The full Lean 4 source trees (`117.1 MB` of `.lean` files across 749 molecular modules, plus the 156-module Milestone 1 archive including `HillSpectrum.lean`) and their compressed kernel proof exports are distributed unchanged as four sealed `.tar` archives attached to the **`v2.0.0`** GitHub Release and Zenodo deposit:

| Archive | Size (bytes) | SHA-256 | Proved Targets | Review Guide |
|---|---:|---|---|---|
| `I9-review.tar` | 171,407,360 | `20ed38ba01c939c494a1699334a10f55ce00f4798308125510818790054b468f` | `Coulomb.i9_theorem : Coulomb.I9` (9 protons, $N=15$; 698 modules, 48,563 lines; includes `Hydride.g1`) | [reviews/I9-REVIEW.md](reviews/I9-REVIEW.md) |
| `Int3-review.tar` | 256,276,480 | `c559711f082115ffc3b184fcf528bc09f97c441c28c0b6183de9504c41a0fc88` | `Coulomb.int3_theorem : Coulomb.Int3` (12 protons, $N=20$; 606 modules, 51,447 lines; includes `Hydride.g1`) | [reviews/Int3-REVIEW.md](reviews/Int3-REVIEW.md) |
| `Threshold-review.tar` | 143,360 | `9b9f383852ee5f942c5f4adecc2f8c4408abeb71be86c11bd98412679864289c` | Supplement (4 modules; joins `Int3 ∧ I9` + minimizing-sequence escape `i9_escape`, `int3_escape`, `both_escape` on top of `I9` + `Int3`) | [reviews/Threshold-REVIEW.md](reviews/Threshold-REVIEW.md) |
| `Hill-review.tar` | 73,062,400 | `d25f861d62f7d413e897b667e385198bd8e7164ae649896b91c20abcde67a802` | `Coulomb.hill : Coulomb.Hill` + `Coulomb.hill_spectrum` + 7 foundational 3D theorems (156 modules, 16,460 lines) | [reviews/Hill-REVIEW.md](reviews/Hill-REVIEW.md) |

All four archives are preserved byte for byte without resealing so every digest matches [ARCHIVES.sha256](ARCHIVES.sha256), [CERT_REPORT.md](CERT_REPORT.md), and [M2_CERT_REPORT.md](M2_CERT_REPORT.md).

**Two transparency notes:**
- **Warning count (`Int3-review.tar`):** The final clean builds emit **46 nonblocking style linter warnings in 19 shared modules** (0 errors, 0 `sorry`). The sealed text inside `Int3-review.tar` counted 47 because of a continuation line in one compiler hint; see [Int3-review.NOTES.md](Int3-review.NOTES.md).
- **`HillSpectrum.lean`:** `Coulomb.hill` is inside both the 749-module joint molecular tree and `Hill-review.tar`. The separate spectral-point corollary `Coulomb.hill_spectrum` is packaged in `Hill-review.tar`.

## Dual-Checker Certification Summary

| Target | Lean Root | Clean Source Rebuild | Axioms | Lean 4.37.1 C++ Kernel | Rust `nanoda 0.4.31` |
|---|---|---|---|---|---|
| **Theorem 1 (`I9`, $N=15$)** | `Coulomb.i9_theorem : Coulomb.I9` | 698/698 modules, byte-identical | Standard 3 only | Accepted (`1,394.24 s`) | Accepted (`445.16 s`, 73,426 decls) |
| **Theorem 2 (`Int3`, $N=20$)** | `Coulomb.int3_theorem : Coulomb.Int3` | 606/606 modules, byte-identical | Standard 3 only | Accepted (`5,925.16 s`) | Accepted (`1,611.67 s`, 92,133 decls) |
| **Joint + Escape (`Threshold`)** | `molecular_results`, `i9_escape`, `int3_escape`, `both_escape` | 749/749 joint modules, digest match | Standard 3 only | Accepted (`5,432.05 s`) | Accepted (`1,566.46 s`, 96,582 decls) |
| **Hydride Atomic Core** | `Coulomb.Hydride.g1` | Byte-identical across both builds | Standard 3 only | Accepted (`1,267.99 s`) | Accepted (`496.43 s`, 66,696 decls) |
| **Hill 1977 (`H-`) + 7 Foundations** | `Coulomb.hill`, `hill_spectrum`, 32 roots | 156/156 modules, 0 warnings | Standard 3 only | Accepted (`86.54 s`) | Accepted (`18.31 s`, 60,299 decls) |
| **Referee Unfolded Restatements** | `cert/M2Cert.lean` (20 theorems, 42 `rfl`) | Clean referee build | Standard 3 only | Accepted (`5,293.59 s`) | Accepted (`1,764.55 s`) |
| **Spectrum & Domain Bridge** | `energy_eq_inf_spectrum`, `dom_iff` | Clean referee export | Standard 3 only | Accepted (`70.33 s`) | Accepted (`29.43 s`) |

## Quick Replay Commands (No Mathlib Needed for Export Replay)

After downloading the release archives into one directory:

```sh
# 1. Verify exact SHA-256 digests against ARCHIVES.sha256
shasum -a 256 -c ARCHIVES.sha256

# 2. Replay the I9 proof directly in Lean 4.37.1's fresh kernel (no Mathlib install required)
tar -xf I9-review.tar
(cd I9-review && bash verify.sh manifest && bash verify.sh proof && bash audit/records.sh && bash verify.sh negative)

# 3. Replay the Int3 proof directly in Lean 4.37.1's fresh kernel
tar -xf Int3-review.tar
(cd Int3-review && bash verify.sh manifest && bash verify.sh proof && bash audit/records.sh && bash verify.sh negative)
```

For full from-source rebuilds against pinned Mathlib (`v4.37.1`, commit `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`), including `Threshold-review.tar` and `Hill-review.tar`, follow the commands in each archive's `REVIEW.md` (mirrored under [reviews/](reviews/)).
