from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, read_csv, write_csv


INPUT_FINAL = DATA_INTERIM / "local_crop_yield_with_soil_climate_filled_v2.csv"
INPUT_UPDATES = DATA_INTERIM / "p_k_updates_round1_v2.csv"
OUTPUT_FINAL = DATA_INTERIM / "final_agriculture_dataset_v2_complete_pk_round1.csv"

PK_COLUMNS = [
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


def apply_updates(df: pd.DataFrame, updates: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["city"] = out["city"].astype(str).str.strip()
    updates["city"] = updates["city"].astype(str).str.strip()

    for col in PK_COLUMNS:
        if col not in out.columns:
            out[col] = pd.NA

    for _, row in updates.iterrows():
        mask = out["city"] == row["city"]
        if not mask.any():
            print(f"[UYARI] Final veri setinde sehir bulunamadi: {row['city']}")
            continue
        for col in PK_COLUMNS:
            value = row.get(col, pd.NA)
            if pd.notna(value) and str(value).strip() != "":
                out.loc[mask, col] = value
    return out


def main() -> None:
    df = read_csv(INPUT_FINAL)
    updates = read_csv(INPUT_UPDATES)
    out = apply_updates(df, updates)
    write_csv(out, OUTPUT_FINAL)
    print_dataset_report("P/K round1 uygulama", out, input_paths=[INPUT_FINAL, INPUT_UPDATES], output_paths=[OUTPUT_FINAL])
    print("P/K status dagilimi:")
    print(out["P_K_status"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()



