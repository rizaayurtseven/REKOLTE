from pathlib import Path
import json
import warnings

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings("ignore")


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports" / "model_reports"

OUT_MODEL = MODELS_DIR / "final_yield_model_v1.joblib"
OUT_METADATA = MODELS_DIR / "final_yield_model_metadata_v1.json"
OUT_TRAIN_PREDICTIONS = REPORTS_DIR / "final_model_training_predictions_v1.csv"
OUT_FEATURES = MODELS_DIR / "final_model_features_v1.json"

TARGET = "target_yield_kg_per_da"

CATEGORICAL_FEATURES = [
    "city",
    "crop",
]

NUMERIC_FEATURES = [
    "year",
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


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"\nEÄŸitim veri seti bulunamadÄ±:\n{DATA_PATH}\n\n"
            "Ã–nce ÅŸu scriptleri Ã§alÄ±ÅŸtÄ±r:\n"
            "python src/data_processing/prepare_ml_dataset.py\n"
            "python src/modeling/clean_zero_yield_records.py"
        )

    df = pd.read_csv(DATA_PATH)

    required_cols = CATEGORICAL_FEATURES + NUMERIC_FEATURES + [TARGET]
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Eksik kolonlar var: {missing_cols}")

    df = df.dropna(subset=required_cols).copy()

    if len(df) == 0:
        raise ValueError("EÄŸitim veri seti boÅŸ.")

    return df


def build_final_pipeline() -> Pipeline:
    numeric_transformer = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )

    model = ExtraTreesRegressor(
        n_estimators=700,
        random_state=42,
        n_jobs=-1,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    return pipeline


def save_training_predictions(df: pd.DataFrame, preds) -> None:
    output = df[["city", "year", "crop", TARGET]].copy()
    output = output.rename(columns={TARGET: "actual_yield_kg_per_da"})
    output["predicted_yield_kg_per_da"] = preds
    output["absolute_error"] = (
        output["actual_yield_kg_per_da"]
        - output["predicted_yield_kg_per_da"]
    ).abs()

    output.to_csv(
        OUT_TRAIN_PREDICTIONS,
        index=False,
        encoding="utf-8-sig",
    )


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    X = df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y = df[TARGET].copy()

    pipeline = build_final_pipeline()

    print("Final model eÄŸitiliyor: ExtraTreesRegressor")
    print("EÄŸitim satÄ±r sayÄ±sÄ±:", len(df))
    print("Åehir sayÄ±sÄ±:", df["city"].nunique())
    print("ÃœrÃ¼n sayÄ±sÄ±:", df["crop"].nunique())
    print("YÄ±l aralÄ±ÄŸÄ±:", df["year"].min(), "-", df["year"].max())

    pipeline.fit(X, y)

    preds = pipeline.predict(X)
    save_training_predictions(df, preds)

    joblib.dump(pipeline, OUT_MODEL)

    metadata = {
        "model_name": "ExtraTreesRegressor",
        "model_type": "regression",
        "target": TARGET,
        "selection_reason": (
            "ExtraTreesRegressor hem rastgele train/test hem de yÄ±l bazlÄ± "
            "2024-2025 testinde en dÃ¼ÅŸÃ¼k MAE deÄŸerini Ã¼retmiÅŸtir."
        ),
        "main_metric": "MAE",
        "secondary_metrics": ["RMSE", "R2"],
        "training_data": str(DATA_PATH),
        "row_count": int(len(df)),
        "city_count": int(df["city"].nunique()),
        "crop_count": int(df["crop"].nunique()),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "categorical_features": CATEGORICAL_FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "excluded_notes": [
            "P ve K deÄŸerleri tÃ¼m ÅŸehirlerde sayÄ±sal olmadÄ±ÄŸÄ± iÃ§in final ana modelde doÄŸrudan kullanÄ±lmamÄ±ÅŸtÄ±r.",
            "0 veya negatif target_yield_kg_per_da kayÄ±tlarÄ± eÄŸitimden Ã§Ä±karÄ±lmÄ±ÅŸtÄ±r.",
            "Model optimizasyonunda MAE Ã¶nceliklendirilmiÅŸtir.",
        ],
        "baseline_results_summary": {
            "random_split_best_model": "ExtraTrees",
            "random_split_test_MAE_approx": 119.58,
            "year_based_best_model": "ExtraTrees",
            "year_based_test_MAE_2024_2025": 168.54,
        },
        "model_params": {
            "n_estimators": 700,
            "random_state": 42,
            "n_jobs": -1,
            "max_depth": None,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
        },
    }

    OUT_METADATA.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    features = {
        "target": TARGET,
        "categorical_features": CATEGORICAL_FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "all_input_features": CATEGORICAL_FEATURES + NUMERIC_FEATURES,
    }

    OUT_FEATURES.write_text(
        json.dumps(features, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\nFinal model kaydedildi:")
    print(OUT_MODEL)

    print("\nModel metadata kaydedildi:")
    print(OUT_METADATA)

    print("\nFeature listesi kaydedildi:")
    print(OUT_FEATURES)

    print("\nEÄŸitim tahminleri kaydedildi:")
    print(OUT_TRAIN_PREDICTIONS)

    print("\nFinal model hazÄ±r.")


if __name__ == "__main__":
    main()


