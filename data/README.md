# Data

The repository does not contain raw or processed competition datasets, nor the private synthetic workbook.

Run the main notebook to download the exact public OpenIPF release (12 December 2026) automatically. If that fails:

1. Download the [archived public CSV](https://drive.google.com/file/d/14uUWrIXqTdRJO3v86i5mAqRPSbHbW6H0/view).
2. Save it as `data/raw/openipf-2026-12-12-01868f5d.csv` (create the directories if needed).
3. Rerun the configuration cell. It verifies the dataset size and SHA-256 checksum.

The main notebook generates `data/processed/athlete_profiles.parquet`, `elite_history.parquet`, and `elite_longitudinal.parquet`. Only `elite_history.parquet` is needed for the Athlete Explorer.

The private synthetic workbook is optional, is not distributed, and must not be uploaded without permission from the researchers. Missing it does not prevent the core analysis.
