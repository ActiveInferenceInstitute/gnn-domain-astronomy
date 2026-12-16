import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace AstronomyPaired

/-- A photometric release eligible under a longer lag is eligible under a shorter lag. -/
theorem shorter_release_preserves_eligibility
    (taken shortLag longLag deadline : ℕ)
    (ordered : shortLag ≤ longLag) (eligible : taken + longLag ≤ deadline) :
    taken + shortLag ≤ deadline :=
  le_trans (Nat.add_le_add_left ordered taken) eligible

/-- Dividing the expected selected count by positive completeness recovers the source stratum mass. -/
theorem expected_inverse_completeness
    (mass completeness : ℚ) (positive : 0 < completeness) :
    mass * completeness / completeness = mass := by
  exact mul_div_cancel_right₀ mass (ne_of_gt positive)

#print axioms shorter_release_preserves_eligibility
#print axioms expected_inverse_completeness

end AstronomyPaired
