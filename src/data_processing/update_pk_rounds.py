from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, read_csv, write_csv


INPUT_FINAL = DATA_INTERIM / "final_agriculture_dataset_v2_complete_pk_round2.csv"
INPUT_UPDATES = DATA_INTERIM / "p_k_updates_round3_karadeniz_v1.csv"
OUTPUT_FINAL = DATA_INTERIM / "final_agriculture_dataset_v2_complete_pk_round3.csv"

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


def main() -> None:
    df = read_csv(INPUT_FINAL)
    updates = read_csv(INPUT_UPDATES)
    df["city"] = df["city"].astype(str).str.strip()
    updates["city"] = updates["city"].astype(str).str.strip()

    for col in PK_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    for _, row in updates.iterrows():
        mask = df["city"] == row["city"]
        if not mask.any():
            print(f"[UYARI] Final veri setinde sehir bulunamadi: {row['city']}")
            continue
        for col in PK_COLUMNS:
            value = row.get(col, pd.NA)
            if pd.notna(value) and str(value).strip() != "":
                df.loc[mask, col] = value

    write_csv(df, OUTPUT_FINAL)
    print_dataset_report("P/K round3 uygulama", df, input_paths=[INPUT_FINAL, INPUT_UPDATES], output_paths=[OUTPUT_FINAL])
    print("P/K status dagilimi:")
    print(df["P_K_status"].value_counts(dropna=False).to_string())
    missing = sorted(df.loc[df["P_K_status"] == "missing_local_P_K_source", "city"].dropna().unique().tolist())
    print(f"missing_local_P_K_source kalan sehirler: {missing}")


if __name__ == "__main__":
    main()



