"""Exact toy models around Jev-Interaction turn-taking headlines.

Only the abstract of arXiv:2612.40556 was read.  Headline inputs:
48 English/Mandarin requests replayed during fixed two-sentence replies;
a switch counted only if, on both runs, one policy cut the first sentence
short and the other played exactly that sentence.  With a 3.2 s limit on
voiced overlap the speech-function-mapped controller switched on 39/48
recordings vs 20/48 for the original four-action direct scorer; at the
default 1.2 s limit the mapped controller switched on just 1/48.  In a
separate 3.2 s replay (matched intent descriptions, three-action direct
scorer, no pooling of stop scores) direct vs mapped switched 42 vs 41
with 6.4-7.9 s left at user onset, 24 vs 23 with about 5 s left, and
0 vs 0 with about 3 s left.  Among sessions commanded to finish the first
sentence, playback stopped at that boundary in 166/166, then 99/160
(61.9%), then 0/100 of sessions as time left shrank.

Everything beyond those numbers is a self-built formalisation and is
labelled as such.  No controller, model, recording or measurement from
the paper is reproduced.
"""

from fractions import Fraction
import math

N = 48
MAPPED_32 = 39
DIRECT_32 = 20
MAPPED_12 = 1
LIMIT_DEFAULT = Fraction(6, 5)   # 1.2 s
LIMIT_RAISED = Fraction(16, 5)   # 3.2 s
# Separate replay at 3.2 s: (time-left label, direct, mapped)
REPLAY = (
    ("6.4-7.9 s", 42, 41),
    ("~5 s", 24, 23),
    ("~3 s", 0, 0),
)
# Boundary-stop sessions: (stopped, total)
BOUNDARY = ((166, 166), (99, 160), (0, 100))


def rate(k, n=N):
    return Fraction(k, n)


def headline_gap():
    """Mapped minus direct at 3.2 s, as exact fractions."""
    return {
        "mapped": rate(MAPPED_32),
        "direct": rate(DIRECT_32),
        "diff": rate(MAPPED_32 - DIRECT_32),
        "ratio": Fraction(MAPPED_32, DIRECT_32),
        "odds_ratio": Fraction(MAPPED_32 * (N - DIRECT_32),
                               (N - MAPPED_32) * DIRECT_32),
    }


def wilson(k, n, z=1.959963984540054):
    """Wilson 95% interval for a binomial proportion (float)."""
    if n == 0:
        raise ValueError("n must be positive")
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar_bounds(k1=MAPPED_32, k2=DIRECT_32, n=N):
    """Range of McNemar chi-square compatible with paired marginals.

    Discordant pairs (b, c) satisfy b - c = k1 - k2, b <= min(k1, n-k2),
    c <= min(k2, n-k1).  Returns (min_chi2, max_chi2, feasible (b, c) list).
    """
    d = k1 - k2
    pairs = []
    for b in range(n + 1):
        c = b - d
        if c < 0 or b + c > n:
            continue
        if b > min(k1, n - k2) or c > min(k2, n - k1):
            continue
        pairs.append((b, c))
    chi2 = [Fraction(d * d, b + c) for b, c in pairs if b + c > 0]
    return min(chi2), max(chi2), pairs


def limit_elasticity():
    """Switches vs overlap limit for the mapped controller (1 -> 39)."""
    limit_ratio = LIMIT_RAISED / LIMIT_DEFAULT          # 8/3
    switch_ratio = Fraction(MAPPED_32, MAPPED_12)       # 39
    elasticity = math.log(float(switch_ratio)) / math.log(float(limit_ratio))
    return limit_ratio, switch_ratio, elasticity


def per_run_probability(k, n=N):
    """Toy: if a switch needs both runs and runs are independent with
    equal per-run probability p, then p = sqrt(k/n)."""
    return math.sqrt(k / n)


def subgroup_bounds(k, n_sub=24, n=N):
    """Bounds on one subgroup's count if the 48 split evenly (toy split;
    the abstract does not give the English/Mandarin split)."""
    lo = max(0, k - (n - n_sub))
    hi = min(n_sub, k)
    return lo, hi


def action_window(time_left, limit=LIMIT_RAISED):
    """Toy mechanics: a finish-then-stop decision can only be carried out
    if the sentence time left exceeds the voiced-overlap limit; the
    usable window is the excess.  Exact fractions, seconds."""
    left = Fraction(time_left)
    return max(Fraction(0), left - limit)


def boundary_stats():
    out = []
    for stopped, total in BOUNDARY:
        out.append({
            "stopped": stopped, "total": total,
            "rate": Fraction(stopped, total),
            "wilson": wilson(stopped, total),
        })
    return out


def clopper_pearson_extreme(k, n, alpha=0.05):
    """One-sided exact bound for k=0 (upper) or k=n (lower)."""
    if k == 0:
        return 1 - alpha ** (1 / n)
    if k == n:
        return alpha ** (1 / n)
    raise ValueError("only for k=0 or k=n")


def replay_decay():
    """Average switches in the separate replay vs time-left midpoints."""
    mids = [Fraction(143, 20), Fraction(5), Fraction(3)]  # 7.15, 5, 3
    avgs = [Fraction(d + m, 2) for _, d, m in REPLAY]
    slopes = [(avgs[i] - avgs[i + 1]) / (mids[i] - mids[i + 1])
              for i in range(2)]
    return mids, avgs, slopes


def census_windows():
    """Grid: time left (s) x overlap limit (s) -> cells with any window."""
    lefts = [Fraction(x, 2) for x in range(2, 19)]        # 1.0 .. 9.0
    limits = [Fraction(6, 5), Fraction(2), Fraction(16, 5), Fraction(4)]
    cells = [(l, lim) for l in lefts for lim in limits]
    feasible = [c for c in cells if action_window(c[0], c[1]) > 0]
    return len(feasible), len(cells)


def census_rates():
    """How many k/48 rates clear 1/2, 3/4, 9/10 (exact)."""
    return {t: sum(1 for k in range(N + 1) if Fraction(k, N) >= t)
            for t in (Fraction(1, 2), Fraction(3, 4), Fraction(9, 10))}


__all__ = [
    "N", "MAPPED_32", "DIRECT_32", "MAPPED_12", "LIMIT_DEFAULT",
    "LIMIT_RAISED", "REPLAY", "BOUNDARY", "rate", "headline_gap",
    "wilson", "mcnemar_bounds", "limit_elasticity",
    "per_run_probability", "subgroup_bounds", "action_window",
    "boundary_stats", "clopper_pearson_extreme", "replay_decay",
    "census_windows", "census_rates",
]
