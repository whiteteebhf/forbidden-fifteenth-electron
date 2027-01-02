# Public Claims Checklist for Milestone 2

**Referee:** Independent Adversarial Referee (`claude-fable-5-2`, `xhigh`), second family.
**Date:** 2027-01-02. **Companion file:** `M2_CERT_REPORT.md` (same folder).

## 0. Bottom line

The Lean theorems are sound and both checkers accept them. The risk for the announcement is
in the **words**, not in the proofs. I found **12 scope notes** (`W-M2-01` to `W-M2-12`).
None is a blocker. Two need an edit before you publish:

1. Do not say "8-digit affinity interval". Lean proves 7 decimal places (W-M2-05).
2. Do not say "axiom-free" for the end-to-end theorems. They use the three standard axioms
   of Lean (W-M2-04).

Two more notes need an edit only in one specific text: the warning count inside the sealed
Int3 archive (W-M2-11) and one sentence of the launch kit (W-M2-12).

Use the wording in the "Safe to say" column. Each line there is a Lean theorem that I
restated myself, that Lean accepted, and that the Lean kernel and `nanoda` both replayed.

**ELI5.** A proof checker confirms exactly the sentence that is written in Lean. It does not
confirm a looser sentence in a press text. This file puts the two side by side.

---

## 1. Claims that are safe to make

| # | Safe to say | Lean root | Exact content in Lean |
|---|---|---|---|
| C-1 | "For nine fixed unit point charges at the listed integer coordinates, the 14th electron lowers the ground energy, the 15th does not, and the 16th lowers it again. There is no 15-electron ground state. There are normalized ground states with 14 and with 16 electrons." | `Coulomb.i9_theorem : Coulomb.I9` | `I9 := missing i9 15`. Seven clauses: energies well defined for `n ≤ 16`; `E 14 < E 13`; `E 15 = E 14`; `E 16 < E 14`; the only 15-electron eigenvector at energy `E 15` is 0; ground states at 14 and 16. |
| C-2 | The same sentence for twelve protons with 19, 20 and 21 electrons. | `Coulomb.int3_theorem : Coulomb.Int3` | `Int3 := missing int3 20`. Same seven clauses with `n ≤ 21`, `E 19 < E 18`, `E 20 = E 19`, `E 21 < E 19`. |
| C-3 | "Both examples are proved in one Lean environment." | `Coulomb.molecular_results : Int3 ∧ I9` | The conjunction. |
| C-4 | "The ground energy is not convex in the electron number: `E 14 + E 16 < 2 E 15` for I9 and `E 19 + E 21 < 2 E 20` for Int3." | `Referee.i9_not_convex`, `Referee.int3_not_convex` (my corollaries) | Direct consequence of C-1 and C-2. |
| C-5 | "The clamped-nucleus, nonrelativistic electron affinity of the hydrogen atom lies strictly between 0.0277510165 and 0.027751071 Hartree." Equivalent: the ground energy of H⁻ lies strictly between -0.527751071 and -0.5277510165 Hartree. | `Coulomb.Hydride.g1`, `Referee.hydride_energy_interval` | `0.0277510165 < -1/2 - E proton 2 < 0.027751071`. Width 5.45e-8 Hartree (0.0015 meV). |
| C-6 | "H⁻ has a normalized singlet ground state. Its overlap with the explicit 810-term trial function misses 1 by less than 1.957395e-6. Eight tail and moment bounds hold for it." | `Coulomb.Hydride.g1`, fourth clause | `∃ a : Dom proton 2, Ground a` with fields `unit`, `spin`, `eigen`, `gap`, `leakage`, `moments`. See W-M2-06 for the exact moments. |
| C-7 | "For I9 the 14-electron energy is at least 0.009901791494 Hartree (269.44 meV) below the 13-electron energy. The 16-electron energy is at least 0.000046891293 Hartree (1.275977 meV) below the 14-electron energy." | `I9Reserves.drops`, `Referee.i9_drop_margins` | `E 14 + 9901791494/10^12 ≤ E 13 ∧ E 16 + 46891293/10^12 ≤ E 14`. |
| C-8 | "For Int3 the 19-electron energy is at least 0.008698971 Hartree (236.71 meV) below the 18-electron energy. The 21-electron energy is at least 0.000091445 Hartree (2.488345 meV) below the 19-electron energy." | `Int3Reserves.drops`, `Referee.int3_drop_margins` | `E 19 + 8698971/10^9 ≤ E 18 ∧ E 21 + 91445/10^9 ≤ E 19`. |
| C-9 | "For every 15-electron state `u` in the form domain of I9 and every real `R`: `0.344360554309 / (R + 22000.00016)` times the mass of `u` in the region where all 15 electrons are within `R` bohr of the origin is at most the energy of `u` minus `E 14 ‖u‖²`." Same for Int3 with `0.564415097 / (R + 13000.00021)`, 20 electrons and `E 19`. | `Coulomb.Threshold.i9_bound`, `Coulomb.Threshold.int3_bound` | As written. For a normalized state and `R ≥ 0`: probability(all electrons within `R`) ≤ (energy - `E 15`) (R + 22000.00016) / 0.344360554309 (`Referee.i9_inside_probability_bound`). |
| C-10 | "Take any sequence of normalized 15-electron states of I9 whose energies tend to the infimum. For every fixed radius `R`, the probability that all 15 electrons are within `R` of the origin tends to 0. So the probability that at least one electron is farther than `R` tends to 1." Same for Int3 with 20 electrons. | `Coulomb.Threshold.i9_escape`, `.int3_escape`, `.both_escape`; `Referee.i9_some_electron_leaves`, `Referee.int3_some_electron_leaves` | `Tendsto (innerMass (v j).u R) atTop (𝓝 0)` for all `R ≥ 0`. My corollary gives the complement: `→ 1`. `both_escape` also proves that such sequences exist, with energies strictly above the infimum. |
| C-11 | "Every Lean theorem above depends on exactly three axioms: `propext`, `Classical.choice`, `Quot.sound`. These are the standard axioms of Lean and Mathlib." | `#print axioms`, both exports | 38 of 38 of my axiom reports. Each export holds exactly 3 axiom records. |
| C-12 | "Two separate proof checkers accepted the complete proofs, including every Mathlib lemma they use: the Lean 4.37.1 kernel (C++) and nanoda 0.4.31 (Rust)." | logs 20 to 25, 63, 64, 69, 70, 75, 76 | See `M2_CERT_REPORT.md`, Section 0.1. |
| C-13 | "All numerical work is inside Lean. The finite certificates are evaluated by the Lean kernel (`decide +kernel`). No `native_decide`, no compiler trust, no `sorry`, no extra axiom." | token scan, export census | 3,313 uses of `decide +kernel` in the I9 tree, 12,766 in the Int3 tree. 0 forbidden tokens. |
| C-14 | "An independent referee rebuilt all 749 modules from source in empty object folders and got byte-identical objects and byte-identical proof exports." | logs 30 to 38 | 698 + 606 modules rebuilt, 559 shared, 4 supplementary. |

---

## 2. Scope notes. Wording to avoid and wording to use

Severity key. **EDIT**: change the text before you publish. **KEEP IN MIND**: the current
text is correct, but a short qualifier prevents a wrong reading.

| Note | Severity | Risky wording | Why it is risky | Safe wording |
|---|---|---|---|---|
| **W-M2-01** | KEEP IN MIND | "a molecule that cannot hold 15 electrons" | The model is fixed (clamped) point nuclei of charge +1, nonrelativistic Coulomb forces, spin-1/2 electrons in all of R³. Nuclear repulsion is a constant and is left out of `E`. Nothing is said about moving nuclei or about a real molecule. | "For fixed unit point charges at these positions ...". The v1.0.0 README already says this. Keep that sentence in every summary. |
| **W-M2-02** | KEEP IN MIND | "the 15th electron is forbidden", "cannot bind", "no bound state" | Lean proves `E 15 = E 14` and that no nonzero eigenvector exists **at the energy `E 15`**. That is: no ground state. Lean does not state the HVZ theorem, says nothing about the essential spectrum, and says nothing about eigenvectors at higher energies or about resonances. | "There is no 15-electron ground state: the infimum of the energy is not attained, and it equals the 14-electron ground energy." |
| **W-M2-03** | KEEP IN MIND | "these systems never bind 15 (or 20) electrons", "a gap in the periodic pattern" in general | Lean addresses only I9 at 13 to 16 electrons and Int3 at 18 to 21 electrons, at these exact integer coordinates. No statement covers other electron numbers, nearby geometries, or a family of examples. Lean proves a ground state only at the two neighbouring numbers (14 and 16, 19 and 21). It says nothing about existence at 13, 17, 18 or 22. | "Two explicit examples: I9 at N = 15 and Int3 at N = 20." |
| **W-M2-04** | **EDIT** | "axiom-free", "no axioms", "from first principles with no assumptions" | The end-to-end theorems use `propext`, `Classical.choice` and `Quot.sound`. README line 110 says "All fourteen reported results are axiom-free". That sentence is about the old finite kernel in `lean/` (v1.0.0). It is not true of `i9_theorem` or `int3_theorem`. | "No hypotheses and no project-specific axioms. The proofs use only the three standard axioms of Lean's classical mathematics." |
| **W-M2-05** | **EDIT** | "exact 8-digit affinity interval" (used in the task brief) | Lean proves `0.0277510165 < A < 0.027751071`. The two ends agree in `0.0277510`, which is 7 decimal places (6 significant figures of the affinity, 7 of the energy -0.5277510). The width is 5.45e-8 Hartree. The lower end is sharp to about 1e-10. The upper end is the weak side. Also: this is the clamped-nucleus, nonrelativistic value. It is not the measured affinity of hydrogen. | "A certified two-sided interval of width 5.45e-8 Hartree: 0.0277510165 < A < 0.027751071." Or: "seven decimal places". |
| **W-M2-06** | KEEP IN MIND | "the first eight moments of the H⁻ ground state", "the dipole moment of H⁻" | The eight bounds are: four tail counts (expected number of electrons beyond 19, 24, 30, 40 bohr is below 4.22078e-4, 6.0e-5, 1.14882e-5, 4.6e-6); two **clipped** second moments (radius cut at 38 and at 46 bohr, each below 25); one clipped fourth moment (cut at 38, below 1600); one clipped squared dipole length `‖x₁ + x₂‖²` (cut at 38, below 23.4830). They are one-sided upper bounds. No unclipped moment is proved. The third clause of `g1` (a residual below 2e-6) and the `leakage` field speak about Astra's 810-term trial function `psi`. They are proof tools. | "Eight upper bounds on tails and clipped moments of the exact H⁻ ground state." |
| **W-M2-07** | KEEP IN MIND | "five certified margins" for each molecule, with no qualifier | Only the two `drops` per molecule are statements about ground energies alone (C-7, C-8). The other three (`inner`, `one`, `many`) are statements about pieces of a smooth antisymmetric function after the proof's partition of unity (`gate`, `branch`, `localPrice`, loss terms). They are exact Lean theorems, and their numerators equal the README table. They have no meaning outside that construction. The README already says the inner comparison "applies only to the localized inner component". | "Two certified binding margins per example. Three further reserves inside the localization argument." All five are lower bounds: say "at least". |
| **W-M2-08** | KEEP IN MIND | "we prove the extra electron escapes to infinity", "the 15th electron flies away" | The Threshold theorems are variational. They speak about sequences of states whose **energy** tends to the infimum. They do not speak about time evolution, scattering, or ionization dynamics. The event is "all electrons within `R` of the origin". Lean proves its probability tends to 0. It follows that at least one electron is outside. Lean does not say which electron, or that exactly one leaves. | C-10 wording. "Every minimizing sequence loses all of its mass from every bounded region." |
| **W-M2-09** | KEEP IN MIND | "the singleton reserve 0.344 Hartree" | The constant `0.344360554309` multiplies `1/(R + 22000.00016)`. At `R = 0` the bound is about 1.565e-5 Hartree. It tends to 0 as `R` grows. There is no uniform gap above `E 15`. The README already says this. | "A reserve of 0.344360554309 / T Hartree, where T is the distance of the far electron. It vanishes at infinity." |
| **W-M2-10** | KEEP IN MIND | "the Threshold archive is a complete proof package" | `Threshold-review.tar` holds 4 source files, one audit file and digests. It ships no proof export and no `Spec.lean` file. It pins all 749 source digests, including the frozen `Spec.lean` digest. A reader needs the I9 and Int3 archives to rebuild it. I did that rebuild. | "The joint package is a supplement to the two main archives." |
| **W-M2-11** | **EDIT** (archive text only) | "47 warnings" in the sealed `Int3-review.tar` (`evidence/verification.md`) | The true count is 46, in 19 modules, in both builds. Astra corrected it in `Int3-review.NOTES.md`, outside the tar. Also `lean -Ewarning` in the build recipe does not turn warnings into errors; it has no effect. The 46 warnings are style messages. None reports `sorry`. | "46 nonblocking linter warnings." Quote the note file, or reseal the archive if the tar text must be right. A reseal changes the tar digest. |
| **W-M2-12** | **EDIT** (if the launch text announces Milestone 2) | LAUNCH_KIT line 29: "Lean checks the finite geometry, reserve comparisons and the deduction from explicit analytic hypotheses." | True for v1.0.0. For Milestone 2 it undersells and confuses: the new theorems have no analytic hypotheses. Keep the two artifacts apart in the text. | "Version 1.0.0 checks the finite part in Lean. The Milestone 2 archives prove both theorems in Lean from the definitions in `Spec.lean`, with no hypotheses." |

---

## 3. Questions an expert may ask, with answers that Lean supports

1. **"Is `E n` the bottom of the spectrum of the self-adjoint Hamiltonian?"**
   In `Spec.lean`, `E X n` is the infimum of the quadratic form over normalized states in the
   form domain (antisymmetric H¹, spin included). `Coulomb.energy_eq_inf_spectrum` proves
   that this equals the infimum of the spectrum of the operator defined by the form, for any
   nonempty list of nuclei. It is in both source trees. It is not a dependency of the two
   molecular roots, so I exported it separately from my Milestone 2 build and both checkers
   accepted it (report, Section 4.5). The public statement should say "form infimum" or cite
   that theorem.
2. **"Could there be an eigenvector at threshold?"** No. Clause 5 of `missing` says that the
   only solution of the weak eigenvalue equation at energy `E N` is 0.
3. **"Is the form domain restricted by the `pot` field?"** No. `Coulomb.dom_iff` proves that
   `Dom X n` is exactly antisymmetric H¹. Both checkers accepted it in the same separate
   export.
4. **"What if the infimum is over an empty or unbounded set?"** Clause 1 of `missing` proves
   that the set is nonempty and bounded below for every `n ≤ N + 1`.
5. **"Do you trust floating point or an external interval library?"** No. `Float` does not
   occur. All arithmetic is exact rational or integer arithmetic evaluated by the kernel.
6. **"Do the Lean theorems depend on the Python and Arb verifiers of v1.0.0?"** No. The
   Lean archives do not read them.
7. **"Does the result hold for nuclei of finite mass, or for a real cluster?"** Lean says
   nothing about that (W-M2-01).
8. **"Is the hydride number the measured electron affinity?"** No (W-M2-05). It is the
   clamped-nucleus nonrelativistic value. It agrees with the standard literature value of the
   H⁻ energy, about -0.527751016544 Hartree, which lies inside the proved interval. That
   literature value is not a Lean theorem.
9. **"Were the coordinates or the electron numbers fitted after the fact?"** The statement
   file `Spec.lean` is frozen: SHA-256 `1c4572af...dcee` in both archives. A one-bohr change of
   one coordinate makes the proof fail (my controls NC-1 and NC-2).

No claim is made here about the approval of any named person.

---

## 4. Numbers that are safe to quote

| Quantity | Value | Source |
|---|---|---|
| Archives | 3 (`I9-review.tar`, `Int3-review.tar`, `Threshold-review.tar`) | Section 9 of the report |
| Source modules | I9 698, Int3 606, joint 749 (559 shared, 4 supplementary) | my count |
| Source lines | I9 48,563, Int3 51,447, joint 61,165 | my count |
| Source bytes | I9 55,738,325, Int3 108,414,487, joint 117,111,174 | my count |
| Statement file | `Spec.lean`, 88 lines | frozen digest |
| Axioms | 3 (`propext`, `Classical.choice`, `Quot.sound`) | both exports |
| Declarations replayed by nanoda | I9 73,426, Int3 92,133, joint 96,582 | logs 22, 23, 25 |
| Project declarations in the compiled environment | I9 18,991, Int3 36,302, joint 40,910, with 0 axioms | log 67 |
| Build warnings | 46 in 19 modules, 0 errors, 0 `sorry` | logs 34, 39 |
| I9 drop margins | 0.009901791494 and 0.000046891293 Hartree (269.44 and 1.275977 meV) | C-7 |
| Int3 drop margins | 0.008698971 and 0.000091445 Hartree (236.71 and 2.488345 meV) | C-8 |
| Hydride affinity | 0.0277510165 < A < 0.027751071 Hartree | C-5 |

The phrases "at least" and "strictly between" belong to these numbers. Do not drop them.

---

## 5. Sentences in the current public files

I did not edit any v1.0.0 file. These are suggestions for the owner.

| File and line | Current text | Status for Milestone 2 |
|---|---|---|
| `README.md` line 9 | "Nine fixed protons bind 14 electrons and 16 electrons, but have no ground state at 15. Twelve fixed protons give a second example at 19, 20 and 21." | Correct. Matches C-1 and C-2. |
| `README.md` line 11 | "One extra electron can escape to infinity." | Acceptable as a heuristic. The Lean content is C-10 (W-M2-08). |
| `README.md` lines 17 to 24 | The table and "ker(H_N - E_N) = {0}" | Correct. Matches the seven clauses. |
| `README.md` lines 28 to 44 | Coordinates | Identical to `Coulomb.i9` and `Coulomb.int3` in `Spec.lean`, same order. |
| `README.md` lines 50 to 59 | Certified reserves table | All ten numerators equal the Lean reserves. The meV values are right. |
| `README.md` line 110 | "All fourteen reported results are axiom-free." | About v1.0.0 only (W-M2-04). |
| `LAUNCH_KIT.md` line 29 | "the deduction from explicit analytic hypotheses" | About v1.0.0 only (W-M2-12). |
| Paper, Theorems 1 and 2 | Statements | Match the Lean statements. |
