import M2Cert

/-!
# M2CertWrong: negative control NC-0. False or unproved restatements.

Every block tagged `MUST_FAIL` changes ONE thing in a statement that Lean accepts in
`M2Cert.lean`. Lean must reject each of them. Every block tagged `MUST_PASS` is the
unchanged twin of the blocks after it. It shows that the shape is right, so the one change
is the only reason for the rejection. The script `check_wrong.py` counts the errors per block.
-/
open MeasureTheory Filter Referee
open scoped Topology

noncomputable section
namespace RefereeWrong

/-- The seven clauses of Theorem 1 with three of them as parameters. -/
def NineShape (top : ℕ) (drop14 flat15 drop16 kernel15 : Prop) : Prop :=
  (∀ n : ℕ, n ≤ top → (energies nineProtons n).Nonempty ∧ BddBelow (energies nineProtons n)) ∧
  drop14 ∧ flat15 ∧ drop16 ∧ kernel15 ∧
  (∃ u : Wave 14, ip u u = 1 ∧ eigenvector nineProtons (Emin nineProtons 14) u) ∧
  (∃ u : Wave 16, ip u u = 1 ∧ eigenvector nineProtons (Emin nineProtons 16) u)

/-- One coordinate changed: the first proton at x = -94 instead of -93. -/
def nineProtonsMoved : Fin 9 → R3 :=
  ![pt (-94) 0 0, pt 93 0 0, pt (-224) 136 0, pt 224 136 0, pt 0 (-235) 0,
    pt (-212) 53 0, pt 212 53 0, pt 0 69 0, pt 0 (-133) 0]

/-! ## Theorem 1 (I9) -/

-- P01 MUST_PASS the true shape
example : NineShape 16 (Emin nineProtons 14 < Emin nineProtons 13)
    (Emin nineProtons 15 = Emin nineProtons 14) (Emin nineProtons 16 < Emin nineProtons 14)
    (∀ u : Wave 15, eigenvector nineProtons (Emin nineProtons 15) u ↔ u = 0) :=
  Coulomb.i9_theorem

-- W01 MUST_FAIL electron number 14 instead of 15
example : Coulomb.missing Coulomb.i9 14 := Coulomb.i9_theorem

-- W02 MUST_FAIL electron number 16 instead of 15
example : Coulomb.missing Coulomb.i9 16 := Coulomb.i9_theorem

-- W03 MUST_FAIL one proton moved by one bohr
example : Coulomb.missing nineProtonsMoved 15 := Coulomb.i9_theorem

-- W04 MUST_FAIL the strict drop at 14 weakened to a non-strict one
example : NineShape 16 (Emin nineProtons 14 ≤ Emin nineProtons 13)
    (Emin nineProtons 15 = Emin nineProtons 14) (Emin nineProtons 16 < Emin nineProtons 14)
    (∀ u : Wave 15, eigenvector nineProtons (Emin nineProtons 15) u ↔ u = 0) :=
  Coulomb.i9_theorem

-- W05 MUST_FAIL the fifteenth electron claimed to lower the energy
example : NineShape 16 (Emin nineProtons 14 < Emin nineProtons 13)
    (Emin nineProtons 15 < Emin nineProtons 14) (Emin nineProtons 16 < Emin nineProtons 14)
    (∀ u : Wave 15, eigenvector nineProtons (Emin nineProtons 15) u ↔ u = 0) :=
  Coulomb.i9_theorem

-- W06 MUST_FAIL a 15-electron ground state claimed to exist
example : NineShape 16 (Emin nineProtons 14 < Emin nineProtons 13)
    (Emin nineProtons 15 = Emin nineProtons 14) (Emin nineProtons 16 < Emin nineProtons 14)
    (∃ u : Wave 15, ip u u = 1 ∧ eigenvector nineProtons (Emin nineProtons 15) u) :=
  Coulomb.i9_theorem

-- W07 MUST_FAIL the drop claimed at 17 electrons instead of 16
example : NineShape 16 (Emin nineProtons 14 < Emin nineProtons 13)
    (Emin nineProtons 15 = Emin nineProtons 14) (Emin nineProtons 17 < Emin nineProtons 14)
    (∀ u : Wave 15, eigenvector nineProtons (Emin nineProtons 15) u ↔ u = 0) :=
  Coulomb.i9_theorem

-- W08 MUST_FAIL the kernel clause stated at the wrong energy (13-electron energy)
example : NineShape 16 (Emin nineProtons 14 < Emin nineProtons 13)
    (Emin nineProtons 15 = Emin nineProtons 14) (Emin nineProtons 16 < Emin nineProtons 14)
    (∀ u : Wave 15, eigenvector nineProtons (Emin nineProtons 13) u ↔ u = 0) :=
  Coulomb.i9_theorem

/-! ## The hydrogen anion input -/

-- P21 MUST_PASS the proved lower end of the affinity interval
example : (0.0277510165 : ℝ) < -1/2 - Emin oneProton 2 := Coulomb.Hydride.g1.1

-- W21 MUST_FAIL lower end raised in the last digit (this statement is false)
example : (0.0277510166 : ℝ) < -1/2 - Emin oneProton 2 := Coulomb.Hydride.g1.1

-- P22 MUST_PASS the proved upper end of the affinity interval
example : -1/2 - Emin oneProton 2 < (0.027751071 : ℝ) := Coulomb.Hydride.g1.2.1

-- W22 MUST_FAIL upper end lowered in the last digit
example : -1/2 - Emin oneProton 2 < (0.027751070 : ℝ) := Coulomb.Hydride.g1.2.1

-- W23 MUST_FAIL the strict lower end weakened to a non-strict one
example : (0.0277510165 : ℝ) ≤ -1/2 - Emin oneProton 2 := Coulomb.Hydride.g1.1

-- P24 MUST_PASS the proved overlap with the trial
example (a : Coulomb.Dom oneProton 2) (h : Coulomb.Hydride.Ground a) :
    1 - ‖ip a.u Coulomb.Hydride.Witness.psi.u‖ ^ 2 < (0.000001957395 : ℝ) := h.leakage

-- W24 MUST_FAIL overlap bound lowered in the last digit
example (a : Coulomb.Dom oneProton 2) (h : Coulomb.Hydride.Ground a) :
    1 - ‖ip a.u Coulomb.Hydride.Witness.psi.u‖ ^ 2 < (0.000001957394 : ℝ) := h.leakage

-- P25 MUST_PASS the first proved tail count
example (a : Coulomb.Dom oneProton 2) (h : Coulomb.Hydride.Ground a) :
    tailCount 19 a.u < 0.000422078 := h.moments.1

-- W25 MUST_FAIL tail count radius 20 instead of 19
example (a : Coulomb.Dom oneProton 2) (h : Coulomb.Hydride.Ground a) :
    tailCount 20 a.u < 0.000422078 := h.moments.1

-- W27 MUST_FAIL tail count bound lowered in the last digit
example (a : Coulomb.Dom oneProton 2) (h : Coulomb.Hydride.Ground a) :
    tailCount 19 a.u < 0.000422077 := h.moments.1

-- W26 MUST_FAIL the moment claimed without clipping
example (a : Coulomb.Dom oneProton 2) (h : Coulomb.Hydride.Ground a) :
    expectation (fun x => ‖x 0‖ ^ 2 + ‖x 1‖ ^ 2) a.u < 25 := h.moments.2.2.2.2.1

/-! ## The physical drop margins -/

-- P41 MUST_PASS
example : Emin nineProtons 14 + 9901791494 / 10 ^ 12 ≤ Emin nineProtons 13 := I9Reserves.drops.1

-- W41 MUST_FAIL margin raised by one picohartree
example : Emin nineProtons 14 + 9901791495 / 10 ^ 12 ≤ Emin nineProtons 13 := I9Reserves.drops.1

-- W42 MUST_FAIL the margin claimed for the wrong pair of electron numbers
example : Emin nineProtons 15 + 9901791494 / 10 ^ 12 ≤ Emin nineProtons 14 := I9Reserves.drops.1

/-! ## Theorem 2 (Int3) -/

-- P11 MUST_PASS
example : Coulomb.missing twelveProtons 20 := Coulomb.int3_theorem

-- W11 MUST_FAIL electron number 19 instead of 20
example : Coulomb.missing twelveProtons 19 := Coulomb.int3_theorem

-- W12 MUST_FAIL electron number 21 instead of 20
example : Coulomb.missing twelveProtons 21 := Coulomb.int3_theorem

-- W13 MUST_FAIL the nine-proton geometry with the twelve-proton theorem
example : Coulomb.missing nineProtons 20 := Coulomb.int3_theorem

-- W14 MUST_FAIL the twelve-proton statement from the nine-proton theorem
example : Coulomb.Int3 := Coulomb.i9_theorem

-- W15 MUST_FAIL the twentieth electron claimed to lower the energy
example : Emin twelveProtons 20 < Emin twelveProtons 19 := Coulomb.int3_theorem.2.2.1

-- W16 MUST_FAIL a 20-electron ground state claimed to exist
example : ∃ u : Wave 20, ip u u = 1 ∧ eigenvector twelveProtons (Emin twelveProtons 20) u :=
  Coulomb.int3_theorem.2.2.2.2.1

-- P43 MUST_PASS
example : Emin twelveProtons 21 + 91445 / 10 ^ 9 ≤ Emin twelveProtons 19 := Int3Reserves.drops.2

-- W43 MUST_FAIL margin raised by one nanohartree
example : Emin twelveProtons 21 + 91446 / 10 ^ 9 ≤ Emin twelveProtons 19 := Int3Reserves.drops.2

/-! ## Threshold supplement -/

-- P31 MUST_PASS
example (R : ℝ) (a : Coulomb.Dom nineProtons 15) :
    0.344360554309 / (R + 22000.00016) * allInside a.u R ≤
      energy a - Emin nineProtons 14 * (ip a.u a.u).re := Coulomb.Threshold.i9_bound R a

-- W31 MUST_FAIL the constant raised in the last digit
example (R : ℝ) (a : Coulomb.Dom nineProtons 15) :
    0.344360554310 / (R + 22000.00016) * allInside a.u R ≤
      energy a - Emin nineProtons 14 * (ip a.u a.u).re := Coulomb.Threshold.i9_bound R a

-- W32 MUST_FAIL the smoothing offset dropped from the denominator
example (R : ℝ) (a : Coulomb.Dom nineProtons 15) :
    0.344360554309 / (R + 22000) * allInside a.u R ≤
      energy a - Emin nineProtons 14 * (ip a.u a.u).re := Coulomb.Threshold.i9_bound R a

-- W33 MUST_FAIL the event "at least one electron inside" instead of "all electrons inside"
example (R : ℝ) (a : Coulomb.Dom nineProtons 15) :
    0.344360554309 / (R + 22000.00016) *
        (∑ s, ∫ x in {x : Pos 15 | ∃ i, ‖x i‖ ≤ R}, ‖a.u s x‖ ^ 2) ≤
      energy a - Emin nineProtons 14 * (ip a.u a.u).re := Coulomb.Threshold.i9_bound R a

-- W34 MUST_FAIL the twelve-proton constant claimed for nine protons
example (R : ℝ) (a : Coulomb.Dom nineProtons 15) :
    0.564415097 / (R + 13000.00021) * allInside a.u R ≤
      energy a - Emin nineProtons 14 * (ip a.u a.u).re := Coulomb.Threshold.i9_bound R a

-- P35 MUST_PASS
example (v : ℕ → Coulomb.Dom nineProtons 15) (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 15)))
    (R : ℝ) (hR : 0 ≤ R) : Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0) :=
  Coulomb.Threshold.i9_escape unit minimizing R hR

-- W35 MUST_FAIL escape claimed for 14 electrons, where a ground state exists
example (v : ℕ → Coulomb.Dom nineProtons 14) (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 14)))
    (R : ℝ) (hR : 0 ≤ R) : Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0) :=
  Coulomb.Threshold.i9_escape unit minimizing R hR

-- W36 MUST_FAIL escape claimed for the stronger event "some electron inside tends to zero"
example (v : ℕ → Coulomb.Dom nineProtons 15) (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 15)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => ∑ s, ∫ x in {x : Pos 15 | ∃ i, ‖x i‖ ≤ R}, ‖(v j).u s x‖ ^ 2) atTop (𝓝 0) :=
  Coulomb.Threshold.i9_escape unit minimizing R hR

-- W37 MUST_FAIL escape claimed for sequences that only approach a higher energy
example (v : ℕ → Coulomb.Dom nineProtons 15) (unit : ∀ j, ip (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => energy (v j)) atTop (𝓝 (Emin nineProtons 15 + 1)))
    (R : ℝ) (hR : 0 ≤ R) : Tendsto (fun j => allInside (v j).u R) atTop (𝓝 0) :=
  Coulomb.Threshold.i9_escape unit minimizing R hR

-- W38 MUST_FAIL the twelve-proton bound with the constant raised in the last digit
example (R : ℝ) (a : Coulomb.Dom twelveProtons 20) :
    0.564415098 / (R + 13000.00021) * allInside a.u R ≤
      energy a - Emin twelveProtons 19 * (ip a.u a.u).re := Coulomb.Threshold.int3_bound R a

end RefereeWrong
