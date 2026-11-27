#!/usr/bin/env python3
"""Independent exact integer verifier for the finite-range polynomial certificates.

Accompanies:
  Yicheng Yang, "Formalized Exact Localization and Optimal Explicit Thresholds
  for Sign Stabilization in Feynman Checkers".

Verifies all 512 infinite-tail integer polynomial positivity certificates for
1 <= d <= 256 (Section 5.2, Lemma 5.1; Appendix A) and computes exact least
stabilization thresholds w_min(d) alongside certified sufficient thresholds T_d
(Section 6.4, Table 2).

No floating-point arithmetic, third-party packages, or precomputed coefficient
tables are used.

Usage:
  python check_thresholds.py
"""
from math import comb


def expected(d: int, w: int) -> int:
    """Expected modulo-eight sign s(d, w) in Eq. (2)."""
    return 1 if (2 * w + d) % 8 in (1, 2, 3, 4) else -1


def linmul(a: list[int], c: int) -> list[int]:
    """Ascending coefficients of (x + c) * a(x)."""
    out = [0] * (len(a) + 1)
    for j, v in enumerate(a):
        out[j] += c * v
        out[j + 1] += v
    return out


def coefficients(d: int, e: int, h: int) -> list[int]:
    """Ascending coefficients of the signed shifted polynomial sigma_{d,e} P_{d,e}(h + x)."""
    k = (d - e) // 2
    T, F = [1], [0]
    for r in range(k, -1, -1):
        a = (-1) ** r * comb(d, 2 * r + e)
        H = linmul(F, h - r)
        for j, v in enumerate(T):
            H[j] += a * v
        T, F = linmul(T, h + e + r), H
    sigma = (-1) ** e * expected(d, e + 1)
    return [sigma * v for v in F]


def signed_numerator(d: int, w: int) -> int:
    """Exact integer sign oracle via Eq. (33); preserves sign of s(d, w) * D(w, d) and zeros."""
    m, e = divmod(w - 1, 2)
    k = (d - e) // 2
    u = comb(d, e)
    for j in range(1, k + 1):
        u *= m + e + j
    total = u
    for r in range(k):
        j = 2 * r + e
        u, rem = divmod(
            -u * (d - j) * (d - j - 1) * (m - r),
            (j + 1) * (j + 2) * (m + e + r + 1),
        )
        if rem:
            raise ArithmeticError("nonexact division")
        total += u
    return (-1) ** e * expected(d, e + 1) * total


def verify() -> None:
    # Offsets shown in Table 2 of the manuscript (plus small powers of two)
    table2_offsets = (1, 2, 3, 4, 5, 8, 16, 32, 64, 128, 255, 256)
    samples: dict[int, tuple[int, int]] = {}

    for d in range(1, 257):
        t = 7 * d * d // (22 if d % 2 else 44)
        for e in (0, 1):
            h = (t + 1 - e) // 2
            c = coefficients(d, e, h)
            if not (c[0] > 0 and all(v >= 0 for v in c)):
                raise ArithmeticError(f"certificate failed: {d=}, {e=}, {h=}")
            if 2 * h > t + 1 - e:
                raise ArithmeticError("coverage failure")
        if d in table2_offsets:
            # The certified infinite tail above T_d makes downward search exact.
            w_min = next((w for w in range(t, 0, -1) if signed_numerator(d, w) <= 0), 0)
            samples[d] = (t, w_min)

    print("PASS: 256 offsets, 512 infinite-tail certificates")
    print(f"{'d':>5} {'T_d':>8} {'w_min(d)':>10}")
    for d in table2_offsets:
        t_d, w_min = samples[d]
        print(f"{d:>5} {t_d:>8} {w_min:>10}")


if __name__ == "__main__":
    verify()
