from __future__ import annotations

import re

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, DATA_RAW, print_dataset_report, require_file, write_csv


INPUT_PIVOT = DATA_RAW / "tuik" / "pivot (1).csv"
OUTPUT_CLEAN = DATA_INTERIM / "tuik_yield_from_pivot_clean_v1.csv"
OUTPUT_DUPLICATES = DATA_INTERIM / "tuik_yield_duplicate_check_v1.csv"
OUTPUT_SUMMARY = DATA_INTERIM / "tuik_yield_pivot_summary_v1.csv"


def clean_city_name(value: str) -> str:
    if pd.isna(value):
        return value
    return re.sub(r"-\d+$", "", str(value).strip()).strip()


def extract_crop_name(value: str) -> str:
    if pd.isna(value):
        return value

    text = str(value).strip()
    match = re.search(
        r"Verim ve\s+[0-9.]+\s*\((.*)\)\s*-\s*Kg/Dekar",
        text,
        flags=re.IGNORECASE,
    )
    if match:
        crop = match.group(1).strip()
    else:
        crop = re.sub(r"^Verim ve\s*", "", text, flags=re.IGNORECASE).strip()
        crop = re.sub(r"-\s*Kg/Dekar\s*$", "", crop, flags=re.IGNORECASE).strip()

    return re.sub(r"\s+", " ", crop).strip()


def read_pivot_file(path):
    require_file(path, "data/raw/tuik/pivot (1).csv bulunamadi. Lutfen ham TUIK pivot dosyasini data/raw icine koyun.")
    return pd.read_csv(path, sep="|", header=None, dtype=str, encoding="utf-8-sig")


def clean_pivot(df: pd.DataFrame) -> pd.DataFrame:
    city_headers = [c for c in df.iloc[1, 3:].dropna().tolist() if str(c).strip()]
    city_columns = list(range(3, 3 + len(city_headers)))
    city_map = {col_idx: clean_city_name(city_headers[i]) for i, col_idx in enumerate(city_columns)}

    data = df.iloc[4:].copy()
    data = data.rename(columns={0: "product_group", 1: "metric_crop_raw", 2: "year"})
    data["product_group"] = data["product_group"].ffill()
    data["metric_crop_raw"] = data["metric_crop_raw"].ffill()
    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data = data.dropna(subset=["year"])
    data["year"] = data["year"].astype(int)
    data["crop_detail"] = data["metric_crop_raw"].apply(extract_crop_name)

    long_rows = []
    for col_idx, city in city_map.items():
        temp = data[["product_group", "metric_crop_raw", "crop_detail", "year", col_idx]].copy()
        temp = temp.rename(columns={col_idx: "yield_kg_per_da"})
        temp["city"] = city
        long_rows.append(temp)

    long_df = pd.concat(long_rows, ignore_index=True)
    long_df["yield_kg_per_da"] = (
        long_df["yield_kg_per_da"].astype(str).str.replace(",", ".", regex=False).replace(["nan", "None", ""], pd.NA)
    )
    long_df["yield_kg_per_da"] = pd.to_numeric(long_df["yield_kg_per_da"], errors="coerce")
    long_df = long_df.dropna(subset=["yield_kg_per_da"])
    long_df = long_df[["city", "year", "product_group", "crop_detail", "yield_kg_per_da", "metric_crop_raw"]]
    return long_df.sort_values(["city", "year", "product_group", "crop_detail"]).reset_index(drop=True)


def create_duplicate_report(clean_df: pd.DataFrame) -> pd.DataFrame:
    dup_counts = clean_df.groupby(["city", "year", "crop_detail"]).size().reset_index(name="duplicate_count")
    dup_keys = dup_counts[dup_counts["duplicate_count"] > 1]
    if dup_keys.empty:
        return pd.DataFrame(columns=clean_df.columns.tolist() + ["duplicate_count"])
    return clean_df.merge(dup_keys, on=["city", "year", "crop_detail"], how="inner")


def create_summary(clean_df: pd.DataFrame) -> pd.DataFrame:
    return (
        clean_df.groupby(["product_group", "crop_detail"])
        .agg(
            row_count=("yield_kg_per_da", "size"),
            city_count=("city", "nunique"),
            year_min=("year", "min"),
            year_max=("year", "max"),
            yield_min=("yield_kg_per_da", "min"),
            yield_mean=("yield_kg_per_da", "mean"),
            yield_max=("yield_kg_per_da", "max"),
        )
        .reset_index()
        .sort_values(["product_group", "crop_detail"])
    )


def main() -> None:
    raw = read_pivot_file(INPUT_PIVOT)
    clean = clean_pivot(raw)
    duplicates = create_duplicate_report(clean)
    summary = create_summary(clean)

    write_csv(clean, OUTPUT_CLEAN)
    write_csv(duplicates, OUTPUT_DUPLICATES)
    write_csv(summary, OUTPUT_SUMMARY)

    print_dataset_report(
        "TUIK pivot verim temizleme",
        clean,
        input_paths=[INPUT_PIVOT],
        output_paths=[OUTPUT_CLEAN, OUTPUT_DUPLICATES, OUTPUT_SUMMARY],
    )
    print(f"Duplicate kayit sayisi: {len(duplicates)}")


if __name__ == "__main__":
    main()




