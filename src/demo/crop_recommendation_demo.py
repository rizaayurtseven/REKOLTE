from pathlib import Path
import argparse
import json

import joblib
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = ROOT / "models" / "final_yield_model_v1.joblib"
FEATURES_PATH = ROOT / "models" / "final_model_features_v1.json"
DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

OUT_RECOMMENDATIONS = ROOT / "reports" / "model_reports" / "crop_recommendation_demo_v1.csv"

DEFAULT_CITY = "Konya"
DEFAULT_YEAR = 2025

TARGET = "target_yield_kg_per_da"

LOCAL_CROPS = [
    "Arpa (DiÄŸer)",
    "AyÃ§iÃ§eÄŸi Tohumu (YaÄŸlÄ±k)",
    "BuÄŸday, Durum BuÄŸdayÄ± HariÃ§",
    "Durum BuÄŸdayÄ±",
    "Mercimek, Kuru (KÄ±rmÄ±zÄ±)",
    "Mercimek, Kuru (YeÅŸil)",
    "MÄ±sÄ±r",
    "MÄ±sÄ±r (Slaj)",
    "Nohut, Kuru",
    "Patates (TatlÄ± Patates HariÃ§)",
    "Åeker PancarÄ±",
]


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"\nModel dosyasÄ± bulunamadÄ±:\n{MODEL_PATH}\n\n"
            "Ã–nce ÅŸu scripti Ã§alÄ±ÅŸtÄ±r:\n"
            "python src/modeling/train_final_model.py"
        )

    return joblib.load(MODEL_PATH)


def load_features() -> dict:
    if not FEATURES_PATH.exists():
        raise FileNotFoundError(
            f"\nFeature dosyasÄ± bulunamadÄ±:\n{FEATURES_PATH}\n\n"
            "Ã–nce ÅŸu scripti Ã§alÄ±ÅŸtÄ±r:\n"
            "python src/modeling/train_final_model.py"
        )

    return json.loads(FEATURES_PATH.read_text(encoding="utf-8"))


def load_dataset() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"\nML veri seti bulunamadÄ±:\n{DATA_PATH}\n\n"
            "Ã–nce ÅŸu scriptleri Ã§alÄ±ÅŸtÄ±r:\n"
            "python src/data_processing/prepare_ml_dataset.py\n"
            "python src/modeling/clean_zero_yield_records.py"
        )

    return pd.read_csv(DATA_PATH)


def get_city_year_base_row(df: pd.DataFrame, city: str, year: int) -> pd.Series:
    city = city.strip()

    exact = df[
        (df["city"] == city) &
        (df["year"] == year)
    ].copy()

    if not exact.empty:
        return exact.iloc[0]

    # EÄŸer istenen yÄ±l yoksa aynÄ± ÅŸehir iÃ§in en yakÄ±n yÄ±lÄ± kullan
    city_df = df[df["city"] == city].copy()

    if city_df.empty:
        available_cities = sorted(df["city"].dropna().unique().tolist())
        raise ValueError(
            f"Åehir bulunamadÄ±: {city}\n"
            f"KullanÄ±labilir ÅŸehirler: {available_cities}"
        )

    city_df["year_distance"] = (city_df["year"] - year).abs()
    nearest = city_df.sort_values(["year_distance", "year"]).iloc[0]

    print(
        f"[UYARI] {city} {year} iÃ§in doÄŸrudan kayÄ±t bulunamadÄ±. "
        f"En yakÄ±n yÄ±l kullanÄ±ldÄ±: {int(nearest['year'])}"
    )

    return nearest


def build_recommendation_input(
    base_row: pd.Series,
    city: str,
    year: int,
    crops: list[str],
    input_features: list[str],
) -> pd.DataFrame:
    rows = []

    for crop in crops:
        row = {}

        for feature in input_features:
            if feature == "city":
                row[feature] = city
            elif feature == "year":
                row[feature] = year
            elif feature == "crop":
                row[feature] = crop
            else:
                row[feature] = base_row[feature]

        rows.append(row)

    return pd.DataFrame(rows)


def recommend_crops(city: str, year: int) -> pd.DataFrame:
    model = load_model()
    features = load_features()
    df = load_dataset()

    input_features = features["all_input_features"]

    base_row = get_city_year_base_row(df, city=city, year=year)

    recommendation_input = build_recommendation_input(
        base_row=base_row,
        city=city,
        year=year,
        crops=LOCAL_CROPS,
        input_features=input_features,
    )

    preds = model.predict(recommendation_input)

    result = recommendation_input[["city", "year", "crop"]].copy()
    result["predicted_yield_kg_per_da"] = preds

    # AynÄ± ÅŸehir/Ã¼rÃ¼n iÃ§in geÃ§miÅŸ gerÃ§ek verim Ã¶zeti
    historical = (
        df[df["city"] == city]
        .groupby("crop")
        .agg(
            historical_mean_yield=("target_yield_kg_per_da", "mean"),
            historical_min_yield=("target_yield_kg_per_da", "min"),
            historical_max_yield=("target_yield_kg_per_da", "max"),
            historical_record_count=("target_yield_kg_per_da", "size"),
        )
        .reset_index()
    )

    result = result.merge(historical, on="crop", how="left")

    result = result.sort_values(
        "predicted_yield_kg_per_da",
        ascending=False,
    ).reset_index(drop=True)

    result["rank"] = range(1, len(result) + 1)

    result = result[
        [
            "rank",
            "city",
            "year",
            "crop",
            "predicted_yield_kg_per_da",
            "historical_mean_yield",
            "historical_min_yield",
            "historical_max_yield",
            "historical_record_count",
        ]
    ]

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Final verim tahmin modeli ile ÅŸehir-yÄ±l bazlÄ± Ã¼rÃ¼n Ã¶nerisi Ã¼retir."
    )

    parser.add_argument(
        "--city",
        type=str,
        default=DEFAULT_CITY,
        help=f"Åehir adÄ±. VarsayÄ±lan: {DEFAULT_CITY}",
    )

    parser.add_argument(
        "--year",
        type=int,
        default=DEFAULT_YEAR,
        help=f"Tahmin yÄ±lÄ±. VarsayÄ±lan: {DEFAULT_YEAR}",
    )

    args = parser.parse_args()

    recommendations = recommend_crops(
        city=args.city,
        year=args.year,
    )

    OUT_RECOMMENDATIONS.parent.mkdir(parents=True, exist_ok=True)

    recommendations.to_csv(
        OUT_RECOMMENDATIONS,
        index=False,
        encoding="utf-8-sig",
    )

    print("ÃœrÃ¼n Ã¶nerisi tamamlandÄ±.")
    print("Ã‡Ä±ktÄ± dosyasÄ±:", OUT_RECOMMENDATIONS)

    print("\nÃ–neri sÄ±ralamasÄ±:")
    print(recommendations.to_string(index=False))

    print("\nNot:")
    print(
        "Bu Ã¶neri, tahmini kg/da verime gÃ¶re sÄ±ralanmÄ±ÅŸtÄ±r. "
        "Pazar fiyatÄ±, su ihtiyacÄ±, maliyet, mÃ¼navebe ve Ã§iftÃ§i tercihi henÃ¼z hesaba katÄ±lmamÄ±ÅŸtÄ±r."
    )


if __name__ == "__main__":
    main()


