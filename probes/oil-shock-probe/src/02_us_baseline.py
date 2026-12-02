"""02_us_baseline.py - reproduce Kanzig's US oil-supply-shock IRFs (sanity baseline).
Shock = +10% oil PRICE (Kanzig convention)."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import oilprobe as op
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(BASE, "data/processed/us_monthly_merged.csv"))
cols = ["loil", "lip", "lcpi"]; names = ["Oil price", "US IP", "US CPI"]
Y = d[cols].values; z = d["surprise"].values
I, S, F = op.estimate(Y, z); H = I.shape[0]-1
print(f"US baseline first-stage F = {F:.1f}")
for j, nm in enumerate(names):
    k = int(np.argmax(np.abs(I[:, j]))); print(f"  {nm:10s} peak {I[k,j]:+.2f}% at {k}m")
fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
for j, nm in enumerate(names):
    lo, hi = op.bands(S, I, j); ax[j].axhline(0, color="k", lw=.6)
    ax[j].fill_between(range(H+1), lo, hi, alpha=.2, color="steelblue"); ax[j].plot(I[:, j], color="navy", lw=1.8)
    ax[j].set_title(nm); ax[j].set_xlabel("months")
ax[0].set_ylabel("% response to +10% oil price")
fig.suptitle("US baseline: oil-supply shock (+10% oil PRICE, Kanzig convention), 1983m7-2017m12", y=1.04)
fig.tight_layout(); fig.savefig(os.path.join(BASE, "output/figures/us_baseline_irf.png"), dpi=130, bbox_inches="tight")
print("saved output/figures/us_baseline_irf.png")
