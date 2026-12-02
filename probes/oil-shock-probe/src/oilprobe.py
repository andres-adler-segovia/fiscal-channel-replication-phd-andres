"""
oilprobe.py  -  shared estimation utilities for the oil-supply-shock probe.

Shock convention (IMPORTANT): throughout, the structural oil-supply shock is
identified with Kanzig (2021)'s OPEC oil-supply surprise series as an EXTERNAL
INSTRUMENT, and is normalized to a +10% OIL PRICE impact. A positive shock is a
+10% increase in the real oil price (i.e. a CONTRACTIONARY oil-supply shock,
like the 1990 Kuwait invasion), NOT an increase in oil production.
"""
import numpy as np, pandas as pd

def load_fred(path, name):
    d = pd.read_csv(path).iloc[:, :2]; d.columns = ["date", name]
    d["date"] = pd.to_datetime(d["date"]); d[name] = pd.to_numeric(d[name], errors="coerce")
    return d.dropna()

def _design(Y, p):
    Tn = len(Y); Xl = np.hstack([Y[p-i-1:Tn-i-1] for i in range(p)])
    return np.hstack([np.ones((Tn-p, 1)), Xl]), Y[p:]

def _minnesota_dummies(Y, p, lam, k):
    n = Y.shape[1]
    s = np.array([np.std(np.diff(Y[:, i]), ddof=1) for i in range(n)])
    Yd1 = np.vstack([np.diag(s)/lam, np.zeros((n*(p-1), n))])
    Xd1 = np.hstack([np.zeros((n*p, 1)), np.kron(np.diag(np.arange(1, p+1)), np.diag(s))/lam])
    Yg = np.vstack([Yd1, np.diag(s), np.zeros((1, n))])
    Xg = np.vstack([Xd1, np.zeros((n, k)), np.zeros((1, k))]); Xg[-1, 0] = 1e-4
    return Yg, Xg

def _fit(X, Yd, Xg, Yg):
    B = np.linalg.lstsq(np.vstack([X, Xg]), np.vstack([Yd, Yg]), rcond=None)[0]
    return B, Yd - X@B

def _irf(B, b, n, p, H):
    A = B[1:].T; C = np.zeros((n*p, n*p)); C[:n, :] = A; C[n:, :-n] = np.eye(n*(p-1))
    st = np.zeros(n*p); st[:n] = b; o = np.zeros((H+1, n))
    for h in range(H+1): o[h] = st[:n]; st = C@st
    return o

def _identify(U, zc, scale=10.0):
    s = (U.T@zc)/len(zc); return s/s[0]*scale   # normalize to +10% oil PRICE

def first_stage_F(Y, z, p=12):
    X, Yd = _design(Y, p); B = np.linalg.lstsq(X, Yd, rcond=None)[0]; U = Yd - X@B
    zc = z[p:]-z[p:].mean(); xz = np.vstack([np.ones_like(zc), zc]).T
    bb = np.linalg.lstsq(xz, U[:, 0], rcond=None)[0]; fit = xz@bb
    return np.var(fit, ddof=1)/(np.var(U[:, 0]-fit, ddof=1)/(len(zc)-2))

def estimate(Y, z, p=12, H=48, lam=0.2, R=800, seed=0):
    """Minnesota-shrunk proxy-SVAR. Returns (irf[H+1,n], bootstrap[R,H+1,n], F)."""
    n = Y.shape[1]; X, Yd = _design(Y, p); zc = z[p:]-z[p:].mean(); k = X.shape[1]
    Yg, Xg = _minnesota_dummies(Y, p, lam, k)
    B, U = _fit(X, Yd, Xg, Yg); b = _identify(U, zc); I = _irf(B, b, n, p, H)
    F = first_stage_F(Y, z, p)
    rng = np.random.default_rng(seed); store = np.zeros((R, H+1, n))
    for r in range(R):
        e = rng.choice([-1, 1], size=(len(Yd), 1)); Bb, Ub = _fit(X, X@B+U*e, Xg, Yg)
        store[r] = _irf(Bb, _identify(Ub, zc), n, p, H)
    return I, store, F

def bands(store, I, j):
    lo, hi = np.percentile(store[:, :, j], 16, 0), np.percentile(store[:, :, j], 84, 0)
    return lo, hi

def difference(store, I, ia, ib):
    """Difference IRF (series ib minus ia) with 68/90% bands and significance horizons."""
    S = store[:, :, ib]-store[:, :, ia]; d = I[:, ib]-I[:, ia]; H = I.shape[0]-1
    lo, hi = np.percentile(S, 16, 0), np.percentile(S, 84, 0)
    lo9, hi9 = np.percentile(S, 5, 0), np.percentile(S, 95, 0)
    sig68 = [h for h in range(H+1) if lo[h] > 0 or hi[h] < 0]
    sig90 = [h for h in range(H+1) if lo9[h] > 0 or hi9[h] < 0]
    return d, (lo, hi, lo9, hi9), sig68, sig90
