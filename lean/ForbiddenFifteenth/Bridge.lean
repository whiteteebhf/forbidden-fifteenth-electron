import ForbiddenFifteenth.Finite

/-!
# Conditional deduction from the analytic estimates

R is an abstract ordered energy type and V n is the n-electron form domain.
In the intended interpretation R is the real line. The integer ledger never
discretizes the spectrum. All analytic statements are explicit parameters.
In particular, the localization hypothesis is non-strict and no threshold
equality or eigenvector exclusion is a premise.
-/

namespace ForbiddenFifteenth

universe u v

/-- Just the ordered arithmetic used below. The intended example is R = ℝ. -/
structure EnergyLaws (R : Type u) [LE R] [LT R] [Zero R] [Add R] [Mul R] : Prop where
  antisymm : ∀ {x y : R}, x ≤ y → y ≤ x → x = y
  leTrans : ∀ {x y z : R}, x ≤ y → y ≤ z → x ≤ z
  leLt : ∀ {x y z : R}, x ≤ y → y < z → x < z
  ltLe : ∀ {x y z : R}, x < y → y ≤ z → x < z
  irrefl : ∀ x : R, ¬ x < x
  zeroOrPos : ∀ {x : R}, 0 ≤ x → x = 0 ∨ 0 < x
  addLt : ∀ (z : R) {x y : R}, x < y → z + x < z + y
  addNN : ∀ {x y : R}, 0 ≤ x → 0 ≤ y → 0 ≤ x + y
  addPN : ∀ {x y : R}, 0 < x → 0 ≤ y → 0 < x + y
  addNP : ∀ {x y : R}, 0 ≤ x → 0 < y → 0 < x + y
  mulPN : ∀ {x y : R}, 0 < x → 0 ≤ y → 0 ≤ x * y
  mulPP : ∀ {x y : R}, 0 < x → 0 < y → 0 < x * y

/-- Analytic hypotheses from the paper, specialized to the indicated ledger.
    The kernel predicate includes membership in the operator domain. -/
structure AnalyticBridge (c : Ledger) (R : Type u) [LE R] [LT R] [Zero R] [Add R] [Mul R]
    (V : Nat → Type v) [∀ n, Zero (V n)] where
  order : EnergyLaws R
  E : Nat → R
  kernel : ∀ n, R → V n → Prop
  /-- unit z s represents z/s. offset is the common shift -(U + M/2). -/
  unit : Int → Int → R
  unitZero : ∀ {s : Int}, 0 < s → unit 0 s = 0
  unitLt : ∀ {s x y : Int}, 0 < s → x < y → unit x s < unit y s
  offset : R
  /-- Trial upper bounds and global lower bounds on the adjacent systems. -/
  adjacent : c.Prepared →
    offset + unit c.lowerEarly c.scale ≤ E c.base ∧
    E (c.base + 1) ≤ offset + unit c.upperPrev c.scale ∧
    offset + unit c.lowerPrev c.scale ≤ E (c.base + 1) ∧
    E (c.base + 3) ≤ offset + unit c.upperNext c.scale
  /-- excess z v is q_N[v] - z times the squared norm of v. -/
  excess : R → V c.missing → R
  variational : ∀ z, (∀ v, 0 ≤ excess z v) → z ≤ E c.missing
  zeroMem : ∀ n z, kernel n z 0
  eigenForm : ∀ z v, kernel c.missing z v → excess z v = 0
  /-- The two consequences of the fixed-centre threshold argument used here. -/
  escape : E c.missing ≤ E (c.base + 1)
  hvz : ∀ n, E (n + 1) < E n →
    ∃ v : V (n + 1), v ≠ 0 ∧ kernel (n + 1) (E (n + 1)) v
  /-- Inner and multiple weights are sums of squared norms.
      The singleton weight is the sum of the integrals weighted by 1/T.
      It can be arbitrarily small on normalized states. -/
  innerMass : V c.missing → R
  singleMass : V c.missing → R
  multiMass : V c.missing → R
  nonnegative : ∀ v, 0 ≤ innerMass v ∧ 0 ≤ singleMass v ∧ 0 ≤ multiMass v
  cover : ∀ v, innerMass v = 0 → singleMass v = 0 → multiMass v = 0 → v = 0
  /-- The three lower bounds after localization, including both kinetic debits. -/
  localized : c.Prepared → ∀ v,
    unit c.inner c.scale * innerMass v +
      (unit c.single c.scale * singleMass v + unit c.multi c.scale * multiMass v)
      ≤ excess (E (c.base + 1)) v

/-- Pointwise equivalence expresses that the kernel at the spectral bottom is {0}. -/
structure MissingBinding {R : Type u} [LT R] {V : Nat → Type v} [∀ n, Zero (V n)]
    (E : Nat → R) (kernel : ∀ n, R → V n → Prop) (N : Nat) : Prop where
  prior : E (N - 1) < E (N - 2)
  pair : E (N + 1) < E (N - 1)
  threshold : E N = E (N - 1)
  trivialKernel : ∀ v, kernel N (E N) v ↔ v = 0
  leftBound : ∃ v : V (N - 1), v ≠ 0 ∧ kernel (N - 1) (E (N - 1)) v
  rightBound : ∃ v : V (N + 1), v ≠ 0 ∧ kernel (N + 1) (E (N + 1)) v

namespace AnalyticBridge

variable {c : Ledger} {R : Type u} [LE R] [LT R] [Zero R] [Add R] [Mul R]
  {V : Nat → Type v} [∀ n, Zero (V n)] (B : AnalyticBridge c R V)

/-- Both comparisons use the same increasing map back to the unshifted energy. -/
private theorem sandwich (ready : c.Prepared) {a b : Int} {x y : R}
    (hx : x ≤ B.offset + B.unit a c.scale) (gap : a < b)
    (hy : B.offset + B.unit b c.scale ≤ y) : x < y :=
  B.order.ltLe (B.order.leLt hx (B.order.addLt B.offset (B.unitLt ready.units gap))) hy

private theorem unitPositive (ready : c.Prepared) {a : Int} (ha : 0 < a) :
    0 < B.unit a c.scale := by
  have h := B.unitLt ready.units ha
  rw [B.unitZero ready.units] at h
  exact h

/-- A nonzero vector must have a positive contribution on at least one branch.
    The disjunction also lets us prove equality to zero constructively. -/
theorem formDichotomy (ready : c.Prepared) (signs : c.Reserves) (v : V c.missing) :
    0 ≤ B.excess (B.E (c.base + 1)) v ∧
      (v = 0 ∨ 0 < B.excess (B.E (c.base + 1)) v) := by
  obtain ⟨_, hi, _, hs, hm⟩ := signs.positive
  have ci := B.unitPositive ready hi
  have cs := B.unitPositive ready hs
  have cm := B.unitPositive ready hm
  obtain ⟨mi, ms, mm⟩ := B.nonnegative v
  have wi := B.order.mulPN ci mi
  have ws := B.order.mulPN cs ms
  have wm := B.order.mulPN cm mm
  have low := B.localized ready v
  refine ⟨B.order.leTrans (B.order.addNN wi (B.order.addNN ws wm)) low, ?_⟩
  rcases B.order.zeroOrPos mi with zi | pi
  · rcases B.order.zeroOrPos ms with zs | ps
    · rcases B.order.zeroOrPos mm with zm | pm
      · exact .inl (B.cover v zi zs zm)
      · exact .inr (B.order.ltLe
          (B.order.addNP wi (B.order.addNP ws (B.order.mulPP cm pm))) low)
    · exact .inr (B.order.ltLe
        (B.order.addNP wi (B.order.addPN (B.order.mulPP cs ps) wm)) low)
  · exact .inr (B.order.ltLe
      (B.order.addPN (B.order.mulPP ci pi) (B.order.addNN ws wm)) low)

theorem strictForm (ready : c.Prepared) (signs : c.Reserves) (v : V c.missing)
    (hv : v ≠ 0) : 0 < B.excess (B.E (c.base + 1)) v :=
  (B.formDichotomy ready signs v).2.resolve_left hv

/-- The lower form bound gives one inequality. Escape supplies its converse.
    An eigenvector attaining the common infimum would have zero excess. -/
theorem conclude (ready : c.Prepared) (signs : c.Reserves) :
    MissingBinding B.E B.kernel c.missing := by
  obtain ⟨early, trialPrev, prev, trialNext⟩ := B.adjacent ready
  have prior := B.sandwich ready trialPrev signs.priorBinding early
  have pair := B.sandwich ready trialNext signs.pairBinding prev
  have lower := B.variational (B.E (c.base + 1))
    (fun v => (B.formDichotomy ready signs v).1)
  have eq := B.order.antisymm B.escape lower
  have next : B.E (c.base + 3) < B.E c.missing := by rw [eq]; exact pair
  refine ⟨prior, pair, eq, ?_, B.hvz c.base prior, B.hvz c.missing next⟩
  intro v
  constructor
  · intro hv
    have zero := B.eigenForm _ _ hv
    rw [eq] at zero
    rcases (B.formDichotomy ready signs v).2 with vanishes | positive
    · exact vanishes
    · rw [zero] at positive
      exact (B.order.irrefl 0 positive).elim
  · intro hv
    rw [hv]
    exact B.zeroMem _ _

end AnalyticBridge
end ForbiddenFifteenth
