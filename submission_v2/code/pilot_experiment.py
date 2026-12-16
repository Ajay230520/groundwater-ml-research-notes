"""Leakage-safe pilot: next pre-monsoon (May) depth-to-water, Vadodara.
Location IDs are coordinate proxies, NOT confirmed CGWB wells.
Usage: python pilot_experiment.py <repo_root> <output_dir>"""
import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, shap
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from xgboost import XGBRegressor
from catboost import CatBoostRegressor
repo, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(f"{repo}/06_Exploratory_Analysis/audit_outputs/AQUAVISTA_CGWB_nonconflicted_candidates.csv", parse_dates=["observation_date"])
d = d[~d.exact_duplicate_row_copy_after_first.astype(bool)]
m = d[d.observation_date.dt.month == 5].copy()
m["year"] = m.observation_date.dt.year
m = m.drop_duplicates(["provisional_location_id","year"]).sort_values(["provisional_location_id","year"])
r = pd.read_csv(f"{repo}/04_Processed_Data/Rainfall/AQUAVISTA_IMD_Vadodara_daily_rainfall_2010_2025.csv", parse_dates=["date"])
r = r[r.date.dt.month.between(6,9)]
r["year"] = r.date.dt.year
r["pid"] = [f"{a:.4f}_{b:.4f}" for a,b in zip(r.well_latitude, r.well_longitude)]
mon = r.groupby(["pid","year"]).rainfall_mm.sum(min_count=100)
district = r.groupby(["year","date"]).rainfall_mm.mean().groupby("year").sum()
rows=[]
for pid,g in m.groupby("provisional_location_id"):
    y, v = g.year.values, g.water_level_mbgl.values
    lat, lon = g.latitude.iloc[0], g.longitude.iloc[0]
    for i in range(1,len(g)):
        if y[i]-y[i-1] > 2: continue
        # causal: only readings <= origin, and the monsoon BEFORE the origin May
        ry = y[i-1]-1
        key=(f"{lat:.4f}_{lon:.4f}", ry)
        rain = mon.get(key, district.get(ry, np.nan))
        rows.append(dict(pid=pid, year=y[i], y=v[i], lag1=v[i-1], lag2=v[i-2] if i>1 else np.nan,
            hist_mean=v[:i].mean(), change=v[i-1]-v[i-2] if i>1 else np.nan, gap=y[i]-y[i-1],
            rain=rain, rain_anom=rain-district.loc[:ry].mean() if ry>=2010 else np.nan, lat=lat, lon=lon))
t = pd.DataFrame(rows)
t = t[t.year >= 2012].reset_index(drop=True)   # rainfall available for every row
tr, te = t[t.year <= 2020], t[t.year >= 2021]
T=["lag1","lag2","hist_mean","change","gap"]; M=["rain","rain_anom"]; S=["lat","lon"]
sets={"A: Temporal":T,"B: Temporal+Rain":T+M,"C: Temporal+Location":T+S,"D: Temporal+Rain+Location":T+M+S}
models={"Ridge":lambda s:make_pipeline(SimpleImputer(),StandardScaler(),Ridge(alpha=1.0)),
 "Random Forest":lambda s:make_pipeline(SimpleImputer(),RandomForestRegressor(400,min_samples_leaf=3,random_state=s)),
 "XGBoost":lambda s:XGBRegressor(n_estimators=250,max_depth=3,learning_rate=0.03,subsample=0.8,colsample_bytree=0.9,reg_lambda=2,random_state=s),
 "CatBoost":lambda s:CatBoostRegressor(iterations=400,depth=4,learning_rate=0.03,l2_leaf_reg=5,random_seed=s,verbose=0,allow_writing_files=False)}
def met(p):
    e=te.y.values-p
    return dict(MAE=np.abs(e).mean(), RMSE=np.sqrt((e**2).mean()), NSE=1-(e**2).sum()/((te.y-te.y.mean())**2).sum())
res=[]; preds={}
for n,p in [("Persistence",te.lag1.values),("Location mean",te.hist_mean.values)]:
    res.append(dict(model=n,features="history only",**met(p))); preds[n]=p
for sn,f in sets.items():
    for mn,mk in models.items():
        seeds=range(1) if mn=="Ridge" else range(5)
        p=np.mean([mk(s).fit(tr[f],tr.y).predict(te[f]) for s in seeds],axis=0)
        res.append(dict(model=mn,features=sn,**met(p))); preds[f"{mn}|{sn}"]=p
res=pd.DataFrame(res); res.to_csv(f"{out}/results/metrics.csv",index=False)
ml=res[res.features!="history only"]; best=ml.loc[ml.RMSE.idxmin()]
bk=f"{best.model}|{best.features}"; bp=preds[bk]
# location-clustered bootstrap: RMSE(best) - RMSE(persistence)
rng=np.random.default_rng(0); ids=te.pid.unique(); idx={i:np.where(te.pid.values==i)[0] for i in ids}
se=lambda p:(te.y.values-p)**2
a,b=se(bp),se(te.lag1.values); diff=[]
for _ in range(2000):
    s=np.concatenate([idx[i] for i in rng.choice(ids,len(ids))]); diff.append(np.sqrt(a[s].mean())-np.sqrt(b[s].mean()))
by=te.assign(e=np.abs(te.y-bp),p=np.abs(te.y-te.lag1)).groupby("year")[["e","p"]].mean(); by.to_csv(f"{out}/results/mae_by_year.csv")
meta=dict(may_readings=len(m),locations=int(m.provisional_location_id.nunique()),first=int(m.year.min()),last=int(m.year.max()),
 rows=len(t),train=len(tr),test=len(te),test_locations=len(ids),best=bk,ci=[float(x) for x in np.percentile(diff,[2.5,97.5])])
plt.rcParams.update({"font.size":12,"savefig.dpi":300,"axes.spines.top":False,"axes.spines.right":False})
def save(n): plt.tight_layout(); plt.savefig(f"{out}/figures/{n}.png"); plt.close()
D=res[res.features.isin(["history only",best.features])].sort_values("RMSE",ascending=False)
plt.figure(figsize=(8,4.5)); plt.barh(D.model,D.RMSE,color="#1f6f8b")
for i,v in enumerate(D.RMSE): plt.text(v,i,f" {v:.2f}",va="center")
plt.xlabel("Test RMSE (m), 2021-2025"); save("model_comparison")
plt.figure(figsize=(6,5.5)); plt.scatter(te.y,bp,s=30,alpha=.7,color="#1f6f8b"); l=[0,max(te.y.max(),bp.max())*1.05]
plt.plot(l,l,"--",color="gray"); plt.xlabel("Observed depth (m bgl)"); plt.ylabel("Predicted (m bgl)"); save("obs_vs_pred")
c=m.groupby("year").water_level_mbgl.agg(["median","count"])
plt.figure(figsize=(8,4)); plt.plot(c.index,c["median"],"o-",color="#1f6f8b"); plt.gca().invert_yaxis(); plt.ylabel("Median May depth (m bgl)"); save("annual_depth")
g=m.groupby(["latitude","longitude"]).water_level_mbgl.median().reset_index()
plt.figure(figsize=(6.5,5)); s=plt.scatter(g.longitude,g.latitude,c=g.water_level_mbgl,cmap="viridis_r",s=55); plt.colorbar(s,label="Median May depth (m bgl)"); plt.xlabel("Longitude"); plt.ylabel("Latitude"); save("locations")
mn,sn=bk.split("|"); f=sets[sn]
# SHAP on a CatBoost model using all features (attribution, not causality)
f=T+M+S; cb=models["CatBoost"](0).fit(tr[f],tr.y); sv=shap.TreeExplainer(cb).shap_values(te[f])
imp=pd.Series(np.abs(sv).mean(0),index=f).sort_values(); imp.to_csv(f"{out}/results/shap_importance.csv")
plt.figure(figsize=(8,4.5)); plt.barh(imp.index,imp.values,color="#2a9d8f"); plt.xlabel("Mean |SHAP| (m), CatBoost set D"); save("shap_importance")
json.dump(meta,open(f"{out}/results/summary.json","w"),indent=1)
print(json.dumps(meta)); print(res.round(3).to_string()); print(by.round(2)); print(imp.round(3))
