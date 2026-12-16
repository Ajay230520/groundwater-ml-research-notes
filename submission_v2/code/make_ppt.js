const P=require('pptxgenjs');const p=new P();p.layout='LAYOUT_WIDE';
const N='0B3954',T='1F6F8B';p.theme={headFontFace:'Calibri',bodyFontFace:'Calibri'};
p.defineSlideMaster({title:'C',background:{color:'FFFFFF'},slideNumber:{x:12.4,y:7.0,fontSize:11,color:'666666'},objects:[
{rect:{x:0,y:0,w:13.333,h:0.18,fill:{color:T}}},
{placeholder:{options:{name:'title',type:'title',x:0.6,y:0.4,w:12.1,h:0.8,fontSize:28,bold:true,color:N,align:'left',margin:0},text:''}}]});
const s=(t)=>{const x=p.addSlide({masterName:'C'});x.addText(t,{placeholder:'title'});return x};
const bl=(x,a,o={})=>x.addText(a.map((t,i)=>({text:t,options:{bullet:true,breakLine:i<a.length-1}})),Object.assign({x:0.6,y:1.5,w:12.1,h:5.3,fontSize:20,color:'222222',valign:'top',paraSpaceAfter:14,isTextBox:true,margin:0},o));
const img=(x,n,bx,by,bw,bh)=>{const b=require('fs').readFileSync(__dirname+'/../latex/figures/'+n+'.png');const W=b.readUInt32BE(16),H=b.readUInt32BE(20);const k=Math.min(bw/W,bh/H);x.addImage({path:__dirname+'/../latex/figures/'+n+'.png',x:bx+(bw-W*k)/2,y:by,w:W*k,h:H*k,altText:n})};
let a=p.addSlide();a.background={color:N};
a.addText('Spatio-Temporal Groundwater Level Forecasting Using Wavelet-Enhanced Gradient Boosting and Explainable AI',{x:0.8,y:1.3,w:11.7,h:2.4,fontSize:34,bold:true,color:'FFFFFF',isTextBox:true});
a.addText('Ajay Muniya | 261190501375\nGuide: Prof. Tushar Champaneria | Domain Expert: Akash Singh\nM.E. Software Engineering, L.D. College of Engineering, Ahmedabad | 2026–27',{x:0.8,y:4.5,w:11.7,h:1.6,fontSize:18,color:'DDEBF0',isTextBox:true});
bl(s('Problem and objectives'),['Groundwater levels vary with rainfall, extraction, geology and terrain','Proposal: causal wavelets + gradient boosting + spatial features + SHAP','Question: do these additions beat simple baselines on real Vadodara records?','Rule: no information from after the forecast origin']);
bl(s('Latest research (2026)'),['Zeydalinejad et al.: wavelets did not consistently help (11 UK wells)','Hiran Basin study: ML with SHAP for seasonal levels in India','Jadhav et al.: AI models for seasonal levels in Surat District','Gupta & Peterson (preprint): North Gujarat hydroclimate drivers','Gap (provisional): leakage-safe test of what sparse district records support']);
let x=s('Data and quality audit');bl(x,['CGWB: 546 May readings, 45 coordinate locations, 1994–2025','IMD daily gridded rainfall, 2010–2025','No confirmed station IDs','77 conflicting coordinate–date groups excluded','160 train / 62 test samples (test 2021–2025)'],{w:6.2});img(x,'locations',7.1,1.5,5.6,5.2);
x=s('Method');bl(x,['Target: next May depth to water (1–2 years ahead)','Features: lags and history, preceding monsoon rainfall, coordinates','Baselines: persistence, location mean, ridge, random forest','Boosting: XGBoost, CatBoost; four-way ablation; SHAP','Wavelet stage not run: series too short and irregular']);
x=s('Results: ridge on history has the lowest error');img(x,'model_comparison',0.6,1.4,8.4,5.0);bl(x,['RMSE 2.89 m vs 3.63 m persistence','NSE 0.875','95% CI of difference includes zero','Picked on test scores, so optimistic'],{x:9.3,w:3.4,fontSize:18});
x=s('Observed against predicted');img(x,'obs_vs_pred',0.6,1.4,7,5.5);bl(x,['Ridge, temporal features','Dashed line marks perfect prediction','Boosting, rainfall and coordinates added no gain'],{x:8.1,w:4.6,fontSize:18});
x=s('SHAP: history dominates');img(x,'shap_importance',0.6,1.4,8.4,5.0);bl(x,['CatBoost with all features','Attribution, not causation','Expert hydrogeological review pending'],{x:9.3,w:3.4,fontSize:18});
bl(s('Limitations'),['Coordinate proxies, not verified wells','Small sample and May-only target','PDF extraction not visually verified','No pumping, lithology or elevation data','No ARIMA or LSTM benchmark: series too short']);
bl(s('Conclusion and next steps'),['Added complexity is not yet supported by the data','Deliverable: reproducible, leakage-safe baseline','Next: station-identified quarterly data and source verification','Then: add spatial layers and test causal wavelets fairly']);
p.writeFile({fileName:__dirname+'/../presentation/Groundwater_Research.pptx'});
