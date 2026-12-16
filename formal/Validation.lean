import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationAstronomy

theorem last_usable_exposure (t lag deadline : ℕ) (h : lag ≤ deadline) :
    t + lag ≤ deadline ↔ t ≤ deadline - lag := by
  omega

#print axioms last_usable_exposure

theorem selection_recovers_mass (mass rate : ℝ) (h : 0 < rate) :
    mass * rate / rate = mass := by
  exact mul_div_cancel_right₀ mass h.ne'

#print axioms selection_recovers_mass

end ValidationAstronomy
