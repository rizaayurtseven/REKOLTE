from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

PREDICTIONS_PATH = ROOT / "reports" / "model_reports" / "baseline_best_model_predictions_no_zero_v1.csv"

OUT_ERROR_BY_CROP = ROOT / "reports" / "model_reports" / "error_by_crop_v1.csv"
OUT_ERROR_BY_CITY = ROOT / "reports" / "model_reports" / "error_by_city_v1.csv"
OUT_ERROR_BY_YEAR = ROOT / "reports" / "model_reports" / "error_by_year_v1.csv"
OUT_WORST_ERRORS = ROOT / "reports" / "model_reports" / "worst_prediction_errors_v1.csv"
OUT_MARKDOWN_REPORT = ROOT / "reports" / "model_reports" / "model_error_analysis_v1.md"


def load_predictions() -> pd.DataFrame:
    if not PREDICTIONS_PATH.exists():
        raise FileNotFoundError(
            f"\nTahmin dosyasÄ± bulunamadÄ±:\n{PREDICTIONS_PATH}\n\n"
            "Ã–nce ÅŸu scripti Ã§alÄ±ÅŸtÄ±r:\n"
            "python src/modeling/train_baseline_models.py"
        )

    df = pd.read_csv(PREDICTIONS_PATH)

    required_cols = [
        "city",
        "year",
        "crop",
        "actual_yield_kg_per_da",
        "predicted_yield_kg_per_da",
        "absolute_error",
    ]

    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Tahmin dosyasÄ±nda eksik kolonlar var: {missing_cols}")

    return df


def df_to_md_table(df: pd.DataFrame) -> str:
    """
    tabulate paketi gerektirmeden basit markdown tablo Ã¼retir.
    """
    if df.empty:
        return "_Veri yok._"

    df = df.copy()

    for col in df.columns:
        if pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].round(2)

    headers = list(df.columns)
    rows = df.astype(str).values.tolist()

    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")

    for row in rows:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)


def create_group_error_report(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    report = (
        df.groupby(group_col)
        .agg(
            sample_count=("absolute_error", "size"),
            MAE=("absolute_error", "mean"),
            median_absolute_error=("absolute_error", "median"),
            max_absolute_error=("absolute_error", "max"),
            actual_yield_mean=("actual_yield_kg_per_da", "mean"),
            predicted_yield_mean=("predicted_yield_kg_per_da", "mean"),
        )
        .reset_index()
        .sort_values("MAE", ascending=False)
    )

    return report


def save_markdown_report(
    df: pd.DataFrame,
    crop_report: pd.DataFrame,
    city_report: pd.DataFrame,
    year_report: pd.DataFrame,
    worst_errors: pd.DataFrame,
) -> None:
    overall_mae = df["absolute_error"].mean()
    overall_median_error = df["absolute_error"].median()
    overall_max_error = df["absolute_error"].max()

    lines = []

    lines.append("# Model Hata Analizi v1")
    lines.append("")
    lines.append(
        "Bu rapor, baseline aÅŸamasÄ±nda MAE Ã¶nceliÄŸiyle seÃ§ilen en iyi modelin "
        "test seti tahmin hatalarÄ±nÄ± Ã¶zetler."
    )
    lines.append("")

    lines.append("## Genel Hata Ã–zeti")
    lines.append("")
    lines.append(f"- Test Ã¶rnek sayÄ±sÄ±: **{len(df)}**")
    lines.append(f"- Genel MAE: **{overall_mae:.2f} kg/da**")
    lines.append(f"- Medyan mutlak hata: **{overall_median_error:.2f} kg/da**")
    lines.append(f"- En yÃ¼ksek mutlak hata: **{overall_max_error:.2f} kg/da**")
    lines.append("")

    lines.append("## En yÃ¼ksek hataya sahip Ã¼rÃ¼nler")
    lines.append("")
    lines.append(df_to_md_table(crop_report.head(10)))
    lines.append("")

    lines.append("## En yÃ¼ksek hataya sahip ÅŸehirler")
    lines.append("")
    lines.append(df_to_md_table(city_report.head(10)))
    lines.append("")

    lines.append("## YÄ±l bazlÄ± hata")
    lines.append("")
    lines.append(df_to_md_table(year_report))
    lines.append("")

    lines.append("## En yÃ¼ksek 20 tahmin hatasÄ±")
    lines.append("")
    lines.append(
        df_to_md_table(
            worst_errors[
                [
                    "city",
                    "year",
                    "crop",
                    "actual_yield_kg_per_da",
                    "predicted_yield_kg_per_da",
                    "absolute_error",
                ]
            ].head(20)
        )
    )
    lines.append("")

    lines.append("## Not")
    lines.append("")
    lines.append(
        "Bu analiz rastgele train/test ayrÄ±mÄ±yla oluÅŸan test seti Ã¼zerindedir. "
        "Daha gerÃ§ekÃ§i deÄŸerlendirme iÃ§in sonraki aÅŸamada yÄ±l bazlÄ± veya ÅŸehir bazlÄ± "
        "ayrÄ±k test stratejileri uygulanmalÄ±dÄ±r."
    )

    OUT_MARKDOWN_REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    df = load_predictions()

    crop_report = create_group_error_report(df, "crop")
    city_report = create_group_error_report(df, "city")
    year_report = create_group_error_report(df, "year")

    worst_errors = df.sort_values(
        "absolute_error",
        ascending=False,
    ).reset_index(drop=True)

    crop_report.to_csv(OUT_ERROR_BY_CROP, index=False, encoding="utf-8-sig")
    city_report.to_csv(OUT_ERROR_BY_CITY, index=False, encoding="utf-8-sig")
    year_report.to_csv(OUT_ERROR_BY_YEAR, index=False, encoding="utf-8-sig")
    worst_errors.to_csv(OUT_WORST_ERRORS, index=False, encoding="utf-8-sig")

    save_markdown_report(
        df=df,
        crop_report=crop_report,
        city_report=city_report,
        year_report=year_report,
        worst_errors=worst_errors,
    )

    print("Hata analizi tamamlandÄ±.")
    print("ÃœrÃ¼n bazlÄ± hata:", OUT_ERROR_BY_CROP)
    print("Åehir bazlÄ± hata:", OUT_ERROR_BY_CITY)
    print("YÄ±l bazlÄ± hata:", OUT_ERROR_BY_YEAR)
    print("En kÃ¶tÃ¼ tahminler:", OUT_WORST_ERRORS)
    print("Markdown rapor:", OUT_MARKDOWN_REPORT)

    print("\nGenel MAE:", round(df["absolute_error"].mean(), 2))
    print("Medyan mutlak hata:", round(df["absolute_error"].median(), 2))
    print("Maksimum mutlak hata:", round(df["absolute_error"].max(), 2))

    print("\nÃœrÃ¼n bazlÄ± en yÃ¼ksek MAE:")
    print(crop_report.head(10))

    print("\nÅehir bazlÄ± en yÃ¼ksek MAE:")
    print(city_report.head(10))

    print("\nYÄ±l bazlÄ± MAE:")
    print(year_report)

    print("\nEn kÃ¶tÃ¼ 10 tahmin:")
    print(
        worst_errors[
            [
                "city",
                "year",
                "crop",
                "actual_yield_kg_per_da",
                "predicted_yield_kg_per_da",
                "absolute_error",
            ]
        ].head(10)
    )


if __name__ == "__main__":
    main()


