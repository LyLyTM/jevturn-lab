"""Print the tables behind the README findings. Stdlib only."""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jevturn_lab import (  # noqa: E402
    BOUNDARY, REPLAY, action_window, census_rates, census_windows,
    clopper_pearson_extreme, headline_gap, limit_elasticity,
    mcnemar_bounds, per_run_probability, rate, replay_decay,
    subgroup_bounds, wilson,
)


def pct(fr):
    return f"{float(fr) * 100:.2f}%"


print("== 1. Headline at 3.2 s overlap limit (n=48) ==")
g = headline_gap()
for name, k in (("mapped", 39), ("direct", 20), ("mapped@1.2s", 1)):
    lo, hi = wilson(k, 48)
    print(f"{name:12s} {k}/48 = {rate(k)} = {pct(rate(k))}  "
          f"Wilson95 [{lo:.3f}, {hi:.3f}]  per-run toy p={per_run_probability(k):.4f}")
print(f"diff {g['diff']} = {pct(g['diff'])}  ratio {g['ratio']}  "
      f"odds ratio {g['odds_ratio']} = {float(g['odds_ratio']):.3f}")

print("\n== 2. McNemar bounds from paired marginals 39 vs 20 ==")
lo, hi, pairs = mcnemar_bounds()
print(f"feasible discordant (b,c): {pairs[0]} .. {pairs[-1]} ({len(pairs)} options)")
print(f"chi2 in [{float(lo):.3f}, {float(hi):.3f}] -> p<0.01 for every pairing")

print("\n== 3. Overlap limit 1.2 s -> 3.2 s (mapped) ==")
lr, sr, el = limit_elasticity()
print(f"limit x{lr} = {float(lr):.3f}, switches x{sr}, elasticity {el:.3f}")

print("\n== 4. Separate replay at 3.2 s (matched intent, 3-action, no pooling) ==")
for label, d, m in REPLAY:
    print(f"time left {label:10s} direct {d}/48 mapped {m}/48 gap {d - m}")
mids, avgs, slopes = replay_decay()
print(f"midpoints {[str(x) for x in mids]}, avg switches {[str(x) for x in avgs]}, "
      f"slopes {[f'{float(s):.2f}/s' for s in slopes]}")

print("\n== 5. Toy action window = time left - overlap limit ==")
for left in (Fraction(3), Fraction(5), Fraction(32, 5), Fraction(79, 10)):
    w = action_window(left)
    print(f"left {float(left):.1f} s, limit 3.2 s -> window {w} = {float(w):.1f} s "
          f"({pct(w / left) if left else '-'} of remaining)")
feasible, total = census_windows()
print(f"census grid: {feasible}/{total} cells have a positive window")

print("\n== 6. Boundary-stop sessions ==")
for stopped, total_n in BOUNDARY:
    lo, hi = wilson(stopped, total_n)
    print(f"{stopped}/{total_n} = {pct(Fraction(stopped, total_n))}  "
          f"Wilson95 [{lo:.3f}, {hi:.3f}]")
print(f"exact one-sided 95%: 166/166 lower {clopper_pearson_extreme(166, 166):.4f}, "
      f"0/100 upper {clopper_pearson_extreme(0, 100):.4f}")

print("\n== 7. Subgroup bounds if 48 split 24/24 (toy; split not in abstract) ==")
for k in (39, 20, 1):
    print(f"k={k}: one subgroup in {subgroup_bounds(k)}")

print("\n== 8. Census of k/48 rates ==")
for t, c in census_rates().items():
    print(f"rates >= {t}: {c}/49")
