import M2Cert

/-!
# M2CertWrongCrisp: negative control NC-0, second pass.

Nine false restatements in `M2CertWrong.lean` (W25, W26, W31 to W36, W38) are refused by Lean
through a resource limit (heartbeats or recursion depth), because Lean tries to unfold real
number arithmetic before it gives up. That is a refusal, but not a clear one.

Here the same nine changes are checked again with `with_reducible`. Lean then compares the
two statements without unfolding arithmetic. Each false block must fail with a plain type
mismatch, and each true twin (`MUST_PASS`), written in exactly the same way, must pass.
Statements use Astra's own names, or the definitions unfolded by `unfold`, so no step
depends on a long unfolding.
-/
open MeasureTheory Filter Coulomb
open scoped Topology

noncomputable section
namespace RefereeCrisp

/-! ## Threshold bound, nine protons -/

-- P51 MUST_PASS the proved bound
example (R : ℝ) (a : Dom i9 15) :
    0.344360554309 / (R + 22000.00016) * Threshold.innerMass a.u R ≤
      q a - E i9 14 * (dot a.u a.u).re := by
  with_reducible exact Threshold.i9_bound R a

-- W51 MUST_FAIL (W31) the constant raised in the last digit
example (R : ℝ) (a : Dom i9 15) :
    0.344360554310 / (R + 22000.00016) * Threshold.innerMass a.u R ≤
      q a - E i9 14 * (dot a.u a.u).re := by
  with_reducible exact Threshold.i9_bound R a

-- W52 MUST_FAIL (W32) the smoothing offset dropped from the denominator
example (R : ℝ) (a : Dom i9 15) :
    0.344360554309 / (R + 22000) * Threshold.innerMass a.u R ≤
      q a - E i9 14 * (dot a.u a.u).re := by
  with_reducible exact Threshold.i9_bound R a

-- W54 MUST_FAIL (W34) the twelve-proton constants claimed for nine protons
example (R : ℝ) (a : Dom i9 15) :
    0.564415097 / (R + 13000.00021) * Threshold.innerMass a.u R ≤
      q a - E i9 14 * (dot a.u a.u).re := by
  with_reducible exact Threshold.i9_bound R a

-- P53 MUST_PASS the proved bound with the event "all electrons inside" written out
example (R : ℝ) (a : Dom i9 15) :
    0.344360554309 / (R + 22000.00016) *
        (∑ s, ∫ x in {x : Pos 15 | ∀ i, ‖x i‖ ≤ R}, ‖a.u s x‖ ^ 2) ≤
      q a - E i9 14 * (dot a.u a.u).re := by
  have h := Threshold.i9_bound R a
  unfold Threshold.innerMass Threshold.inside at h
  with_reducible exact h

-- W53 MUST_FAIL (W33) the event "at least one electron inside"
example (R : ℝ) (a : Dom i9 15) :
    0.344360554309 / (R + 22000.00016) *
        (∑ s, ∫ x in {x : Pos 15 | ∃ i, ‖x i‖ ≤ R}, ‖a.u s x‖ ^ 2) ≤
      q a - E i9 14 * (dot a.u a.u).re := by
  have h := Threshold.i9_bound R a
  unfold Threshold.innerMass Threshold.inside at h
  with_reducible exact h

/-! ## Threshold bound, twelve protons -/

-- P58 MUST_PASS the proved bound
example (R : ℝ) (a : Dom int3 20) :
    0.564415097 / (R + 13000.00021) * Threshold.innerMass a.u R ≤
      q a - E int3 19 * (dot a.u a.u).re := by
  with_reducible exact Threshold.int3_bound R a

-- W58 MUST_FAIL (W38) the constant raised in the last digit
example (R : ℝ) (a : Dom int3 20) :
    0.564415098 / (R + 13000.00021) * Threshold.innerMass a.u R ≤
      q a - E int3 19 * (dot a.u a.u).re := by
  with_reducible exact Threshold.int3_bound R a

/-! ## Escape -/

-- P55 MUST_PASS the proved escape statement (the sequence is passed by name)
example (v : ℕ → Dom i9 15) (unit : ∀ j, dot (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => q (v j)) atTop (𝓝 (E i9 15)))
    (R : ℝ) (hR : 0 ≤ R) : Tendsto (fun j => Threshold.innerMass (v j).u R) atTop (𝓝 0) := by
  with_reducible exact Threshold.i9_escape (v := v) unit minimizing R hR

-- W55 MUST_FAIL (W35) escape claimed for 14 electrons, where a ground state exists
example (v : ℕ → Dom i9 14) (unit : ∀ j, dot (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => q (v j)) atTop (𝓝 (E i9 14)))
    (R : ℝ) (hR : 0 ≤ R) : Tendsto (fun j => Threshold.innerMass (v j).u R) atTop (𝓝 0) := by
  with_reducible exact Threshold.i9_escape (v := v) unit minimizing R hR

-- P56 MUST_PASS the proved escape statement with the event written out
example (v : ℕ → Dom i9 15) (unit : ∀ j, dot (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => q (v j)) atTop (𝓝 (E i9 15)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => ∑ s, ∫ x in {x : Pos 15 | ∀ i, ‖x i‖ ≤ R}, ‖(v j).u s x‖ ^ 2) atTop (𝓝 0) := by
  have h := Threshold.i9_escape unit minimizing R hR
  unfold Threshold.innerMass Threshold.inside at h
  with_reducible exact h

-- W56 MUST_FAIL (W36) escape claimed for the event "at least one electron inside"
example (v : ℕ → Dom i9 15) (unit : ∀ j, dot (v j).u (v j).u = 1)
    (minimizing : Tendsto (fun j => q (v j)) atTop (𝓝 (E i9 15)))
    (R : ℝ) (hR : 0 ≤ R) :
    Tendsto (fun j => ∑ s, ∫ x in {x : Pos 15 | ∃ i, ‖x i‖ ≤ R}, ‖(v j).u s x‖ ^ 2) atTop (𝓝 0) := by
  have h := Threshold.i9_escape unit minimizing R hR
  unfold Threshold.innerMass Threshold.inside at h
  with_reducible exact h

/-! ## Hydride tail count and clipped moment -/

-- P61 MUST_PASS the first proved tail count
example (a : Dom proton 2) (h : Hydride.Ground a) :
    Residual.expect (Residual.count 19) a.u < 0.000422078 := by
  have h1 := h.moments.1
  with_reducible exact h1

-- W61 MUST_FAIL (W25) tail count radius 20 instead of 19
example (a : Dom proton 2) (h : Hydride.Ground a) :
    Residual.expect (Residual.count 20) a.u < 0.000422078 := by
  have h1 := h.moments.1
  with_reducible exact h1

-- P62 MUST_PASS the proved clipped second moment
example (a : Dom proton 2) (h : Hydride.Ground a) :
    Residual.expect (Residual.limited 38 2) a.u < 25 := by
  have h5 := h.moments.2.2.2.2.1
  with_reducible exact h5

-- W62 MUST_FAIL (W26) the second moment claimed without clipping
example (a : Dom proton 2) (h : Hydride.Ground a) :
    Residual.expect (Residual.radius 2) a.u < 25 := by
  have h5 := h.moments.2.2.2.2.1
  with_reducible exact h5

end RefereeCrisp
