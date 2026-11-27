module

import FeynmanCheckerboard

open Filter
open scoped Topology

-- Exact type checks prevent unproved analytic parameters from entering the public results.
example : ∀ (d : ℕ) (hd : 1 ≤ d),
    FeynmanCheckerboard.wMin d hd ≤ 32 * d ^ 2 :=
  FeynmanCheckerboard.quadratic_upper

example : ∀ (d : ℕ) (hd : 1 ≤ d) (_hlarge : 4000 ≤ d),
    (d : ℝ) ^ 2 / 8 - 1 < (FeynmanCheckerboard.wMin d hd : ℝ) :=
  FeynmanCheckerboard.quadratic_lower

example : ∀ (d : ℕ) (hd : 1 ≤ d) (_hlarge : 4000 ≤ d),
    |(FeynmanCheckerboard.wMin d hd : ℝ) - FeynmanCheckerboard.sharpCenter d| < 100001 :=
  FeynmanCheckerboard.sharp_position

example : Filter.Tendsto
    (fun k : ℕ => (FeynmanCheckerboard.wMin (2 * k + 1) (by omega) : ℝ) /
      ((2 * k + 1 : ℝ) ^ 2)) Filter.atTop (nhds (1 / Real.pi)) :=
  FeynmanCheckerboard.odd_limit

example : Filter.Tendsto
    (fun k : ℕ => (FeynmanCheckerboard.wMin (2 * k + 2) (by omega) : ℝ) /
      ((2 * k + 2 : ℝ) ^ 2)) Filter.atTop (nhds (1 / (2 * Real.pi))) :=
  FeynmanCheckerboard.even_limit

#check FeynmanCheckerboard.D
#check FeynmanCheckerboard.B
#check FeynmanCheckerboard.H
#check FeynmanCheckerboard.wMin
#check FeynmanCheckerboard.quadratic_upper
#check FeynmanCheckerboard.quadratic_lower
#check FeynmanCheckerboard.sharp_position
#check FeynmanCheckerboard.odd_limit
#check FeynmanCheckerboard.even_limit
#check FeynmanCheckerboard.sufficient_threshold_not_littleO

#print axioms FeynmanCheckerboard.main_sign_and_nonzero
#print axioms FeynmanCheckerboard.main_sign_pattern
#print axioms FeynmanCheckerboard.main_negative_pattern
#print axioms FeynmanCheckerboard.counterexample_d_zero
#print axioms FeynmanCheckerboard.quadratic_upper
#print axioms FeynmanCheckerboard.quadratic_lower
#print axioms FeynmanCheckerboard.sharp_position
#print axioms FeynmanCheckerboard.odd_limit
#print axioms FeynmanCheckerboard.even_limit
#print axioms FeynmanCheckerboard.sufficient_threshold_not_littleO
#print axioms FeynmanCheckerboard.D_eq_fourier_integral
#print axioms FeynmanCheckerboard.D_eq_phaseIntegral
#print axioms FeynmanCheckerboard.integral_sector
#print axioms FeynmanCheckerboard.gaussian_phase_error
#print axioms FeynmanCheckerboard.candidate_is_failure
#print axioms FeynmanCheckerboard.OptimalThreshold.wMin_eq_public
