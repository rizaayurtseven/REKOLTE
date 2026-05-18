from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, DATA_PROCESSED, print_dataset_report, read_csv, write_csv


INPUT_FINAL_ROUND3 = DATA_INTERIM / "final_agriculture_dataset_v2_complete_pk_round3.csv"
OUTPUT_FINAL = DATA_PROCESSED / "final_agriculture_dataset_v3_complete.csv"

QUALITY_COLUMNS = [
    "temperature_avg",
    "humidity_avg",
    "rainfall_total",
    "N",
    "pH",
    "target_yield_kg_per_da",
]


def main() -> None:
    df = read_csv(INPUT_FINAL_ROUND3)
    write_csv(df, OUTPUT_FINAL)

    print_dataset_report(
        "Final veri seti v3",
        df,
        input_paths=[INPUT_FINAL_ROUND3],
        output_paths=[OUTPUT_FINAL],
    )

    print()
    print("=== Final kalite kontrol ===")
    print(f"Final veri seti yolu: {OUTPUT_FINAL}")
    print(f"Final satir sayisi: {len(df)}")
    print(f"Sehir sayisi: {df['city'].nunique(dropna=True) if 'city' in df.columns else 'city kolonu yok'}")
    print(f"Urun sayisi: {df['crop'].nunique(dropna=True) if 'crop' in df.columns else 'crop kolonu yok'}")
    if "year" in df.columns:
        print(f"Yil araligi: {df['year'].min()} - {df['year'].max()}")

    for col in QUALITY_COLUMNS:
        if col in df.columns:
            print(f"{col} eksik sayisi: {int(df[col].isna().sum())}")
        else:
            print(f"{col} eksik sayisi: kolon yok")

    if "P_K_status" in df.columns:
        print("P_K_status dagilimi:")
        print(df["P_K_status"].value_counts(dropna=False).to_string())
        missing_local = int((df["P_K_status"] == "missing_local_P_K_source").sum())
        print(f"missing_local_P_K_source satir sayisi: {missing_local}")
    else:
        print("P_K_status dagilimi: kolon yok")


if __name__ == "__main__":
    main()



