# Oil-Supply Shock Probe

Feasibility probes extending the replicated fiscal-channel model to an identified
oil-supply shock.

## Shock convention (read first)

The structural shock is Kanzig (2021)'s OPEC oil-supply surprise series, used as an
EXTERNAL INSTRUMENT and normalized to a **+10% oil PRICE impact**. A positive shock is
a +10% rise in the real oil price, i.e. a CONTRACTIONARY oil-supply shock (fewer
barrels, as in the 1990 Kuwait invasion). It is NOT an increase in oil production.
The US responses confirm the sign convention: a +10% oil price shock lowers US
industrial production and raises US CPI.

## What each script does (run in order, from `src/`)

| Script | Output |
|---|---|
| `01_build_data.py` | Builds all model-ready monthly datasets into `data/processed/` |
| `02_us_baseline.py` | Reproduces Kanzig's US oil-shock IRFs (sanity baseline), F about 19 |
| `03_probe1_us_japan.py` | Probe 1: US vs Japan, levels AND difference IRF (Japan minus US) |
| `04_probe1b_japan_canada.py` | Probe 1b: Japan vs Canada, levels AND difference IRF |
| `05_probe2_fiscal_channel.py` | Probe 2: fiscal channel of the oil shock (LP on Geiger fiscal block) |
| `06_fx_augmented.py` | Robustness: difference IRFs with the USD exchange-rate channel added |

`oilprobe.py` holds the shared Minnesota-shrunk proxy-SVAR estimator.

## Findings (honest summary)

- Baseline reproduces Kanzig (US IP down, CPI up; F about 19).
- Probes 1 and 1b: the cross-country DIFFERENCE IRF (the correct test) is NOT
  significant at 68% or 90%, and stays null even after adding the exchange-rate
  channel. The cross-country exposure contrast is not detectable at the aggregate
  output/price level in this sample.
- Probe 2: feeding the oil shock into the fiscal system, output falls, prices rise,
  the deficit widens, and transfers rise, with prices, deficit and transfers
  significant at 90%. This is the paper's own fiscal mechanism appearing for a
  supply shock. Caveats: the quarterly instrument is weak (F about 4), so Probe 2
  uses Kanzig's pre-identified shock directly; and the tax response is not robust
  across methods. The exchange-rate transmission channel for Japan is a next step.

## Reproduce

1. Place raw data (gitignored) under `data/raw/`: the Kanzig file
   `oilSupplyNewsShocks_2017M12.xlsx` (from github.com/dkaenzig/oilsupplynews),
   `WTISPLC.csv` (FRED), and the Japan/Canada FRED series under `data/raw/japan`
   and `data/raw/canada`.
2. From `src/`: `python3 01_build_data.py` then run `02`..`06`.
   Requires: numpy, pandas, matplotlib, openpyxl.
