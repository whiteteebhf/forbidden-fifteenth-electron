import ThresholdSequence
import HydrideG1
import I9Reserves
import Int3Reserves

/-!
# M2Cert: the referee's own restatements for Milestone 2

Author: the independent referee (Fable). This file is NOT part of Astra's archives.

Method. Section 0 writes the physics again from Mathlib primitives only, in the referee's
own names. Section 1 proves by `rfl` that each referee definition is the frozen `Spec.lean`
definition. Sections 2 to 6 restate every Milestone 2 claim with the referee's definitions
and with every helper definition unfolded. Lean accepts `theorem T : S := c` only when the
type of `c` is definitionally equal to `S`. A mismatch is a compile error.

The named theorems in `namespace Referee` are exported and replayed in both kernels.
-/
open MeasureTheory Filter
open scoped Topology ContDiff

noncomputable section
namespace Referee

/-! ## 0. Physics vocabulary, from Mathlib only -/

/-- Physical space. -/
abbrev R3 := EuclideanSpace ℝ (Fin 3)
/-- Positions of `n` electrons, in bohr. -/
abbrev Pos (n : ℕ) := Fin n → R3
/-- One spin label (0 or 1) per electron. -/
abbrev Spin (n : ℕ) := Fin n → Fin 2
/-- A square-integrable function of the `3n` position coordinates. -/
abbrev Orb (n : ℕ) := Lp ℂ 2 (volume : Measure (Pos n))
/-- An `n`-electron wave: one `L²` function for each of the `2^n` spin assignments. -/
abbrev Wave (n : ℕ) := Spin n → Orb n

/-- The physical inner product, summed over all spin assignments. -/
def ip {n : ℕ} (v u : Wave n) : ℂ := ∑ s, inner ℂ (v s) (u s)

/-- Pauli principle: a joint permutation of spins and positions gives the sign. -/
def antisymmetric {n : ℕ} (u : Wave n) : Prop :=
  ∀ (p : Equiv.Perm (Fin n)) (s : Spin n), ∀ᵐ x : Pos n,
    u (s ∘ p) (x ∘ p) = ((p.sign : ℤ) : ℂ) * u s x

/-- Coulomb potential in Hartree for unit point nuclei at `X`:
    electron pairs repel, each electron is attracted to each nucleus. -/
def coulomb {m n : ℕ} (X : Fin m → R3) (x : Pos n) : ℝ :=
  (∑ i, ∑ j, if i < j then ‖x i - x j‖⁻¹ else 0) - ∑ i, ∑ a, ‖x i - X a‖⁻¹

/-- `g` is the weak derivative of `u` in Cartesian direction `k` of electron `i`. -/
def weakDerivative {n : ℕ} (u g : Orb n) (i : Fin n) (k : Fin 3) : Prop :=
  ∀ f : Pos n → ℝ, ContDiff ℝ ∞ f → HasCompactSupport f →
    (∫ x, (f x : ℂ) * g x) =
      - ∫ x, (fderiv ℝ f x (Pi.single i (EuclideanSpace.single k 1)) : ℂ) * u x

/-- Energy form: half the gradient pairing plus the Coulomb pairing. -/
def energyForm {m n : ℕ} {X : Fin m → R3} (v u : Coulomb.Dom X n) : ℂ :=
  (∑ i, ∑ k, ∑ s, inner ℂ (v.d i k s) (u.d i k s)) / 2 +
    ∑ s, inner ℂ (v.u s) ((u.pot s).toLp _)

/-- Energy expectation of one state. -/
def energy {m n : ℕ} {X : Fin m → R3} (u : Coulomb.Dom X n) : ℝ := (energyForm u u).re

/-- All energies of normalized antisymmetric states in the form domain. -/
def energies {m : ℕ} (X : Fin m → R3) (n : ℕ) : Set ℝ :=
  {r | ∃ u : Coulomb.Dom X n, ip u.u u.u = 1 ∧ energy u = r}

/-- The `n`-electron energy: the infimum of the energy form on normalized states. -/
def Emin {m : ℕ} (X : Fin m → R3) (n : ℕ) : ℝ := if n = 0 then 0 else sInf (energies X n)

/-- `u` is a weak eigenvector of the Hamiltonian at energy `e` (`u = 0` is allowed here). -/
def eigenvector {m n : ℕ} (X : Fin m → R3) (e : ℝ) (u : Wave n) : Prop :=
  antisymmetric ((e : ℂ) • u) ∧
    ∃ a : Coulomb.Dom X n, a.u = u ∧ ∀ b : Coulomb.Dom X n, energyForm b a = ip b.u ((e : ℂ) • u)

/-- A point of space from three Cartesian coordinates in bohr. -/
def pt (x y z : ℝ) : R3 := WithLp.toLp 2 ![x, y, z]

/-- One proton at the origin. -/
def oneProton : Fin 1 → R3 := fun _ => 0

/-- Theorem 1 geometry: nine coplanar protons (all `z = 0`). -/
def nineProtons : Fin 9 → R3 :=
  ![pt (-93) 0 0, pt 93 0 0, pt (-224) 136 0, pt 224 136 0, pt 0 (-235) 0,
    pt (-212) 53 0, pt 212 53 0, pt 0 69 0, pt 0 (-133) 0]

/-- Theorem 2 geometry: twelve protons. -/
def twelveProtons : Fin 12 → R3 :=
  ![pt 0 (-146) (-13), pt 174 9 18, pt (-174) 9 18, pt 331 (-110) (-35),
    pt (-331) (-110) (-35), pt 449 4 (-64), pt (-449) 4 (-64), pt 145 (-133) 0,
    pt (-145) (-133) 0, pt 318 33 (-6), pt (-318) 33 (-6), pt 0 0 0]

/-- Probability mass of the event "every electron is within `R` bohr of the origin". -/
def allInside {n : ℕ} (u : Wave n) (R : ℝ) : ℝ :=
  ∑ s, ∫ x in {x : Pos n | ∀ i, ‖x i‖ ≤ R}, ‖u s x‖ ^ 2

/-- Probability mass of the event "at least one electron is farther than `R` bohr". -/
def someOutside {n : ℕ} (u : Wave n) (R : ℝ) : ℝ :=
  ∑ s, ∫ x in {x : Pos n | ∃ i, R < ‖x i‖}, ‖u s x‖ ^ 2

/-- Expectation of a position observable in a two-electron state. -/
def expectation (p : Pos 2 → ℝ) (u : Wave 2) : ℝ := ∑ s, ∫ x, p x * ‖u s x‖ ^ 2

/-- Expected number of electrons farther than `R` bohr from the proton. -/
def tailCount (R : ℝ) (u : Wave 2) : ℝ :=
  expectation (fun x => (if ‖x 0‖ ≤ R then (0 : ℝ) else 1) + (if ‖x 1‖ ≤ R then (0 : ℝ) else 1)) u

/-- Expectation of `r₁^k + r₂^k`, where a radius above `R` counts as zero. -/
def clippedMoment (R : ℝ) (k : ℕ) (u : Wave 2) : ℝ :=
  expectation (fun x => ‖(if ‖x 0‖ ≤ R then x 0 else 0)‖ ^ k + ‖(if ‖x 1‖ ≤ R then x 1 else 0)‖ ^ k) u

/-- Expectation of `|x₁ + x₂|²`, where a position with radius above `R` counts as zero. -/
def clippedDipole (R : ℝ) (u : Wave 2) : ℝ :=
  expectation (fun x => ‖(if ‖x 0‖ ≤ R then x 0 else 0) + (if ‖x 1‖ ≤ R then x 1 else 0)‖ ^ 2) u

/-! ## 1. The referee vocabulary IS the frozen specification (all by `rfl`) -/

example (n : ℕ) : Wave n = Coulomb.Wave n := rfl
example (n : ℕ) : Pos n = Coulomb.Pos n := rfl
example {n : ℕ} (v u : Wave n) : ip v u = Coulomb.dot v u := rfl
example {n : ℕ} (u : Wave n) : antisymmetric u = Coulomb.Fermi u := rfl
example {m n : ℕ} (X : Fin m → R3) (x : Pos n) : coulomb X x = Coulomb.V X x := rfl
example {n : ℕ} (u g : Orb n) (i : Fin n) (k : Fin 3) :
    weakDerivative u g i k = Coulomb.Weak u g i k := rfl
example {m n : ℕ} {X : Fin m → R3} (v u : Coulomb.Dom X n) :
    energyForm v u = Coulomb.form v u := rfl
example {m n : ℕ} {X : Fin m → R3} (u : Coulomb.Dom X n) : energy u = Coulomb.q u := rfl
example {m : ℕ} (X : Fin m → R3) (n : ℕ) : energies X n = Coulomb.values X n := rfl
example {m : ℕ} (X : Fin m → R3) (n : ℕ) : Emin X n = Coulomb.E X n := rfl
example {m n : ℕ} (X : Fin m → R3) (e : ℝ) (u : Wave n) :
    eigenvector X e u = Coulomb.level X e u := rfl
example (x y z : ℝ) : pt x y z = Coulomb.xyz x y z := rfl
example : oneProton = Coulomb.proton := rfl
example : nineProtons = Coulomb.i9 := rfl
example : twelveProtons = Coulomb.int3 := rfl

-- The fields of the form domain `Coulomb.Dom` say what the referee expects.
example {m n : ℕ} {X : Fin m → R3} (a : Coulomb.Dom X n) : antisymmetric a.u := a.anti
example {m n : ℕ} {X : Fin m → R3} (a : Coulomb.Dom X n) (i : Fin n) (k : Fin 3) (s : Spin n) :
    weakDerivative (a.u s) (a.d i k s) i k := a.weak i k s
example {m n : ℕ} {X : Fin m → R3} (a : Coulomb.Dom X n) (s : Spin n) :
    MemLp (fun x => (coulomb X x : ℂ) * a.u s x) 2 volume := a.pot s

-- The frozen names have the frozen shape.
example : Coulomb.I9 = Coulomb.missing Coulomb.i9 15 := rfl
example : Coulomb.Int3 = Coulomb.missing Coulomb.int3 20 := rfl

-- The Threshold supplement's own definitions, unfolded.
example (n : ℕ) (R : ℝ) : Coulomb.Threshold.inside n R = {x : Pos n | ∀ i, ‖x i‖ ≤ R} := rfl
example {n : ℕ} (u : Wave n) (R : ℝ) : allInside u R = Coulomb.Threshold.innerMass u R := rfl

/-! ## 2. Theorem 1: nine coplanar protons, the missing fifteenth electron -/

example : Coulomb.I9 := Coulomb.i9_theorem
example : Coulomb.missing Coulomb.i9 15 := Coulomb.i9_theorem

/-- `Coulomb.I9`, written out in full with explicit electron numbers. -/
theorem i9_unfolded :
    -- every energy up to 16 electrons is a finite infimum over a nonempty set
    (∀ n : ℕ, n ≤ 16 → (energies nineProtons n).Nonempty ∧ BddBelow (energies nineProtons n)) ∧
    -- the 14th electron lowers the energy
    Emin nineProtons 14 < Emin nineProtons 13 ∧
    -- the 15th electron does not
    Emin nineProtons 15 = Emin nineProtons 14 ∧
    -- the 16th electron lowers it again
    Emin nineProtons 16 < Emin nineProtons 14 ∧
    -- no nonzero 15-electron eigenvector at the 15-electron energy
    (∀ u : Wave 15, eigenvector nineProtons (Emin nineProtons 15) u ↔ u = 0) ∧
    -- normalized ground states with 14 and with 16 electrons
    (∃ u : Wave 14, ip u u = 1 ∧ eigenvector nineProtons (Emin nineProtons 14) u) ∧
    (∃ u : Wave 16, ip u u = 1 ∧ eigenvector nineProtons (Emin nineProtons 16) u) :=
  Coulomb.i9_theorem

/-- Referee corollary: there is no normalized 15-electron ground state. -/
theorem i9_no_ground_state :
    ¬ ∃ u : Wave 15, ip u u = 1 ∧ eigenvector nineProtons (Emin nineProtons 15) u := by
  rintro ⟨u, hu, h⟩
  have h0 : u = 0 := (i9_unfolded.2.2.2.2.1 u).mp h
  rw [h0] at hu
  simp [ip] at hu

/-- Referee corollary: the energy is not convex in the electron number at 15. -/
theorem i9_not_convex :
    Emin nineProtons 14 + Emin nineProtons 16 < 2 * Emin nineProtons 15 := by
  have h := i9_unfolded
  linarith [h.2.2.1, h.2.2.2.1]

/-! ## 3. Theorem 2: twelve protons, the missing twentieth electron -/

example : Coulomb.Int3 := Coulomb.int3_theorem
example : Coulomb.missing Coulomb.int3 20 := Coulomb.int3_theorem

/-- `Coulomb.Int3`, written out in full with explicit electron numbers. -/
theorem int3_unfolded :
    (∀ n : ℕ, n ≤ 21 → (energies twelveProtons n).Nonempty ∧ BddBelow (energies twelveProtons n)) ∧
    Emin twelveProtons 19 < Emin twelveProtons 18 ∧
    Emin twelveProtons 20 = Emin twelveProtons 19 ∧
    Emin twelveProtons 21 < Emin twelveProtons 19 ∧
    (∀ u : Wave 20, eigenvector twelveProtons (Emin twelveProtons 20) u ↔ u = 0) ∧
    (∃ u : Wave 19, ip u u = 1 ∧ eigenvector twelveProtons (Emin twelveProtons 19) u) ∧
    (∃ u : Wave 21, ip u u = 1 ∧ eigenvector twelveProtons (Emin twelveProtons 21) u) :=
  Coulomb.int3_theorem

theorem int3_no_ground_state :
    ¬ ∃ u : Wave 20, ip u u = 1 ∧ eigenvector twelveProtons (Emin twelveProtons 20) u := by
  rintro ⟨u, hu, h⟩
  have h0 : u = 0 := (int3_unfolded.2.2.2.2.1 u).mp h
  rw [h0] at hu
  simp [ip] at hu

theorem int3_not_convex :
    Emin twelveProtons 19 + Emin twelveProtons 21 < 2 * Emin twelveProtons 20 := by
  have h := int3_unfolded
  linarith [h.2.2.1, h.2.2.2.1]

/-- The joint statement of the Threshold supplement. -/
theorem both_unfolded : Coulomb.missing Coulomb.int3 20 ∧ Coulomb.missing Coulomb.i9 15 :=
  Coulomb.molecular_results

/-! ## 4. The hydrogen anion input `Coulomb.Hydride.g1` -/

-- Helper definitions of Astra's statement, unfolded one by one.
example (a : Coulomb.Dom oneProton 2) (e : ℝ) :
    Coulomb.Eigen a e = ∀ b : Coulomb.Dom oneProton 2, energyForm b a = (e : ℂ) * ip b.u a.u := rfl
example (u : Wave 2) : Coulomb.singlet u = (u ![0,0] = 0 ∧ u ![1,1] = 0 ∧ u ![0,1] = -u ![1,0]) := rfl
example (p : Pos 2 → ℝ) (u : Wave 2) : expectation p u = Coulomb.Residual.expect p u := rfl
example (R : ℝ) (u : Wave 2) :
    tailCount R u = Coulomb.Residual.expect (Coulomb.Residual.count R) u := rfl
example (R : ℝ) (k : ℕ) (u : Wave 2) :
    clippedMoment R k u = Coulomb.Residual.expect (Coulomb.Residual.limited R k) u := rfl
example (R : ℝ) (u : Wave 2) :
    clippedDipole R u = Coulomb.Residual.expect (Coulomb.Residual.dipole R) u := rfl
-- The a posteriori leakage bound is an explicit formula in three real numbers.
example (μ b y : ℝ) :
    Coulomb.Residual.eps μ b y = 3 * (Real.sqrt (24 * y) + |μ + b|) ^ 2 / (2 * (-1/2 - μ) ^ 2) := rfl
example : Coulomb.Residual.bStar = 0.527751016544377 := rfl
example (f : Wave 2) : Coulomb.Residual.J f = ∑ s, ∫ x : Pos 2, ‖f s x‖ ^ 2 /
    (‖x 0‖⁻¹ * ‖x 1‖⁻¹ + ‖x 0‖⁻¹ * ‖x 0 - x 1‖⁻¹ + ‖x 1‖⁻¹ * ‖x 0 - x 1‖⁻¹) := rfl
-- The trial `psi` is normalized, and `force b` is its true weak residual `(H + b) psi`.
example : ip Coulomb.Hydride.Witness.psi.u Coulomb.Hydride.Witness.psi.u = 1 :=
  Coulomb.Hydride.Witness.normalized
example (b : ℝ) (v : Coulomb.Dom oneProton 2) :
    energyForm v Coulomb.Hydride.Witness.psi + (b : ℂ) * ip v.u Coulomb.Hydride.Witness.psi.u =
      ip v.u (Coulomb.Hydride.Witness.force b) := Coulomb.Hydride.Witness.physical b v

/-- `Coulomb.Hydride.g1`, written out in full.
    (1, 2) the affinity interval, (3) the computed leakage bound of the trial,
    (4) ONE exact ground vector with: unit norm, singlet spin, the eigen-equation,
    the gap to -1/2 on its orthogonal complement, overlap with the trial, and eight moments. -/
theorem g1_unfolded :
    (0.0277510165 : ℝ) < -1/2 - Emin oneProton 2 ∧
    -1/2 - Emin oneProton 2 < (0.027751071 : ℝ) ∧
    3 * (Real.sqrt (24 * Coulomb.Residual.J (Coulomb.Hydride.Witness.force 0.527751016544377)) +
        |energy Coulomb.Hydride.Witness.psi + 0.527751016544377|) ^ 2 /
      (2 * (-1/2 - energy Coulomb.Hydride.Witness.psi) ^ 2) < (0.000002 : ℝ) ∧
    ∃ a : Coulomb.Dom oneProton 2,
      ip a.u a.u = 1 ∧
      (a.u ![0,0] = 0 ∧ a.u ![1,1] = 0 ∧ a.u ![0,1] = -a.u ![1,0]) ∧
      (∀ b : Coulomb.Dom oneProton 2, energyForm b a = (Emin oneProton 2 : ℂ) * ip b.u a.u) ∧
      (∀ b : Coulomb.Dom oneProton 2, ip a.u b.u = 0 → -1/2 * (ip b.u b.u).re ≤ energy b) ∧
      1 - ‖ip a.u Coulomb.Hydride.Witness.psi.u‖ ^ 2 < (0.000001957395 : ℝ) ∧
      tailCount 19 a.u < 0.000422078 ∧
      tailCount 24 a.u < 0.000060 ∧
      tailCount 30 a.u < 0.0000114882 ∧
      tailCount 40 a.u < 0.0000046 ∧
      clippedMoment 38 2 a.u < 25 ∧
      clippedMoment 46 2 a.u < 25 ∧
      clippedMoment 38 4 a.u < 1600 ∧
      clippedDipole 38 a.u < 23.4830 := by
  obtain ⟨h1, h2, h3, a, ha⟩ := Coulomb.Hydride.g1
  exact ⟨h1, h2, h3, a, ha.unit, ha.spin, ha.eigen, ha.gap, ha.leakage, ha.moments⟩

/-- Referee corollary: the same interval for the H⁻ energy itself. -/
theorem hydride_energy_interval :
    (-0.527751071 : ℝ) < Emin oneProton 2 ∧ Emin oneProton 2 < (-0.5277510165 : ℝ) := by
  obtain ⟨h1, h2, -⟩ := g1_unfolded
  constructor <;> norm_num at h1 h2 ⊢ <;> linarith

/-! ## 5. Threshold supplement: quantitative escape -/

/-- Energy above the 14-electron energy costs at least a fixed multiple of the
    probability that all 15 electrons stay within `R` bohr of the origin. Any real `R`. -/
theorem i9_bound_unfolded (R : ℝ) (a : Coulomb.Dom nineProtons 15) :
    0.344360554309 / (R + 22000.00016) * allInside a.u R ≤
      energy a - Emin nineProtons 14 * (ip a.u a.u).re :=
  Coulomb.Threshold.i9_bound R a

theorem int3_bound_unfolded (R : ℝ) (a : Coulomb.Dom twelveProtons 20) :
    0.564415097 / (R + 13000.00021) * allInside a.u R ≤
      energy a - Emin twelveProtons 19 * (ip a.u a.u).re :=
  Coulomb.Threshold.int3_bound R a

/-- Every normalized minimizing sequence: the all-inside probability tends to zero. -/
theorem i9_escape_unfolded (v : ℕ → Coulomb.Dom nineProtons 15)
    (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 15)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0) :=
  Coulomb.Threshold.i9_escape unit minimizing R hR

theorem int3_escape_unfolded (v : ℕ → Coulomb.Dom twelveProtons 20)
    (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin twelveProtons 20)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0) :=
  Coulomb.Threshold.int3_escape unit minimizing R hR

/-- `Coulomb.Threshold.Escaping`, unfolded: one sequence that works for every radius. -/
theorem both_escape_unfolded :
    (∃ v : ℕ → Coulomb.Dom twelveProtons 20, (∀ j, ip (v j).u (v j).u = 1) ∧
      (∀ j, Emin twelveProtons 20 < energy (v j) ∧
        energy (v j) < Emin twelveProtons 20 + 1 / ((j : ℝ) + 1)) ∧
      Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin twelveProtons 20)) ∧
      ∀ R : ℝ, 0 ≤ R → Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0)) ∧
    (∃ v : ℕ → Coulomb.Dom nineProtons 15, (∀ j, ip (v j).u (v j).u = 1) ∧
      (∀ j, Emin nineProtons 15 < energy (v j) ∧
        energy (v j) < Emin nineProtons 15 + 1 / ((j : ℝ) + 1)) ∧
      Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 15)) ∧
      ∀ R : ℝ, 0 ≤ R → Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0)) :=
  Coulomb.Threshold.both_escape

/-- Referee lemma, proved here: the two events split the total probability. -/
theorem inside_add_outside {n : ℕ} (u : Wave n) (R : ℝ) :
    allInside u R + someOutside u R = (ip u u).re := by
  have hm : MeasurableSet {x : Pos n | ∀ i, ‖x i‖ ≤ R} :=
    (Coulomb.Threshold.compact_inside n R).measurableSet
  have hc : {x : Pos n | ∃ i, R < ‖x i‖} = {x : Pos n | ∀ i, ‖x i‖ ≤ R}ᶜ := by
    ext x
    simp
  have hs : (ip u u).re = ∑ s, ‖u s‖ ^ 2 := Coulomb.mass u
  rw [hs, allInside, someOutside, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun s _ => ?_
  rw [hc, Coulomb.norm_sq_integral]
  exact integral_add_compl hm (Lp.memLp (u s)).norm.integrable_sq

/-- Referee corollary in plain physical words: along every normalized minimizing sequence,
    the probability that at least one electron is farther than `R` bohr tends to one. -/
theorem i9_some_electron_leaves (v : ℕ → Coulomb.Dom nineProtons 15)
    (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 15)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => someOutside (v j).u R) atTop (𝓝 1) := by
  have h := i9_escape_unfolded v unit minimizing R hR
  have e : (fun j => someOutside (v j).u R) = fun j => 1 - allInside (v j).u R := by
    funext j
    have hj := inside_add_outside (v j).u R
    rw [unit j, Complex.one_re] at hj
    linarith
  rw [e]
  simpa using tendsto_const_nhds.sub h

theorem int3_some_electron_leaves (v : ℕ → Coulomb.Dom twelveProtons 20)
    (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin twelveProtons 20)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => someOutside (v j).u R) atTop (𝓝 1) := by
  have h := int3_escape_unfolded v unit minimizing R hR
  have e : (fun j => someOutside (v j).u R) = fun j => 1 - allInside (v j).u R := by
    funext j
    have hj := inside_add_outside (v j).u R
    rw [unit j, Complex.one_re] at hj
    linarith
  rw [e]
  simpa using tendsto_const_nhds.sub h

/-- Referee corollary: the explicit bound for a normalized state. -/
theorem i9_inside_probability_bound (R : ℝ) (hR : 0 ≤ R) (a : Coulomb.Dom nineProtons 15)
    (unit : ip a.u a.u = 1) :
    allInside a.u R ≤ (energy a - Emin nineProtons 15) * (R + 22000.00016) / 0.344360554309 := by
  have h := i9_bound_unfolded R a
  rw [unit, Complex.one_re, mul_one, ← i9_unfolded.2.2.1] at h
  have hp : (0 : ℝ) < R + 22000.00016 := by linarith
  have hne : R + 22000.00016 ≠ 0 := hp.ne'
  have hc : (0 : ℝ) < 0.344360554309 := by norm_num
  have h2 := mul_le_mul_of_nonneg_right h hp.le
  rw [le_div_iff₀ hc]
  calc allInside a.u R * 0.344360554309
      = 0.344360554309 / (R + 22000.00016) * allInside a.u R * (R + 22000.00016) := by
        field_simp
    _ ≤ (energy a - Emin nineProtons 15) * (R + 22000.00016) := h2

/-! ## 6. The quantitative margins (`I9Reserves`, `Int3Reserves`) -/

/-- The two physical drop margins for nine protons, as decimals in Hartree. -/
theorem i9_drop_margins :
    Emin nineProtons 14 + 0.009901791494 ≤ Emin nineProtons 13 ∧
    Emin nineProtons 16 + 0.000046891293 ≤ Emin nineProtons 14 := by
  have h : Emin nineProtons 14 + 9901791494 / 10 ^ 12 ≤ Emin nineProtons 13 ∧
      Emin nineProtons 16 + 46891293 / 10 ^ 12 ≤ Emin nineProtons 14 := I9Reserves.drops
  constructor <;> norm_num at h ⊢ <;> linarith [h.1, h.2]

/-- The two physical drop margins for twelve protons, as decimals in Hartree. -/
theorem int3_drop_margins :
    Emin twelveProtons 19 + 0.008698971 ≤ Emin twelveProtons 18 ∧
    Emin twelveProtons 21 + 0.000091445 ≤ Emin twelveProtons 19 := by
  have h : Emin twelveProtons 19 + 8698971 / 10 ^ 9 ≤ Emin twelveProtons 18 ∧
      Emin twelveProtons 21 + 91445 / 10 ^ 9 ≤ Emin twelveProtons 19 := Int3Reserves.drops
  constructor <;> norm_num at h ⊢ <;> linarith [h.1, h.2]

-- The three localization margins are statements inside the proof's partition of unity.
-- The targets they refer to, unfolded.
example (x : Pos 15) : Coulomb.NineOuter.markedTarget x =
    Emin nineProtons 14 + 0.344360554309 / Coulomb.Soft.high x + 980 / (Coulomb.Soft.high x) ^ 2 := rfl
example (z : Pos 15) : I9Reserves.pairTarget z =
    Emin nineProtons 14 + 3966675471 / 10 ^ 12 + 980 / (Coulomb.Soft.high z) ^ 2 := rfl
example : Coulomb.NineOuter.interior = -0.102200412921 - Coulomb.offset Coulomb.i9 := rfl
example (x : Pos 20) : Coulomb.Outer.markedTarget x =
    Emin twelveProtons 19 + 0.564415097 / Coulomb.Soft.high x + 1300 / (Coulomb.Soft.high x) ^ 2 := rfl
-- `localPrice X G u` is the integral of the energy density of `u` at the local level `G x`.
example {m n : ℕ} (X : Fin m → R3) (G : Pos n → ℝ) (u : Coulomb.Smooth n) :
    Coulomb.localPrice X G u = ∑ s, ∫ x,
      ((∑ i, ∑ k, ‖fderiv ℝ (u.f s) x (Pi.single i (EuclideanSpace.single k 1))‖ ^ 2) / 2
        + coulomb X x * ‖u.f s x‖ ^ 2 - G x * ‖u.f s x‖ ^ 2) := rfl

end Referee

/-! ## 7. Signatures and axioms, printed for the log -/

#check @Coulomb.i9_theorem
#check @Coulomb.int3_theorem
#check @Coulomb.molecular_results
#check @Coulomb.Hydride.g1
#check @Coulomb.Threshold.i9_bound
#check @Coulomb.Threshold.int3_bound
#check @Coulomb.Threshold.i9_escape
#check @Coulomb.Threshold.int3_escape
#check @Coulomb.Threshold.both_escape
#check @I9Reserves.drops
#check @I9Reserves.inner
#check @I9Reserves.one
#check @I9Reserves.many
#check @Int3Reserves.drops
#check @Int3Reserves.inner
#check @Int3Reserves.one
#check @Int3Reserves.many

#print axioms Coulomb.i9_theorem
#print axioms Coulomb.int3_theorem
#print axioms Coulomb.molecular_results
#print axioms Coulomb.Hydride.g1
#print axioms Coulomb.Hydride.exact_ground
#print axioms Coulomb.Threshold.i9_bound
#print axioms Coulomb.Threshold.int3_bound
#print axioms Coulomb.Threshold.i9_escape
#print axioms Coulomb.Threshold.int3_escape
#print axioms Coulomb.Threshold.both_escape
#print axioms I9Reserves.drops
#print axioms I9Reserves.inner
#print axioms I9Reserves.one
#print axioms I9Reserves.many
#print axioms Int3Reserves.drops
#print axioms Int3Reserves.inner
#print axioms Int3Reserves.one
#print axioms Int3Reserves.many
#print axioms Referee.i9_unfolded
#print axioms Referee.i9_no_ground_state
#print axioms Referee.i9_not_convex
#print axioms Referee.int3_unfolded
#print axioms Referee.int3_no_ground_state
#print axioms Referee.int3_not_convex
#print axioms Referee.both_unfolded
#print axioms Referee.g1_unfolded
#print axioms Referee.hydride_energy_interval
#print axioms Referee.i9_bound_unfolded
#print axioms Referee.int3_bound_unfolded
#print axioms Referee.i9_escape_unfolded
#print axioms Referee.int3_escape_unfolded
#print axioms Referee.both_escape_unfolded
#print axioms Referee.inside_add_outside
#print axioms Referee.i9_some_electron_leaves
#print axioms Referee.int3_some_electron_leaves
#print axioms Referee.i9_inside_probability_bound
#print axioms Referee.i9_drop_margins
#print axioms Referee.int3_drop_margins
