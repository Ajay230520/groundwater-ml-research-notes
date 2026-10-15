# Reproducibility Plan

## Current status

No real-data experiment has been run in this repository.

## Environment

Record Python version, operating system/Colab runtime, package versions, environment file, random seeds and code commit hash.

## Data provenance

Do not commit restricted, personal or unlicensed data. Prefer source links, retrieval scripts and metadata. Record source URL/access date, licence/terms, version/checksum, raw and cleaned filenames, transformations, missingness/exclusions, and whether values are observed or estimated.

## Experiment artefacts

Store configuration, split definition, predictions, metrics and logs per run. Avoid overwriting results; assign stable run IDs.

## Minimum reproducible baseline

1. Load verified data.
2. Validate units and dates.
3. Define target and horizon.
4. Split chronologically.
5. Fit a naive baseline.
6. Calculate MAE and RMSE.
7. Save predictions and metadata.
8. Confirm no future information entered training or feature generation.
