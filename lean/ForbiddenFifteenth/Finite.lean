import ForbiddenFifteenth.Data

/-!
# Exact geometry and reserve comparisons

The proofs below use kernel evaluation of closed statements. The local
finite quantifier splits off index zero, then recurses on the successors.
It needs no classical principle and never uses an external evaluator.
-/

namespace ForbiddenFifteenth

private def checkAll :
    (n : Nat) → (P : Fin n → Prop) → ((i : Fin n) → Decidable (P i)) → Decidable (∀ i, P i)
  | 0, _, _ => .isTrue (fun i => i.elim0)
  | n+1, P, d =>
    match d ⟨0, Nat.succ_pos n⟩ with
    | .isFalse no => .isFalse (fun all => no (all _))
    | .isTrue first =>
      match checkAll n (fun i => P i.succ) (fun i => d i.succ) with
      | .isFalse no => .isFalse (fun all => no (fun i => all i.succ))
      | .isTrue rest => .isTrue (fun i =>
        match i with
        | ⟨0, _⟩ => first
        | ⟨j+1, h⟩ => rest ⟨j, Nat.lt_of_succ_lt_succ h⟩)

local instance (priority := high) {n : Nat} (P : Fin n → Prop) [d : (i : Fin n) → Decidable (P i)] :
    Decidable (∀ i, P i) := checkAll n P d

/-- Every unordered index pair occurs as i < j. A witness gives the exact minimum. -/
structure Geometry.Valid (g : Geometry) : Prop where
  pairs : ∀ i j : Fin g.sites.length, i < j →
    g.minSq ≤ (g.sites.get i).distSq (g.sites.get j)
  radii : ∀ i : Fin g.sites.length,
    (g.sites.get i).distSq ⟨0, 0, 0⟩ ≤ g.radius^2
  attained : ∃ i j : Fin g.sites.length, i < j ∧
    (g.sites.get i).distSq (g.sites.get j) = g.minSq
  positive : 0 < g.siteR ∧ 0 < g.trialR ∧ 0 < g.radius ∧ 0 < g.spacing10
  spacing : g.spacing10^2 < 100 * g.minSq
  siteBalls : 10 * (2 * g.siteR) < g.spacing10
  trialBalls : 10 * (2 * g.trialR) < g.spacing10

theorem i9GeometryValid : i9Geometry.Valid where
  pairs := by decide
  radii := by decide
  attained := ⟨⟨2, by decide⟩, ⟨5, by decide⟩, by decide, by decide⟩
  positive := by decide
  spacing := by decide
  siteBalls := by decide
  trialBalls := by decide

theorem int3GeometryValid : int3Geometry.Valid where
  pairs := by decide
  radii := by decide
  attained := ⟨⟨1, by decide⟩, ⟨7, by decide⟩, by decide, by decide⟩
  positive := by decide
  spacing := by decide
  siteBalls := by decide
  trialBalls := by decide

theorem geometrySizes :
    i9.geo.sites.length = 9 ∧ int3.geo.sites.length = 12 ∧
    i9.geo.sites.length * (i9.geo.sites.length - 1) = 2 * 36 ∧
    int3.geo.sites.length * (int3.geo.sites.length - 1) = 2 * 66 ∧
    100 * i9.geo.minSq > 838^2 ∧ int3.geo.minSq ≥ 146^2 ∧
    2 * int3.geo.siteR < 146 ∧ 2 * int3.geo.trialR < 146 := by decide

namespace Ledger

/- Let k stand for scale * K in the closed unit interval [kCeil - 1, kCeil].
   The three quotients have integer numerators and positive denominators.
   Here a* = 3/10, b* = 9/20 and K = (36 + 481 N) π² / 72.
   The singleton numerator decreases in k. The two costs increase in k.
   We check the rounding at both endpoints by cross multiplication.
   The interval input for K itself is proved by the external verifiers. -/

def singleDen (c : Ledger) : Int :=
  29 * (c.geo.switchD - c.geo.radius) * c.geo.switchD

def singleNum (c : Ledger) (k : Int) : Int :=
  let d := c.geo.switchD
  let r := c.geo.radius
  20 * (Int.ofNat c.missing - 1) * c.scale * (d - r) * d -
    29 * Int.ofNat c.geo.sites.length * c.scale * d^2 - 29 * k * (d - r)

def multiDen (c : Ledger) : Int :=
  c.geo.switchD^2 * (3 * c.geo.switchD - 10 * c.geo.radius)

def multiNum (c : Ledger) (k : Int) : Int :=
  20 * Int.ofNat c.geo.sites.length * c.scale * c.geo.switchD^2 +
    k * (3 * c.geo.switchD - 10 * c.geo.radius)

def switchDen (c : Ledger) : Int :=
  (36 + 481 * Int.ofNat c.missing) * c.geo.switchD^2

structure Rounding (c : Ledger) : Prop where
  distances : c.geo.radius < c.geo.switchD ∧ 10 * c.geo.radius < 3 * c.geo.switchD
  denominators : 0 < c.singleDen ∧ 0 < c.multiDen ∧ 0 < c.switchDen
  singleFloor : c.single * c.singleDen ≤ c.singleNum c.kCeil ∧
    c.singleNum (c.kCeil - 1) < (c.single + 1) * c.singleDen
  multiCeil : (c.multiCost - 1) * c.multiDen < c.multiNum (c.kCeil - 1) ∧
    c.multiNum c.kCeil ≤ c.multiCost * c.multiDen
  switchCeil : (c.switchCost - 1) * c.switchDen < 9 * (c.kCeil - 1) ∧
    9 * c.kCeil ≤ c.switchCost * c.switchDen

structure Prepared (c : Ledger) : Prop where
  geometry : c.geo.Valid
  rounding : c.Rounding
  units : 0 < c.scale
  fractions : 0 ≤ c.shellPermille ∧ 0 ≤ c.touchPermille ∧
    c.shellPermille + c.touchPermille < 1000
  affinity : 0 < affinityLo ∧ affinityLo < affinityHi

structure Reserves (c : Ledger) : Prop where
  priorBinding : c.upperPrev < c.lowerEarly
  innerComparison : c.upperPrev < c.lowerInner
  pairBinding : c.upperNext < c.lowerPrev
  positive : 0 < c.prior ∧ 0 < c.inner ∧ 0 < c.pair ∧ 0 < c.single ∧ 0 < c.multi

end Ledger

theorem i9Prepared : i9.Prepared where
  geometry := i9GeometryValid
  rounding := by constructor <;> decide
  units := by decide
  fractions := by decide
  affinity := by decide

theorem int3Prepared : int3.Prepared where
  geometry := int3GeometryValid
  rounding := by constructor <;> decide
  units := by decide
  fractions := by decide
  affinity := by decide

theorem i9Reserves : i9.Reserves := by constructor <;> decide
theorem int3Reserves : int3.Reserves := by constructor <;> decide

/-- Exact equalities in 10^(-12) Ha, with the singleton coefficient in the same scale. -/
theorem i9Values :
    i9.missing = 15 ∧ i9.scale = 10^12 ∧ i9.lowerInner = -102200423117 ∧
    i9.prior = 9901791494 ∧ i9.inner = 27147825 ∧ i9.pair = 46891293 ∧
    i9.single = 344360554309 ∧ i9.multi = 3966675471 := by decide

/-- Exact equalities in 10^(-9) Ha, with the singleton coefficient in the same scale. -/
theorem int3Values :
    int3.missing = 20 ∧ int3.scale = 10^9 ∧ int3.lowerInner = -131637564 ∧
    int3.prior = 8698971 ∧ int3.inner = 90891 ∧ int3.pair = 91445 ∧
    int3.single = 564415097 ∧ int3.multi = 1720473 := by decide

end ForbiddenFifteenth
