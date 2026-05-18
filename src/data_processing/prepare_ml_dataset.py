from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data" / "processed" / "final_agriculture_dataset_v3_complete.csv"

OUT_DATASET = ROOT / "data" / "processed" / "ml_yield_dataset_v1.csv"
OUT_REPORT = ROOT / "reports" / "model_reports" / "ml_dataset_summary_v1.csv"

TARGET = "target_yield_kg_per_da"

FEATURE_COLS = [
    "city",
    "year",
    "crop",
    "temperature_avg",
    "humidity_avg",
    "rainfall_total",
    "N",
    "pH",
    "organic_carbon",
    "cec",
    "clay",
    "sand",
    "silt",
]

OPTIONAL_COLS = [
    "P",
    "P_unit",
    "K",
    "K_unit",
    "P_K_status",
    "P_K_value_type",
    "P_K_source_name",
    "P_K_reference_note",
]


def validate_input_file() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(
            f"\nFinal veri seti bulunamadÄ±:\n{INPUT}\n\n"
            "LÃ¼tfen final_agriculture_dataset_v3_complete.csv dosyasÄ±nÄ± "
            "data/processed/ klasÃ¶rÃ¼ne koy."
        )


def load_dataset() -> pd.DataFrame:
    validate_input_file()
    df = pd.read_csv(INPUT)
    return df


def check_required_columns(df: pd.DataFrame) -> None:
    required_cols = FEATURE_COLS + [TARGET]
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(
            "Final veri setinde eksik zorunlu kolonlar var:\n"
            f"{missing_cols}"
        )


def prepare_ml_dataset(df: pd.DataFrame) -> pd.DataFrame:
    check_required_columns(df)

    selected_cols = FEATURE_COLS + [TARGET]
    selected_cols += [col for col in OPTIONAL_COLS if col in df.columns]

    ml_df = df[selected_cols].copy()

    if "P_K_status" in ml_df.columns:
        ml_df["has_numeric_or_range_P_K"] = ml_df["P_K_status"].isin(
            [
                "usable",
                "usable_as_range",
                "usable_with_district_level_note",
                "usable_as_range_with_unit_check",
            ]
        ).astype(int)

    critical_cols = FEATURE_COLS + [TARGET]

    before_rows = len(ml_df)
    ml_df = ml_df.dropna(subset=critical_cols).copy()
    after_rows = len(ml_df)

    removed_rows = before_rows - after_rows

    print(f"Kritik eksiklerden dolayÄ± Ã§Ä±karÄ±lan satÄ±r sayÄ±sÄ±: {removed_rows}")

    return ml_df


def save_summary_report(ml_df: pd.DataFrame) -> None:
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)

    summary_rows = [
        {"metric": "row_count", "value": len(ml_df)},
        {"metric": "city_count", "value": ml_df["city"].nunique()},
        {"metric": "crop_count", "value": ml_df["crop"].nunique()},
        {"metric": "year_min", "value": ml_df["year"].min()},
        {"metric": "year_max", "value": ml_df["year"].max()},
        {"metric": "target_min", "value": ml_df[TARGET].min()},
        {"metric": "target_mean", "value": ml_df[TARGET].mean()},
        {"metric": "target_max", "value": ml_df[TARGET].max()},
    ]

    pd.DataFrame(summary_rows).to_csv(
        OUT_REPORT,
        index=False,
        encoding="utf-8-sig",
    )


def save_dataset(ml_df: pd.DataFrame) -> None:
    OUT_DATASET.parent.mkdir(parents=True, exist_ok=True)

    ml_df.to_csv(
        OUT_DATASET,
        index=False,
        encoding="utf-8-sig",
    )


def print_quality_summary(ml_df: pd.DataFrame) -> None:
    critical_cols = FEATURE_COLS + [TARGET]

    print("\nML veri seti oluÅŸturuldu:")
    print(OUT_DATASET)

    print("\nRapor dosyasÄ±:")
    print(OUT_REPORT)

    print("\nGenel Ã¶zet:")
    print("SatÄ±r sayÄ±sÄ±:", len(ml_df))
    print("Åehir sayÄ±sÄ±:", ml_df["city"].nunique())
    print("ÃœrÃ¼n sayÄ±sÄ±:", ml_df["crop"].nunique())
    print("YÄ±l aralÄ±ÄŸÄ±:", ml_df["year"].min(), "-", ml_df["year"].max())

    print("\nKritik eksik deÄŸer kontrolÃ¼:")
    print(ml_df[critical_cols].isna().sum())

    print("\nÃœrÃ¼n daÄŸÄ±lÄ±mÄ±:")
    print(ml_df["crop"].value_counts())

    print("\nÅehir daÄŸÄ±lÄ±mÄ±:")
    print(ml_df["city"].value_counts())

    if "P_K_status" in ml_df.columns:
        print("\nP/K durum daÄŸÄ±lÄ±mÄ±:")
        print(ml_df["P_K_status"].value_counts(dropna=False))


def main() -> None:
    df = load_dataset()
    ml_df = prepare_ml_dataset(df)

    save_dataset(ml_df)
    save_summary_report(ml_df)
    print_quality_summary(ml_df)


if __name__ == "__main__":
    main()


