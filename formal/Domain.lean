import FepSketches.finite_information

namespace Edition5.Transients

open FEP FEP.FiniteInformation

/-- The two policies coincide on clear first visits; their only changed branch
    is a clear second visit conditional on failure of the first. -/
theorem retry_information_contrast
    {Flash Ember Photometry : Type*} [Fintype Flash] [Fintype Ember] [Fintype Photometry]
    (flash : FiniteLaw (Flash × Photometry)) (ember : FiniteLaw (Ember × Photometry))
    (p persistence common : ℝ) :
    (common + (1 - persistence) * p * (1 - p) * mutualInformation flash) -
      (common + (1 - persistence) * p * (1 - p) * mutualInformation ember) =
      (1 - persistence) * (p * (1 - p) * (mutualInformation flash - mutualInformation ember)) := by
  ring

#print axioms Edition5.Transients.retry_information_contrast

/-- True denotes acquisition failure. A shared weather shock gives identical
outcomes, otherwise the two visits have independent weather. -/
noncomputable def mass (p r : ℝ) (w : Bool × Bool) : ℝ :=
  let a := if w.1 then p else 1-p
  let b := if w.2 then p else 1-p
  (1-r)*a*b + r * (if w.1 = w.2 then a else 0)

variable (p r : ℝ) (hp : p ∈ Set.Icc (0 : ℝ) 1) (hr : r ∈ Set.Icc (0 : ℝ) 1)

noncomputable def weather (hp : p ∈ Set.Icc (0 : ℝ) 1) (hr : r ∈ Set.Icc (0 : ℝ) 1) : FiniteLaw (Bool × Bool) where
  mass := mass p r
  nonneg := by
    have ha : 0 ≤ p := hp.1
    have hb : 0 ≤ 1 - p := sub_nonneg.mpr hp.2
    have hc : 0 ≤ r := hr.1
    have hd : 0 ≤ 1 - r := sub_nonneg.mpr hr.2
    rintro ⟨a,b⟩
    cases a <;> cases b <;> simp [mass] <;> positivity
  sum_one := by
    rw [Fintype.sum_prod_type]
    simp [mass]
    ring

theorem fixed_marginals :
    weather p r hp hr (true,false) + weather p r hp hr (true,true) = p ∧
    weather p r hp hr (false,true) + weather p r hp hr (true,true) = p := by
  simp [weather, mass]
  constructor <;> ring

/-- All unchanged branches may have different base gains. Only the
first-failed, second-clear branch takes the alternative exposure. -/
theorem changed_branch
    (base : Bool × Bool → ℝ) (retry fallback : ℝ) :
    (∑ w, weather p r hp hr w * (if w = (true,false) then retry else base w)) -
    (∑ w, weather p r hp hr w * (if w = (true,false) then fallback else base w)) =
      (1-r) * p * (1-p) * (retry - fallback) := by
  rw [Fintype.sum_prod_type, Fintype.sum_prod_type]
  simp [weather, mass]
  ring

#print axioms Edition5.Transients.fixed_marginals
#print axioms Edition5.Transients.changed_branch

/-- Conditional clear probability after an outage under the shared-shock law.
Positive first-outage mass is necessary to define the conditional. -/
theorem clear_given_outage (p r : ℝ) (positive : 0 < p) :
    mass p r (true, false) / (mass p r (true, false) + mass p r (true, true)) =
      (1 - r) * (1 - p) := by
  have marginal : mass p r (true, false) + mass p r (true, true) = p := by
    simp [mass]
    ring
  rw [marginal]
  apply (div_eq_iff (ne_of_gt positive)).2
  simp [mass]
  ring

/-- A fallback remains feasible on the retry branch. The option has
nonnegative conditional value, with the gain reached when retry is better. -/
theorem nonnegative_retry_option
    (clear retry fallback : ℝ) (hc : 0 ≤ clear) :
    0 ≤ clear * (max retry fallback - fallback) :=
  mul_nonneg hc (sub_nonneg.mpr (le_max_right retry fallback))

#print axioms Edition5.Transients.clear_given_outage
#print axioms Edition5.Transients.nonnegative_retry_option

end Edition5.Transients
