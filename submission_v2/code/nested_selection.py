"""Select among 16 configurations on 2016-2020 rolling-origin RMSE only, then score 2021-2025 once.
Usage: python code/nested_selection.py <repo_root> ."""
import sys,json,numpy as np,pandas as pd,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
repo,out=sys.argv[1:3]
src=open(f"{out}/code/pilot_experiment.py").read()
exec(src[src.index("from sklearn"):src.index("repo, out =")])
exec(src[src.index("d = pd.read_csv"):src.index("res=[]; preds={}")])
def roll(mk,f,years,seeds):
    P=[]
    for yr in years:
        a,b=t[t.year<yr],t[t.year==yr]
        P.append(b.assign(pred=np.mean([mk(s).fit(a[f],a.y).predict(b[f]) for s in seeds],axis=0)))
    return pd.concat(P)
rm=lambda P,c="pred":float(np.sqrt(((P.y-P[c])**2).mean()))
V=[]
for sn,f in sets.items():
    for mn,mk in models.items():
        P=roll(mk,f,range(2016,2021),range(1) if mn=="Ridge" else range(5))
        V.append(dict(model=mn,set=sn[0],val_rmse=rm(P),val_persist=rm(P,"lag1"),n=len(P),key=sn))
V=pd.DataFrame(V).sort_values("val_rmse");V.drop(columns="key").to_csv(f"{out}/results/validation_selection.csv",index=False)
b=V.iloc[0]
P=roll(models[b.model],sets[b.key],range(2021,2026),range(1) if b.model=="Ridge" else range(5))
rng=np.random.default_rng(0);ids=P.pid.unique();ix={i:np.where(P.pid.values==i)[0] for i in ids}
a,c=((P.y-P.pred)**2).values,((P.y-P.lag1)**2).values;D=[]
for _ in range(2000):
    s=np.concatenate([ix[i] for i in rng.choice(ids,len(ids))]);D.append(np.sqrt(a[s].mean())-np.sqrt(c[s].mean()))
R=dict(selected=f"{b.model} {b.set}",val_rmse=b.val_rmse,val_persist=b.val_persist,val_n=int(b.n),n=len(P),
 rmse=rm(P),mae=float(abs(P.y-P.pred).mean()),nse=float(1-a.sum()/((P.y-P.y.mean())**2).sum()),persist=rm(P,"lag1"),ci=np.percentile(D,[2.5,97.5]).tolist())
json.dump(R,open(f"{out}/results/nested_result.json","w"),indent=1)
plt.figure(figsize=(8,4));plt.scatter(P.pred,P.y-P.pred,c="#1f6f8b");plt.axhline(0,color="gray",ls="--");plt.xlabel("Predicted depth (m bgl)");plt.ylabel("Observed minus predicted (m)");plt.tight_layout();plt.savefig(f"{out}/latex/figures/residuals.png",dpi=250)
print(json.dumps(R));print(V.drop(columns="key").head(5).round(3).to_string(index=False))
