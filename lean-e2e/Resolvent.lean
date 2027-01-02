import Variational

/- A bounded inverse at z is a unique solution of (H-z)u=f for each
   fermionic datum, with a uniform bound in the physical L² norm. -/
noncomputable section
open MeasureTheory
open scoped ComplexConjugate NNReal
namespace Coulomb
variable {m n : ℕ} {X : Sites m}

def boundedInverse (X : Sites m) (n : ℕ) (z : ℂ) : Prop :=
  ∃ C : ℝ, 0 ≤ C ∧ ∀ f : Wave n, Fermi f → ∃ u : Wave n,
    H X u (f + z • u) ∧ ‖vec u‖ ≤ C * ‖vec f‖ ∧
    ∀ v : Wave n, H X v (f + z • v) → v = u

def operatorSpectrum (X : Sites m) (n : ℕ) := {z : ℂ | ¬ boundedInverse X n z}

private lemma positive_bijective {G : Type*} [NormedAddCommGroup G] [InnerProductSpace ℂ G]
    [CompleteSpace G] (B : G →L[ℂ] G) {K : ℝ} (hk : 0 ≤ K)
    (h : ∀ x, ‖x‖^2 ≤ K * ‖inner ℂ x (B x)‖) : Function.Bijective B := by
  have hb (x : G) : ‖x‖ ≤ K * ‖B x‖ := by
    by_cases hx : x = 0
    · simp [hx]
    have he := (h x).trans (mul_le_mul_of_nonneg_left (norm_inner_le_norm _ _) hk)
    apply le_of_mul_le_mul_left _ (norm_pos_iff.mpr hx)
    linarith only [he]
  have ht : AntilipschitzWith (⟨K,hk⟩ : ℝ≥0) B := B.antilipschitz_of_bound hb
  have hc := ht.isClosed_range B.uniformContinuous
  let S := B.toLinearMap.range
  have : CompleteSpace S := hc.isComplete.completeSpace_coe
  refine ⟨ht.injective, (LinearMap.range_eq_top (f := B.toLinearMap)).mp ?_⟩
  apply (Submodule.orthogonal_eq_bot_iff (K := S)).mp
  apply eq_bot_iff.mpr
  intro x hx
  have he := (S.mem_orthogonal x).mp hx (B x) ⟨x,rfl⟩
  have h0 : inner ℂ x (B x) = 0 := by rw [← inner_conj_symm,he,map_zero]
  have hu := h x
  rw [h0,norm_zero,mul_zero] at hu
  exact norm_eq_zero.mp (sq_eq_zero_iff.mp (le_antisymm hu (sq_nonneg _)))

variable [NeZero m]

def pencil (X : Sites m) (n : ℕ) (z : ℂ) : Dom X n →L[ℂ] Dom X n :=
  ContinuousLinearMap.id ℂ _ - (z + (shift m n : ℂ)) •
    ((inclusion X n).adjoint.comp (inclusion X n))

theorem pencil_form (z : ℂ) (a b : Dom X n) :
    inner ℂ b (pencil X n z a) = form b a - z * dot b.u a.u := by
  change inner ℂ b (a - (z + (shift m n : ℂ)) • (inclusion X n).adjoint (inclusion X n a)) = _
  rw [inner_sub_right,inner_smul_right,ContinuousLinearMap.adjoint_inner_right]
  change form b a + (shift m n : ℂ) * dot b.u a.u -
    (z + (shift m n : ℂ)) * inner ℂ (vec b.u) (vec a.u) = _
  rw [vec_dot]
  ring

theorem pencil_diag (z : ℂ) (a : Dom X n) :
    inner ℂ a (pencil X n z a) = (q a : ℂ) - z * (‖vec a.u‖^2 : ℝ) := by
  have h : form a a = (q a : ℂ) := by
    have hs := form_swap a a
    have hi := congrArg Complex.im hs
    rw [Complex.conj_im] at hi
    exact Complex.ext rfl (by rw [Complex.ofReal_im]; linarith only [hi])
  rw [pencil_form,h,vec_norm,← dot_real]

theorem pencil_solves (z : ℂ) (a : Dom X n) {f : Wave n} (hf : Fermi f) :
    H X a.u (f + z • a.u) ↔ pencil X n z a = resolve X f := by
  constructor
  · rintro ⟨_,b,hb,h⟩
    have he : b = a := Dom.inj hb
    subst b
    apply ext_inner_left ℂ
    intro w
    rw [pencil_form,h,dot_add,dot_scale,add_sub_cancel_right]
    exact (resolve_eq f w).symm
  · intro he
    refine ⟨hf.add (a.anti.scale z),a,rfl,fun b => ?_⟩
    have h := pencil_form z a b
    rw [he] at h
    rw [dot_add,dot_scale,← resolve_eq f b]
    exact (eq_add_of_sub_eq h.symm)

private theorem separated {z : ℂ} (hz : z.im ≠ 0 ∨ z.re < E X n) :
    ∃ d : ℝ, 0 < d ∧ ∀ a : Dom X n, d * ‖vec a.u‖^2 ≤ ‖inner ℂ a (pencil X n z a)‖ := by
  rcases hz with hi|hr
  · refine ⟨|z.im|,abs_pos.mpr hi,fun a => ?_⟩
    rw [pencil_diag]
    refine le_trans (b := |((q a : ℂ) - z * (‖vec a.u‖^2 : ℝ)).im|) ?_ (Complex.abs_im_le_norm _)
    rw [Complex.sub_im,Complex.ofReal_im,Complex.mul_im,Complex.ofReal_im,Complex.ofReal_re,
      mul_zero,zero_add,zero_sub,abs_neg,abs_mul,abs_of_nonneg (sq_nonneg ‖vec a.u‖)]
  · refine ⟨E X n - z.re,sub_pos.mpr hr,fun a => ?_⟩
    rw [pencil_diag]
    apply le_trans _ (Complex.re_le_norm _)
    rw [Complex.sub_re,Complex.ofReal_re,Complex.mul_re,Complex.ofReal_re,Complex.ofReal_im,
      mul_zero,sub_zero,sub_mul]
    linarith only [energy_lower a]


private theorem pencil_bijective (z : ℂ) {d : ℝ} (hd : 0 < d)
    (h : ∀ a : Dom X n, d * ‖vec a.u‖^2 ≤ ‖inner ℂ a (pencil X n z a)‖) :
    Function.Bijective (pencil X n z) := by
  let c := z + (shift m n : ℂ)
  refine positive_bijective _ (K := 1+‖c‖/d) (by positivity) ?_
  intro a
  let y := inner ℂ a (pencil X n z a)
  have he : y + c * (‖vec a.u‖^2 : ℝ) = (‖a‖^2 : ℝ) := by
    unfold y c
    rw [pencil_diag,Dom.norm_sq,vec_norm,Complex.ofReal_add,Complex.ofReal_mul]
    ring
  have ha := norm_add_le y (c * (‖vec a.u‖^2 : ℝ))
  rw [he,Complex.norm_of_nonneg (sq_nonneg _),norm_mul,Complex.norm_of_nonneg (sq_nonneg _)] at ha
  have hb : ‖vec a.u‖^2 ≤ ‖y‖/d := (le_div_iff₀' hd).mpr (h a)
  have hc := mul_le_mul_of_nonneg_left hb (norm_nonneg c)
  refine ha.trans ?_
  change ‖y‖ + ‖c‖ * ‖vec a.u‖^2 ≤ (1+‖c‖/d)*‖y‖
  rw [add_mul,one_mul,div_mul_eq_mul_div,← mul_div_assoc] at *
  exact add_le_add le_rfl hc

theorem outside (X : Sites m) (n : ℕ) {z : ℂ} (hz : z.im ≠ 0 ∨ z.re < E X n) :
    boundedInverse X n z := by
  obtain ⟨d,hd,h⟩ := separated hz
  have hb := pencil_bijective z hd h
  refine ⟨d⁻¹,(inv_pos.mpr hd).le,fun f hf => ?_⟩
  obtain ⟨a,ha⟩ := hb.surjective (resolve X f)
  refine ⟨a.u,(pencil_solves z a hf).mpr ha,?_,?_⟩
  · have h0 := h a
    have he : inner ℂ a (resolve X f) = inner ℂ (vec a.u) (vec f) :=
      (inclusion X n).adjoint_inner_right a _
    rw [ha,he] at h0
    have h1 := h0.trans (norm_inner_le_norm (𝕜 := ℂ) _ _)
    rw [← div_eq_inv_mul]
    by_cases hu : ‖vec a.u‖ = 0
    · rw [hu]; exact div_nonneg (norm_nonneg _) hd.le
    apply (le_div_iff₀' hd).mpr
    apply le_of_mul_le_mul_left _ (lt_of_le_of_ne (norm_nonneg _) (Ne.symm hu))
    linarith only [h1]
  · intro v hv
    obtain ⟨b,rfl⟩ := hv.2.imp (fun b h' => h'.1)
    exact congrArg Dom.u (hb.injective (((pencil_solves z b hf).mp hv).trans ha.symm))

theorem spectrum_real (X : Sites m) (n : ℕ) {z : ℂ} (hz : z ∈ operatorSpectrum X n) :
    z.im = 0 ∧ E X n ≤ z.re :=
  ⟨by_contra fun hi => hz (outside X n (.inl hi)), le_of_not_gt fun h => hz (outside X n (.inr h))⟩

#print axioms outside
#print axioms spectrum_real

end Coulomb
