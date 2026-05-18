from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

ML_DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_v1.csv"
WORST_ERRORS_PATH = ROOT / "reports" / "model_reports" / "worst_prediction_errors_v1.csv"

OUT_CROP_STATS = ROOT / "reports" / "model_reports" / "target_yield_stats_by_crop_v1.csv"
OUT_CITY_CROP_STATS = ROOT / "reports" / "model_reports" / "target_yield_stats_by_city_crop_v1.csv"
OUT_OUTLIER_CANDIDATES = ROOT / "reports" / "model_reports" / "target_yield_outlier_candidates_v1.csv"
OUT_SUGAR_BEET_DETAIL = ROOT / "reports" / "model_reports" / "sugar_beet_yield_detail_v1.csv"
OUT_MARKDOWN = ROOT / "reports" / "model_reports" / "target_outlier_analysis_v1.md"


TARGET = "target_yield_kg_per_da"


def load_data() -> pd.DataFrame:
    if not ML_DATA_PATH.exists():
        raise FileNotFoundError(
            f"ML veri seti bulunamadÄ±: {ML_DATA_PATH}\n"
            "Ã–nce python src/data_processing/prepare_ml_dataset.py Ã§alÄ±ÅŸtÄ±r."
        )

    df = pd.read_csv(ML_DATA_PATH)

    required = ["city", "year", "crop", TARGET]
    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"Eksik kolonlar: {missing}")

    return df


def calculate_crop_stats(df: pd.DataFrame) -> pd.DataFrame:
    stats = (
        df.groupby("crop")
        .agg(
            row_count=(TARGET, "size"),
            yield_min=(TARGET, "min"),
            yield_q1=(TARGET, lambda x: x.quantile(0.25)),
            yield_median=(TARGET, "median"),
            yield_mean=(TARGET, "mean"),
            yield_q3=(TARGET, lambda x: x.quantile(0.75)),
            yield_max=(TARGET, "max"),
            yield_std=(TARGET, "std"),
        )
        .reset_index()
        .sort_values("yield_mean", ascending=False)
    )

    return stats


def calculate_city_crop_stats(df: pd.DataFrame) -> pd.DataFrame:
    stats = (
        df.groupby(["city", "crop"])
        .agg(
            row_count=(TARGET, "size"),
            yield_min=(TARGET, "min"),
            yield_median=(TARGET, "median"),
            yield_mean=(TARGET, "mean"),
            yield_max=(TARGET, "max"),
            yield_std=(TARGET, "std"),
        )
        .reset_index()
        .sort_values(["crop", "yield_mean"], ascending=[True, False])
    )

    return stats


def detect_iqr_outliers(df: pd.DataFrame) -> pd.DataFrame:
    outlier_frames = []

    for crop, group in df.groupby("crop"):
        q1 = group[TARGET].quantile(0.25)
        q3 = group[TARGET].quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        temp = group[
            (group[TARGET] < lower) |
            (group[TARGET] > upper)
        ].copy()

        temp["crop_q1"] = q1
        temp["crop_q3"] = q3
        temp["crop_iqr"] = iqr
        temp["outlier_lower_bound"] = lower
        temp["outlier_upper_bound"] = upper

        if not temp.empty:
            outlier_frames.append(temp)

    if not outlier_frames:
        return pd.DataFrame()

    outliers = pd.concat(outlier_frames, ignore_index=True)
    outliers = outliers.sort_values(["crop", TARGET]).reset_index(drop=True)

    return outliers


def load_worst_errors() -> pd.DataFrame:
    if WORST_ERRORS_PATH.exists():
        return pd.read_csv(WORST_ERRORS_PATH)
    return pd.DataFrame()


def write_markdown_report(
    df: pd.DataFrame,
    crop_stats: pd.DataFrame,
    outliers: pd.DataFrame,
    sugar_beet: pd.DataFrame,
    worst_errors: pd.DataFrame,
) -> None:
    lines = []

    lines.append("# Hedef DeÄŸiÅŸken ve UÃ§ DeÄŸer Analizi v1")
    lines.append("")
    lines.append("Bu rapor `target_yield_kg_per_da` deÄŸiÅŸkeninin Ã¼rÃ¼n, ÅŸehir ve yÄ±l bazÄ±nda daÄŸÄ±lÄ±mÄ±nÄ± inceler.")
    lines.append("AmaÃ§, model hatasÄ±nÄ±n veri daÄŸÄ±lÄ±mÄ±ndan mÄ± yoksa olasÄ± veri anomalilerinden mi kaynaklandÄ±ÄŸÄ±nÄ± anlamaktÄ±r.")
    lines.append("")

    lines.append("## Genel Ã–zet")
    lines.append("")
    lines.append(f"- Toplam satÄ±r: **{len(df)}**")
    lines.append(f"- Åehir sayÄ±sÄ±: **{df['city'].nunique()}**")
    lines.append(f"- ÃœrÃ¼n sayÄ±sÄ±: **{df['crop'].nunique()}**")
    lines.append(f"- YÄ±l aralÄ±ÄŸÄ±: **{df['year'].min()} - {df['year'].max()}**")
    lines.append(f"- Hedef min: **{df[TARGET].min():.2f} kg/da**")
    lines.append(f"- Hedef ortalama: **{df[TARGET].mean():.2f} kg/da**")
    lines.append(f"- Hedef max: **{df[TARGET].max():.2f} kg/da**")
    lines.append("")

    lines.append("## ÃœrÃ¼n BazlÄ± Verim Ã–zeti")
    lines.append("")
    lines.append(crop_stats.to_string(index=False))
    lines.append("")

    lines.append("## IQR UÃ§ DeÄŸer AdaylarÄ±")
    lines.append("")
    lines.append(f"- UÃ§ deÄŸer adayÄ± satÄ±r sayÄ±sÄ±: **{len(outliers)}**")
    lines.append("")
    if not outliers.empty:
        lines.append(outliers[["city", "year", "crop", TARGET, "outlier_lower_bound", "outlier_upper_bound"]].head(50).to_string(index=False))
    else:
        lines.append("IQR yÃ¶ntemine gÃ¶re uÃ§ deÄŸer adayÄ± bulunmadÄ±.")
    lines.append("")

    lines.append("## Åeker PancarÄ± Detay")
    lines.append("")
    lines.append(f"- Åeker pancarÄ± satÄ±r sayÄ±sÄ±: **{len(sugar_beet)}**")
    if not sugar_beet.empty:
        lines.append(sugar_beet[["city", "year", TARGET]].sort_values(TARGET).to_string(index=False))
    lines.append("")

    if not worst_errors.empty:
        lines.append("## En KÃ¶tÃ¼ Tahmin HatalarÄ± ile KarÅŸÄ±laÅŸtÄ±rma")
        lines.append("")
        lines.append(worst_errors.head(20).to_string(index=False))
        lines.append("")

    lines.append("## Yorum")
    lines.append("")
    lines.append(
        "Åeker pancarÄ±, patates ve silajlÄ±k mÄ±sÄ±r gibi yÃ¼ksek verimli Ã¼rÃ¼nler diÄŸer Ã¼rÃ¼nlerden Ã§ok daha bÃ¼yÃ¼k kg/da Ã¶lÃ§eÄŸine sahiptir. "
        "Bu nedenle mutlak hata metriklerinde bu Ã¼rÃ¼nler genel MAE Ã¼zerinde daha fazla etki yaratÄ±r. "
        "Bir sonraki modelleme aÅŸamasÄ±nda Ã¼rÃ¼n bazlÄ± hata, log-transform hedef deÄŸiÅŸken veya Ã¼rÃ¼n grubu bazlÄ± modelleme seÃ§enekleri karÅŸÄ±laÅŸtÄ±rÄ±lmalÄ±dÄ±r."
    )

    OUT_MARKDOWN.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    df = load_data()

    crop_stats = calculate_crop_stats(df)
    city_crop_stats = calculate_city_crop_stats(df)
    outliers = detect_iqr_outliers(df)
    worst_errors = load_worst_errors()

    sugar_beet = df[df["crop"] == "Åeker PancarÄ±"].copy()

    crop_stats.to_csv(OUT_CROP_STATS, index=False, encoding="utf-8-sig")
    city_crop_stats.to_csv(OUT_CITY_CROP_STATS, index=False, encoding="utf-8-sig")
    outliers.to_csv(OUT_OUTLIER_CANDIDATES, index=False, encoding="utf-8-sig")
    sugar_beet.to_csv(OUT_SUGAR_BEET_DETAIL, index=False, encoding="utf-8-sig")

    write_markdown_report(
        df=df,
        crop_stats=crop_stats,
        outliers=outliers,
        sugar_beet=sugar_beet,
        worst_errors=worst_errors,
    )

    print("Hedef/uÃ§ deÄŸer analizi tamamlandÄ±.")
    print("ÃœrÃ¼n istatistikleri:", OUT_CROP_STATS)
    print("Åehir-Ã¼rÃ¼n istatistikleri:", OUT_CITY_CROP_STATS)
    print("UÃ§ deÄŸer adaylarÄ±:", OUT_OUTLIER_CANDIDATES)
    print("Åeker pancarÄ± detay:", OUT_SUGAR_BEET_DETAIL)
    print("Markdown rapor:", OUT_MARKDOWN)

    print("\nÃœrÃ¼n bazlÄ± verim istatistikleri:")
    print(crop_stats)

    print("\nIQR uÃ§ deÄŸer adayÄ± sayÄ±sÄ±:", len(outliers))

    print("\nÅeker PancarÄ± en dÃ¼ÅŸÃ¼k 15 deÄŸer:")
    print(
        sugar_beet[["city", "year", TARGET]]
        .sort_values(TARGET)
        .head(15)
    )

    print("\nÅeker PancarÄ± en yÃ¼ksek 15 deÄŸer:")
    print(
        sugar_beet[["city", "year", TARGET]]
        .sort_values(TARGET, ascending=False)
        .head(15)
    )


if __name__ == "__main__":
    main()


