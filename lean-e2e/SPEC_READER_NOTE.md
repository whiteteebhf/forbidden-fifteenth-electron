# Reader note for `Spec.lean` (proposed wording)

Author: Fable (independent referee). Date: 2027-01-01.
Place this page next to `Spec.lean`. Do not edit `Spec.lean`. Its SHA-256 is
`1c4572afe55f6e919fe03ea68dddedcd94c183e56cba9a4c881f5c81dd4dbcee`. Any edit changes the hash
and voids every replay.

## The ten-minute path

1. Read `Spec.lean` lines 14 to 69 (56 lines). They define the space, the statistics, the
   potential, the weak derivative, the form domain, the form, the energy, the operator and
   the theorem `Hill`.
2. Read the two notes below.
3. Read the six lines of `Resolvent.lean` quoted in Note A.
4. Read the seven statements in `CERT_REPORT.md`, Section 4. Each is one to five lines.
5. Run the two commands in `REVIEW.md` if you want to see the kernel accept the proof.

## Note A (closes IMP-2). Where the word "spectrum" is defined

`Spec.lean` defines the ground energy as a form infimum. It never uses the word spectrum.

> `E X n` is the infimum of the energy form `q` over unit vectors of the form domain
> `Dom X n`. For a closed form that is bounded below, this number is the bottom of the
> spectrum of the associated self-adjoint operator. The three facts below make this exact in
> Lean.

The spectral statements need two more definitions. Both are in `Resolvent.lean`, lines 11 to 16:

```lean
def boundedInverse (X : Sites m) (n : ℕ) (z : ℂ) : Prop :=
  ∃ C : ℝ, 0 ≤ C ∧ ∀ f : Wave n, Fermi f → ∃ u : Wave n,
    H X u (f + z • u) ∧ ‖vec u‖ ≤ C * ‖vec f‖ ∧
    ∀ v : Wave n, H X v (f + z • v) → v = u

def operatorSpectrum (X : Sites m) (n : ℕ) := {z : ℂ | ¬ boundedInverse X n z}
```

> In words: `z` has a bounded inverse when, for every antisymmetric `f` in L², the equation
> `(H - z) u = f` has exactly one solution `u`, and `‖u‖ ≤ C ‖f‖` with one constant `C` for
> all `f`. The spectrum is the set of `z` with no bounded inverse. This is the textbook
> resolvent set of the operator `H` on the fermionic Hilbert space. The norm `‖vec u‖` is the
> physical L² norm: `‖vec u‖² = (dot u u).re` (`vec_norm`).

Three kernel-checked theorems join these definitions to `Spec.lean`:

| Theorem | Statement in words |
|---|---|
| `Coulomb.H.adjoint_iff` | The graph `H` of `Spec.lean` line 55 equals its own adjoint on the fermionic space. So `H` is self-adjoint. |
| `Coulomb.spectrum_real` | Every point of the spectrum is real and is at least `E X n`. |
| `Coulomb.energy_eq_inf_spectrum` | `E X n = sInf (Re '' operatorSpectrum X n)`. The form infimum is the bottom of the spectrum. `Coulomb.spectral_bottom` says the infimum is a minimum. |

With these, `Coulomb.hill_spectrum` reads: the part of the spectrum of the two-electron
operator with real part below -1/2 Ha is the single point `E proton 2`.

## Note B (closes IMP-4). Three Lean conventions that `Spec.lean` does not spell out

> **B1. Line 52, `sInf`.** In Lean, the infimum of an empty set of reals, or of a set with no
> lower bound, is 0. This case never occurs here. `Coulomb.proper_all` proves that the set
> of energies is non-empty and bounded below for every electron number and every non-empty
> list of nuclei. The targets `Hill` and `missing` also carry `proper` as an explicit claim.

> **B2. Line 28, division by zero.** In Lean, `‖x‖⁻¹ = 0` when `x = 0`. This changes the
> potential `V` only where two particles sit at the same point. That set has Lebesgue
> measure zero (`Shell.off_nuclei`, `Shell.separated`). No integral changes.

> **B3. Line 41, the field `pot`.** The form domain asks that `V u` is in L². This looks
> like an extra restriction. It is not one. `Coulomb.dom_iff` proves that `u` is in
> `Dom X n` exactly when `u` is antisymmetric and every spin component has weak first
> derivatives in L². Hardy's inequality supplies `pot` for free. So `Dom X n` is the usual
> form domain: antisymmetric H¹.

## Note C. What the seven statements do not say

These are limits of scope. They are not errors.

1. **Hill.** "Below -1/2" is strict. The theorem says nothing about the spectrum at or
   above -1/2 Ha. `Coulomb.One.hydrogen` proves that -1/2 is the hydrogen ground energy
   `E proton 1`. No Lean theorem says that -1/2 is the bottom of the essential spectrum of
   the two-electron operator.
2. **Hydrogen gap.** Lean proves that the gap is at least 3/8 Ha: the form is at least
   -1/8 on the orthogonal complement of the two 1s spin states. Lean does not build an
   eigenfunction at -1/8, so it does not prove that the gap is exactly 3/8.
3. **Proton plateau.** The statement is the energy equality `E proton n = E proton 2` for
   `n ≥ 2`. It does not say that no eigenvector exists at that energy for `n ≥ 3`.
4. **Ground state after a drop.** `drop_ground` and `escape_energy` are the two facts taken
   from HVZ theory. The HVZ theorem itself (the essential spectrum of the `(n+1)`-electron
   operator starts at `E X n`) is not stated in Lean.
5. **Sphere inequality.** The functions are real and C¹ on all of R³, then restricted to
   the sphere. Lean proves the inequality with constant 2. Lean does not prove that 2 is
   the best constant.
6. **Local compactness.** The source space is the antisymmetric form domain with the form
   norm. At least one nucleus is required.
7. **IMS identity.** It is a pointwise identity for smooth functions with compact support.
   The partition is `centre² + Σ w(x_i)² = 1` with `Σ w(x_i)² ≤ 1/2`.
