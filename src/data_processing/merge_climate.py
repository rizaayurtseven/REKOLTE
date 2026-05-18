from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, DATA_RAW, print_dataset_report, read_csv, write_csv


INPUT_DATASET = DATA_INTERIM / "local_crop_yield_with_soil_v1.csv"
INPUT_CLIMATE_SOURCE = DATA_RAW / "climate" / "final_agriculture_dataset_LOCKED_v1.csv"
OUTPUT_DATASET = DATA_INTERIM / "local_crop_yield_with_soil_climate_v1.csv"

CLIMATE_COLUMNS = ["temperature_avg", "rainfall_total", "humidity_avg"]


def main() -> None:
    base = read_csv(INPUT_DATASET)
    climate_source = read_csv(INPUT_CLIMATE_SOURCE)

    required = ["city", "year"]
    for col in required:
        if col not in climate_source.columns:
            raise SystemExit(f"{INPUT_CLIMATE_SOURCE.relative_to(DATA_RAW.parent.parent)} icinde {col} kolonu yok.")

    available_climate_cols = [col for col in CLIMATE_COLUMNS if col in climate_source.columns]
    climate = climate_source[["city", "year"] + available_climate_cols].copy()
    climate["city"] = climate["city"].astype(str).str.strip()
    climate["year"] = pd.to_numeric(climate["year"], errors="coerce")
    climate = climate.dropna(subset=["city", "year"])

    for col in available_climate_cols:
        climate[col] = pd.to_numeric(climate[col], errors="coerce")

    climate = climate.groupby(["city", "year"], as_index=False)[available_climate_cols].mean()
    for col in CLIMATE_COLUMNS:
        if col not in climate.columns:
            climate[col] = pd.NA

    base["city"] = base["city"].astype(str).str.strip()
    base["year"] = pd.to_numeric(base["year"], errors="coerce")
    merged = base.merge(climate[["city", "year"] + CLIMATE_COLUMNS], on=["city", "year"], how="left")

    write_csv(merged, OUTPUT_DATASET)
    print_dataset_report(
        "Ilk iklim merge",
        merged,
        input_paths=[INPUT_DATASET, INPUT_CLIMATE_SOURCE],
        output_paths=[OUTPUT_DATASET],
    )


if __name__ == "__main__":
    main()




