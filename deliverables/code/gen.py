import pandas as pd, json
m=pd.read_csv("../results/metrics.csv"); s=json.load(open("../results/summary.json"))
L="../latex/"
def w(p,t): open(L+p,"w").write(t)
TITLE="Spatio-Temporal Groundwater Level Forecasting Using Wavelet-Enhanced Gradient Boosting and Explainable Artificial Intelligence (XAI)"
short={"history only":"--","A: Temporal":"A","B: Temporal+Rain":"B","C: Temporal+Location":"C","D: Temporal+Rain+Location":"D"}
rows="\n".join(f"{r.model} & {short[r.features]} & {r.MAE:.3f} & {r.RMSE:.3f} & {r.NSE:.3f} \\\\" for r in m.itertuples())
w("results_table.tex","\\begin{tabular}{llrrr}\\toprule Model & Set & MAE (m) & RMSE (m) & NSE\\\\\\midrule\n"+rows+"\n\\bottomrule\\end{tabular}\n")
w("main.tex",r"""\documentclass[12pt,a4paper]{report}
\usepackage[a4paper,margin=1in]{geometry}
\usepackage{mathptmx,microtype,setspace,amsmath,graphicx,float,booktabs,tabularx,enumitem,tikz}
\usetikzlibrary{arrows.meta,positioning}
\usepackage[colorlinks=true,linkcolor=black,citecolor=black,urlcolor=blue]{hyperref}
\usepackage{url}
\graphicspath{{figures/}}\onehalfspacing
\begin{document}
\pagenumbering{roman}
\input{frontmatter/titlepage}
\input{frontmatter/certificate}
\input{frontmatter/declaration}
\input{frontmatter/acknowledgement}
\input{frontmatter/abstract}
\tableofcontents\listoftables\listoffigures
\clearpage\pagenumbering{arabic}
\input{chapters/ch1}\input{chapters/ch2}\input{chapters/ch3}\input{chapters/ch4}\input{chapters/ch5}\input{chapters/ch6}
\bibliographystyle{unsrt}
\addcontentsline{toc}{chapter}{Bibliography}
\bibliography{references}
\end{document}
""")
w("frontmatter/titlepage.tex",r"""\begin{titlepage}\centering
{\Large\bfseries GUJARAT TECHNOLOGICAL UNIVERSITY\par}\medskip
{\large\bfseries L.D. COLLEGE OF ENGINEERING, AHMEDABAD\par}\medskip
Department of Computer Science and Engineering\par\bigskip
\includegraphics[width=3cm]{college_logo.png}\par\bigskip
{\large\bfseries RESEARCH PROJECT REPORT\par}\bigskip
{\Large\bfseries """+TITLE+r"""\par}\bigskip
Submitted in partial fulfilment of the requirements for the degree of\par
\textbf{Master of Engineering in Software Engineering}\par\vfill
\begin{tabular}{ll}Submitted by:&\textbf{Ajay Muniya}\\Enrollment No.:&261190501375\\Internal Guide:&Prof. Tushar Champaneria\\Domain Expert:&Akash Singh (M.Sc. Geology), Senior Geologist\end{tabular}\par\vfill
Academic Year 2026--2027
\end{titlepage}
""")
sign=r"\vspace{3cm}\noindent\rule{5cm}{0.4pt}\hfill\rule{5cm}{0.4pt}\\ "
w("frontmatter/certificate.tex",r"\chapter*{Certificate}\addcontentsline{toc}{chapter}{Certificate}This is to certify that the research project report entitled \textbf{``"+TITLE+r"''} is the work of \textbf{Ajay Muniya} (Enrollment No. 261190501375), carried out under my guidance in partial fulfilment of the requirements for the degree of Master of Engineering in Software Engineering."+"\n\n"+sign+r"Prof. Tushar Champaneria (Guide)\hfill Head of Department"+"\n")
w("frontmatter/declaration.tex",r"\chapter*{Declaration}\addcontentsline{toc}{chapter}{Declaration}I declare that this report describes my research project. Sources are cited, data come from the Central Ground Water Board (CGWB) and India Meteorological Department (IMD), and the reported numbers are produced by the accompanying code. Use of AI tools is to be declared as required by institute policy."+"\n\n\\vspace{3cm}\\noindent Signature: \\rule{5cm}{0.4pt}\\\\ Ajay Muniya\n")
w("frontmatter/acknowledgement.tex",r"\chapter*{Acknowledgement}\addcontentsline{toc}{chapter}{Acknowledgement}I thank my guide, Prof. Tushar Champaneria, and domain expert Mr. Akash Singh for their guidance, L.D. College of Engineering for its support, and CGWB and IMD for making observations available."+"\n")
b=m[(m.model+"|"+m.features)==s["best"]].iloc[0]; p=m[m.model=="Persistence"].iloc[0]; ci=s["ci"]
w("frontmatter/abstract.tex",r"\chapter*{Abstract}\addcontentsline{toc}{chapter}{Abstract}"+f"""
This work studies next pre-monsoon (May) depth-to-water forecasting in Vadodara district, Gujarat. A data audit of CGWB records found no confirmed well identifiers and mostly annual, irregular observations, so the planned wavelet stage could not be justified. A leakage-safe pilot was therefore run on {s['may_readings']} May readings at {s['locations']} coordinate locations ({s['first']}--{s['last']}), giving {s['rows']} forecasting samples (train target years up to 2020: {s['train']}; test 2021--2025: {s['test']} samples at {s['test_locations']} locations). Ridge regression on groundwater history gave the lowest test RMSE, {b.RMSE:.2f} m (NSE {b.NSE:.3f}), against {p.RMSE:.2f} m for persistence. The 95\\% location-clustered bootstrap interval of the RMSE difference is [{ci[0]:.2f}, {ci[1]:.3f}] m, which includes zero, so the improvement is not established. Gradient boosting did not outperform the linear model, and adding monsoon rainfall or coordinates did not reduce error.

\\medskip\\noindent\\textbf{{Keywords:}} groundwater level; forecasting; gradient boosting; SHAP; data leakage; Vadodara.
""")
w("chapters/ch1.tex",r"""\chapter{Introduction}
\section{Background}
Groundwater supports irrigation and domestic supply in much of India. Its level responds to rainfall, extraction, aquifer properties and terrain, which vary in space and time. Data-driven models are widely used where the parameters needed by numerical models such as MODFLOW are unavailable.
\section{Problem Statement}
The proposal identifies three challenges: temporal non-stationarity, spatial heterogeneity and limited interpretability of models. A fourth emerged during the work: public records for the study area may not support the planned model complexity.
\section{Objectives}
\begin{enumerate}
\item Audit and prepare CGWB groundwater and IMD rainfall data for Vadodara.
\item Forecast the next pre-monsoon depth to water without using future information.
\item Compare gradient boosting with persistence, location-mean, linear and random-forest baselines.
\item Test whether rainfall and location features add predictive value.
\item Interpret feature attributions with SHAP.
\item Assess whether wavelet decomposition is feasible.
\end{enumerate}
\section{Scope}
This is a regional pilot. Locations are coordinate proxies, not confirmed wells. Elevation, lithology, drainage and land-use layers were not integrated.
""")
w("chapters/ch2.tex",r"""\chapter{Literature Review}
\section{Background Methods}
Reviews describe wavelet--AI hybrids as an established family in hydrology \cite{nourani2014}. Random forests \cite{breiman2001}, XGBoost \cite{chen2016}, CatBoost \cite{prokhorenkova2018} and SHAP \cite{lundberg2017} are the standard tools used here.
\section{Recent Studies (2026)}
\begin{table}[H]\centering\small\caption{Recent work and its bearing on this study}
\begin{tabularx}{\textwidth}{p{4.2cm}XX}\toprule Study & Focus & Lesson for this work\\\midrule
Zeydalinejad et al. \cite{zeydalinejad2026} & ML and wavelet variants, 11 UK wells & Wavelets did not consistently help\\
Hiran Basin \cite{hiran2026} & Seasonal levels in India with SHAP & ML with SHAP alone is not novel\\
Jadhav et al. \cite{jadhav2026} & AI models, Surat District & Nearby regional comparison\\
Gupta and Peterson \cite{gupta2026} & North Gujarat hydroclimate drivers (preprint) & Long quarterly records matter\\
Kumar et al. \cite{kumar2026} & Anand District geostatistics & Spatial heterogeneity is strong\\
Stacking framework \cite{stacking2026} & Stacked ML with SHAP & Single models may transfer poorly\\
Physics--ML coupling \cite{coupled2026} & MODFLOW with LSTM & Physics can add structure\\
India monthly dataset \cite{indiadata2026} & National well series & Separate observed from reconstructed values\\
\bottomrule\end{tabularx}\end{table}
\section{Research Gap}
Overlap with existing work means that combining wavelets, boosting and SHAP is not by itself a contribution. A more defensible one is a transparent, leakage-safe test of what sparse public district records can support. This gap is provisional and has not been established by a systematic review.
""")
w("chapters/ch3.tex",r"""\chapter{Study Area and Data}
\section{Study Area}
Vadodara district lies in central Gujarat. Monitoring locations used here are shown in Fig.~\ref{fig:loc}.
\begin{figure}[H]\centering\includegraphics[width=.75\textwidth]{locations}\caption{Coordinate locations coloured by median May depth (not a geological map)}\label{fig:loc}\end{figure}
\section{Sources}
Groundwater depth (metres below ground level) was extracted from CGWB PDF tables. Daily gridded rainfall ($0.25^\circ$) is from IMD for 2010--2025, sampled at the nearest grid cell.
\section{Quality Audit}
The curated master has 802 rows from nine source PDFs. It has no station identifier. There are 77 coordinate--date groups (154 rows) with conflicting readings; these were excluded, not averaged. Exact duplicate copies were removed. PDF page matches are text-based candidates and have not been visually verified.
\section{Temporal Coverage}
Observations are dominated by May. Only one 2010--2025 coordinate series passed the regular annual screen (13 readings).
\begin{figure}[H]\centering\includegraphics[width=.85\textwidth]{annual_depth}\caption{Median May depth by year. The set of locations changes between years, so this is not a trend estimate.}\end{figure}
""")
w("chapters/ch4.tex",r"""\chapter{Methodology}
\section{Workflow}
\begin{figure}[H]\centering
\begin{tikzpicture}[node distance=5mm,every node/.style={draw,rounded corners,minimum width=8cm,align=center,font=\small},>={Stealth}]
\node(a){CGWB PDFs and IMD NetCDF};\node(b)[below=of a]{Extraction and quality control};\node(c)[below=of b]{Causal lag and rainfall features};\node(d)[below=of c]{Chronological train/test split};\node(e)[below=of d]{Baselines, boosting, ablation, SHAP};
\foreach \x/\y in {a/b,b/c,c/d,d/e}\draw[->](\x)--(\y);
\end{tikzpicture}\caption{Pilot workflow}\end{figure}
\section{Forecasting Task}
For location $s$ with origin May reading $t$, the target is the next May reading at $t+h$, $h\in\{1,2\}$ years: $\hat y_{s,t+h}=f(T_{s,t},M_{s,t},S_s)$. Temporal features $T$ are the last two readings, their change, the historical mean and the gap. Rainfall $M$ is the June--September total of the monsoon preceding the origin, and its anomaly from the district mean up to that year. $S$ is latitude and longitude. No information after the origin is used.
\section{Split and Models}
Target years 2012--2020 form the training set and 2021--2025 the test set. Test forecasts may use observed readings from earlier test years, as in one-step operational forecasting. Models: persistence, location mean, ridge regression, random forest, XGBoost and CatBoost. Hyperparameters were fixed in advance of the reported run and not tuned on a validation set. Stochastic models are averaged over five seeds. Feature sets: A temporal; B adds rainfall; C adds location; D adds both.
\section{Metrics}
\begin{equation}RMSE=\sqrt{\tfrac1N\sum(y_i-\hat y_i)^2},\quad MAE=\tfrac1N\sum|y_i-\hat y_i|,\quad NSE=1-\frac{\sum(y_i-\hat y_i)^2}{\sum(y_i-\bar y)^2}\end{equation}
Uncertainty of the RMSE difference uses 2000 bootstrap resamples of locations.
\section{Wavelet Feasibility}
A discrete wavelet transform assumes a reasonably long, regularly sampled series. The records are short, irregular and of uncertain identity, so no wavelet model was trained. The causal wavelet stage remains planned work, conditional on station-identified quarterly or monthly data.
\section{Explainability}
SHAP values are computed for a CatBoost model with feature set D. They describe that model's behaviour, not physical causes.
""")
w("chapters/ch5.tex",r"""\chapter{Results and Discussion}
\section{Model Comparison}
\begin{table}[H]\centering\small\caption{Test results, 2021--2025}\input{results_table}\end{table}
\begin{figure}[H]\centering\includegraphics[width=.8\textwidth]{model_comparison}\caption{Baselines and set A models}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=.6\textwidth]{obs_vs_pred}\caption{Observed against predicted depth, ridge set A}\end{figure}
"""+f"""
Ridge set A reduced RMSE from {p.RMSE:.2f} m (persistence) to {b.RMSE:.2f} m. The bootstrap interval [{ci[0]:.2f}, {ci[1]:.3f}] m includes zero. Because the best configuration was picked from {len(m)-2} configurations using test scores, this figure is also optimistic.
"""+r"""
\section{Ablation}
Within each model family, adding rainfall (A to B) or location (A to C) did not produce a meaningful reduction in RMSE. This does not show that rainfall is unimportant for recharge: the lag used here is about one year, the gridded product is coarse and the sample is small.
\section{SHAP Attribution}
\begin{figure}[H]\centering\includegraphics[width=.8\textwidth]{shap_importance}\caption{Mean absolute SHAP values}\end{figure}
Previous readings and the historical mean dominate, followed by longitude. Correlated features share attribution, so the ranking among them should not be over-read.
\section{Answers to the Research Questions}
\begin{itemize}
\item Wavelet benefit: not testable with these records.
\item Spatial features: no benefit seen from coordinates alone; other layers were not tested.
\item Seasonal contribution: not testable with May-only targets.
\item Boosting: did not outperform the linear model.
\item SHAP consistency: persistence dominance is plausible; hydrogeological validation by the domain expert is pending.
\end{itemize}
\section{Limitations}
Coordinate proxies, small and unbalanced sample, unverified PDF extraction, May-only target, no extraction (pumping) data, no lithology or elevation, ARIMA and LSTM omitted because series are too short, and no external test district.
""")
w("chapters/ch6.tex",r"""\chapter{Conclusion and Future Work}
\section{Conclusion}
With current public records, a simple linear model on groundwater history is the strongest pilot forecaster, and its advantage over persistence is not statistically established. Added model complexity was not supported by the data. The main outcome is a reproducible, leakage-safe baseline and a clear statement of data requirements.
\section{Future Work}
\begin{enumerate}
\item Obtain station identifiers and quarterly histories from CGWB, India-WRIS and the Gujarat Water Resources Department.
\item Verify extracted and conflicting readings against the source pages.
\item Add elevation, lithology, land use and drainage layers.
\item Test causal wavelet features against identical non-wavelet models.
\item Use a validation window for tuning and hold out whole wells.
\end{enumerate}
""")
w("references.bib",r"""@article{zeydalinejad2026,author={Zeydalinejad, N. and Javadi, A. A. and Jacob, M. and Webber, J. L.},title={Performance and Limitations of Machine Learning Models for Groundwater Level Prediction Using Hydro-Climatic Variables},journal={Earth Systems and Environment},volume={10},pages={13477--13515},year={2026},note={doi: 10.1007/s41748-026-01281-6}}
@article{hiran2026,key={Hiran},title={Comparative assessment of machine learning models for seasonal groundwater-level prediction in the {Hiran Basin, India}},journal={Discover Sustainability},volume={7},year={2026},note={art. 2098, doi: 10.1007/s43621-026-04584-w}}
@article{jadhav2026,author={Jadhav, P. P. and Manekar, V. L. and Patel, J. N.},title={Comparative evaluation of artificial intelligence models for simulating and predicting seasonal groundwater levels using climatic variables in {Surat District, India}},journal={Progress in Artificial Intelligence},year={2026},note={doi: 10.1007/s13748-026-00492-2}}
@misc{gupta2026,author={Gupta, M. and Peterson, T.},title={Advancing identification of drivers of groundwater head change using commonly available observed hydroclimate data},year={2026},note={EGUsphere preprint, doi: 10.5194/egusphere-2026-3346}}
@article{kumar2026,author={Kumar, A. and Singh, D. K. and Hasan, M. and Mali, S. S. and Kumar, A.},title={Spatio-temporal dynamics of groundwater levels using geostatistical approaches in alluvial aquifers of {Anand District, Gujarat, India}},journal={International Journal of Environment and Climate Change},volume={16},number={4},pages={588--597},year={2026}}
@article{stacking2026,key={Stacking},title={Refined simulation of groundwater level dynamics based on a machine learning stacking framework},journal={Frontiers in Water},year={2026},note={doi: 10.3389/frwa.2026.1913490}}
@article{coupled2026,key={Coupled},title={Accurate groundwater level predictions: integration of physics-driven and machine learning approaches},journal={Applied Water Science},volume={16},year={2026},note={art. 203, doi: 10.1007/s13201-026-02862-6}}
@article{indiadata2026,key={India},title={Development of a monthly groundwater well observation dataset in {India}},journal={Scientific Data},year={2026},note={doi: 10.1038/s41597-026-08089-z}}
@article{nourani2014,author={Nourani, V. and Baghanam, A. H. and Adamowski, J. and Kisi, O.},title={Applications of hybrid wavelet--artificial intelligence models in hydrology: A review},journal={Journal of Hydrology},volume={514},pages={358--377},year={2014}}
@article{breiman2001,author={Breiman, L.},title={Random forests},journal={Machine Learning},volume={45},pages={5--32},year={2001}}
@inproceedings{chen2016,author={Chen, T. and Guestrin, C.},title={{XGBoost}: A scalable tree boosting system},booktitle={Proc. ACM SIGKDD},pages={785--794},year={2016}}
@inproceedings{prokhorenkova2018,author={Prokhorenkova, L. and Gusev, G. and Vorobev, A. and Dorogush, A. V. and Gulin, A.},title={{CatBoost}: Unbiased boosting with categorical features},booktitle={Advances in Neural Information Processing Systems},volume={31},year={2018}}
@inproceedings{lundberg2017,author={Lundberg, S. M. and Lee, S.-I.},title={A unified approach to interpreting model predictions},booktitle={Advances in Neural Information Processing Systems},volume={30},year={2017}}
""")
# poster
P=r"""\documentclass[17pt]{extarticle}
\usepackage[a2paper,margin=16mm]{geometry}
\usepackage{mathptmx,graphicx,booktabs,xcolor,multicol,enumitem}
\usepackage[most]{tcolorbox}
\definecolor{navy}{HTML}{0B3954}\definecolor{teal}{HTML}{1F6F8B}
\newtcolorbox{blk}[1]{title={#1},colback=white,colframe=teal,fonttitle=\bfseries\Large,boxrule=1.5pt,before skip=5mm,after skip=0pt}
\graphicspath{{../latex/figures/}}\pagestyle{empty}\setlength{\parindent}{0pt}\setlist{nosep,leftmargin=*}
\begin{document}
\begin{tcolorbox}[colback=navy,colframe=navy,coltext=white,halign=center]
{\Huge\bfseries Groundwater Level Forecasting in Vadodara:\\[2mm] What Can Sparse Public Records Support?\par}\medskip
{\large Ajay Muniya (261190501375) \quad Guide: Prof. Tushar Champaneria \quad Domain Expert: Akash Singh\\ M.E. Software Engineering, L.D. College of Engineering, Ahmedabad (GTU), 2026--27}
\end{tcolorbox}
\begin{multicols}{2}\raggedcolumns
\begin{blk}{Problem and aim}Forecast next pre-monsoon (May) depth to water without future information, and test whether boosting, rainfall and location improve on simple baselines. The proposal planned causal wavelet features with gradient boosting and SHAP.\end{blk}
\begin{blk}{Data}\begin{itemize}\item CGWB: """+f"{s['may_readings']} May readings, {s['locations']} coordinate locations, {s['first']}--{s['last']}"+r"""\item IMD $0.25^\circ$ daily rainfall, 2010--2025\item """+f"{s['train']} training and {s['test']} test samples (2021--2025)"+r"""\item No confirmed well IDs; conflicting readings excluded\end{itemize}\centering\includegraphics[width=.82\linewidth]{locations}\end{blk}
\begin{blk}{Method}Lagged readings + preceding monsoon rainfall + coordinates; chronological split; persistence, mean, ridge, random forest, XGBoost, CatBoost; four-way ablation; SHAP. \textbf{Wavelets not run:} series too short and irregular.\end{blk}
\begin{blk}{Results (test)}\centering\footnotesize\resizebox{.9\linewidth}{!}{\input{../latex/results_table}}\par\smallskip\normalsize Sets: A temporal, B +rain, C +location, D all.\end{blk}
\columnbreak
\begin{blk}{Model comparison}\centering\includegraphics[width=\linewidth]{model_comparison}\par\includegraphics[width=.62\linewidth]{obs_vs_pred}\end{blk}
\begin{blk}{SHAP attribution (CatBoost, set D)}\includegraphics[width=\linewidth]{shap_importance}\end{blk}
\begin{blk}{Conclusions}\begin{itemize}\item """+f"Ridge on history: RMSE {b.RMSE:.2f} m vs {p.RMSE:.2f} m persistence; 95\\% CI of difference [{ci[0]:.2f}, {ci[1]:.3f}] includes 0"+r"""\item Boosting, rainfall and coordinates gave no gain\item SHAP shows attribution, not causation\item Best model chosen on test scores, so optimistic\end{itemize}\end{blk}
\begin{blk}{Next steps}Station-identified quarterly data; verify extraction; add DEM, lithology, land use; then test causal wavelets.\end{blk}
\end{multicols}
\end{document}
"""
open("../poster/poster_A2.tex","w").write(P)
json.dump(dict(rmse=b.RMSE,nse=b.NSE,p=p.RMSE),open("../results/best.json","w"))
