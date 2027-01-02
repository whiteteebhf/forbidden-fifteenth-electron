import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Calculus.ContDiff.Basic
import Mathlib.MeasureTheory.Measure.Haar.InnerProductSpace
import Mathlib.MeasureTheory.Function.L2Space
import Mathlib.GroupTheory.Perm.Sign

/- Fixed nuclei in bohr. Energies in Hartree, without the constant nuclear repulsion.
   All target declarations are propositions to prove, with no assumed results. -/
noncomputable section
open MeasureTheory
open scoped ContDiff
namespace Coulomb

abbrev R3 := EuclideanSpace ℝ (Fin 3)
abbrev Sites (m : ℕ) := Fin m → R3
abbrev Pos (n : ℕ) := Fin n → R3
abbrev Spin (n : ℕ) := Fin n → Fin 2
abbrev Orb (n : ℕ) := Lp ℂ 2 (volume : Measure (Pos n))
abbrev Wave (n : ℕ) := Spin n → Orb n

variable {m n : ℕ}
def dot (v u : Wave n) : ℂ := ∑ s, inner ℂ (v s) (u s)
def Fermi (u : Wave n) : Prop :=
  ∀ (p : Equiv.Perm (Fin n)) (s : Spin n), ∀ᵐ x : Pos n,
    u (s ∘ p) (x ∘ p) = ((p.sign : ℤ) : ℂ) * u s x

def V (X : Sites m) (x : Pos n) : ℝ :=
  (∑ i, ∑ j, if i < j then ‖x i - x j‖⁻¹ else 0) - ∑ i, ∑ a, ‖x i - X a‖⁻¹

def Weak (u g : Orb n) (i : Fin n) (k : Fin 3) : Prop :=
  ∀ f : Pos n → ℝ, ContDiff ℝ ∞ f → HasCompactSupport f →
    (∫ x, (f x : ℂ) * g x) =
      - ∫ x, (fderiv ℝ f x (Pi.single i (EuclideanSpace.single k 1)) : ℂ) * u x

/-- Cartesian H¹ data. Hardy implies the last condition on every H¹ vector. -/
structure Dom (X : Sites m) (n : ℕ) where
  u : Wave n
  anti : Fermi u
  d : Fin n → Fin 3 → Wave n
  weak : ∀ i k s, Weak (u s) (d i k s) i k
  pot : ∀ s, MemLp (fun x => (V X x : ℂ) * u s x) 2 volume

def form {X : Sites m} (v u : Dom X n) : ℂ :=
  (∑ i, ∑ k, dot (v.d i k) (u.d i k)) / 2 +
    ∑ s, inner ℂ (v.u s) ((u.pot s).toLp _)

def q {X : Sites m} (u : Dom X n) : ℝ := (form u u).re
def values (X : Sites m) (n : ℕ) : Set ℝ :=
  {r | ∃ u : Dom X n, dot u.u u.u = 1 ∧ q u = r}
def proper (X : Sites m) (n : ℕ) : Prop :=
  (values X n).Nonempty ∧ BddBelow (values X n)
def E (X : Sites m) (n : ℕ) : ℝ := if n = 0 then 0 else sInf (values X n)

/-- Graph of the operator associated to the form. The test vector comes first. -/
def H (X : Sites m) (u w : Wave n) : Prop :=
  Fermi w ∧ ∃ a : Dom X n, a.u = u ∧ ∀ b : Dom X n, form b a = dot b.u w
def level (X : Sites m) (e : ℝ) (u : Wave n) : Prop := H X u ((e : ℂ) • u)
def ground (X : Sites m) (n : ℕ) : Prop :=
  ∃ u : Wave n, dot u u = 1 ∧ level X (E X n) u
def singlet (u : Wave 2) : Prop :=
  u ![0,0] = 0 ∧ u ![1,1] = 0 ∧ u ![0,1] = -u ![1,0]

def proton : Sites 1 := fun _ => 0
def Hill : Prop :=
  proper proton 2 ∧ E proton 2 < -1/2 ∧
  ∃ u : Wave 2, dot u u = 1 ∧ singlet u ∧ level proton (E proton 2) u ∧
    (∀ v : Dom proton 2, dot u v.u = 0 → -1/2 * (dot v.u v.u).re ≤ q v) ∧
    ∀ e : ℝ, e < -1/2 → ∀ v : Wave 2, v ≠ 0 → level proton e v →
      e = E proton 2 ∧ ∃ c : ℂ, v = c • u

def xyz (x y z : ℝ) : R3 := WithLp.toLp 2 ![x,y,z]
def i9 : Sites 9 :=
  ![xyz (-93) 0 0, xyz 93 0 0, xyz (-224) 136 0, xyz 224 136 0, xyz 0 (-235) 0,
    xyz (-212) 53 0, xyz 212 53 0, xyz 0 69 0, xyz 0 (-133) 0]
def int3 : Sites 12 :=
  ![xyz 0 (-146) (-13), xyz 174 9 18, xyz (-174) 9 18, xyz 331 (-110) (-35),
    xyz (-331) (-110) (-35), xyz 449 4 (-64), xyz (-449) 4 (-64), xyz 145 (-133) 0,
    xyz (-145) (-133) 0, xyz 318 33 (-6), xyz (-318) 33 (-6), xyz 0 0 0]

def missing (X : Sites m) (N : ℕ) : Prop :=
  (∀ n : ℕ, n ≤ N+1 → proper X n) ∧
  E X (N-1) < E X (N-2) ∧ E X N = E X (N-1) ∧ E X (N+1) < E X (N-1) ∧
  (∀ u : Wave N, level X (E X N) u ↔ u = 0) ∧ ground X (N-1) ∧ ground X (N+1)

def I9 : Prop := missing i9 15
def Int3 : Prop := missing int3 20

end Coulomb
