from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data" / "processed" / "ml_yield_dataset_v1.csv"

OUT_CLEAN = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"
OUT_ZERO_ROWS = ROOT / "reports" / "model_reports" / "zero_yield_records_v1.csv"
OUT_REPORT = ROOT / "reports" / "model_reports" / "zero_yield_cleaning_report_v1.csv"

TARGET = "target_yield_kg_per_da"


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(
            f"ML veri seti bulunamadÄ±: {INPUT}\n"
            "Ã–nce python src/data_processing/prepare_ml_dataset.py Ã§alÄ±ÅŸtÄ±r."
        )

    df = pd.read_csv(INPUT)

    zero_rows = df[df[TARGET] <= 0].copy()
    clean = df[df[TARGET] > 0].copy()

    zero_rows.to_csv(OUT_ZERO_ROWS, index=False, encoding="utf-8-sig")
    clean.to_csv(OUT_CLEAN, index=False, encoding="utf-8-sig")

    report_rows = [
        {"metric": "input_rows", "value": len(df)},
        {"metric": "zero_or_negative_yield_rows", "value": len(zero_rows)},
        {"metric": "clean_rows", "value": len(clean)},
        {"metric": "city_count_clean", "value": clean["city"].nunique()},
        {"metric": "crop_count_clean", "value": clean["crop"].nunique()},
        {"metric": "year_min_clean", "value": clean["year"].min()},
        {"metric": "year_max_clean", "value": clean["year"].max()},
    ]

    pd.DataFrame(report_rows).to_csv(OUT_REPORT, index=False, encoding="utf-8-sig")

    print("0 veya negatif verim temizliÄŸi tamamlandÄ±.")
    print("Temiz veri:", OUT_CLEAN)
    print("0 verim kayÄ±tlarÄ±:", OUT_ZERO_ROWS)
    print("Rapor:", OUT_REPORT)

    print("\nGirdi satÄ±r:", len(df))
    print("0 veya negatif verim satÄ±rÄ±:", len(zero_rows))
    print("Temiz satÄ±r:", len(clean))

    print("\n0 verim kayÄ±tlarÄ± Ã¼rÃ¼n daÄŸÄ±lÄ±mÄ±:")
    if len(zero_rows) > 0:
        print(zero_rows["crop"].value_counts())
    else:
        print("0 verim kaydÄ± yok.")

    print("\n0 verim kayÄ±tlarÄ±:")
    if len(zero_rows) > 0:
        print(zero_rows[["city", "year", "crop", TARGET]].to_string(index=False))
    else:
        print("Yok.")


if __name__ == "__main__":
    main()


