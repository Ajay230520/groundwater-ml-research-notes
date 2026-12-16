import json,sys,numpy as np,pandas as pd,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
repo,out=sys.argv[1:3]
src=open(f"{out}/code/pilot_experiment.py").read()
# reuse the pilot's table construction exactly
exec(src[src.index("d = pd.read_csv"):src.index('T=["lag1"')],globals())
F=["lag1","lag2","hist_mean","change","gap"]
mk=lambda:make_pipeline(SimpleImputer(),StandardScaler(),Ridge(1.0))
P=[]
for yr in range(2016,2026):
    a,b=t[t.year<yr],t[t.year==yr]
    if len(b): P.append(b.assign(pred=mk().fit(a[F],a.y).predict(b[F])))
P=pd.concat(P);P["e"]=abs(P.y-P.pred);P["p"]=abs(P.y-P.lag1)
Y=P.groupby("year").agg(n=("y","size"),ridge=("e","mean"),persist=("p","mean"))
rmse=lambda x:float(np.sqrt(((P.y-x)**2).mean()))
# interval: width from errors before 2021, coverage checked on 2021-2025
q=float(np.quantile(P[P.year<2021].e,.9));cov=float((P[P.year>=2021].e<=q).mean())
S=dict(n=len(P),ridge=rmse(P.pred),persist=rmse(P.lag1),q=q,cov=cov)
Y.plot(y=["ridge","persist"],marker="o",figsize=(8,4));plt.ylabel("MAE (m)");plt.tight_layout();plt.savefig(f"{out}/latex/figures/rolling.png",dpi=250)
final=mk().fit(t[F],t.y);im,sc,rg=final[0],final[1],final[2]
W=[dict(id=k,lat=float(g.latitude.iloc[0]),lon=float(g.longitude.iloc[0]),y=g.year.astype(int).tolist(),v=g.water_level_mbgl.round(2).tolist()) for k,g in m.groupby("provisional_location_id") if len(g)>=3]
J=dict(model=dict(fill=im.statistics_.tolist(),mean=sc.mean_.tolist(),sd=sc.scale_.tolist(),coef=rg.coef_.tolist(),b=float(rg.intercept_)),wells=W,roll=Y.reset_index().to_dict("records"),s=S,metrics=pd.read_csv(f"{out}/results/metrics.csv").round(2).to_dict("records"))
json.dump(J,open(f"{out}/results/site_data.json","w"))
rows="".join(f"{int(i)} & {int(r.n)} & {r.ridge:.2f} & {r.persist:.2f}\\\\\n" for i,r in Y.iterrows())
M=pd.read_csv(f"{out}/results/metrics.csv")
allm="".join(f"{r.model} & {r.features.split(':')[0]} & {r.MAE:.2f} & {r.RMSE:.2f} & {r.NSE:.3f}\\\\\n" for r in M.itertuples())
def table(c,h,b,cap):return f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\begin{{tabular}}{{{c}}}\\toprule {h}\\\\\\midrule\n{b}\\bottomrule\\end{{tabular}}\\end{{table}}\n"
tex=r"""\chapter{Extended Evaluation and Prediction System}
\section{Rolling-origin validation}
A single chronological split depends on one choice of cut-off year. As a second check, ridge regression on the temporal features was refitted for every year from 2016 to 2025 using only earlier samples. This analysis was added after the pilot, and the model family had already been selected on 2021--2025 scores, so it is a robustness check and not an independent test.
"""+f"Across {S['n']} forecasts, ridge obtained an RMSE of {S['ridge']:.2f}~m against {S['persist']:.2f}~m for persistence.\n"+table("rrrr","Year & Samples & Ridge MAE (m) & Persistence MAE (m)",rows,"Rolling-origin error by year")+r"""\begin{figure}[H]\centering\includegraphics[width=.9\linewidth]{rolling}\caption{Yearly mean absolute error}\end{figure}
\section{Empirical prediction interval}
"""+f"The 90th percentile of absolute rolling errors before 2021 is {q:.2f}~m. The band prediction $\\pm$ {q:.2f}~m covered {cov*100:.0f}\\% of the 2021--2025 observations. It is an empirical band, with no formal coverage guarantee for dependent, spatial data.\n"+r"""\section{Complete model comparison}
Feature sets: A temporal, B temporal and rainfall, C temporal and location, D all.
"""+table("llrrr","Model & Set & MAE & RMSE & NSE",allm,"All baseline and model runs, test years 2021--2025")+r"""\section{Prediction dashboard}
The fitted ridge model is exported as imputation values, scaling constants and coefficients, so the dashboard computes forecasts in the browser without a server. A user selects a coordinate location, sees its May history and obtains the next pre-monsoon estimate with the empirical band. The dashboard model is refitted on all samples, so its own accuracy has not been separately tested. Locations are coordinate proxies, and the output is for research demonstration, not for well design or water allocation.
"""
open(f"{out}/latex/chapters/ch7.tex","w").write(tex)
h=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vadodara groundwater forecast</title>
<style>@import url(https://fonts.googleapis.com/css2?family=Fraunces:wght@600&family=Public+Sans:wght@400;600&display=swap);
body{margin:0;background:#eef3f4;color:#10313d;font:17px/1.65 'Public Sans',sans-serif}h1,h2{font-family:Fraunces,serif;line-height:1.15}h1{font-size:clamp(2rem,6vw,4rem);max-width:15ch}
section{max-width:900px;margin:auto;padding:48px 20px}.hero{display:flex;gap:32px;align-items:center;flex-wrap:wrap}.well{width:90px;height:320px;border:4px solid #10313d;border-top:0;position:relative;background:#d9c7a3}#water{position:absolute;bottom:0;width:100%;height:55%;background:#1676a0}
svg{width:100%;background:#fff}select{font:inherit;padding:8px;max-width:100%}td,th{padding:4px 12px;text-align:right;border-bottom:1px solid #bcd}td:first-child{text-align:left}.scroll{overflow:auto}#out{font:600 2rem Fraunces,serif}</style>
<section class="hero"><div class="well"><div id="water"></div></div><div style="flex:1;min-width:260px"><h1>How deep will Vadodara’s water be next May?</h1><p>A research pilot on 30 years of public CGWB readings and IMD rainfall.</p><a href="#dash">Try a forecast</a></div></section>
<section><h2>The question</h2><p>Can machine learning beat the simple guess that next May will look like the last one, using sparse public records and no future information?</p><h2>How the study works</h2><ol><li>Keep May readings and drop conflicting or duplicate records.</li><li>Build each sample from earlier readings and the preceding monsoon only.</li><li>Train on years up to 2020 and test on 2021 to 2025.</li><li>Compare ridge, random forest, XGBoost and CatBoost with two baselines.</li></ol><h2>What we found</h2><p>Ridge regression on past readings had the lowest test RMSE, 2.89 m against 3.63 m for persistence. The 95% interval of the difference (−1.33 to 0.002 m) includes zero, so the gain is not established. Boosting, rainfall and coordinates did not help. Wavelet features were not run because the series are short and irregular.</p></section>
<section id="dash"><h2>Forecast dashboard</h2><label>Location (latitude, longitude) <select id="w"></select></label><p id="out"></p><p id="note"></p><svg id="c" viewBox="0 0 600 260" role="img" aria-label="May depth history and forecast"></svg><p>Depth is metres below ground, so lower on the chart means deeper water. Locations are not confirmed well IDs. Research demonstration only.</p></section>
<section><h2>All test results</h2><div class="scroll"><table id="m"></table></div><h2>Year by year</h2><div class="scroll"><table id="r"></table></div></section>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script>const D=__D__,$=i=>document.getElementById(i),M=D.model,q=D.s.q;
D.wells.forEach((w,i)=>$('w').add(new Option(w.lat.toFixed(4)+', '+w.lon.toFixed(4)+' ('+w.y.length+' readings)',i)));
function draw(){const w=D.wells[$('w').value],v=w.v,n=v.length,last=w.y[n-1];
const x=[v[n-1],v[n-2],v.reduce((a,b)=>a+b)/n,v[n-1]-v[n-2],1];
const p=x.reduce((s,a,i)=>s+M.coef[i]*(a-M.mean[i])/M.sd[i],M.b);
$('out').textContent='May '+(last+1)+': '+p.toFixed(1)+' m below ground';
$('note').textContent='Empirical 90% band: '+Math.max(0,p-q).toFixed(1)+' to '+(p+q).toFixed(1)+' m.'+(last<2025?' This record ends in '+last+', so it is a historical forecast.':'');
const top=Math.max(...v,p+q)*1.05,X=y=>40+(y-w.y[0])/(last+1-w.y[0])*540,Y=d=>15+d/top*220;
let s='<polyline fill="none" stroke="#1676a0" stroke-width="2.5" points="'+w.y.map((y,i)=>X(y)+','+Y(v[i])).join(' ')+'"/>';
w.y.forEach((y,i)=>s+=`<circle cx="${X(y)}" cy="${Y(v[i])}" r="3.5" fill="#10313d"><title>${y}: ${v[i]} m</title></circle>`);
s+=`<line x1="${X(last+1)}" x2="${X(last+1)}" y1="${Y(Math.max(0,p-q))}" y2="${Y(p+q)}" stroke="#c4661f" stroke-width="6" opacity=".35"/><circle cx="${X(last+1)}" cy="${Y(p)}" r="6" fill="#c4661f"/><text x="2" y="20">0 m</text><text x="2" y="235">${(top/1.05).toFixed(0)} m</text><text x="40" y="255">${w.y[0]}</text><text x="555" y="255">${last+1}</text>`;
$('c').innerHTML=s}
$('w').onchange=draw;draw();
const tb=(id,h,r)=>$(id).innerHTML='<tr>'+h.map(a=>'<th>'+a+'</th>').join('')+'</tr>'+r.map(a=>'<tr>'+a.map(b=>'<td>'+b+'</td>').join('')+'</tr>').join('');
tb('m',['Model','Features','MAE','RMSE','NSE'],D.metrics.map(o=>[o.model,o.features,o.MAE,o.RMSE,o.NSE]));
tb('r',['Year','Samples','Ridge MAE','Persistence MAE'],D.roll.map(o=>[o.year,o.n,o.ridge.toFixed(2),o.persist.toFixed(2)]));
if(window.gsap&&!matchMedia('(prefers-reduced-motion:reduce)').matches)gsap.from('#water',{height:'5%',duration:2.2,ease:'power2.out'});</script></html>'''
open(f"{out}/website/index.html","w").write(h.replace("__D__",json.dumps(J)))
print(S,len(W))
