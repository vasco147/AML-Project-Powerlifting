# Data

The repository includes only the small [`processed/elite_history.parquet`](processed/elite_history.parquet) snapshot required by the deployed Athlete Explorer: 5,254 competition entries for 399 elite athletes, derived from the public OpenIPF release. It does not contain the full raw CSV, the larger processed datasets, or the private synthetic workbook.

Run the main notebook to download the exact public OpenIPF release (12 December 2026) automatically. If that fails:

1. Download the [archived public CSV](https://drive.google.com/file/d/14uUWrIXqTdRJO3v86i5mAqRPSbHbW6H0/view).
2. Save it as `data/raw/openipf-2026-12-12-01868f5d.csv` (create the directories if needed).
3. Rerun the configuration cell. It verifies the dataset size and SHA-256 checksum.

The main notebook generates `data/processed/athlete_profiles.parquet`, `elite_history.parquet`, and `elite_longitudinal.parquet`. Only `elite_history.parquet` is needed for the Athlete Explorer; the tracked snapshot allows the app to run without rerunning the notebooks.

The private synthetic workbook is optional, is not distributed, and must not be uploaded without permission from the researchers. Missing it does not prevent the core analysis.
