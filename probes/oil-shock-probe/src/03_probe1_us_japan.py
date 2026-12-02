"""03_probe1_us_japan.py - Probe 1: US vs Japan. Plots each country's IRF AND the
difference IRF (Japan minus US) with a single band on the difference (the correct
test for a cross-country difference). Shock = +10% oil PRICE."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import oilprobe as op
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(BASE, "data/processed/us_japan_monthly_merged.csv"))
cols = ["loil", "lip", "lcpi", "ljpip", "ljpcpi"]; names = ["Oil", "US IP", "US CPI", "JP IP", "JP CPI"]
Y = d[cols].values; z = d["surprise"].values
I, S, F = op.estimate(Y, z); H = I.shape[0]-1
print(f"Probe 1 (US vs Japan) first-stage F = {F:.1f}")
# levels figure
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for axi, (a, b, t) in zip(ax, [(1, 3, "Industrial production"), (2, 4, "CPI")]):
    axi.axhline(0, color="k", lw=.6)
    for idx, col, lab in [(a, "navy", "US"), (b, "crimson", "Japan")]:
        lo, hi = op.bands(S, I, idx); axi.fill_between(range(H+1), lo, hi, alpha=.15, color=col); axi.plot(I[:, idx], color=col, lw=2, label=lab)
    axi.set_title(t); axi.set_xlabel("months"); axi.legend()
ax[0].set_ylabel("% response to +10% oil price")
fig.suptitle("Probe 1: US vs Japan (+10% oil PRICE shock)", y=1.03); fig.tight_layout()
fig.savefig(os.path.join(BASE, "output/figures/us_japan_irf_minnesota.png"), dpi=130, bbox_inches="tight")
# difference figure (JP - US)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for axi, (ia, ib, t) in zip(ax, [(1, 3, "IP difference"), (2, 4, "CPI difference")]):
    dd, (lo, hi, lo9, hi9), s68, s90 = op.difference(S, I, ia, ib)
    axi.axhline(0, color="k", lw=.8); axi.fill_between(range(H+1), lo9, hi9, alpha=.12, color="purple")
    axi.fill_between(range(H+1), lo, hi, alpha=.25, color="purple"); axi.plot(dd, color="purple", lw=2)
    axi.set_title(f"{t}: Japan minus US"); axi.set_xlabel("months")
    print(f"  {t}: sig68 {s68 if s68 else 'none'} | sig90 {s90 if s90 else 'none'}")
ax[0].set_ylabel("% difference")
fig.suptitle("Probe 1 difference IRF: Japan minus US (68% & 90% bands)", y=1.03); fig.tight_layout()
fig.savefig(os.path.join(BASE, "output/figures/diff_us_japan.png"), dpi=130, bbox_inches="tight")
print("saved us_japan_irf_minnesota.png, diff_us_japan.png")
