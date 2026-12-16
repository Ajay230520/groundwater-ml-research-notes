# Reproduce (run from this folder)
pip install -r requirements.txt
python code/pilot_experiment.py data .      # exploratory comparison
python code/nested_selection.py data .      # validation-based selection (headline)
python code/extend.py data .                # rolling origin, chapter 7, dashboard. Overwrites later hand edits to ch7.tex and index.html; run on a copy.
cd latex && pdflatex main && bibtex main && pdflatex main && pdflatex main
Dashboard: open website/index.html. To deploy, upload that file to any static host such as GitHub Pages.

## Data dictionary (main columns used)
provisional_location_id: coordinate-based proxy. observation_date: reading date. water_level_mbgl: depth below ground (m). latitude, longitude: CGWB table coordinates. exact_duplicate_row_copy_after_first: duplicate flag.
Rainfall file: date, rainfall_mm (IMD gridded), well_latitude, well_longitude.

## Configuration
Seeds 0-4 (ridge deterministic); hyperparameters are in code/pilot_experiment.py. Validation 2016-2020; test 2021-2025.
