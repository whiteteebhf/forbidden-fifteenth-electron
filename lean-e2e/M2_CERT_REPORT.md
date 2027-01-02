# Milestone 2 Final Independent Second-Family Certification

**Referee:** Independent Adversarial Referee (`claude-fable-5-2`, `xhigh`), second model family.
**Author under review:** Astra (`gpt-6.3-astra`), folder `lean_e2e_m2/astra/`.
**Date:** 2027-01-02. **Machine:** White's Mac mini (arm64, 12 cores, 34 GB RAM).
**Toolchain:** Lean 4.37.1 (commit `6be762c4573d467cf3159beda61a8e74cc269a36`), Mathlib commit
`58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`, `lean4export` 3.1.0, `nanoda_bin` 0.4.31.
**Companion file:** `PUBLIC_CLAIMS_CHECKLIST.md` (same folder).

---

## 0. Bottom line

# PUBLICATION-READY GRAND SLAM PASS

All four targets pass all six surfaces. I found **0 BLOCKER** and **0 FATAL** defects.
I found **12 scope notes** for the prose (`W-M2-01` to `W-M2-12`) and 7 minor notes. No
Lean file needs a change. Two phrases need an edit before the announcement:
"8-digit affinity interval" (Lean proves 7 decimal places) and "axiom-free" (the theorems use
the three standard axioms). Two more edits are local: the warning count in the sealed Int3
archive (47, true count 46) and one sentence of the launch kit.

### 0.1 Certification table

| Target | Lean root | Clean rebuild from source | Axioms | Lean 4.37.1 kernel (C++) | nanoda 0.4.31 (Rust) | Negative controls | Statement audit | Verdict |
|---|---|---|---|---|---|---|---|---|
| **I9** (Theorem 1, nine protons, no 15-electron ground state) | `Coulomb.i9_theorem : Coulomb.I9` | 698 of 698 modules, empty object folder. Objects and proof export byte-identical to Astra's. | standard 3 | **accepted**, 1,394.24 s | **accepted**, 445.16 s, 73,426 declarations | 4 export tampers rejected by both checkers. 1 source tamper rejected. 8 false restatements rejected. | matches the paper. Notes W-M2-01, 02, 03 | **PASS** |
| **Int3** (Theorem 2, twelve protons, no 20-electron ground state) | `Coulomb.int3_theorem : Coulomb.Int3` | 606 of 606 modules, empty object folder. Objects and proof export byte-identical to Astra's. | standard 3 | **accepted**, 5,925.16 s | **accepted**, 1,611.67 s, 92,133 declarations | 3 export tampers rejected by both checkers. 1 source tamper rejected. 6 false restatements rejected. | matches the paper. Notes W-M2-01, 02, 03 | **PASS** |
| **Threshold** (joint proof and quantitative escape) | `Coulomb.molecular_results`, `Coulomb.Threshold.i9_bound`, `.int3_bound`, `.i9_escape`, `.int3_escape`, `.both_escape` | 749-module joint environment. 4 supplementary modules compiled from the archive. Export digest equals the archive's `evidence/proof.sha256`. | standard 3 (6 of 6 roots) | **accepted**, 5,432.05 s | **accepted**, 1,566.46 s, 96,582 declarations | 8 false restatements rejected. The 7 that first hit a resource limit were rejected again in a second pass with a plain type mismatch. | clean. Notes W-M2-08, 09, 10 | **PASS** |
| **Hydride.g1** (affinity interval, leakage, 8 moment bounds) | `Coulomb.Hydride.g1` | Part of both clean builds. Same object in both. | standard 3 | **accepted**, 1,267.99 s (own export). Also inside the I9, Int3 and Threshold exports. | **accepted**, 496.43 s, 66,696 declarations | 7 false restatements rejected. The 2 that first hit a resource limit were rejected again in the second pass. | clean. Notes W-M2-05, 06 | **PASS** |

Two further replays support the table:

| Extra export | Content | Lean kernel | nanoda |
|---|---|---|---|
| `M2Cert` (my restatement file) | My 20 theorems, the 8 reserve theorems, and all roots above: 38 roots | **accepted**, 5,293.59 s | **accepted**, 1,764.55 s, 96,691 declarations |
| `Bridge` | `E = inf spectrum`, form domain = antisymmetric H¹, energies well defined, drop gives ground state | **accepted**, 70.33 s | **accepted**, 29.43 s, 52,850 declarations |

"Standard 3" means exactly `[propext, Classical.choice, Quot.sound]`.

### 0.2 What the verdict means

1. **The statements are the right ones.** I wrote my own definitions from Mathlib alone in
   `cert/M2Cert.lean`. Lean proves by `rfl` that each equals the definition in the frozen
   `Spec.lean`. Lean accepts Astra's proofs against my unfolded statements.
2. **The proofs are complete.** No `sorry`, no extra axiom, no `native_decide`, no compiler
   trust. Two separate checkers replayed every step, including every Mathlib lemma used.
3. **The checks can fail.** Every tampered copy was rejected. Every false restatement was
   rejected. So an "accepted" verdict carries information.
4. **The prose must stay inside the Lean statements.** See Section 7 and the checklist.

### 0.3 ELI5

Astra wrote two very long proofs and one short add-on. A proof checker is a small program
that reads a proof one step at a time and stops at the first wrong step. I did four things.
(1) I built everything again from the source text, starting from an empty folder, and got
the same files byte for byte. (2) I gave the complete proofs to two different checkers,
written by different people in different programming languages. Both said yes. (3) I broke
the proofs on purpose in small ways: I moved one proton by one bohr, I changed 15 electrons
to 14, I removed the last proof step. Both checkers said no every time. (4) I wrote the
theorems again in my own words and Lean confirmed that my words and Astra's words say the
same thing.

---

## 1. Scope, isolation and method

**Task.** Final independent certification of Milestone 2: `Coulomb.i9_theorem : Coulomb.I9`,
`Coulomb.int3_theorem : Coulomb.Int3`, and `Threshold-review.tar`. Six surfaces: (1) frozen
`Spec.lean` and my own restatements, (2) forbidden tokens and hygiene, (3) clean rebuild and
two checkers, (4) negative controls, (5) adversarial statement audit, (6) deliverables.

**Isolation, verified at the end of the work.**

| Rule | Evidence |
|---|---|
| `lean_e2e_gate1/astra/` and `lean_e2e_m2/astra/` are read-only | `find ... -newer` my first script: 0 files changed in either tree. |
| All work inside `lean_e2e_m2_cert/fable/` | Every script writes below `$C`. `TMPDIR` is `$C/tmp/`. The only other write is my own memory note under `~/.claude`. |
| No edit of v1.0.0 files, no commit | `git status` shows 4 untracked folders only. `git log -1` is still `b89c0b0`. `git diff` is empty. |
| No second Mathlib cache | `LEAN_PATH` points read-only at `lean_e2e_gate1/astra/smoke/.lake/packages`. No download was made. |
| Free disk above 12 GiB at all times | Start 24 GiB. Lowest observed 15 GiB. End 23 GiB. |

**Method.** I did not run Astra's `verify.sh`. I wrote my own scripts (`scripts/`, 25 files):
my own Makefile generator from the `import` lines, my own export census, my own tamper tool.
I called `lean`, `leanexport`, `leanchecker` and `nanoda_bin` directly. Each replay ran in a
fresh process with no `LEAN_PATH`, so a checker saw only the export file.

The archives are untrusted input. I extracted each into its own folder (`x_i9/`, `x_int3/`,
`x_thr/`), checked for symlinks and path escapes (none), and kept my scripts elsewhere.

---

## 2. Surface 1: frozen `Spec.lean` and my own restatements

### 2.1 `Spec.lean` integrity

| Place | SHA-256 of `Spec.lean` | Result |
|---|---|---|
| Required digest | `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee` | |
| `I9-review.tar`, `sources/Spec.lean` (88 lines) | same | OK |
| `Int3-review.tar`, `sources/Spec.lean` (88 lines) | same | OK |
| `Threshold-review.tar` | **The file is not in this archive.** The archive pins the same digest in `audit/sources.sha256`, line 504. | OK as a pin. Note W-M2-10. |
| Milestone 1 copy that I certified on 2027-01-01 | same | OK |

The statement cannot have moved since Milestone 1.

**Definition export test.** I compiled `Spec.lean` alone in an empty folder, exported only the
definition `Coulomb.I9` (and `Coulomb.Int3`), and compared with the proof export.

| | Isolated definition export | SHA-256 | Result |
|---|---|---|---|
| I9 | 186,439,153 bytes, 3,452,957 lines | `dac7f1abc46c4da6d51a03776b6479c4e11e371e80feebeb158dd7c742fa2a91` | Equal to the first 186,439,153 bytes of the proof export |
| Int3 | 186,445,761 bytes, 3,453,089 lines | `cac5a708554f5a01b71fdce5ac14bf0ce40629d67fa0963e5b5d5f7c2da5c296` | Equal to the first 186,445,761 bytes of the proof export |

So the statement that the checkers replayed is the statement that `Spec.lean` alone produces.
The proof files cannot have changed its meaning. **ELI5:** the question is printed first,
before any proof text, and it is the same print as the question sheet on its own.

### 2.2 My restatement file `cert/M2Cert.lean`

475 lines. SHA-256 `17c0a03421118131ba21a6fee7e33b66882c35446e1f5082ea6360baa1021ada`.
It compiles in 4 s with 0 errors, 0 warnings, 0 `sorry`.

- One limit first: a Lean structure cannot be restated by `rfl`. So the carrier of a state in
  the form domain is still Astra's structure `Coulomb.Dom`. I restated its fields instead:
  three examples confirm that `a.u` is antisymmetric, that `a.d` holds its weak derivatives,
  and that `V u` is in L².
- Namespace `Referee` defines the rest of the physics again from Mathlib only: `R3`, `Pos`, `Spin`, `Orb`,
  `Wave`, `ip` (inner product), `antisymmetric`, `coulomb` (potential), `weakDerivative`,
  `energyForm`, `energy`, `energies`, `Emin`, `eigenvector`, `oneProton`, `nineProtons`,
  `twelveProtons`, `allInside`, `someOutside`, `expectation`, `tailCount`, `clippedMoment`,
  `clippedDipole`.
- 42 `rfl` and term examples prove that each of my definitions equals Astra's: `Coulomb.dot`,
  `Fermi`, `V`, `Weak`, `form`, `q`, `values`, `E`, `level`, `xyz`, `proton`, `i9`, `int3`,
  the fields of `Dom`, `I9 = missing i9 15`, `Int3 = missing int3 20`, `Threshold.inside`,
  `Threshold.innerMass`, `Eigen`, `singlet`, `Residual.expect`, `count`, `limited`, `dipole`,
  `eps`, `bStar`, `J`, and the targets used by the reserves.
- 20 named theorems. Lean accepts each against Astra's proof:

| My theorem | What it says |
|---|---|
| `i9_unfolded`, `int3_unfolded` | The seven clauses of Theorems 1 and 2 with every definition unfolded to my own. |
| `i9_no_ground_state`, `int3_no_ground_state` | No normalized eigenvector at `E 15` (at `E 20`). |
| `i9_not_convex`, `int3_not_convex` | `E 14 + E 16 < 2 E 15`, `E 19 + E 21 < 2 E 20`. |
| `both_unfolded` | `missing int3 20 ∧ missing i9 15`. |
| `g1_unfolded` | The full hydride statement: interval, residual, ground state with 6 fields and 8 bounds. |
| `hydride_energy_interval` | `-0.527751071 < E < -0.5277510165` for H⁻. |
| `i9_bound_unfolded`, `int3_bound_unfolded` | The two Threshold inequalities. |
| `i9_escape_unfolded`, `int3_escape_unfolded`, `both_escape_unfolded` | The escape statements, with `Escaping` unfolded. |
| `inside_add_outside` | My own lemma: mass inside plus mass outside equals `‖u‖²`. |
| `i9_some_electron_leaves`, `int3_some_electron_leaves` | The probability that at least one electron is beyond `R` tends to 1. |
| `i9_inside_probability_bound` | Explicit bound on the probability that all electrons are within `R`. |
| `i9_drop_margins`, `int3_drop_margins` | The two binding margins per molecule, in decimals. |

- 38 `#print axioms` lines. 38 of 38 are exactly `[propext, Classical.choice, Quot.sound]`.
- One early version of my own corollary `i9_inside_probability_bound` did not compile. The
  fault was in my proof script. I fixed my script. No file of Astra's was involved.

The 38 roots were exported (700,966,828 bytes, 10,673,635 lines, SHA-256
`939e4a30661b1ae32af63f4b3b4ed172c9fc03355772ace00faa1818879b538c`, 3 axiom records, 94,347
declaration records) and replayed by both checkers. See Section 4.5.

### 2.3 False restatements are rejected (NC-0)

`cert/M2CertWrong.lean` holds 32 blocks tagged `MUST_FAIL` and 10 blocks tagged `MUST_PASS`.
Each false block changes one thing in a statement that Lean accepts. Each true twin is the
unchanged statement in the same form.

| Group | False blocks | Examples of the one change |
|---|---|---|
| I9 (W01 to W08) | 8 | 14 or 16 electrons in place of 15; one proton moved by one bohr; strict drop weakened; "the 15th electron lowers the energy"; "a 15-electron ground state exists"; drop claimed at 17; eigenvector clause at the wrong energy |
| Hydride (W21 to W27) | 7 | interval end moved in the last digit; strict made non-strict; overlap bound lowered; tail radius 20 in place of 19; tail bound lowered; moment without clipping |
| Margins (W41 to W43) | 3 | margin raised by one unit in the last digit; margin for the wrong pair of electron numbers |
| Int3 (W11 to W16) | 6 | 19 or 21 electrons in place of 20; I9 geometry with the Int3 theorem and the reverse; "the 20th electron lowers the energy"; "a 20-electron ground state exists" |
| Threshold (W31 to W38) | 8 | constant raised in the last digit; offset dropped; event "at least one electron inside"; constants of the other molecule; escape for 14 electrons; escape toward a higher energy |

**Result: 32 of 32 false blocks rejected, 10 of 10 true twins accepted, 0 errors outside the
tagged blocks.** Lean accepted no false restatement.

Honest detail on the 32 rejections: 22 are "Type mismatch", 1 is "Application type
mismatch", and 9 are resource limits (W25 and W26: heartbeat limit; W31 to W36 and W38:
recursion depth). In those 9 cases Lean starts to unfold real-number arithmetic and gives up.
That is a refusal, but not a clear one. So I ran a **second pass**,
`cert/M2CertWrongCrisp.lean` (SHA-256
`ec83bca762231bc47f368a37a35d59f30fee2067be51a5e4c97cf7fb13fc5e75`). It states the same 9
changes with `with_reducible`, which stops the unfolding. Result: **9 of 9 rejected (8 "Type
mismatch", 1 "Application type mismatch"), 7 of 7 true twins accepted, 0 resource-limit
messages.** Logs: `62-cert-build.log`, `61-m2cert-wrong.out`, `65-m2cert-wrong-crisp.log`,
`66-m2cert-wrong-crisp.out`.

---

## 3. Surface 2: forbidden tokens and hygiene

### 3.1 Token scan

My scanner (`scripts/token_scan.py`) reads every `.lean` file in the three archives. It
counts each token in the raw text and again after it removes comments and string literals.

| Archive | `.lean` files scanned | Lines | Bytes |
|---|---|---|---|
| `I9-review.tar` (sources and audit) | 703 | 48,908 | 55,750,359 |
| `Int3-review.tar` (sources and audit) | 611 | 51,758 | 108,425,503 |
| `Threshold-review.tar` (sources and audit) | 5 | 232 | 10,305 |

**Hits in code, all three archives: 0** for each of these tokens:
`sorry`, `admit`, `axiom`, `native_decide`, `ofReduceBool`, `reduceBool`, `trustCompiler`,
`implemented_by`, `extern`, `unsafe`, `partial`, `opaque`, `Float`, `csimp`, `bv_decide`,
`skipKernelTC`, `debug.`, `run_cmd`, `run_elab`, `run_meta`, `#eval`, `elab`, `macro`,
`syntax`, `declare_syntax_cat`, `notation`, `infix`, `prefix`, `postfix`, `initialize`,
`import Lean`, `open Lean`, `Lean.Elab`, `Lean.Meta`, `MetaM`, `TacticM`, `CommandElabM`,
`addDecl`, `simproc`.

Raw-text hits that are not code: `partial` 6 times and `prefix` a few times, all inside
comments ("partial derivatives", "prefix columns").

### 3.2 Other hygiene checks

| Check | Result |
|---|---|
| `set_option` | Only `maxRecDepth`, `maxHeartbeats`, `Elab.async false`, and `exponentiation.threshold 600` (2 uses, I9 only). These change resource limits of the elaborator. They cannot change what the kernel accepts. |
| `attribute` | Only `[local irreducible] Coulomb.dot Coulomb.q`. One `@[instance_reducible] def Dom.core`. `@[simp]` 62 times and `@[fun_prop]` 13 times (I9 tree). |
| Instances | Only on project types (`Dom X n`, `Rate`, `Poly`, `Row`, `Jet`, project measures), plus one `local instance` in `Mollify`. No instance on a Mathlib type that could change a definition. |
| Shadowing of `Spec` names | None. `Ledger.i9`, `Ledger.int3`, `Layout.missing` and a local lemma `ground` live in other namespaces. |
| Kernel evaluation | `decide +kernel`: 3,313 uses in the I9 sources, 12,766 in the Int3 sources, 0 in the Threshold sources. This is evaluation inside the kernel. It adds no axiom. Both checkers repeat it. |
| Invisible or bidirectional characters | None. |
| Em dashes (U+2014) | 0 in all `.lean` files. 0 in Astra's `STATUS.md`, `PROGRESS.md`, `GAME-PLAN.md`, `REVIEW.md` files. |

### 3.3 Environment-level audit (stronger than a text scan)

A text scan can miss a token that is built in an unusual way. So I also looked at the
compiled result.

- **Exports.** Each export holds exactly 3 axiom records: `Classical.choice`, `Quot.sound`,
  `propext`. Every definition record has `safety = safe`. No record is flagged unsafe.
  `sorryAx`, `Lean.ofReduceBool` and `Lean.trustCompiler` are absent. The 2 opaque records are
  Lean core (`String.Internal.append`, `Lean.opaqueId`).
- **Environments.** I counted the declarations that the project modules add
  (`scripts/count_decls.sh`, log `67-decl-counts.log`): **0 axioms** among 18,991 (I9),
  36,302 (Int3) and 40,910 (joint) project declarations.
- In each environment 22 compiler helpers carry a `partial` or `unsafe` flag (18
  `_unsafe_rec`, 4 `ctorIdx._impl`). Lean makes them for executable code of recursive
  functions. They occur 0 times in every export. The kernel forbids a theorem to use them.

### 3.4 The 46 warnings

Both clean builds print **46 warnings in 19 modules, 0 errors**. The text is identical in
the two builds. The four Threshold modules print 0 warnings.

| Linter | Count |
|---|---|
| `unnecessarySeqFocus` | 12 |
| `unusedTactic` | 16 |
| `unusedSimpArgs` | 7 |
| deprecated lemma name | 6 |
| `unreachableTactic` | 2 |
| `unusedSectionVars` | 2 |
| `unusedVariables` | 1 |
| **Total** | **46** |

Modules: ExteriorDebit 2, ExteriorFlags 2, FixedLog 2, Frullani 4, HoleExterior 1, LineSound 7,
NeutralAction 2, OccupiedReal 5, PairTotal 2, RootDistance 1, SiteEnergy 1, SiteGradient 1,
SiteGrid 1, SmoothFamily 1, SpatialEnergy 1, StrictReserve 1, TouchAngle 1, TrialBounds 10,
Truncate 1.

**All 46 are nonblocking.** Each is a style message about a tactic script. None says
`declaration uses 'sorry'`. None changes a proof term. Two corrections to Astra's text:
the sealed Int3 archive says 47 (true count 46, note W-M2-11), and the build flag `-Ewarning`
has no effect (it does not turn warnings into errors).

---

## 4. Surface 3: clean rebuild and dual-checker verification

### 4.1 Archives and manifests

| Archive | Bytes | SHA-256 | Sidecar | Manifest |
|---|---|---|---|---|
| `I9-review.tar` | 171,407,360 | `20ed38ba01c939c494a1699334a10f55ce00f4798308125510818790054b468f` | match | 733 of 733 files OK |
| `Int3-review.tar` | 256,276,480 | `c559711f082115ffc3b184fcf528bc09f97c441c28c0b6183de9504c41a0fc88` | match | 641 of 641 files OK |
| `Threshold-review.tar` | 143,360 | `9b9f383852ee5f942c5f4adecc2f8c4408abeb71be86c11bd98412679864289c` | match | 16 of 16 files OK |

No extra file, no symlink, no path that leaves the folder. The module graphs that I derived
from the `import` lines equal Astra's `build.mk` (698 modules and 1,165 edges, 606 and 1,037,
749 and 1,246).

### 4.2 I9

| Step | Result |
|---|---|
| Clean build | 698 objects from an empty folder, all exit status 0, 718 s (5 jobs). 266,034,512 object bytes. |
| Objects against Astra's | 698 of 698 byte-identical. |
| Root | `Coulomb.i9_theorem : Coulomb.I9`, `I9 := missing i9 15`, coordinates as in `Spec.lean`. Output identical to the archive's `evidence/compiler.txt`. |
| Axioms of the root | `[propext, Classical.choice, Quot.sound]` |
| Axiom reports in the build logs | 1,142 (799 with three axioms, 340 with two, 3 with one). None outside the standard three. |
| Reader files | `Pillars` 45, `Consequences` 7, `I9Reserves` 4 axiom reports. All standard. Output identical to the archive's evidence. |
| Shipped export | 585,326,537 bytes, 9,821,170 lines, SHA-256 `9e4284b7028ce90833b4752c44633597fe82e0f2975b25cfb7d8b2d205b1116b` (gz `72be37530e65296fca98a97d1c865e6a1e9238469de8f074e5072d7bae5e3f41`). Matches the sidecar. |
| My own export from my objects | Byte-identical to the shipped export (162 s). |
| Export census | 71,106 declaration records: 55,453 theorems, 14,540 definitions, 1,104 inductive types, 3 axioms, 4 `quot`, 2 opaque. Last record: `Coulomb.i9_theorem`. |
| **Lean kernel** | **"Lean default kernel accepts the solution"**, 1,394.24 s, 2.85 GB |
| **nanoda** | **"Checked 73426 declarations with no errors"**, 445.16 s (3 threads), 6.39 GB. It printed the statement: `theorem Coulomb.i9_theorem : Coulomb.I9`, `I9 := missing i9 15`, the nine coordinates. |

### 4.3 Int3

| Step | Result |
|---|---|
| Clean build | 606 objects from an empty folder, all exit status 0, 1,864 s (4 jobs). 276,383,416 object bytes. |
| Objects against Astra's | 606 of 606 byte-identical. |
| Root | `Coulomb.int3_theorem : Coulomb.Int3`, `Int3 := missing int3 20`, coordinates as in `Spec.lean`. Output identical to `evidence/compiler.txt`. |
| Axioms of the root | `[propext, Classical.choice, Quot.sound]` |
| Axiom reports in the build logs | 1,012 (658 with three axioms, 352 with two, 2 with one). None outside the standard three. |
| Reader files | `Pillars` 30, `Consequences` 7, `Int3Reserves` 4 axiom reports. All standard. Output identical to the archive's evidence. |
| Shipped export | 659,851,473 bytes, 10,066,991 lines, SHA-256 `18667fd985c35ebe4644d569f996259c350db8f5c38d5299eb9835f8720f0b28` (gz `1f9651298c58f6990086a625b24ee79900f54a6972c2d42a37325e01ab55bcb3`). Matches the sidecar. |
| My own export from my objects | Byte-identical to the shipped export (420 s). |
| Export census | 89,817 declaration records: 74,235 theorems, 14,471 definitions, 1,102 inductive types, 3 axioms, 4 `quot`, 2 opaque. Last record: `Coulomb.int3_theorem`. |
| **Lean kernel** | **"Lean default kernel accepts the solution"**, 5,925.16 s, 3.02 GB |
| **nanoda** | **"Checked 92133 declarations with no errors"**, 1,611.67 s (3 threads), 8.35 GB. It printed `theorem Coulomb.int3_theorem : Coulomb.Int3`, `Int3 := missing int3 20`, the twelve coordinates. |

### 4.4 Threshold (joint)

| Step | Result |
|---|---|
| Pinned sources | 749 of 749 digests in `audit/sources.sha256` match the sources of the two main archives and the 4 new files. |
| Shared modules | 559 modules are in both trees. Sources byte-identical. My two clean builds give byte-identical objects for all 559. |
| Joint object folder | 745 objects from my two clean builds, plus the 4 supplementary modules compiled here from the archive (`MolecularResults`, `ThresholdMass`, `MolecularThreshold`, `ThresholdSequence`: 0 errors, 0 warnings, 10 s in total). 749 objects, 322,417,728 bytes, equal to Astra's count and size. |
| Roots | `audit/Roots.lean` output identical to `evidence/roots.txt`. 6 of 6 axiom lines are the standard three. |
| Export of the 6 roots | 699,116,709 bytes, 10,640,381 lines, SHA-256 `6d17c7b5d9a52a9f5edd9f4b8c9997159a098f9eec4a431d32942faa96eb08f8`. **Equal to the archive's `evidence/proof.sha256`.** (450 s) |
| Export census | 94,238 declaration records: 78,141 theorems, 14,972 definitions, 1,116 inductive types, 3 axioms, 4 `quot`, 2 opaque. Last record: `Coulomb.Threshold.both_escape`. |
| **Lean kernel** | **"Lean default kernel accepts the solution"**, 5,432.05 s, 2.92 GB |
| **nanoda** | **"Checked 96582 declarations with no errors"**, 1,566.46 s (3 threads), 7.13 GB. It printed the six root statements and the definitions `Escaping`, `innerMass`, `inside`. They match the source. |

Limit: the joint folder was composed from my two clean builds. I did not run a third build of
all 749 modules from zero. The composition is sound because the 559 shared objects are
byte-identical and the export digest equals Astra's.

### 4.5 Hydride G1, my restatements, and the bridge theorems

| Export | Roots | Size and SHA-256 | Lean kernel | nanoda |
|---|---|---|---|---|
| `Hydride` | `Coulomb.Hydride.g1`, `Coulomb.Hydride.exact_ground` | 516,028,257 bytes, 8,669,079 lines, `f156e07053720ea4fa3e1abcec92012a7580522f670be55fff4efad0266391ad` | **accepted**, 1,267.99 s, 3.00 GB | **accepted**, 66,696 declarations, 496.43 s (2 threads) |
| `M2Cert` | 38 roots (Section 2.2) | 700,966,828 bytes, 10,673,635 lines, `939e4a30661b1ae32af63f4b3b4ed172c9fc03355772ace00faa1818879b538c` | **accepted**, 5,293.59 s, 3.31 GB | **accepted**, 96,691 declarations, 1,764.55 s (3 threads), 8.74 GB |
| `Bridge` | `energy_eq_inf_spectrum`, `spectral_bottom`, `energy_mem_spectrum`, `spectrum_real`, `dom_iff`, `proper_all`, `drop_ground`, `escape_energy` | 368,302,770 bytes, 6,833,385 lines, `c3707f017f843b0293d8f46781a5e2670a1ed08e94a780458df0350ad1285116` | **accepted**, 70.33 s, 0.77 GB | **accepted**, 52,850 declarations, 29.43 s (2 threads) |

`Coulomb.Hydride.g1` is a dependency of both molecular roots. The census finds it as a
theorem record inside the I9, Int3, Threshold and M2Cert exports. So it was also replayed in
each of those runs. `HydrideG1.olean` is byte-identical in my two clean builds.

The reserve theorems (`I9Reserves.*`, `Int3Reserves.*`) live in audit files downstream of the
roots. They are not in the two shipped exports. I compiled them as modules from byte-identical
copies (output identical to `evidence/reserves.txt`) and put all 8 into the `M2Cert` export.
So both checkers replayed them.

`energy_eq_inf_spectrum` and `spectral_bottom` are not dependencies of the molecular roots:
their names do not occur in the I9 or Int3 export. So I exported them separately. The names
`dom_iff`, `proper_all`, `drop_ground` and `escape_energy` do occur in both molecular exports.
The sources of all of them are byte-identical to the Milestone 1 sources that I certified.

---

## 5. Surface 4: negative controls

A control passes when the checker **rejects** the tampered input.

### 5.1 NC-2, kernel level: one record changed in a copy of the proof export

| Copy (SHA-256 prefix) | The one change | Lean kernel | nanoda |
|---|---|---|---|
| `i9/final` (`0f261178`) | Last record: the root proof `f a` replaced by `f` (final proof step removed) | **REJECTED** at `Coulomb.i9_theorem`: "declaration type mismatch ... has type `JointI9.OccupiedBound → Coulomb.I9` but it is expected to have type `Coulomb.I9`", 1,572.93 s | **REJECTED**, status 101, `assertion failed: self.def_eq(u, v)`, 626.81 s |
| `i9/number` (`962b3988`) | `Coulomb.I9 := missing i9 14` in place of 15 | **REJECTED** at `Coulomb.I9_iff`: declaration type mismatch, 1,597.79 s | **REJECTED**, status 101, same assertion, 831.43 s |
| `i9/literal` (`58ffd87a`) | First proton coordinate literal 93 changed to 94 | **REJECTED** at `Coulomb.i9`: application type mismatch, 130.50 s | **REJECTED** at parse time ("duplicate Expr"), 2.01 s. Not a type check. See `literal2`. |
| `i9/literal2` (`e5181557`) | Same literal changed to 105 (a numeral absent from the export) | **REJECTED** at `Coulomb.i9`: application type mismatch, 134.00 s | **REJECTED**, status 101, `def_eq` assertion, 1,027.00 s |
| `int3/final` (`1bfc011c`) | Final proof step removed | **REJECTED** at `Coulomb.int3_theorem`: "declaration type mismatch ... has type `JointInt3.OccupiedBound → Coulomb.Int3` but it is expected to have type `Coulomb.Int3`", 6,102.45 s | **REJECTED**, status 101, `def_eq` assertion, 957.15 s (4 threads) |
| `int3/number` (`656d0f3f`) | `Coulomb.Int3 := missing int3 16` in place of 20 | **REJECTED** at `Coulomb.Int3_iff`: declaration type mismatch, 5,691.95 s | **REJECTED**, status 101, `def_eq` assertion, 3,352.50 s |
| `int3/literal2` (`0bf8677e`) | Coordinate literal 449 changed to 451 (absent from the export) | **REJECTED** at `Coulomb.int3`: application type mismatch, 230.06 s | **REJECTED**, status 101, `def_eq` assertion, 1,139.13 s |

**Every tampered copy was rejected by both checkers.** Each copy differs from the good export
in one record. The good exports were accepted by the same binaries in the same session.

Five honest notes:

1. nanoda rejects with a Rust panic (exit status 101) and does not name the declaration. The
   Lean kernel names it.
2. The coordinate tampers are refused at the **definition** `Coulomb.i9` (or `Coulomb.int3`).
   The numeral carries a small proof that it is at least 2, and that proof no longer fits.
   So these copies show that the kernel is strict on numerals. They do not show that the
   proof depends on the coordinate. NC-1 below shows that.
3. For Int3 the electron number was changed to 16, because no numeral node for 19 or 21 of the
   right type exists before the definition in the export.
4. An eighth copy, `int3/literal` (449 changed to 450, `07355bc9`), was made and not run.
   `int3/literal2` replaced it, for the reason in row `i9/literal`.
5. The nanoda run on `int3/final` used 4 threads through a hard link named `final4`
   (same bytes, same SHA-256). A slower 2-thread duplicate of that run was stopped. Its
   partial log is kept as `53-nc-int3-final-nanoda.STOPPED-duplicate.txt` and carries no verdict.

### 5.2 NC-1, source level: one coordinate changed in a disposable copy of `Spec.lean`

| Copy | The one change | Build from an empty folder | Result |
|---|---|---|---|
| `negative/src_i9` | `xyz (-93) 0 0` changed to `xyz (-94) 0 0` | 58 modules attempted, 57 compiled, 154 s | **REJECTED** at `YNineGrid.lean:18`: "unsolved goals ⊢ xyz (-93) 0 0 = xyz (-94) 0 0" |
| `negative/src_int3` | `xyz 449 4 (-64)` changed to `xyz 450 4 (-64)` | 58 modules attempted, 57 compiled, 157 s | **REJECTED** at `IntGrid.lean:23`: "unsolved goals ⊢ xyz 449 4 (-64) = xyz 450 4 (-64)" |

The geometry module ties the integer grid of the finite certificate to the sites of
`Spec.lean`. With one proton moved by one bohr it cannot be built, so nothing above it can be
built. **The proofs depend on the exact coordinates.** Only `Spec.lean` differs from the
archive in each copy. The frozen file was not touched.

### 5.3 NC-0, statement level

32 of 32 false restatements rejected, 10 of 10 true twins accepted. Second pass: 9 of 9
rejected with plain type mismatches, 7 of 7 twins accepted. See Section 2.3.

---

## 6. Surface 5: adversarial statement audit

I compared the prose (paper, `README.md`, `LAUNCH_KIT.md`, Astra's `REVIEW.md` files, the task
brief) with the Lean statements. The full table of safe and unsafe wording is in
`PUBLIC_CLAIMS_CHECKLIST.md`.

### 6.1 `Coulomb.I9` and `Coulomb.Int3`

`missing X N` has seven clauses. With every definition unfolded (my `i9_unfolded`):

1. For every `n ≤ N + 1` the set of energies of normalized states in the form domain is
   nonempty and bounded below.
2. `E (N-1) < E (N-2)`.
3. `E N = E (N-1)`.
4. `E (N+1) < E (N-1)`.
5. For every `u`: `u` solves the weak eigenvalue equation at energy `E N` if and only if
   `u = 0`.
6. A normalized ground state exists with `N - 1` electrons.
7. A normalized ground state exists with `N + 1` electrons.

The model: `n` electrons in R³ with spin 1/2, full antisymmetry under joint exchange of spin
and position (`Fermi`), kinetic energy `(1/2) ∫ |∇u|²` with weak derivatives in L², potential
`Σ_{i<j} 1/|x_i - x_j| - Σ_i Σ_a 1/|x_i - X_a|`, fixed nuclei of charge +1, no nuclear
repulsion term. `E X n` is the infimum of the form over normalized states.

Findings:

- The paper's Theorems 1 and 2, the README table, and the README coordinates match the Lean
  statements, including the order of the sites.
- "No ground state" is exact. "Cannot bind" and "forbidden" are looser (W-M2-02).
- The statement is about two fixed geometries and two electron numbers (W-M2-03).
- Fixed nuclei, nonrelativistic (W-M2-01).
- Energies near -0.0923, -0.1022, -0.1023 (shifted totals used inside the proof) are
  consistent with a count of H⁻ ions and pair repulsions. No sign or unit error.

### 6.2 `Coulomb.Hydride.g1`

```
0.0277510165 < -1/2 - E proton 2 ∧ -1/2 - E proton 2 < 0.027751071 ∧
Residual.eps (q psi) Residual.bStar (Residual.J (force Residual.bStar)) < 0.000002 ∧
∃ a : Dom proton 2, Ground a
```

`Ground a` has six fields: `unit` (norm 1), `spin` (singlet), `eigen` (weak eigenvector at
`E proton 2`), `gap` (the form is at least `-1/2` on the orthogonal complement), `leakage`
(`1 - |⟨a, psi⟩|² < 0.000001957395`), `moments` (8 bounds).

Findings:

- **"8-digit affinity interval" is an overclaim (W-M2-05).** The two ends agree in
  `0.0277510`: 7 decimal places. The width is 5.45e-8 Hartree.
- The value is the clamped-nucleus nonrelativistic affinity. It is not the measured one.
- The 8 bounds are 4 tail counts, 2 clipped second moments, 1 clipped fourth moment and
  1 clipped dipole-length bound. All are one-sided. None is an unclipped moment (W-M2-06).
- The residual clause and `leakage` are statements about Astra's 810-term trial function.

### 6.3 The five quantitative margins per molecule

| Margin | I9 | Int3 | Kind |
|---|---|---|---|
| Prior binding, `drops.1` | `E 14 + 9901791494/10^12 ≤ E 13` | `E 19 + 8698971/10^9 ≤ E 18` | About ground energies only. Safe to quote. |
| Next pair, `drops.2` | `E 16 + 46891293/10^12 ≤ E 14` | `E 21 + 91445/10^9 ≤ E 19` | About ground energies only. Safe to quote. |
| `inner` | 27147825/10^12 | 90891/10^9 | Inside the localization scheme. |
| `one` | `0.344360554309 / ‖z i‖` | `0.564415097 / ‖z i‖` | Inside the localization scheme. Vanishes at infinity. |
| `many` | 3966675471/10^12 | 1720473/10^9 | Inside the localization scheme. |

All ten numerators equal the "Certified reserves" table of the README. The meV values there
are right (1.275977, 2.488345, 0.738730, 2.473270). Only the `drops` are free of the proof's
partition of unity (W-M2-07). All are lower bounds: say "at least". The reader file
`Consequences` proves slightly larger drop bounds (0.009902657775 and 0.000047757569 for I9,
0.008698987289 and 0.000091465416 for Int3). Quote the README numbers, which are the weaker
ones.

### 6.4 The Threshold theorems

```
i9_bound (R : ℝ) (a : Dom i9 15) :
  0.344360554309 / (R + 22000.00016) * innerMass a.u R ≤ q a - E i9 14 * (dot a.u a.u).re
i9_escape : (∀ j, dot (v j).u (v j).u = 1) → Tendsto (fun j => q (v j)) atTop (𝓝 (E i9 15)) →
  ∀ R, 0 ≤ R → Tendsto (fun j => innerMass (v j).u R) atTop (𝓝 0)
```

`innerMass u R` is the mass of `u` in the region where **every** electron is within `R` of the
origin. Int3 has the constants `0.564415097` and `13000.00021`, 20 electrons and `E int3 19`.

Findings:

- The statement is variational. It is about minimizing sequences. It is not about time
  evolution (W-M2-08).
- The event is "all electrons inside". Lean proves that its probability tends to 0. My
  corollaries prove that the probability of "at least one electron outside" tends to 1. Lean
  does not say which electron leaves, or how many.
- `both_escape` also proves that minimizing sequences exist, with energies strictly above
  the infimum. So the theorem is not empty.
- The reserve vanishes as `R` grows (W-M2-09). No uniform gap is claimed.
- The archive is a supplement, not a self-contained package (W-M2-10).

---

## 7. Findings

### 7.1 FATAL or BLOCKER

**None.**

### 7.2 Scope notes for the prose. No Lean change is needed.

| Note | Target | Short form | Action |
|---|---|---|---|
| W-M2-01 | I9, Int3 | Fixed point nuclei, nonrelativistic. Not a statement about a real molecule. | Keep the qualifier in every summary. |
| W-M2-02 | I9, Int3 | "No ground state" is proved. "Cannot bind", HVZ and the essential spectrum are not Lean statements. | Use "no ground state". |
| W-M2-03 | I9, Int3 | Two explicit examples at N = 15 and N = 20. Nothing for other N or other geometries. | Say "two explicit examples". |
| W-M2-04 | all | The theorems use 3 standard axioms. "Axiom-free" is wrong for them. | **Edit.** |
| W-M2-05 | Hydride | Interval `0.0277510165 < A < 0.027751071`: 7 decimal places, not 8 digits. Clamped-nucleus value. | **Edit.** |
| W-M2-06 | Hydride | The 8 bounds are tails and clipped moments, one-sided. | Say "eight upper bounds on tails and clipped moments". |
| W-M2-07 | margins | Only the 2 `drops` per molecule are free of the localization scheme. All are lower bounds. | Say "at least". Quote the drops. |
| W-M2-08 | Threshold | Variational statement about minimizing sequences, not dynamics. Event: all electrons inside. | Use the C-10 wording of the checklist. |
| W-M2-09 | Threshold | The constant multiplies `1/(R + 22000.00016)`. No uniform gap. | Do not quote "0.344 Hartree" alone. |
| W-M2-10 | Threshold | The archive ships no `Spec.lean` file and no proof export. It pins digests. | Call it a supplement. |
| W-M2-11 | Int3 archive | Sealed text says 47 warnings. True count 46. `-Ewarning` has no effect. | Quote 46. Reseal only if the tar text must be right. |
| W-M2-12 | launch text | "deduction from explicit analytic hypotheses" describes v1.0.0, not Milestone 2. | **Edit** if the text announces Milestone 2. |

### 7.3 Minor notes

| Note | Finding |
|---|---|
| M-1 | `logs/32-i9-post-build.log` holds one stale line "FAIL definition export is not a prefix". The fault was in my script: macOS `cmp -n` reports end of file on the shorter input. I fixed the script and repeated the test: PASS in `logs/33-i9-spec-prefix.log`. The Int3 run used the fixed script. |
| M-2 | nanoda refused the tamper `93 to 94` at parse time, because the new literal duplicated an existing expression. I added duplicate-free variants (`literal2`). |
| M-3 | Export-level coordinate tampers fail at the definition, not in the proof. The source-level control NC-1 closes this gap. |
| M-4 | The joint Threshold environment was composed, not built a third time from zero (Section 4.4). |
| M-5 | 9 of the 32 first-pass rejections of false restatements are resource limits. The second pass gives plain type mismatches for all 9. |
| M-6 | `Threshold-review.tar` has no export, so there is no shipped file to replay. I produced the export myself. Its digest equals the archive's recorded digest. |
| M-7 | The checker binaries come from Astra's toolchain folder (installed by `elan`). I did not download them again, because of the disk rule. |

---

## 8. Timings

All times are wall-clock seconds on this Mac mini. Up to seven replays ran at the same time,
so the long runs are slower than on an idle machine. For reference, Astra reported 1,629.30 s
(I9) and 4,575.66 to 5,212.30 s (Int3) for the Lean kernel.

| Run | Lean kernel (1 thread) | Peak memory | nanoda | Threads | Peak memory |
|---|---|---|---|---|---|
| I9 proof export | 1,394.24 s | 2.85 GB | 445.16 s | 3 | 6.39 GB |
| Int3 proof export | 5,925.16 s | 3.02 GB | 1,611.67 s | 3 | 8.35 GB |
| Threshold joint export | 5,432.05 s | 2.92 GB | 1,566.46 s | 3 | 7.13 GB |
| Hydride G1 export | 1,267.99 s | 3.00 GB | 496.43 s | 2 | 5.32 GB |
| M2Cert export (38 roots) | 5,293.59 s | 3.31 GB | 1,764.55 s | 3 | 8.74 GB |
| Bridge export | 70.33 s | 0.77 GB | 29.43 s | 2 | 0.71 GB |

| Other step | Time |
|---|---|
| I9 clean build, 698 modules, 5 jobs | 718 s |
| Int3 clean build, 606 modules, 4 jobs | 1,864 s |
| 4 Threshold modules | 10 s |
| `M2Cert.lean` | 4 s |
| Exports: I9 162 s, Int3 420 s, Threshold 450 s, M2Cert 470 s, Bridge 38 s, Hydride 135 s | |
| Isolated `Spec.lean` definition export | 14 s |
| Source-level negative controls | 154 s and 157 s |

---

## 9. Counts and hashes

### 9.1 Counts

| Quantity | I9 | Int3 | Threshold / joint |
|---|---|---|---|
| Files in the manifest | 733 | 641 | 16 |
| Source modules | 698 | 606 | 4 new, 749 joint (559 shared) |
| Source lines | 48,563 | 51,447 | 61,165 joint |
| Source bytes | 55,738,325 | 108,414,487 | 117,111,174 joint |
| `.lean` files with audit files | 703 (48,908 lines) | 611 (51,758 lines) | 5 (232 lines) |
| Import edges | 1,165 | 1,037 | 1,246 |
| Declaration keywords in the sources (`theorem`, `lemma`, `def`, `abbrev`, `structure`, `inductive`, `instance`) | 11,224 (4,514 / 2,618 / 3,900 / 66 / 90 / 8 / 28) | 19,687 (13,904 / 2,134 / 3,478 / 60 / 77 / 8 / 26) | 17 in the 4 new files |
| Project declarations in the compiled environment | 18,991 | 36,302 | 40,910 |
| of these: theorems / definitions / inductive types / constructors / recursors / axioms | 13,730 / 4,939 / 102 / 118 / 102 / **0** | 31,600 / 4,419 / 89 / 105 / 89 / **0** | 35,596 / 4,989 / 103 / 119 / 103 / **0** |
| of these: named by the author (not made by the compiler) | 12,504 | 20,828 | 23,528 |
| Declaration records in the proof export (with all Mathlib dependencies) | 71,106 | 89,817 | 94,238 |
| Declarations checked by nanoda (it also counts constructors and recursors) | 73,426 | 92,133 | 96,582 |
| Axiom records in the export | 3 | 3 | 3 |
| Build warnings / errors | 46 / 0 | 46 / 0 | 0 / 0 (4 new modules) |
| Object bytes | 266,034,512 | 276,383,416 | 322,417,728 |

The environment count is larger than the keyword count because Lean adds helper theorems
(equation lemmas, `decide` certificates, structure projections).

### 9.2 SHA-256

| Object | SHA-256 |
|---|---|
| `I9-review.tar` | `20ed38ba01c939c494a1699334a10f55ce00f4798308125510818790054b468f` |
| `Int3-review.tar` | `c559711f082115ffc3b184fcf528bc09f97c441c28c0b6183de9504c41a0fc88` |
| `Threshold-review.tar` | `9b9f383852ee5f942c5f4adecc2f8c4408abeb71be86c11bd98412679864289c` |
| `Spec.lean` (frozen) | `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee` |
| I9 proof export | `9e4284b7028ce90833b4752c44633597fe82e0f2975b25cfb7d8b2d205b1116b` |
| Int3 proof export | `18667fd985c35ebe4644d569f996259c350db8f5c38d5299eb9835f8720f0b28` |
| Threshold joint export | `6d17c7b5d9a52a9f5edd9f4b8c9997159a098f9eec4a431d32942faa96eb08f8` |
| I9 isolated definition export | `dac7f1abc46c4da6d51a03776b6479c4e11e371e80feebeb158dd7c742fa2a91` |
| Int3 isolated definition export | `cac5a708554f5a01b71fdce5ac14bf0ce40629d67fa0963e5b5d5f7c2da5c296` |
| Hydride export | `f156e07053720ea4fa3e1abcec92012a7580522f670be55fff4efad0266391ad` |
| M2Cert export | `939e4a30661b1ae32af63f4b3b4ed172c9fc03355772ace00faa1818879b538c` |
| M2Cert export, compressed (`exports/M2Cert.ndjson.gz`) | `d40426a6032cb027dd16931d990c941be6d92f79368ab8e8aad267779b0fadc4` |
| Bridge export | `c3707f017f843b0293d8f46781a5e2670a1ed08e94a780458df0350ad1285116` |
| `cert/M2Cert.lean` | `17c0a03421118131ba21a6fee7e33b66882c35446e1f5082ea6360baa1021ada` |
| `cert/M2CertWrong.lean` | `1d910827e84f64784605c467a1d9438e40b6c95c40473bd6ddd86a97079f5885` |
| `cert/M2CertWrongCrisp.lean` | `ec83bca762231bc47f368a37a35d59f30fee2067be51a5e4c97cf7fb13fc5e75` |
| I9 object list (698 objects) | `db428707bf51633db42d7b0eb602480a25d2564acec03da9a9eda0436aba306f` |
| Int3 object list (606 objects) | `31cb90fc6bd407da212eb8adfdddb7346691b6459bbb900e59aac5fc2213d94b` |
| Joint object list (749 objects) | `6d2ad8994bf7905fe6701a5b229a08bf163ddef248d0a35b56ecd87fecff453b` |

---

## 10. Trust base and limits

What a reader must trust after this certification:

1. **The definitions.** `Spec.lean` (88 lines), and for the Threshold theorems the two short
   definitions `Threshold.inside` and `Threshold.innerMass`. For the hydride statement the
   definitions of `Ground`, `hydride_bounds`, `expect`, `count`, `limited`, `dipole`. I read
   them and restated them. A mathematician should read them too. No claim is made here about
   the approval of any named person.
2. **Mathlib's definitions** of L², Lebesgue measure, the Frechet derivative, limits and
   filters. The proofs inside Mathlib are not trusted: each export contains them and both
   checkers replayed them. So the prebuilt Mathlib cache is not part of the trust base of
   the replays.
3. **One of two checkers.** The Lean 4.37.1 kernel or nanoda 0.4.31. They are separate
   programs in different languages. Both accepted.
4. **The exporter** (`leanexport`, lean4export 3.1.0). Its output for the statements was
   compared byte for byte with an export from `Spec.lean` alone. nanoda printed the statements
   that it checked, and they match the source.

Limits of my work:

- I did not review the analytic estimates line by line. That is the kernel's job.
- Two checkers, not three. The bundled `lean4lean` cannot load these objects.
- The checker binaries come from Astra's toolchain folder (M-7).
- The joint environment was composed (M-4).
- Times were taken under load.
- The token scan is textual. The environment-level audit (Section 3.3) covers its blind spot.

---

## 11. Disk, paths and how to repeat

**Free disk at the end (`df -h /`):** `/dev/disk3s1s1   926Gi    13Gi    23Gi    37%   /` (23 GiB free, measured 2027-01-02 02:43 after cleanup). My whole folder uses 1.5 GB.

Every uncompressed `.ndjson` export above 200 MB was deleted after hashing and checking:
the four positive exports (I9, Int3, Threshold, M2Cert), the Hydride and Bridge exports, the two
isolated definition exports, and all eight tampered copies.
I kept one compressed file, `exports/M2Cert.ndjson.gz` (156,841,003 bytes), because it is
my own artifact.

All paths are below `/Users/kitchen/Code/forbidden-fifteenth-electron-lean-e2e/`.

| Path | Content |
|---|---|
| `lean_e2e_m2_cert/fable/M2_CERT_REPORT.md` | This report |
| `lean_e2e_m2_cert/fable/PUBLIC_CLAIMS_CHECKLIST.md` | Safe wording, 12 scope notes, expert questions |
| `lean_e2e_m2_cert/fable/cert/M2Cert.lean` | My restatements: 20 theorems, 42 examples, 38 axiom prints |
| `lean_e2e_m2_cert/fable/cert/M2CertWrong.lean` | 32 false restatements and 10 true twins |
| `lean_e2e_m2_cert/fable/cert/M2CertWrongCrisp.lean` | Second pass: 9 false restatements and 7 true twins |
| `lean_e2e_m2_cert/fable/scripts/` | All my scripts (25 files) |
| `lean_e2e_m2_cert/fable/logs/` | All logs. File numbers follow the order of work. |
| `lean_e2e_m2_cert/fable/x_i9/`, `x_int3/`, `x_thr/` | The three archives, extracted |
| `lean_e2e_m2_cert/fable/b_i9/obj/`, `b_int3/obj/` | My clean builds: 698 and 606 objects |
| `lean_e2e_m2_cert/fable/b_union/obj/`, `b_union/certobj/` | Joint folder (749 objects) and the objects of my cert files |
| `lean_e2e_m2_cert/fable/exports/M2Cert.ndjson.gz` | The 38-root export, compressed |
| `lean_e2e_m2_cert/fable/negative/src_i9/`, `src_int3/` | Source-level controls (sources and logs, no objects) |

Key logs:

| Log | Content |
|---|---|
| `20-i9-leanchecker.log`, `22-i9-nanoda.log` | I9 positive replays |
| `21-int3-leanchecker.log`, `23-int3-nanoda.log` | Int3 positive replays |
| `24-threshold-leanchecker.log`, `25-threshold-nanoda.log` | Threshold positive replays |
| `30-`, `31-` clean builds; `32-`, `33-`, `38-` post-build checks; `34-`, `39-` warnings | Rebuild evidence |
| `35-`, `36-`, `71-`, `72-`, `73-` | Export census |
| `37-union-build.log` | Joint environment and Threshold roots |
| `40-token-scan.log`, `41-token-followup.log`, `67-decl-counts.log` | Hygiene |
| `50-`, `51-`, `54-` tamper records; `52-nc-*`, `53-nc-*` | Kernel-level negative controls |
| `55-nc-source-i9.log`, `55-nc-source-int3.log` | Source-level negative controls |
| `60-`, `61-`, `62-`, `65-`, `66-` | My restatements and the false restatements |
| `63-m2cert-leanchecker.log`, `64-m2cert-nanoda.log` | Replays of my restatements |
| `68-`, `69-`, `70-` | Bridge theorems |
| `74-`, `75-`, `76-` | Hydride G1 alone |

To repeat the main runs (no download, nothing written outside this folder):

```sh
cd /Users/kitchen/Code/forbidden-fifteenth-electron-lean-e2e/lean_e2e_m2_cert/fable
# objects are kept, so the builds can be skipped. To rebuild, move b_i9 and b_int3 away first.
bash scripts/clean_build.sh i9   5 x_i9/I9-review/sources        # about 12 min
bash scripts/clean_build.sh int3 4 x_int3/Int3-review/sources    # about 31 min
bash scripts/union_build.sh                                      # joint folder, roots, export
bash scripts/cert_build.sh                                       # M2Cert, NC-0, export
bash scripts/crisp_build.sh                                      # NC-0 second pass
bash scripts/unpack_export.sh x_i9/I9-review/proof/I9.ndjson.gz \
     x_i9/I9-review/proof/I9.sha256 exports/I9.ndjson
bash scripts/kernel_replay.sh exports/I9.ndjson logs/20-i9-leanchecker.log
bash scripts/nanoda_replay.sh exports/I9.ndjson logs/22-i9-nanoda.log 3 Coulomb.i9_theorem
bash scripts/negative_source.sh i9 "$PWD/x_i9/I9-review" YNineGrid 'xyz (-93) 0 0' 'xyz (-94) 0 0'
```

Delete each `.ndjson` file after its replay. Each is 0.4 to 0.7 GB.
