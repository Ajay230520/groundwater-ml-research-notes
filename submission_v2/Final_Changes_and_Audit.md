# Changes
- Title no longer claims wavelets (title page, certificate). Get guide/GTU approval for the title change.
- Model selection rerun without test scores: Random Forest C, test RMSE 3.34 m vs persistence 3.63 m, CI [-1.00, 0.62]. Ridge A 2.89 m is now labelled exploratory.
- Added: literature table, abbreviations, selection protocol, three diagrams, residual plot, dashboard screenshot.

# References
Checked on publisher/repository/index pages: Zeydalinejad 2026, Ali (Hiran) 2026, Jadhav 2026, Frontiers stacking 2026, Solanki 2026.
Removed because not verified: Gupta & Peterson, Kumar et al., physics-ML coupling paper.
Not re-verified in this round: the five older method references. Stacking study authors still missing from references.bib: add them.

# Experiments rerun (from a clean copy)
pilot_experiment.py (ridge A RMSE 2.8877 and CI reproduced); nested_selection.py.

# Unresolved
- Test years had been seen before the selection rule was fixed.
- PDF extraction not visually verified; 802-row and 77-conflict counts not re-checked.
- Dashboard is the new single-page version, not the older one in the repository root; it lacks SHAP, data-quality and study-map panels.
- Dashboard uses exploratory ridge, not the validation-selected model. GSAP animation not tested.
- PPT text updated to the validation-based result; no new slides. Poster title and results updated.
- Full-text literature review not done. Signatures, approvals and AI-use declaration are yours to complete.

# Checks
[x] LaTeX compiles, no undefined references  [x] page layout checked via thumbnails  [x] pilot metrics reproduced
[x] location selection gives a forecast  [ ] domain-expert validation  [ ] guide approval
