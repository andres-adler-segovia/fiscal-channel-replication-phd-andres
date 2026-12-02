"""01_build_data.py - build all model-ready monthly datasets from raw sources.
Outputs CSVs into data/processed/. Shock = Kanzig OPEC oil-supply surprise."""
import os, numpy as np, pandas as pd
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(BASE))
raw = lambda *a: os.path.join(BASE, "data", "raw", *a)
proc = lambda f: os.path.join(BASE, "data", "processed", f)
def lf(p, nm):
    d = pd.read_csv(p).iloc[:, :2]; d.columns = ["date", nm]
    d["date"] = pd.to_datetime(d["date"]); d[nm] = pd.to_numeric(d[nm], errors="coerce"); return d.dropna()

# Kanzig monthly sheet: surprise (instrument) + identified news shock
m = pd.read_excel(raw("kanzig", "oilSupplyNewsShocks_2017M12.xlsx"), sheet_name="Monthly")
m.columns = ["date", "surprise", "news_shock"]
m["date"] = pd.to_datetime(m["date"].str.replace("M", "-")+"-01")
m.to_csv(proc("kanzig_shock_monthly.csv"), index=False)

oil = lf(raw("fred", "WTISPLC.csv"), "oil")
usip = lf(os.path.join(REPO, "Raw_Data/FRED/Macro/Industrial_Production_INDPRO.csv"), "usip")
uscpi = lf(os.path.join(REPO, "Raw_Data/FRED/Macro/CPI_CPIAUCSL.csv"), "uscpi")
jpip = lf(raw("japan", "JPNPROINDMISMEI.csv"), "jpip"); jpcpi = lf(raw("japan", "JPNCPIALLMINMEI.csv"), "jpcpi")
jpfx = lf(raw("japan", "EXJPUS.csv"), "jpfx")
caip = lf(raw("canada", "CANPROINDMISMEI.csv"), "caip"); cacpi = lf(raw("canada", "CANCPIALLMINMEI.csv"), "cacpi")
cafx = lf(raw("canada", "EXCAUS.csv"), "cafx")

def win(df): return df[(df.date >= "1983-07-01") & (df.date <= "2017-12-01")].reset_index(drop=True)

# US only
us = win(m[["date", "surprise", "news_shock"]].merge(oil, on="date").merge(usip, on="date").merge(uscpi, on="date"))
for a, b in [("oil", "loil"), ("usip", "lip"), ("uscpi", "lcpi")]: us[b] = 100*np.log(us[a])
us.to_csv(proc("us_monthly_merged.csv"), index=False)

# US + Japan
uj = win(m[["date", "surprise"]].merge(oil, on="date").merge(usip, on="date").merge(uscpi, on="date")
         .merge(jpip, on="date").merge(jpcpi, on="date"))
for a, b in [("oil", "loil"), ("usip", "lip"), ("uscpi", "lcpi"), ("jpip", "ljpip"), ("jpcpi", "ljpcpi")]: uj[b] = 100*np.log(uj[a])
uj.to_csv(proc("us_japan_monthly_merged.csv"), index=False)

# Japan + Canada
jc = win(m[["date", "surprise"]].merge(oil, on="date").merge(jpip, on="date").merge(jpcpi, on="date")
         .merge(caip, on="date").merge(cacpi, on="date"))
for a, b in [("oil", "loil"), ("jpip", "ljpip"), ("jpcpi", "ljpcpi"), ("caip", "lcaip"), ("cacpi", "lcacpi")]: jc[b] = 100*np.log(jc[a])
jc.to_csv(proc("japan_canada_monthly_merged.csv"), index=False)

# FX-augmented (all)
fx = m[["date", "surprise"]]
for x in [oil, usip, uscpi, jpip, jpcpi, jpfx, caip, cacpi, cafx]: fx = fx.merge(x, on="date")
fx = win(fx)
for a in ["oil", "usip", "uscpi", "jpip", "jpcpi", "jpfx", "caip", "cacpi", "cafx"]: fx["l"+a] = 100*np.log(fx[a])
fx.to_csv(proc("fx_augmented_merged.csv"), index=False)
print("Built processed datasets. Sample 1983Q3-2017M12, T =", len(uj))
