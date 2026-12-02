"""06_fx_augmented.py - robustness: add the USD exchange-rate channel (JPY/USD,
CAD/USD) to the cross-country systems, since oil is priced in USD. Reports the
difference IRFs (the correct cross-country test) with the FX channel included."""
import os, numpy as np, pandas as pd
import oilprobe as op
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(BASE, "data/processed/fx_augmented_merged.csv"))
def report(cols, names, ia, ib, tag):
    Y = d[cols].values; z = d["surprise"].values
    I, S, F = op.estimate(Y, z); print(f"\n{tag}: first-stage F = {F:.1f}")
    for lab, a, b in [("IP diff", ia[0], ib[0]), ("CPI diff", ia[1], ib[1])]:
        dd, _, s68, s90 = op.difference(S, I, a, b)
        k = int(np.argmax(np.abs(dd))); print(f"  {lab}: peak {dd[k]:+.2f} at {k}m | sig68 {s68 if s68 else 'none'} | sig90 {s90 if s90 else 'none'}")
# US vs Japan + yen:  loil,lusip,luscpi,ljpip,ljpcpi,ljpfx
report(["loil", "lusip", "luscpi", "ljpip", "ljpcpi", "ljpfx"], None, (1, 2), (3, 4), "US vs Japan + yen/USD")
# Japan vs Canada + both FX: loil,ljpip,ljpcpi,ljpfx,lcaip,lcacpi,lcafx
report(["loil", "ljpip", "ljpcpi", "ljpfx", "lcaip", "lcacpi", "lcafx"], None, (1, 2), (4, 5), "Japan vs Canada + FX")
