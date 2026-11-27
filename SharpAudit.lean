module

public import Sharp

@[expose] public section

open FeynmanCheckerboard

-- Preserve the exact unconditional types, not merely their displayed names.
#check (second_order_phase_error : ∀ (n d : ℕ), 16 ≤ d → d ^ 2 ≤ 16 * n →
  ‖normalizedPhaseIntegral n d - unitPhase (gaussianDelta n d) *
    (1 + ((correctionA (gaussianDelta n d) : ℂ) +
      Complex.I * (correctionB (gaussianDelta n d) : ℂ)) /
        (gaussianN n d : ℂ))‖ ≤ 1300000 / gaussianN n d ^ 2)

#check (two_candidates : ∀ (d : ℕ) (hd : 1 ≤ d), 32768 ≤ d →
  wMin d hd = leftCandidate d ∨ wMin d hd = leftCandidate d + 2)

#check (exact_threshold_single_query : ∀ (d : ℕ) (hd : 1 ≤ d), 32768 ≤ d →
  wMin d hd = if exactGood d (leftCandidate d + 2)
    then leftCandidate d else leftCandidate d + 2)

#check (thresholdQuery20_correct : ∀ (d : ℕ) (hd : 1 ≤ d),
  32768 ≤ d → d ≤ 1000000000 → wMin d hd = thresholdQuery20 d)

#check (optimal_upper : ∀ (d : ℕ) (hd : 1 ≤ d),
  wMin d hd ≤ ⌊(if d % 2 = 0 then 1 / (2 * Real.pi) else 1 / Real.pi) *
    (d : ℝ) ^ 2⌋₊)

#print axioms FeynmanCheckerboard.main_sign_and_nonzero
#print axioms FeynmanCheckerboard.main_sign_pattern
#print axioms FeynmanCheckerboard.main_negative_pattern
#print axioms FeynmanCheckerboard.counterexample_d_zero
#print axioms FeynmanCheckerboard.quadratic_upper
#print axioms FeynmanCheckerboard.quadratic_lower
#print axioms FeynmanCheckerboard.sharp_position
#print axioms FeynmanCheckerboard.odd_limit
#print axioms FeynmanCheckerboard.even_limit

#print axioms FeynmanCheckerboard.log_cos_second_order
#print axioms FeynmanCheckerboard.log_odd_second_order
#print axioms FeynmanCheckerboard.log_one_add_sin_second_order
#print axioms FeynmanCheckerboard.complex_gaussian_moment_recurrence
#print axioms FeynmanCheckerboard.complex_gaussian_moment_three
#print axioms FeynmanCheckerboard.complex_gaussian_moment_four
#print axioms FeynmanCheckerboard.gaussian_moment_correction
#print axioms FeynmanCheckerboard.corrected_gaussian_integral
#print axioms FeynmanCheckerboard.abs_exp_second_order_le_max
#print axioms FeynmanCheckerboard.global_second_order_majorant
#print axioms FeynmanCheckerboard.second_order_phase_error
#print axioms FeynmanCheckerboard.second_order_effective_phase_error
#print axioms FeynmanCheckerboard.second_order_effective_phase_error_tight

#print axioms FeynmanCheckerboard.second_critical_geometry_explicit
#print axioms FeynmanCheckerboard.refined_tail_good
#print axioms FeynmanCheckerboard.refined_noncontrolling_good
#print axioms FeynmanCheckerboard.refined_left_bad
#print axioms FeynmanCheckerboard.leftCandidate_is_failure
#print axioms FeynmanCheckerboard.two_candidates
#print axioms FeynmanCheckerboard.exact_threshold_single_query
#print axioms FeynmanCheckerboard.refined_threshold_bounds
#print axioms FeynmanCheckerboard.exactGood_correct
#print axioms FeynmanCheckerboard.two_candidates_from_pi_bounds
#print axioms FeynmanCheckerboard.exact_threshold_from_pi_bounds
#print axioms FeynmanCheckerboard.piBoundsCertificate20
#print axioms FeynmanCheckerboard.thresholdQuery20_correct

#print axioms FeynmanCheckerboard.S_minimal_clear
#print axioms FeynmanCheckerboard.minimalNumeratorFast_correct
#print axioms FeynmanCheckerboard.tailCertificate_sound
#print axioms FeynmanCheckerboard.isThreshold_of_tailCertificateChecks
#print axioms FeynmanCheckerboard.optimal_upper_small
#print axioms FeynmanCheckerboard.optimal_upper_large
#print axioms FeynmanCheckerboard.optimal_upper
#print axioms FeynmanCheckerboard.optimal_upper_odd
#print axioms FeynmanCheckerboard.optimal_upper_even
#print axioms FeynmanCheckerboard.odd_leading_constant_optimal
#print axioms FeynmanCheckerboard.even_leading_constant_optimal
