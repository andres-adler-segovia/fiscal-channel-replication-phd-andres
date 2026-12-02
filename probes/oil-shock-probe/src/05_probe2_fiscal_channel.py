"""05_probe2_fiscal_channel.py - Probe 2: the fiscal channel of an oil-supply shock.
Local projections of the Geiger fiscal block on Kanzig's identified oil shock
(aggregated to quarterly), normalized to +10% oil PRICE. Newey-West bands.
This is the novel step: Kanzig's shock meets Geiger's fiscal block (deficit, taxes,
transfers, spending) - neither paper did this jointly."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(BASE))
sh = pd.read_csv(os.path.join(BASE, "data/processed/kanzig_shock_monthly.csv")); sh["date"] = pd.to_datetime(sh["date"])
sh["q"] = sh["date"].dt.to_period("Q"); shock_q = sh.groupby("q")["news_shock"].sum().reset_index()
oil = pd.read_csv(os.path.join(BASE, "data/raw/fred/WTISPLC.csv")); oil.columns = ["date", "oil"]
oil["date"] = pd.to_datetime(oil["date"]); oil["q"] = oil["date"].dt.to_period("Q")
oilq = oil.groupby("q")["oil"].mean().reset_index(); oilq["loil"] = 100*np.log(oilq["oil"])
g = pd.read_csv(os.path.join(REPO, "Data_Processing/Final_VAR_Dataset/baseline_var_dataset_v2.csv"))
g["date"] = pd.to_datetime(g["date"]); g["q"] = g["date"].dt.to_period("Q")
m = g.merge(oilq, on="q").merge(shock_q, on="q")
m = m[(m["q"] >= pd.Period("1983Q3")) & (m["q"] <= pd.Period("2017Q4"))].reset_index(drop=True)
T = len(m); s = m["news_shock"].values; H = 16; L = 4
def ols_nw(y, X, lag):
    b = np.linalg.lstsq(X, y, rcond=None)[0]; u = y-X@b; XtXi = np.linalg.inv(X.T@X)
    S = (X*u[:, None]).T@(X*u[:, None])
    for l in range(1, lag+1):
        w = 1-l/(lag+1); Xu = X*u[:, None]; G = Xu[l:].T@Xu[:-l]; S += w*(G+G.T)
    V = XtXi@S@XtXi; return b, np.sqrt(np.diag(V))
def lp(yv):
    beta = np.zeros(H+1); se = np.zeros(H+1)
    for h in range(H+1):
        rows = []; dep = []
        for t in range(L, T-h):
            rows.append([1.0, s[t]]+[yv[t-1-i] for i in range(L)]+[s[t-1-i] for i in range(L)]); dep.append(yv[t+h])
        b, sd = ols_nw(np.array(dep), np.array(rows), max(h, 1)); beta[h] = b[1]; se[h] = sd[1]
    return beta, se
boil, _ = lp(m["loil"].values); factor = 10.0/np.max(np.abs(boil))   # normalize to +10% oil price
targets = {"GDP": "real_GDP", "Deflator": "GDP_deflator", "Deficit": "fiscal_deficit_ratio",
           "Tax rev": "real_tax_revenues", "Transfers": "real_transfers", "Gov spend": "real_gov_spending"}
fig, ax = plt.subplots(2, 3, figsize=(12, 6))
for axi, (nm, col) in zip(ax.flat, targets.items()):
    b, se = lp(m[col].values); b *= factor; se *= factor
    k = int(np.argmax(np.abs(b))); t = abs(b[k])/se[k]
    print(f"  {nm:9s} peak {b[k]:+.2f}% at {k}q (t={t:.2f})")
    axi.axhline(0, color="k", lw=.6); axi.fill_between(range(H+1), b-se, b+se, alpha=.25, color="teal")
    axi.plot(b, color="teal", lw=2); axi.set_title(nm); axi.set_xlabel("quarters")
fig.suptitle("Probe 2: fiscal channel of oil-supply shock (+10% oil PRICE), LP on Kanzig shock, 68% NW bands", y=1.02)
fig.tight_layout(); fig.savefig(os.path.join(BASE, "output/figures/oil_fiscal_LP.png"), dpi=130, bbox_inches="tight")
print("saved output/figures/oil_fiscal_LP.png")
