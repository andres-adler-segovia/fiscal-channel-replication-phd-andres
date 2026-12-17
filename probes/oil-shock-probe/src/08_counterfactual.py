"""08_counterfactual.py - fiscal cushioning counterfactual for the oil shock.
Geiger-style experiment: estimate the baseline response of the fiscal system to a
+10% oil PRICE shock, then switch OFF the fiscal response by feeding offsetting
own-equation shocks that hold the fiscal block (deficit, tax, transfers, spending)
at zero, and compare the output and price paths. Figure: output/figures/oil_counterfactual.png.
Finding: output falls deeper without the fiscal response (tax-driven), consistent with
cushioning; magnitude is imprecise (bootstrap cushioning share ~24%, wide band)."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(os.path.dirname(BASE))
sh = pd.read_csv(os.path.join(BASE,"data/processed/kanzig_shock_monthly.csv")); sh["date"]=pd.to_datetime(sh["date"]); sh["q"]=sh["date"].dt.to_period("Q")
zq = sh.groupby("q")["surprise"].sum().reset_index()
oil = pd.read_csv(os.path.join(BASE,"data/raw/fred/WTISPLC.csv")); oil.columns=["date","oil"]; oil["date"]=pd.to_datetime(oil["date"]); oil["q"]=oil["date"].dt.to_period("Q")
oilq = oil.groupby("q")["oil"].mean().reset_index(); oilq["loil"]=100*np.log(oilq["oil"])
g = pd.read_csv(os.path.join(REPO,"Data_Processing/Final_VAR_Dataset/baseline_var_dataset_v2.csv")); g["date"]=pd.to_datetime(g["date"]); g["q"]=g["date"].dt.to_period("Q")
m = g.merge(oilq,on="q").merge(zq,on="q"); m = m[(m["q"]>=pd.Period("1983Q3"))&(m["q"]<=pd.Period("2017Q4"))].reset_index(drop=True)
vars=["loil","real_GDP","GDP_deflator","EBP","y1_yield","fiscal_deficit_ratio","real_tax_revenues","real_transfers","real_gov_spending"]
GDP,DEF=1,2; FISC=[5,6,7,8]
Y=m[vars].values; z=m["surprise"].values; n=len(vars); p=4; H=20; lam=0.2; Tn=len(Y)
Xl=np.hstack([Y[p-i-1:Tn-i-1] for i in range(p)]); X=np.hstack([np.ones((Tn-p,1)),Xl]); Yd=Y[p:]; zc=z[p:]-z[p:].mean(); k=X.shape[1]
s=np.array([np.std(np.diff(Y[:,i]),ddof=1) for i in range(n)])
Yg=np.vstack([np.vstack([np.diag(s)/lam,np.zeros((n*(p-1),n))]),np.diag(s),np.zeros((1,n))])
Xg=np.vstack([np.hstack([np.zeros((n*p,1)),np.kron(np.diag(np.arange(1,p+1)),np.diag(s))/lam]),np.zeros((n,k)),np.zeros((1,k))]); Xg[-1,0]=1e-4
def fit(Yd_): B=np.linalg.lstsq(np.vstack([X,Xg]),np.vstack([Yd_,Yg]),rcond=None)[0]; return B,Yd_-X@B
def companion(B): A=B[1:].T; C=np.zeros((n*p,n*p)); C[:n,:]=A; C[n:,:-n]=np.eye(n*(p-1)); return C
def irf_base(C,b):
    st=np.zeros(n*p); st[:n]=b; o=np.zeros((H+1,n))
    for h in range(H+1): o[h]=st[:n]; st=C@st
    return o
def irf_cf(C,b,hold):
    st=np.zeros(n*p); st[:n]=b
    for idx in hold: st[idx]=0.0
    o=np.zeros((H+1,n))
    for h in range(H+1):
        o[h]=st[:n].copy(); st=C@st
        for idx in hold: st[idx]=0.0
    return o
B,U=fit(Yd); b=(U.T@zc)/len(zc); b=b/b[0]*10.0; C=companion(B)
base=irf_base(C,b); cf=irf_cf(C,b,FISC)
kG=int(np.argmax(np.abs(cf[:,GDP]))); share=(abs(cf[kG,GDP])-abs(base[kG,GDP]))/abs(cf[kG,GDP])*100
print(f"Output: baseline {base[kG,GDP]:+.2f}% vs no-fiscal {cf[kG,GDP]:+.2f}% at q{kG}  (point cushioning {share:.0f}%)")
rng=np.random.default_rng(0); R=400; sh_=[]
for r in range(R):
    e=rng.choice([-1,1],size=(Tn-p,1)); Bb,Ub=fit(X@B+U*e); b2=(Ub.T@zc)/len(zc); b2=b2/b2[0]*10.0; Cb=companion(Bb)
    ba=irf_base(Cb,b2); ca=irf_cf(Cb,b2,FISC); kk=int(np.argmax(np.abs(ca[:,GDP])))
    if abs(ca[kk,GDP])>1e-6: sh_.append((abs(ca[kk,GDP])-abs(ba[kk,GDP]))/abs(ca[kk,GDP])*100)
sh_=np.array(sh_); print(f"Bootstrap output cushioning share: median {np.median(sh_):.0f}% [{np.percentile(sh_,16):.0f}, {np.percentile(sh_,84):.0f}]")
fig,ax=plt.subplots(1,2,figsize=(11,4))
for axi,(idx,ttl) in zip(ax,[(GDP,"Output (GDP)"),(DEF,"Prices (GDP deflator)")]):
    axi.axhline(0,color="k",lw=.7)
    axi.plot(base[:,idx],color="navy",lw=2.2,label="Baseline (fiscal response on)")
    axi.plot(cf[:,idx],color="crimson",lw=2.2,ls="--",label="Counterfactual (fiscal response off)")
    axi.fill_between(range(H+1),base[:,idx],cf[:,idx],alpha=.15,color="grey"); axi.set_title(ttl); axi.set_xlabel("quarters")
ax[0].set_ylabel("% response to +10% oil price"); ax[0].legend(loc="lower left",fontsize=8)
fig.suptitle("Fiscal cushioning of an oil-supply shock: baseline vs fiscal response switched off",y=1.02)
fig.tight_layout(); fig.savefig(os.path.join(BASE,"output/figures/oil_counterfactual.png"),dpi=130,bbox_inches="tight"); print("saved output/figures/oil_counterfactual.png")
