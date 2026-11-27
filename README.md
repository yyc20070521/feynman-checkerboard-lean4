# Formalized Exact Localization and Optimal Explicit Thresholds for Sign Stabilization in Feynman Checkers

**Author:** Yicheng Yang (Shanxi University, Taiyuan, Shanxi, China)

This repository contains the complete Lean 4 formalization, audit suite, SHA-256 source manifest, and independent exact-integer Python verification scripts accompanying the manuscript:

> **Formalized Exact Localization and Optimal Explicit Thresholds for Sign Stabilization in Feynman Checkers**

---

## Overview of Formalized Results

In the unit-mass one-dimensional Feynman checkerboard model, the real amplitude along any fixed spatial offset $d \ge 1$ is proportional to the alternating binomial sum

$$D(w,d) = \sum_{j=0}^{w-1} (-1)^j \binom{w-1}{j}\binom{w+d-1}{j},$$

and eventually obeys a strict modulo-eight sign rule $\mathrm{Good}(d,w) \iff s(d,w)\,D(w,d) > 0$. Writing $w_{\min}(d)$ for the exact least integer width beyond which $\mathrm{Good}(d,w)$ holds for all $w > w_{\min}(d)$, this Lean 4 development proves:

1. **Uniform Corrected Gaussian Approximation (Theorem 3.1 & Lemma 3.3):** An explicit real-variable estimate with uniform remainder $\le 1{,}300{,}000 / N^2$ ($N = w - 1 + d/2$), avoiding complex contour deformation.
2. **Strict Two-Candidate Lattice Localization (Theorem 1.1):** For every $d \ge 32768$, $w_{\min}(d) \in \lbrace L_d, L_d + 2 \rbrace$, decided by a single exact integer sign query without floating-point arithmetic, together with an executable rational-enclosure procedure (`thresholdQuery20_correct` on $32768 \le d \le 10^9$).
3. **All-Offset Optimal Upper Bound (Theorem 1.2 & Corollary 1.3):** For every $d \ge 1$, $w_{\min}(d) \le \lfloor c_d d^2 \rfloor$ where $c_d = 1/\pi$ for odd $d$ and $c_d = 1/(2\pi)$ for even $d$, combining the analytic bound for $d \ge 257$ with $512$ infinite-tail integer polynomial positivity certificates for $1 \le d \le 256$ verified directly inside the Lean 4 kernel (`decide +kernel`), plus asymptotic optimality of both leading constants.

### Principal Lean 4 Declarations (`namespace FeynmanCheckerboard`)

| Mathematical Result | Lean 4 Identifier(s) |
| :--- | :--- |
| Uniform corrected Gaussian estimate (Thm. 3.1, Lem. 3.3) | `second_order_phase_error` |
| Strict infinite tail, noncontrolling branch, and left failure (Lem. 4.1) | `refined_tail_good`, `refined_noncontrolling_good`, `refined_left_bad` |
| Two-candidate localization and single query (Thm. 1.1) | `two_candidates`, `exact_threshold_single_query` |
| Fixed-precision rational query ($32768 \le d \le 10^9$) | `thresholdQuery20_correct` |
| Finite polynomial certificate soundness (Lem. 5.1) | `tailCertificate_sound` |
| All-offset optimal upper bound (Thm. 1.2) | `optimal_upper` |
| Optimality of leading coefficients (Thm. 1.2, Cor. 1.3) | `odd_leading_constant_optimal`, `even_leading_constant_optimal` |

---

## Repository Structure

- `FeynmanCheckerboard/` — Modular Lean 4 proof development (core definitions, real Fourier-Gaussian asymptotics, lattice localization, rational enclosures, and 512 kernel-checked polynomial tail certificates).
- `Sharp.lean` / `FeynmanCheckerboard.lean` — Top-level public module entry points.
- `Audit.lean`, `OptimalityAudit.lean`, `SharpAudit.lean` — Kernel type and axiom-dependency audit modules covering 60 distinct declarations (`propext`, `Classical.choice`, `Quot.sound` only; zero `sorryAx` and zero custom axioms).
- `lean-toolchain`, `lake-manifest.json`, `lakefile.toml` — Pinned toolchain (`leanprover/lean4:v4.35.0`) and Mathlib revision (`56a005855ea17e0b0958f73ec801ae140b0a1679`).
- `SHA256SUMS` — SHA-256 checksum manifest for all 74 Lean source files.
- `build.log`, `audit.log`, `optimality-audit.log`, `sharp-audit.log`, `verification/` — Archived integration build and audit records.
- `check_thresholds.py` — Independent exact-integer Python verifier for the 512 finite-range polynomial certificates ($1 \le d \le 256$) and Table 2 values (`finite_check.log`).
- `query_threshold.py` — Exact rational-enclosure and single-query reference script for $d \ge 32768$ reproducing Table 3 (`query_check.log`).
- `paper/` — Editable LaTeX manuscript source and compiled PDF.

---

## Reproducing the Lean 4 Build and Kernel Audits

With [`elan`](https://github.com/leanprover/elan) installed, run the following commands from the repository root (matching Section 7.2 of the manuscript):

```bash
lake exe cache get
lake build
lake env lean -DwarningAsError=true Audit.lean
lake env lean -DwarningAsError=true OptimalityAudit.lean
lake env lean -DwarningAsError=true SharpAudit.lean
sha256sum -c SHA256SUMS
```

Every library target in `lakefile.toml` builds with `-DwarningAsError=true`.

---

## Running the Independent Python Verification Scripts

Requires Python 3.10+ (standard library only; no third-party packages or floating-point arithmetic):

```bash
# Verify all 512 infinite-tail polynomial certificates (1 <= d <= 256) and reproduce Table 2
python3 check_thresholds.py

# Run certified rational-enclosure single-query evaluations and reproduce Table 3
python3 query_threshold.py 32768 32769 45622 73745
```

---

## License

This project is released under the [Apache License 2.0](LICENSE).
