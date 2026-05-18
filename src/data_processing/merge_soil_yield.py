from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, read_csv, write_csv


INPUT_YIELD = DATA_INTERIM / "tuik_yield_local_crops_v1.csv"
INPUT_SOIL = DATA_INTERIM / "final_soil_dataset_19_cities_v1.csv"
OUTPUT_DATASET = DATA_INTERIM / "local_crop_yield_with_soil_v1.csv"


SOIL_COLUMNS = [
    "city",
    "N",
    "N_unit",
    "N_g_kg",
    "pH",
    "pH_unit",
    "organic_carbon",
    "organic_carbon_unit",
    "organic_carbon_g_kg",
    "cec",
    "cec_unit",
    "cec_cmolc_kg",
    "clay",
    "clay_unit",
    "clay_percent",
    "sand",
    "sand_unit",
    "sand_percent",
    "silt",
    "silt_unit",
    "silt_percent",
    "soil_source",
    "soil_data_level",
    "soil_depth_cm",
    "P",
    "P_unit",
    "K",
    "K_unit",
    "P_K_status",
    "P_K_source_name",
    "P_K_source_url",
    "P_K_reference_note",
    "P_K_value_type",
]


def main() -> None:
    yield_df = read_csv(INPUT_YIELD)
    soil_df = read_csv(INPUT_SOIL)

    yield_df["city"] = yield_df["city"].astype(str).str.strip()
    soil_df["city"] = soil_df["city"].astype(str).str.strip()
    soil_small = soil_df[[col for col in SOIL_COLUMNS if col in soil_df.columns]].copy()

    merged = yield_df.merge(soil_small, on="city", how="left")
    merged = merged.rename(columns={"crop_detail": "crop", "yield_kg_per_da": "target_yield_kg_per_da"})
    merged["yield_source"] = "TUIK pivot verim verisi - Kg/Dekar"
    merged["soil_numeric_source_note"] = (
        "N, pH, organic carbon, CEC, clay, sand and silt are from ISRIC SoilGrids 250m v2.0. "
        "P and K are included only where local academic or TAGEM-related sources exist."
    )

    write_csv(merged, OUTPUT_DATASET)
    print_dataset_report(
        "TUIK yerel urun verimi + toprak verisi",
        merged,
        input_paths=[INPUT_YIELD, INPUT_SOIL],
        output_paths=[OUTPUT_DATASET],
    )
    unmatched = merged[merged["N"].isna() | merged["pH"].isna()]["city"].drop_duplicates().tolist()
    print(f"Toprak eslesmeyen sehirler: {unmatched}")


if __name__ == "__main__":
    main()



