"""07_tax_diagnostic.py - reconcile the tax-revenue response across estimators.
Plots the structural-VAR tax IRF and the local-projection tax IRF (both to a
+10% oil PRICE shock) with 68% bands, and reports whether they are statistically
consistent. Figure: output/figures/tax_diagnostic.png."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(os.path.dirname(BASE))
sh = pd.read_csv(os.path.join(BASE,"data/processed/kanzig_shock_monthly.csv")); sh["date"]=pd.to_datetime(sh["date"]); sh["q"]=sh["date"].dt.to_period("Q")
zq = sh.groupby("q")["surprise"].sum().reset_index(); sq = sh.groupby("q")["news_shock"].sum().reset_index()
oil = pd.read_csv(os.path.join(BASE,"data/raw/fred/WTISPLC.csv")); oil.columns=["date","oil"]; oil["date"]=pd.to_datetime(oil["date"]); oil["q"]=oil["date"].dt.to_period("Q")
oilq = oil.groupby("q")["oil"].mean().reset_index(); oilq["loil"]=100*np.log(oilq["oil"])
g = pd.read_csv(os.path.join(REPO,"Data_Processing/Final_VAR_Dataset/baseline_var_dataset_v2.csv")); g["date"]=pd.to_datetime(g["date"]); g["q"]=g["date"].dt.to_period("Q")
m = g.merge(oilq,on="q").merge(zq,on="q").merge(sq,on="q"); m = m[(m["q"]>=pd.Period("1983Q3"))&(m["q"]<=pd.Period("2017Q4"))].reset_index(drop=True)
T=len(m); H=16
vars=["loil","real_GDP","GDP_deflator","EBP","y1_yield","fiscal_deficit_ratio","real_tax_revenues","real_transfers","real_gov_spending"]; TAX=vars.index("real_tax_revenues")
Y=m[vars].values; z=m["surprise"].values; n=len(vars); p=4; lam=0.2; Tn=len(Y)
Xl=np.hstack([Y[p-i-1:Tn-i-1] for i in range(p)]); X=np.hstack([np.ones((Tn-p,1)),Xl]); Yd=Y[p:]; zc=z[p:]-z[p:].mean(); k=X.shape[1]
s=np.array([np.std(np.diff(Y[:,i]),ddof=1) for i in range(n)])
Yg=np.vstack([np.vstack([np.diag(s)/lam,np.zeros((n*(p-1),n))]),np.diag(s),np.zeros((1,n))])
Xg=np.vstack([np.hstack([np.zeros((n*p,1)),np.kron(np.diag(np.arange(1,p+1)),np.diag(s))/lam]),np.zeros((n,k)),np.zeros((1,k))]); Xg[-1,0]=1e-4
def fit(Yd_): B=np.linalg.lstsq(np.vstack([X,Xg]),np.vstack([Yd_,Yg]),rcond=None)[0]; return B,Yd_-X@B
def irf(B,b):
    A=B[1:].T; C=np.zeros((n*p,n*p)); C[:n,:]=A; C[n:,:-n]=np.eye(n*(p-1)); st=np.zeros(n*p); st[:n]=b; o=np.zeros((H+1,n))
    for h in range(H+1): o[h]=st[:n]; st=C@st
    return o
B,U=fit(Yd); b=(U.T@zc)/len(zc); b=b/b[0]*10.0; I=irf(B,b)
rng=np.random.default_rng(0); R=500; store=np.zeros((R,H+1))
for r in range(R):
    e=rng.choice([-1,1],size=(Tn-p,1)); Bb,Ub=fit(X@B+U*e); sb=(Ub.T@zc)/len(zc); store[r]=irf(Bb,sb/sb[0]*10.0)[:,TAX]
svar=I[:,TAX]; slo=np.percentile(store,16,0); shi=np.percentile(store,84,0)
# local projection on the identified shock
sv=m["news_shock"].values; L=4
def ols_nw(y,Xm,lag):
    bb=np.linalg.lstsq(Xm,y,rcond=None)[0]; u=y-Xm@bb; XtXi=np.linalg.inv(Xm.T@Xm); S=(Xm*u[:,None]).T@(Xm*u[:,None])
    for l in range(1,lag+1): w=1-l/(lag+1); Xu=Xm*u[:,None]; G=Xu[l:].T@Xu[:-l]; S+=w*(G+G.T)
    V=XtXi@S@XtXi; return bb,np.sqrt(np.diag(V))
def lp(yv):
    be=np.zeros(H+1); se=np.zeros(H+1)
    for h in range(H+1):
        rows=[];dep=[]
        for t in range(L,T-h): rows.append([1.0,sv[t]]+[yv[t-1-i] for i in range(L)]+[sv[t-1-i] for i in range(L)]); dep.append(yv[t+h])
        bb,sd=ols_nw(np.array(dep),np.array(rows),max(h,1)); be[h]=bb[1]; se[h]=sd[1]
    return be,se
boil,_=lp(m["loil"].values); f=10.0/np.max(np.abs(boil)); lpt,lpse=lp(m["real_tax_revenues"].values); lpt*=f; lpse*=f
sep=[h for h in range(H+1) if slo[h]>lpt[h]+lpse[h] or lpt[h]-lpse[h]>shi[h]]
print("Horizons where SVAR and LP tax bands do NOT overlap:", sep if sep else "NONE (statistically consistent)")
fig,ax=plt.subplots(figsize=(7,4)); ax.axhline(0,color="k",lw=.7)
ax.fill_between(range(H+1),slo,shi,alpha=.2,color="darkred"); ax.plot(svar,color="darkred",lw=2,label="SVAR (proxy-SVAR)")
ax.fill_between(range(H+1),lpt-lpse,lpt+lpse,alpha=.2,color="teal"); ax.plot(lpt,color="teal",lw=2,label="Local projection (identified shock)")
ax.set_title("Tax-revenue response to +10% oil PRICE shock: SVAR vs LP (68% bands)"); ax.set_xlabel("quarters"); ax.set_ylabel("% response"); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(BASE,"output/figures/tax_diagnostic.png"),dpi=130,bbox_inches="tight"); print("saved output/figures/tax_diagnostic.png")
