# Milestone 1 Final Independent Fresh-Kernel Certification

Referee: Fable (`claude-fable-5-2`, `xhigh`), independent adversarial referee.
Date: 2027-01-01. Start 16:23:03 CST.
Machine: White's Mac mini (12 cores, 32 GiB, Darwin 27.2.0).
Work folder: `/Users/kitchen/Code/forbidden-fifteenth-electron-lean-e2e/lean_e2e_m1_cert/fable/`

## 0. Bottom line

**Milestone 1 is PASS and publication-ready.** `Coulomb.hill : Coulomb.Hill` and
`Coulomb.hill_spectrum` are proved with no hypotheses. I rebuilt them from source in an empty
object folder. The Lean kernel accepted them in fresh processes. A second, independent checker
written in Rust (`nanoda_bin 0.4.31`) accepted them also. All seven foundational theorems pass
the same tests. I found **0 FATAL, 0 BLOCKER** defects. I found 7 scope notes for the prose
(Section 8). No Lean file needs a change.

### 0.1 Certification table

| # | Theorem | Main Lean root | Fresh build | Axioms | Lean kernel (fresh) | nanoda (independent) | Statement audit | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | Hydrogen: `E = -1/2` Ha, two normalized 1s spin states, gap of at least 3/8 Ha | `Coulomb.One.hydrogen`, `.eigen`, `.level_iff`, `.gap` | OK | standard 3 | accepted | accepted | clean, note W-1 | **PASS** |
| 2 | Sphere Poincare inequality on S², constant 2 | `SphereGap.sphere_gap` | OK | standard 3 | accepted | accepted | clean, note W-5 | **PASS** |
| 3a | Hill 1977 for H⁻ | `Coulomb.hill : Coulomb.Hill` | OK (two builds) | standard 3 | accepted (3 runs) | accepted | clean, note W-4 | **PASS** |
| 3b | Spectrum below -1/2 Ha is one point | `Coulomb.hill_spectrum` | OK | standard 3 | accepted | accepted | clean | **PASS** (IMP-1 closed) |
| 4 | Proton plateau, `E_n = E_2` for `n ≥ 2` | `Coulomb.proton_plateau` | OK | standard 3 | accepted | accepted | clean, note W-2 | **PASS** |
| 5 | n-electron local compactness | `Coulomb.Local.rellich` | OK | standard 3 | accepted | accepted | clean, note W-6 | **PASS** |
| 6 | Ground state after a strict drop, and `E_{n+1} ≤ E_n` | `Coulomb.drop_ground`, `Coulomb.escape_energy` | OK | standard 3 | accepted | accepted | clean, note W-3 | **PASS** |
| 7 | Exact smooth IMS identity | `Coulomb.Slice.Window.ims` | OK | standard 3 | accepted | accepted | clean, note W-7 | **PASS** |

"Standard 3" means exactly `[propext, Classical.choice, Quot.sound]`.

### 0.2 Overall verdict

| Item | Result |
|---|---|
| **Milestone 1 Publication-Ready Verdict** | **PASS** |
| `Spec.lean` hash | unchanged: `1c4572af...dbcee`, 88 lines |
| IMP-1 (`hill_spectrum` had no replay) | **CLOSED** by fresh build, axiom print, kernel replay and nanoda |
| IMP-2 (spectrum defined outside `Spec.lean`) | **CLOSED by reader note.** Exact wording in Section 7.1 |
| IMP-3 (no two-sided hydrogen anchor) | **CLOSED.** `Coulomb.One.hydrogen : E proton 1 = -1/2` |
| IMP-4 (three silent Lean conventions) | **CLOSED by reader note.** Exact wording in Section 7.2 |
| Negative controls | 3 of 3 rejected (Section 5) |
| Forbidden tokens in the 156 modules | 0 (Section 6) |
| Milestone 2 (`I9`, `Int3`) | Still open. Not part of this verdict. |

Conditions for publication. All three are documentation, not mathematics:

1. Ship the reader note (`SPEC_READER_NOTE.md`, Notes A, B and C) with the package.
2. Use the exact claim wording of Section 8 in the prose.
3. State the trust base as in Section 10.

### 0.3 ELI5

Astra wrote a long proof. A proof checker (the Lean kernel) reads every step and says yes or
no. I did not trust Astra's copy of the answer. I took the source text, built the proof again
in an empty folder, and gave it to the checker myself. The checker said yes. Then I gave the
same proof to a different checker, written by other people in another language. It said yes
too. Then I broke things on purpose in three ways. Lean said no each time. For the broken
proof file, both checkers said no. So the checkers are really reading the proof. Last, I read
the seven theorem statements word by word to make sure each one says what the paper will claim.

---

## 1. Scope, isolation and method

| Rule | What I did |
|---|---|
| `lean_e2e_gate1/astra/` is frozen and read-only | I wrote nothing there. I ran no `lake` there. `find -newermt 16:23` shows 0 changed files. `shasum -c GATE_FILES.sha256` gives 859 of 859 OK. Both checks were repeated at 17:30 after the last replay, with the same result (`logs/92-closing-gate-files-check.log`). |
| Do not touch `lean_e2e_m2/` | I did not read, list or touch it. One disclosure: at 17:30 the process table showed a `leanchecker` job (started 17:16:19) whose working folder is under `lean_e2e_m2/astra/`. It is not mine. I left it alone. It shared the CPU with my last replay. |
| Write only in `lean_e2e_m1_cert/fable/` | All output is there. |
| No duplicate Mathlib cache | No download. I read Astra's precompiled packages at `lean_e2e_gate1/astra/smoke/.lake/packages` through `LEAN_PATH` and one symlink. |
| No `v1.0.0` edits, no commits | Git HEAD is still `b89c0b0`. No tracked file changed. |
| Delete temporary files over 200 MB | Done. Three exports (436 MB, 449 MB, 436 MB) were hashed, checked and deleted. The largest file I leave is 74 MB. |

Toolchain. I called the binaries in
`lean_e2e_gate1/astra/.local/elan/toolchains/leanprover--lean4---v4.37.1/bin` directly. I did
not use the `elan` proxy or `lake`. So nothing could write into Astra's tree.

| Tool | Identity |
|---|---|
| Lean | 4.37.1, commit `6be762c4573d467cf3159beda61a8e74cc269a36` |
| Mathlib | commit `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf` |
| `lean` | sha256 `c7da4c1b7adf0834e19aff92bf06da80172405a93f54964b4abbe820366a96de` |
| `leanexport` (lean4export 3.1.0) | sha256 `748692e11022c0d73fc0d206631b47520efae6de8cd883c4f4f3ce86b592cd17` |
| `leanchecker` | sha256 `126e8d474af2ce45618018dbdac36cfe1bbd6cb40727a816c48650ad547ccd00` |
| `leanchecker-paranoid` | sha256 `7a75f5cddf10542e453209c9b8b87fba4d022a86d275352ea81dae8a06da76f8` |
| `nanoda_bin` 0.4.31 | sha256 `cd46b91a3273d56e0c65e447e672a97f3fd9568c117ff6606d5602f1f14eaf91` |
| `lean4lean` | sha256 `5d9522abac7f701e7b5324c96b0be5b0091d5d557b558d2a023d950688eccdea`. **Not usable**, see M-1. |

The machine was under load from the Milestone 2 sprint (load average 11 to 16). All times below
are wall-clock under that load.

---

## 2. Check 1: reports and `Spec.lean`

| Item | Result |
|---|---|
| `REPORT.md` and `REVIEW.md` | Read in full. |
| `Spec.lean` sha256 | `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee`. **Equal to the audited hash.** |
| `Spec.lean` length | 88 lines |
| Same file in the tar | Same hash |
| Claims in `REPORT.md` that I reproduced | 156 modules and 16,460 lines. Export of 435,941,019 bytes with 7,699,595 expression records, 11,192 definitions, 45,131 theorems. Export hash `823de853...ff62d6`. Definition prefix of 186,371,306 bytes. Archive manifest of 183 files. Kernel time near 85 s. |

Every claim that I re-checked is true. I did not re-check every sentence of the two files.
One phrase in `REPORT.md` is loose (W-1). One sentence in `REVIEW.md` can now be made
stronger (M-5).

---

## 3. Check 2: fresh-kernel replay of `Hill-review.tar`

### 3.1 The archive

| Item | Value |
|---|---|
| File | `lean_e2e_gate1/astra/smoke/out/Hill-review.tar` |
| Size | 73,062,400 bytes, 184 entries |
| sha256 | `d25f861d62f7d413e897b667e385198bd8e7164ae649896b91c20abcde67a802` |
| Path safety | No absolute path, no `..`, no link |
| Unpacked to | `lean_e2e_m1_cert/fable/replay_tar/Hill-review/` in 0.08 s |
| `CONTENTS.sha256` | 183 of 183 OK |
| Lean sources | 156 files. All 156 are byte-identical to the frozen `smoke/` tree. |

### 3.2 Run A: the archive's own two scripts, not modified

Setup without download: `.local/elan` is a symlink to the toolchain folder and
`smoke/.lake/packages` is a symlink to Astra's package folder. No project object existed.

| Script | Result | Wall time | Kernel time | Detail |
|---|---|---|---|---|
| `definition-recheck.sh --compressed` | rc 0 | 98 s | 84.97 s | `Spec.lean` compiled alone. Its export of `Coulomb.Hill` (186,371,306 bytes, sha256 `e31143a4...c8db`) is the exact first part of the proof export. "Lean default kernel accepts the solution." Peak memory 799 MB. |
| `rebuild-hill.sh` | rc 0, "PASS" | 338 s | 81.79 s | 105 modules compiled from source. Printed `Coulomb.hill : Coulomb.Hill`. Axioms: standard 3. Export hash OK. Kernel accepted. |

### 3.3 Run B: my own build, my own scripts

I copied the 156 sources to `replay/src/` and compiled all of them into the empty folder
`replay/obj/` with my own Makefile (`lean -Ewarning -R . -o`). `-Ewarning` turns every warning
into an error, so a hidden `sorry` cannot pass.

| Step | Result | Wall time |
|---|---|---|
| Compile 156 modules, 4 jobs | rc 0, 156 of 156, no warning | 160 s (sum over modules 340 s) |
| In-source `#print axioms` lines | 296 in total. 294 give the standard 3. 2 give no axiom (`RadialCheck.result`, `RadialCheck.bounds`). | |
| Export `Coulomb.hill` with all dependencies | 435,941,019 bytes | 18 s |
| sha256 of my export | `823de853a913272691b06e56eb9529f7fa9a98e256bf6b380de98fd655ff62d6`. **Equal to Astra's hash.** | |
| My census of the export | 45,131 theorems, 11,192 definitions, 1,029 inductive records, 2 opaque, 4 quotient records, 3 axioms | 18 s |
| Axiom declarations in the export | `Classical.choice`, `Quot.sound`, `propext`. No other. | |
| The 2 opaque constants | `String.Internal.append`, `Lean.opaqueId`. Both are Lean core with kernel-checked values. Neither is an axiom. | |
| **Lean default kernel, fresh process** | **"Lean default kernel accepts the solution"** | **82.45 s**, 801 MB |
| **nanoda 0.4.31, 4 threads** | **"Checked 59520 declarations with no typechecker errors"** | **17.92 s**, 1.67 GB |

### 3.4 Which checkers were available

| Checker | Kind | Status |
|---|---|---|
| `leanchecker --from-export` | Lean's own C++ kernel, fresh process, reads only the export | Used. Accepted. |
| `leanchecker-paranoid --from-export` | Bundled variant of the same | Used on the 32-root export. Accepted in 106.94 s. |
| `nanoda_bin` 0.4.31 | **Independent implementation in Rust** | Used. Accepted. It also rejected the broken export (Section 5). |
| `lean4lean` | Independent implementation in Lean | **Not usable.** See M-1. |

The nanoda result is new evidence. `REVIEW.md` says the procedure "is not an independent
implementation of type theory". With nanoda, it now is.

---

## 4. Check 3: the seven theorems

### 4.0 Method for every theorem

1. **Read** the Lean statement and every definition it uses.
2. **Restate** it in my own file `replay/cert/Cert.lean`, with helper definitions unfolded by
   hand. Lean accepts `example : T := c` only if the type of `c` equals `T` by definition.
   All 34 restatements compiled (rc 0, 2 s). Three false restatements failed, as they must
   (Section 5, NC-0).
3. **Print axioms** for 32 roots. All 32 give the standard 3.
4. **Export** the 32 roots with all dependencies: 449,365,217 bytes, sha256
   `42d7ab3ac3127a3cf73cee08bdd9fdeb5ad5d6b3b6be31ac9b96e7de9ffecc08`. Census: 45,775 theorems,
   11,315 definitions, 1,033 inductive records, 3 axioms. All 32 roots are present as theorems.
5. **Replay** the export in fresh processes:

| Checker | Result | Time |
|---|---|---|
| `leanchecker` | "Lean default kernel accepts the solution" | 86.54 s |
| `leanchecker-paranoid` | "Lean default kernel accepts the solution" | 106.94 s |
| `nanoda_bin` | "Checked 60299 declarations with no typechecker errors" | 18.31 s |

nanoda also printed the statements it checked (`logs/45-nanoda-pp-cert.log`). They match the
Lean source, and its axiom list is the standard 3.

The 32 roots are the seven theorems plus the anchors `gap_inverse`, `gap_spectrum`,
`energy_eq_inf_spectrum`, `spectral_bottom`, `spectrum_real`, `H.adjoint_iff`,
`H.single_valued`, `proper_all`, `dom_iff`, `domain_closure`, `Dom.complete`,
`Dom.form_core`, `hill_iff_overlap`, `Polar.area`, `Local.local_mass`, `I9_iff`, `Int3_iff`.
The list is in `logs/32-cert-roots.txt`.

### 4.1 Theorem 1: hydrogen (IMP-3)

```lean
theorem Coulomb.One.hydrogen : E proton 1 = -1/2
theorem Coulomb.One.eigen (b : Spin 1) : level proton (-1/2) (slot b orbital)
lemma   Coulomb.One.norm_state (b : Spin 1) : dot (state b).u (state b).u = 1
theorem Coulomb.One.level_iff (v : Wave 1) :
    level proton (-1/2) v ↔ ∃ c : Spin 1 → ℂ, ∀ s, v s = c s • orbital
theorem Coulomb.One.gap (a : Dom proton 1) :
    -1/8 * (dot a.u a.u).re - 3/8 * score a.u ≤ q a      -- score w = ∑ s, ‖⟪orbital, w s⟫‖²
theorem Coulomb.One.gap_perp (a : Dom proton 1) (h : ∀ s, inner ℂ orbital (a.u s) = 0) :
    -1/8 * (dot a.u a.u).re ≤ q a
```

| Attack | Result |
|---|---|
| Is `E` a junk infimum? | No. A junk `sInf` is 0 in Lean. The theorem says the value is -1/2. So the statement itself excludes the trap. |
| Is `orbital` the real 1s function? | Yes. `One.repr`: it equals `π^(-1/2) exp(-‖x‖)` almost everywhere. I restated this with the formula written out. |
| Normalized? | Yes. `norm_state`, and `(state b).u = slot b orbital` holds by `rfl`. |
| Both spins? | Yes. `b : Spin 1` ranges over up and down. `level_iff` says the whole eigenspace at -1/2 is the span of the two spin copies. Its dimension is exactly 2. |
| Same domain as the other theorems? | Yes. Same `Dom`, `E`, `level` from `Spec.lean` with `n = 1`. |
| The gap | **Note W-1.** Lean proves the form is at least -1/8 on the complement of the 1s space. So the gap is **at least** 3/8 Ha. Lean builds no eigenfunction at -1/8. "Exactly 3/8" is a textbook fact that is not in Lean. |

**IMP-3 is closed.** The kinetic constant, the sign and the measure are now pinned from both
sides by one line.

### 4.2 Theorem 2: sphere Poincare inequality

```lean
theorem SphereGap.sphere_gap (hf : ContDiff ℝ 1 f) (hm : (∫ a : S, f a.val ∂law) = 0) :
    2*(∫ a : S, f a.val^2 ∂law) ≤ ∫ a : S, tangent f a.val ∂law
```

Here `f : R3 → ℝ`, `S = sphere 0 1`, `law = (4π)⁻¹ • volume.toSphere` and
`tangent f a = |∇f(a)|² - (a·∇f(a))²`.

| Attack | Result |
|---|---|
| Is `law` the normalized surface measure? | Yes. `Polar.area`: total area is `4π`. `law` is a probability measure. |
| Is `tangent` the squared tangential gradient? | Yes, at unit `a`. I restated it with the sum written out. |
| Can a non-integrable right side help? | No. A junk integral is 0, and `2 ∫ f² ≤ 0` would be a stronger claim, not a free one. Also every integrand is continuous on a compact set. |
| Domain | **Note W-5.** Real C¹ functions on all of R³, restricted to the sphere. The extension to H¹(S²) is not in Lean. |
| "Sharp" | **Note W-5.** Lean proves the inequality with constant 2. Lean does not prove that 2 is the best constant. |

### 4.3 Theorem 3: Hill 1977 and the spectral form (IMP-1)

```lean
theorem Coulomb.hill : Hill
theorem Coulomb.hill_spectrum :
    {z : ℂ | z ∈ operatorSpectrum proton 2 ∧ z.re < -1/2} = {(E proton 2 : ℂ)}
```

`Hill` is `Spec.lean` lines 64 to 69. I audited it before with 0 blockers. The kernel printed
the same text again today. The spectrum definitions are quoted in Section 7.1.

| Attack on `hill_spectrum` | Result |
|---|---|
| Is `operatorSpectrum` the real spectrum? | Yes. `boundedInverse` is: for every antisymmetric `f`, exactly one `u` with `(H - z) u = f`, and `‖u‖ ≤ C ‖f‖`. This is the textbook resolvent set. I restated the theorem with both definitions unfolded by hand. |
| Is it a fake operator? | No. `H.adjoint_iff` proves the graph equals its own adjoint. `H.single_valued`, `domain_closure`, `Dom.complete` close the other gaps. All are in the replayed export. |
| Wrong Hilbert space? | No. `f` ranges over `Fermi f` only. If `f` ranged over all of L², every `z` would be in the spectrum and the theorem would be false, not cheap. |
| Can the set be empty? | No. The equality says `E proton 2` is in the spectrum and below -1/2. |
| Non-real `z`? | Covered. `spectrum_real`. |
| Wrong norm in the bound? | No. `‖vec u‖² = (dot u u).re` (`vec_norm`). |
| Does it include non-eigenvalue spectrum? | Yes. That is the point of this theorem. `Hill` alone excludes other eigenvalues and gives a form bound. `hill_spectrum` excludes every other spectral point. |
| Multiplicity | Not in `hill_spectrum`. It is in `Hill`: every eigenvector below -1/2 is a multiple of one singlet. Quote both together. |
| Scope | **Note W-4.** "Below -1/2" is strict. Nothing is said at or above -1/2. |

**IMP-1 is closed.** Evidence for `hill_spectrum`, `gap_inverse` and `gap_spectrum`: fresh
build, axioms are the standard 3, all three are roots in the 32-root export, accepted by
`leanchecker`, `leanchecker-paranoid` and nanoda.

### 4.4 Theorem 4: proton plateau

```lean
theorem Coulomb.proton_plateau (n : ℕ) (hn : 2 ≤ n) : E proton n = E proton 2
```

| Attack | Result |
|---|---|
| Uses only `Spec.lean` names? | Yes: `E`, `proton`. |
| Junk infimum on both sides? | No. `Hill` gives `proper proton 2` and `E proton 2 < -1/2`. `proper_all` covers every `n`. |
| Empty base case? | `n = 2` is trivial. The content starts at `n = 3` (`proton_no_drop`). |
| Is the bound `2 ≤ n` needed? | Yes. At `n = 1` the claim is false: `E proton 1 = -1/2` and `E proton 2 < -1/2`. Lean rejects my restatement with `1 ≤ n` (NC-0). |
| Scope | **Note W-2.** This is an energy equality. It is the energy form of Lieb 1984 for one proton. It does not say that no eigenvector exists at that energy for `n ≥ 3`. |

### 4.5 Theorem 5: local compactness

```lean
theorem Coulomb.Local.rellich (X : Sites m) (hK : IsCompact K) :
    IsCompactOperator (localization X hK)           -- [NeZero m], K : Set (Pos n)
theorem Coulomb.Local.local_mass (hK : IsCompact K) (v : Dom X n) :
    ‖localization X hK v‖^2 = ∑ s, ∫ x in K, ‖v.u s x‖^2
```

| Attack | Result |
|---|---|
| What is the source space? | `Dom X n` with the form norm `‖a‖² = q a + (1 + n m²) ‖a.u‖²` (`Dom.norm_sq`). `Dom.norm_low` bounds the H¹ norm by it. |
| What is the target? | L² of the compact set `K`, all `2^n` spin components, sum-of-squares norm (`local_mass`). |
| Any `n`? Any nuclei? | Any `n`. Any `m ≥ 1`. |
| Scope | **Note W-6.** The source is the antisymmetric form domain, not all of H¹. At least one nucleus is required. |

### 4.6 Theorem 6: ground state after a strict drop, and the escape bound

```lean
theorem Coulomb.drop_ground (h : E X (n+1) < E X n) : ground X (n+1)     -- [NeZero m]
theorem Coulomb.escape_energy {m : ℕ} [NeZero m] (X : Sites m) (n : ℕ) : E X (n+1) ≤ E X n
```

| Attack | Result |
|---|---|
| Uses only `Spec.lean` names? | Yes: `E`, `ground`. |
| What is `ground`? | A vector `u` with `dot u u = 1` and `H u = E u`. It is a true eigenvector of the operator, not only a near-minimizer. I restated it unfolded. |
| Vacuous hypothesis? | No. `E proton 2 < -1/2 = E proton 1 < 0 = E proton 0`. So the theorem applies to H and to H⁻. |
| `n = 0` | Sound. `E X 0 = 0`. The theorem then says: `E X 1 < 0` gives a one-electron ground state. |
| Nuclei | Any `m ≥ 1`. Nuclei need not be distinct. |
| Scope | **Note W-3.** These are the two facts used from HVZ theory. The HVZ theorem itself is not stated in Lean. |

### 4.7 Theorem 7: IMS identity, and the saved I9 and Int3 claims

```lean
theorem Coulomb.Slice.Window.ims (X : Sites m) (e : ℝ) (u : Smooth n) (s : Spin n) (x : Pos n) :
    cost X e ((W.inner u).f s) x + (∑ i, cost X e ((W.side i u).f s) x) =
    cost X e (u.f s) x + (∑ i, (W.C x i + W.D (x i))) / 2 * ‖u.f s x‖^2
```

| Attack | Result |
|---|---|
| What is `cost`? | `|∇f|²/2 + V |f|² - e |f|²` at the point `x`. Confirmed by `rfl`. |
| What is the partition? | `centre(x)² + Σ_i w(x_i)² = 1` (`W.square`), with `Σ_i w(x_i)² ≤ 1/2`. |
| Is the error term right? | Yes. `C` and `D` are the squared gradients of `centre` and of `w`. The identity is `Σ_a |∇(J_a u)|² = |∇u|² + Σ_a |∇J_a|² |u|²`. |
| Can a window exist? | Yes. `drop_ground` and `proton_plateau` build windows and use them. |
| Scope | **Note W-7.** A pointwise identity on smooth functions with compact support. It is exact. It is not an operator inequality. |

**The molecular reductions.** `Coulomb.I9_iff` and `Coulomb.Int3_iff` are proved, are in my
32-root export and passed all three checkers. Each says: the full target is equivalent to two
strict drops and one strict form bound on every non-zero middle vector. **`I9` and `Int3`
themselves are not proved.** Milestone 2 is open.

**Astra's saved finite coverage claims.** I did not rebuild these generated modules. I checked
the saved exports: hash against Astra's log, my own census, a fresh kernel and nanoda.

| Saved root | Export bytes | Hash equals Astra's log | Theorems (mine = Astra's) | Lean kernel, my run | nanoda, my run | Astra's kernel time |
|---|---:|---|---:|---|---|---:|
| `CoverageI9.all_keys` | 27,732,000 | yes | 4,290 | accepted, 5.59 s | accepted, 1.02 s | 5.16 s |
| `CoverageInt3.all_keys` | 47,602,934 | yes | 16,452 | accepted, 116.34 s | accepted, 21.49 s | 89.21 s |
| `JointI9.all_occupied` | 38,847,973 | yes | 6,480 | accepted, 92.44 s | accepted, 15.95 s | 88.56 s |
| `JointInt3.all_occupied` | 118,031,536 | yes | 25,432 | accepted, 2,667.46 s | accepted, 556.10 s | 2,399.36 s |

Note on the last row. The default-kernel replay of `JointInt3.all_occupied` ran from 16:43:48
to 17:28:16 and ended with "Lean default kernel accepts the solution" (rc 0). nanoda checked
28,612 declarations on 4 threads. My kernel time is 11% above Astra's. The likely cause is shared CPU:
other checker jobs ran on the machine during this replay. I did not measure that. This row is outside the Milestone 1 verdict. Log:
`logs/70-coverage-leanchecker-JointInt3.log`.

Each export has exactly the standard 3 axioms. So the "pure kernel" claim is true: no
`native_decide`, no compiler trust. What the claims mean: they are finite facts about integer
tables (every occupation key is covered, every no-hole occupation gets an accepted integer
energy check). They are **not** the physical theorems. `REPORT.md` says this plainly, and I
agree with its list of what is still open.

---

## 5. Negative controls

All three were run on disposable copies. All three were rejected.

### NC-2 (headline, kernel level): one literal changed in the proof export

I copied the proof export and changed one record: the binding constant 253 (as in
`E(H⁻) < -253/500`) became 264. Two bytes differ. One line differs. The changed chain claims
`E < -0.528` Ha, which is false (the true value is about -0.52775 Ha).

| Checker | Result | Time |
|---|---|---|
| `leanchecker` | **rc 1.** "Lean default kernel rejects the solution: while replaying declaration 'Coulomb.Gaussian.entry': (kernel) application type mismatch" | 75.81 s |
| `nanoda_bin` | **rc 101.** "assertion failed: self.def_eq(u, v)" | 9.14 s |

`Coulomb.Gaussian.entry` is a dependency of `Coulomb.hill`. The replay stopped there, so
`Coulomb.hill` was never admitted. Hash of the broken file:
`7e249a2aad82f55a855edfde58dfb7dd18963240ff7523a72f54c84026b24be2`. The file is deleted.

### NC-1 (source level): one token changed in the critical binding lemma

In a disposable copy of the sources I changed line 11 of `Binding.lean`:
`q u < -253/500 * ...` became `q u < -264/500 * ...`. No other file differs.

| Step | Result |
|---|---|
| Compile `Binding` | **Error.** "linarith failed to find a contradiction", then a type mismatch in `energy_bound`. Lean's axiom print for the failed lemma shows `sorryAx`. |
| `Binding.olean`, `HillTheorem.olean`, `HillSpectrum.olean` | Not produced |
| Audit driver `#check (Coulomb.hill : Coulomb.Hill)` | **rc 1.** "unknown module prefix 'HillTheorem'" |

So Lean rejects `Coulomb.hill` when the binding lemma is changed. Total time 3 s.

### NC-0 (my own driver): three false restatements

`E proton 1 = -1/3`, the plateau with `1 ≤ n`, and `hill_spectrum` with threshold 0.
Lean gave 3 errors for 3 lines (rc 1). So my restatement file has teeth.

Astra's own control (last proof argument removed, rejected at the root `Coulomb.hill`) is in
`lean_e2e_gate1/astra/logs/hill-negative.log`. I read it. It is a different and valid control.

---

## 6. Check 4: hygiene and forbidden tokens

Scope A: the 156 local modules, 16,460 lines. They are byte-identical in the frozen tree, in the
tar and in my copy. Scope B: 66 other Lean files in the frozen tree (`audit/`, `smoke/out/`,
`smoke/bench/`), 89,116 lines, 324 MB. Whole-word search.

| Token | Scope A | Scope B |
|---|---:|---:|
| `sorry` | 0 | 0 |
| `admit` | 0 | 0 |
| `axiom` (declaration) | 0 | 0 |
| `native_decide` | 0 | 0 |
| `Lean.ofReduceBool`, `reduceBool`, `trustCompiler` | 0 | 0 |
| `implemented_by` | 0 | 0 |
| `extern` | 0 | 0 |
| `unsafe` | 0 | 0 |
| `partial` (keyword) | 0 | 0 |
| `Float` | 0 | 0 |
| `opaque` (declaration) | 0 | 0 |
| `macro`, `elab`, `syntax`, `notation` | 0 | 0 |
| `#eval` | 0 | 0 |
| `debug.*` options, `skipKernelTC` | 0 | 0 |

Notes:

- The word "partial" occurs 3 times in scope A. All 3 are in comments ("partial derivatives"):
  `Hardy.lean:60`, `PairCoordinates.lean:4`, `ProjectionDerivative.lean:3`.
- Scope B has one `run_cmd` and the text `.opaqueInfo` in `smoke/out/Inventory.lean`. It is a
  generated inventory printer. It is not one of the 156 modules and no theorem imports it.
- `set_option` in scope A: only `maxHeartbeats`, `maxRecDepth`, `Elab.async`, all in
  `RadialFull.lean`. Scope B: the same three options only.
- Attributes in scope A: 9 `@[simp]`, 1 `@[instance_reducible]`. One `local instance`
  (`Mollify.lean:30`), proved.
- Scope A declares 16 instances (`logs/51-instances.log`). All are on the project's own types
  (`Dom X n`, `State`) or are proved facts about a measure. None changes the meaning of an
  operation on a Mathlib type. So `<`, `‖·‖`, `inner` and `∫` in the statements are Mathlib's.
- `lakefile.toml` has no Lean options and no extra arguments.
- The compiler ran with `-Ewarning`. A `sorry` gives a warning, so it would stop the build.
- The kernel view is stronger than the text search: the exports contain exactly 3 axiom
  declarations.

---

## 7. IMP closure and the exact reader-note wording

| ID | Finding in my earlier audit | Status now | Evidence |
|---|---|---|---|
| IMP-1 | `hill_spectrum` compiled but not replayed | **CLOSED** | Section 4.3 |
| IMP-2 | Spectrum is defined outside `Spec.lean` | **CLOSED by note** | Wording 7.1. Bridge theorems replayed. |
| IMP-3 | No two-sided hydrogen anchor | **CLOSED** | `Coulomb.One.hydrogen`, Section 4.1 |
| IMP-4 | Three silent Lean conventions | **CLOSED by note** | Wording 7.2. `proper_all`, `dom_iff` replayed. |

The full note is the file `SPEC_READER_NOTE.md` in this folder. Do not edit `Spec.lean`.

### 7.1 Exact wording for IMP-2

> **Where the word "spectrum" is defined.** `Spec.lean` defines the ground energy `E X n` as
> the infimum of the energy form over unit vectors of the form domain. It never uses the word
> spectrum. The spectral statements use two more definitions, in `Resolvent.lean`, lines 11 to 16:
>
> ```lean
> def boundedInverse (X : Sites m) (n : ℕ) (z : ℂ) : Prop :=
>   ∃ C : ℝ, 0 ≤ C ∧ ∀ f : Wave n, Fermi f → ∃ u : Wave n,
>     H X u (f + z • u) ∧ ‖vec u‖ ≤ C * ‖vec f‖ ∧
>     ∀ v : Wave n, H X v (f + z • v) → v = u
> def operatorSpectrum (X : Sites m) (n : ℕ) := {z : ℂ | ¬ boundedInverse X n z}
> ```
>
> In words: `z` has a bounded inverse when, for every antisymmetric `f` in L², the equation
> `(H - z) u = f` has exactly one solution `u`, and `‖u‖ ≤ C ‖f‖` with one constant `C` for
> all `f`. The spectrum is the set of `z` with no bounded inverse. This is the textbook
> resolvent set of `H` on the fermionic Hilbert space. The norm is the physical L² norm
> (`vec_norm`).
>
> Three kernel-checked theorems join this to `Spec.lean`. `H.adjoint_iff`: the graph `H`
> equals its own adjoint, so `H` is self-adjoint. `spectrum_real`: every spectral point is
> real and at least `E X n`. `energy_eq_inf_spectrum`: `E X n` is the bottom of the spectrum.
> So the reader must trust the 88 lines of `Spec.lean` plus these 6 lines.

### 7.2 Exact wording for IMP-4

> **Three Lean conventions that `Spec.lean` does not spell out.**
>
> **Line 52, `sInf`.** In Lean, the infimum of an empty set of reals, or of a set with no
> lower bound, is 0. This case never occurs. `proper_all` proves that the set of energies is
> non-empty and bounded below for every electron number and every non-empty list of nuclei.
> `Hill` and `missing` also carry `proper` as an explicit claim.
>
> **Line 28, division by zero.** In Lean, `‖x‖⁻¹ = 0` when `x = 0`. This changes the
> potential only where two particles sit at the same point. That set has measure zero
> (`Shell.off_nuclei`, `Shell.separated`). No integral changes.
>
> **Line 41, the field `pot`.** The form domain asks that `V u` is in L². This is not an
> extra restriction. `dom_iff` proves that `u` is in `Dom X n` exactly when `u` is
> antisymmetric and has weak first derivatives in L². Hardy's inequality supplies `pot`.

---

## 8. Findings

### FATAL or BLOCKER

**None.**

### IMPORTANT: scope notes for the prose. No Lean change is needed.

| ID | Theorem | Loose wording to avoid | Exact wording to use |
|---|---|---|---|
| W-1 | 1 | "the 3/8 Ha excitation gap" | "The form is at least -1/8 Ha on the orthogonal complement of the two 1s spin states. So the gap is at least 3/8 Ha." Exactness needs an eigenfunction at -1/8, which is not in Lean. `REPORT.md` line 37 says "proves the 3/8 Ha gap". |
| W-2 | 4 | "Lieb's 1984 theorem" | "The energy plateau `E_n = E_2` for one proton and all `n ≥ 2`. This is the energy form of Lieb's bound." It does not say that no eigenvector exists at that energy for `n ≥ 3`. |
| W-3 | 6 | "the HVZ theorem" | "A strict drop `E_{n+1} < E_n` gives a normalized ground state, and `E_{n+1} ≤ E_n` always." The statement that the essential spectrum starts at `E_n` is not in Lean. |
| W-4 | 3 | "H⁻ has exactly one bound state" with no qualifier | "Below -1/2 Ha the spectrum is one simple eigenvalue with a singlet eigenvector." The theorem is silent at and above -1/2 Ha. -1/2 is proved to be the hydrogen energy `E proton 1`. No Lean theorem says it is the bottom of the essential spectrum of the two-electron operator. |
| W-5 | 2 | "sharp inequality on H¹(S²)" | "For real C¹ functions on R³ with mean zero on the unit sphere, `2 ∫ f² ≤ ∫ |∇_S f|²`." Lean does not prove that 2 is the best constant. |
| W-6 | 5 | "Rellich-Kondrachov on H¹" | "The restriction map from the antisymmetric form domain (form norm) to L² of a compact set is compact, for any `n` and at least one nucleus." |
| W-7 | 7 | "IMS localization formula for the operator" | "An exact pointwise identity for smooth functions with compact support and the partition `centre² + Σ w(x_i)² = 1`." |

### MINOR

| ID | Finding |
|---|---|
| M-1 | The bundled `lean4lean` cannot read any `.olean` of this toolchain. It fails on `Init/Prelude.olean` with "incompatible header". The binary embeds the commit string `c155094f...`. The toolchain library carries `6be762c4...`. A version mismatch inside the release archive is the likely cause. This is not Astra's fault. nanoda is the independent checker here. |
| M-2 | No manifest records the hash of `Hill-review.tar` itself. Record `d25f861d...a802`. |
| M-3 | `smoke/out/Inventory.lean` uses `run_cmd`. It is a diagnostic. It is outside the 156 modules. |
| M-4 | With no print list, nanoda adds "1 pretty printer errors: Unable to print axioms" to its success line. With a print list it prints the 3 axioms and says "Checked 60299 declarations with no errors". The type checker result is the same. |
| M-5 | `REVIEW.md` line 28 says the procedure "is not an independent implementation of type theory". Add the nanoda run and this limit goes away. |
| M-6 | In NC-2 the kernel caught the changed literal at its numeral instance, before it reached the inequality itself. The rejection is valid. NC-1 shows the inequality failure directly. |

---

## 9. Timings, counts and hashes

### 9.1 Wall-clock times (this Mac, under load)

| Step | Time |
|---|---:|
| Unpack tar | 0.08 s |
| Tar script `definition-recheck.sh --compressed` (total) | 98 s |
| Kernel replay inside it | 84.97 s |
| Tar script `rebuild-hill.sh`, 105 modules, serial (total) | 338 s |
| Kernel replay inside it | 81.79 s |
| My build, 156 modules, 4 jobs | 160 s |
| Sum of my per-module compile times | 340 s |
| Slowest modules | `RadialFull` 25 s, `GaussianPair` 16 s, `ManyBody` 7 s, `Hardy` 7 s |
| My restatement driver `Cert.lean` | 2 s |
| Export `Coulomb.hill` | 18 s |
| Export 32 roots | 19 s |
| `leanchecker`, Hill export | 82.45 s |
| `leanchecker`, 32-root export | 86.54 s |
| `leanchecker-paranoid`, 32-root export | 106.94 s |
| nanoda, Hill export | 17.92 s |
| nanoda, 32-root export | 18.31 s |
| NC-2 rejection, `leanchecker` | 75.81 s |
| NC-2 rejection, nanoda | 9.14 s |
| NC-1 rejection | 3 s |

### 9.2 Counts

| Item | Count |
|---|---:|
| Local Lean modules | 156 |
| Physical lines | 16,460 |
| `theorem` declarations in source | 776 |
| `lemma` declarations in source | 836 |
| `def`, `abbrev`, `structure`, `instance`, `inductive` in source | 865 |
| In-source `#print axioms` commands | 296 |
| Modules needed for `Coulomb.hill` | 105 |
| Hill export: theorems / definitions / inductive records / axioms | 45,131 / 11,192 / 1,029 / 3 |
| Hill export: expression records / lines | 7,699,595 / 8,119,941 |
| 32-root export: theorems / definitions / inductive records / axioms | 45,775 / 11,315 / 1,033 / 3 |
| nanoda declarations checked: Hill / 32 roots | 59,520 / 60,299 |

### 9.3 `#print axioms` output (my fresh build)

All 32 lines have this form, with the same list:

```
'Coulomb.hill' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.hill_spectrum' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.One.hydrogen' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.One.eigen' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.One.level_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.One.gap' depends on axioms: [propext, Classical.choice, Quot.sound]
'SphereGap.sphere_gap' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.proton_plateau' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.Local.rellich' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.drop_ground' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.escape_energy' depends on axioms: [propext, Classical.choice, Quot.sound]
'Coulomb.Slice.Window.ims' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Full output: `logs/30-cert-driver.log`.

### 9.4 SHA-256 hashes

| Object | sha256 |
|---|---|
| `Spec.lean` | `1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee` |
| `Hill-review.tar` | `d25f861d62f7d413e897b667e385198bd8e7164ae649896b91c20abcde67a802` |
| `Hill.ndjson.gz` (in tar and in frozen tree) | `9cf2dee84b44cd9caa6a02371d8272ea59e566070a1e4b13d085462f62ac3b2e` |
| Hill export, uncompressed. Mine, the tar's and Astra's are equal. | `823de853a913272691b06e56eb9529f7fa9a98e256bf6b380de98fd655ff62d6` |
| Fresh `Coulomb.Hill` definition export (186,371,306 bytes) | `e31143a4e29a1fe8e09b6e86920861473ddee736b5b19b3c1f4dafb16a0cc8db` |
| My 32-root export, uncompressed (449,365,217 bytes, deleted) | `42d7ab3ac3127a3cf73cee08bdd9fdeb5ad5d6b3b6be31ac9b96e7de9ffecc08` |
| My 32-root export, kept as `replay/exports/Cert.ndjson.gz` (74,092,403 bytes) | `c90308b44a6a8f39528aea5085989ea7305651642402be89c587214ee100a82f` |
| NC-2 broken export (deleted) | `7e249a2aad82f55a855edfde58dfb7dd18963240ff7523a72f54c84026b24be2` |
| `HillTheorem.lean` | `f7c48a039a442ee06d960242179f1d7983f1f7b9196db546bccbf099c6b36c47` |
| `HillSpectrum.lean` | `ef0b1e1c3d12cbc6027ec28ec6c3318e5f6da55770e2d6abac4703d5caab017f` |
| `Resolvent.lean` | `67ae846f767e1fafe58c4a35659b974e87701171f36ebb5c49eb737263111b01` |
| `GapResolvent.lean` | `6e281fda45a65d3829b0941b2f867fb9f0629b5d85863ac64921b93e5f7f853a` |
| `SpectralBottom.lean` | `8ffadfadfd679a5bed7c98756a13b431ff30a28171b568a266a193dc3290abbc` |
| `OneOrb.lean` | `07581a9fd16eecbf4c4690f88c7383df13e4df13d7744aa0311b67d378184b26` |
| `OneEnergy.lean` | `404b62ae0cb218476cebdce28d923966e08b916c9e5e25ced630814b326432cc` |
| `OneGap.lean` | `622b771a9622abe47f399067c79c978a56f965e8c11d0efad9b50ca35c28d57b` |
| `SphereGap.lean` | `e0e11bd130940f5f252240aca5c6c5530dc5cb9c670c683c1db092c26d15049b` |
| `IonPairs.lean` | `25c0d554dd6e72aa991ad225b8ae58d0455b9aafe070d1a50d708466c2e9820c` |
| `RellichLocal.lean` | `b9b4d95aa33d4c861f451dfedc0df33a837c87fbebd5d0d919e301806e6c0bc3` |
| `DropGround.lean` | `98fa4e8601f354e6488066a02984f587c9591dbd38139177d62ec27b975fde2a` |
| `Escape.lean` | `50b4384057df07bed056d889b2fdabccf119b1e526956706a990ec3fc541793c` |
| `SmoothIMS.lean` | `54f2d917bad884d591066eb1e5f31e6b102f955fdc4577c6c4eee2a4f09afe46` |
| `MissingReduction.lean` | `7fd7fbe6bf14dca20fd55d8b76d7464fad4bfa290ca9be7d861fa9fab6ae0c0a` |

All 156 source hashes: `logs/20-source-sha256.txt`.

---

## 10. Trust base and limits

What a reader must trust after this certification:

1. **The definitions.** `Spec.lean` (88 lines) and `Resolvent.lean` lines 11 to 16 (6 lines).
   For theorems 1, 2, 5 and 7 also the short helper definitions quoted in Section 4. I read
   them. A mathematician should read them too. No claim is made here about any named person's
   approval.
2. **Mathlib's definitions** of L², Lebesgue measure, the Frechet derivative, the sphere
   measure. The proofs inside Mathlib are not trusted: the export contains them and both
   checkers replayed them.
3. **One of two checkers.** The Lean 4.37.1 kernel, or nanoda 0.4.31. They are separate
   programs. Both accepted.
4. **The exporter** (`leanexport`, lean4export 3.1.0). Its output for the statement
   `Coulomb.Hill` was compared byte for byte with a fresh export from `Spec.lean` alone. nanoda
   printed the statements it checked, and they match the source.

Limits of my work:

- I used the checker binaries from Astra's toolchain folder. Astra's `logs/toolchain.log`
  shows that `elan` installed them from `releases.lean-lang.org`. I did not download them again.
- `lean4lean` could not run (M-1). So there are two checkers, not three.
- I did not rebuild the generated I9 and Int3 coverage modules from source. I replayed the
  saved exports.
- I did not review the analytic estimates line by line. That is the kernel's job.
- Times were taken while another sprint used the machine.

---

## 11. Disk, paths and how to repeat

| Path on White's Mac mini | Content |
|---|---|
| `lean_e2e_m1_cert/fable/CERT_REPORT.md` | This report |
| `lean_e2e_m1_cert/fable/SPEC_READER_NOTE.md` | Reader note: Notes A (IMP-2), B (IMP-4), C (scope) |
| `lean_e2e_m1_cert/fable/replay_tar/Hill-review/` | Unpacked archive, with the two symlinks |
| `lean_e2e_m1_cert/fable/replay/src/` | My copy of the 156 sources |
| `lean_e2e_m1_cert/fable/replay/obj/` | 156 fresh `.olean` files (66 MB) |
| `lean_e2e_m1_cert/fable/replay/cert/Cert.lean` | My 34 restatements and 32 axiom prints |
| `lean_e2e_m1_cert/fable/replay/exports/Cert.ndjson.gz` | The 32-root export, compressed |
| `lean_e2e_m1_cert/fable/negative/` | The three negative controls |
| `lean_e2e_m1_cert/fable/scripts/` | All my scripts |
| `lean_e2e_m1_cert/fable/logs/` | All logs. File numbers follow the order of work. |

To repeat the main run (about 6 minutes, no download, nothing written outside this folder):

```bash
cd /Users/kitchen/Code/forbidden-fifteenth-electron-lean-e2e/lean_e2e_m1_cert/fable
source scripts/env.sh
cd replay && make -j4 B="$B" OBJ="$PWD/obj" LOGS="$PWD/buildlogs" PKG_PATH="$PKG_PATH"
cd cert && LEAN_PATH="$C/replay/obj:$PKG_PATH" "$B/lean" -Ewarning Cert.lean
bash "$C/scripts/export_cert.sh"
bash "$C/scripts/kernel_replay.sh" leanchecker "$C/replay/exports/Cert.ndjson" "$C/logs/41-kernel-cert.log"
"$B/nanoda_bin" "$C/replay/nanoda/Cert.json"
```

**Free disk space (`df -h /`, 17:30 CST, after the last replay):** Size 926Gi, Used 13Gi,
**Avail 29Gi**, Capacity 31% (`logs/93-closing-df.log`). At my start (16:23) the same command
showed Avail 29Gi. At 16:52 it showed 28Gi. My whole folder is 282 MB in 1,027 files. No file
is over 200 MB. None of my processes is still running.
