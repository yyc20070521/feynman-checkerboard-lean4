#!/usr/bin/env python3
"""Certified rational-enclosure and single-query decision procedure (d >= 32768).

Accompanies:
  Yicheng Yang, "Formalized Exact Localization and Optimal Explicit Thresholds
  for Sign Stabilization in Feynman Checkers" (Theorem 1.1, Section 6, Table 3).

Uses exact rational Machin enclosures of pi and a single integer sign query via
check_thresholds.signed_numerator, with no floating-point operations.
Note: This script is an executable reference implementation of the proved
rational-enclosure theorem, not a substitute for the Lean 4 kernel checker.

Usage:
  python query_threshold.py [d1 d2 ...]
  (Defaults to the four benchmark offsets in Table 3: 32768 32769 45622 73745)
"""
from fractions import Fraction as F
import sys

from check_thresholds import signed_numerator

DEFAULT_OFFSETS = ("32768", "32769", "45622", "73745")


def atan_bounds(q: int, terms: int) -> tuple[F, F]:
    """Certified alternating-series rational enclosure for arctan(1/q)."""
    s, p = F(0), q
    for j in range(terms):
        s += F((-1) ** j, (2 * j + 1) * p)
        p *= q * q
    other = s + F((-1) ** terms, (2 * terms + 1) * p)
    return min(s, other), max(s, other)


def pi_bounds(d: int) -> tuple[F, F]:
    """Machin enclosure 3 < pi_- < pi < pi_+ < 4 with pi_+ - pi_- < 1 / (8 * d^2)."""
    n = max(4, d.bit_length())
    while True:
        a, b = atan_bounds(5, n)
        c, e = atan_bounds(239, n)
        lo, hi = 16 * a - 4 * e, 16 * b - 4 * c
        if 3 < lo < hi < 4 and hi - lo < F(1, 8 * d * d):
            return lo, hi
        n *= 2


def candidate(d: int) -> int:
    """Greatest controlling integer L_hat strictly smaller than U_- - e_d (Section 6.1)."""
    if d < 32768:
        raise ValueError("Theorem 1.1 (two-candidate localization) requires d >= 32768")
    lo, hi = pi_bounds(d)
    alpha, beta = (1, 12) if d % 2 else (2, 6)
    eps = F(1 << 28, d * d)
    lower = F(d * d, alpha) / hi + F(1 - d, 2) + lo / beta - eps
    upper = F(d * d, alpha) / lo + F(1 - d, 2) + hi / beta + eps
    if not upper - lower < 2:
        raise ArithmeticError("lattice enclosure too wide")
    r = (1 + (d + 1) // 2) % 2
    y = (lower - r) / 2
    L = 2 * (-((-y.numerator) // y.denominator) - 1) + r
    if L < 1:
        raise ArithmeticError("nonpositive candidate")
    return L


def threshold(d: int) -> tuple[int, int, bool, int]:
    """Decide w_min(d) from (L_hat, L_hat + 2) via a single exact integer sign query."""
    L = candidate(d)
    good = signed_numerator(d, L + 2) > 0
    return L, L + 2, good, L if good else L + 2


if __name__ == "__main__":
    args = sys.argv[1:] or list(DEFAULT_OFFSETS)
    for arg in args:
        d = int(arg)
        L, U, good, w = threshold(d)
        good_str = "Yes" if good else "No"
        print(
            f"d={d} candidates=({L},{U}) Good(d,L+2)={good_str} w_min={w}",
            flush=True,
        )
