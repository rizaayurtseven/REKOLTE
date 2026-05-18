from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    ExtraTreesRegressor,
    RandomForestRegressor,
    HistGradientBoostingRegressor,
)
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings("ignore")


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

REPORTS_DIR = ROOT / "reports" / "model_reports"
MODELS_DIR = ROOT / "models" / "other_models"

OUT_METRICS = REPORTS_DIR / "year_based_model_results_v1.csv"
OUT_PREDICTIONS = REPORTS_DIR / "year_based_best_model_predictions_v1.csv"
OUT_INFO = REPORTS_DIR / "year_based_best_model_info_v1.json"
OUT_MODEL = MODELS_DIR / "year_based_best_model_v1.joblib"

TARGET = "target_yield_kg_per_da"

TRAIN_END_YEAR = 2023
TEST_YEARS = [2024, 2025]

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


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"\nVeri seti bulunamadÄ±:\n{DATA_PATH}\n\n"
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
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype(int)

    return df


def build_preprocessor() -> ColumnTransformer:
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

    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )


def get_models() -> dict:
    return {
        "ExtraTrees": ExtraTreesRegressor(
            n_estimators=700,
            random_state=42,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        ),
        "RandomForest": RandomForestRegressor(
            n_estimators=700,
            random_state=42,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        ),
        "HistGradientBoosting_MAE": HistGradientBoostingRegressor(
            random_state=42,
            loss="absolute_error",
            learning_rate=0.05,
            max_iter=500,
            max_leaf_nodes=31,
        ),
    }


def evaluate_model(model_name, pipeline, X_train, X_test, y_train, y_test) -> tuple[dict, np.ndarray]:
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)

    result = {
        "model": model_name,
        "test_years": ",".join(str(y) for y in TEST_YEARS),
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "test_MAE": mean_absolute_error(y_test, preds),
        "test_RMSE": rmse(y_test, preds),
        "test_R2": r2_score(y_test, preds),
    }

    return result, preds


def make_group_error_report(predictions: pd.DataFrame, group_col: str) -> pd.DataFrame:
    return (
        predictions
        .groupby(group_col)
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


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    train_df = df[df["year"] <= TRAIN_END_YEAR].copy()
    test_df = df[df["year"].isin(TEST_YEARS)].copy()

    if train_df.empty:
        raise ValueError("Train veri seti boÅŸ. YÄ±l filtresini kontrol et.")
    if test_df.empty:
        raise ValueError("Test veri seti boÅŸ. TEST_YEARS deÄŸerini kontrol et.")

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_train = train_df[TARGET].copy()

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_test = test_df[TARGET].copy()

    print("YÄ±l bazlÄ± test veri Ã¶zeti")
    print("Train yÄ±l aralÄ±ÄŸÄ±:", train_df["year"].min(), "-", train_df["year"].max())
    print("Test yÄ±llarÄ±:", sorted(test_df["year"].unique()))
    print("Train satÄ±r:", len(train_df))
    print("Test satÄ±r:", len(test_df))
    print("Train ÅŸehir:", train_df["city"].nunique())
    print("Test ÅŸehir:", test_df["city"].nunique())
    print("Train Ã¼rÃ¼n:", train_df["crop"].nunique())
    print("Test Ã¼rÃ¼n:", test_df["crop"].nunique())
    print()

    models = get_models()
    preprocessor = build_preprocessor()

    results = []
    prediction_store = {}
    fitted_pipelines = {}

    for model_name, model in models.items():
        print(f"Model eÄŸitiliyor: {model_name}")

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model),
            ]
        )

        result, preds = evaluate_model(
            model_name=model_name,
            pipeline=pipeline,
            X_train=X_train,
            X_test=X_test,
            y_train=y_train,
            y_test=y_test,
        )

        results.append(result)
        prediction_store[model_name] = preds
        fitted_pipelines[model_name] = pipeline

        print(
            f"{model_name} | "
            f"Year Test MAE: {result['test_MAE']:.2f} | "
            f"RMSE: {result['test_RMSE']:.2f} | "
            f"R2: {result['test_R2']:.3f}"
        )

    results_df = pd.DataFrame(results).sort_values("test_MAE").reset_index(drop=True)
    results_df.to_csv(OUT_METRICS, index=False, encoding="utf-8-sig")

    best_model_name = results_df.iloc[0]["model"]
    best_pipeline = fitted_pipelines[best_model_name]
    best_preds = prediction_store[best_model_name]

    predictions = test_df[["city", "year", "crop", TARGET]].copy()
    predictions = predictions.rename(columns={TARGET: "actual_yield_kg_per_da"})
    predictions["predicted_yield_kg_per_da"] = best_preds
    predictions["absolute_error"] = (
        predictions["actual_yield_kg_per_da"]
        - predictions["predicted_yield_kg_per_da"]
    ).abs()

    predictions = predictions.sort_values("absolute_error", ascending=False).reset_index(drop=True)
    predictions.to_csv(OUT_PREDICTIONS, index=False, encoding="utf-8-sig")

    error_by_crop = make_group_error_report(predictions, "crop")
    error_by_city = make_group_error_report(predictions, "city")
    error_by_year = make_group_error_report(predictions, "year")

    error_by_crop.to_csv(REPORTS_DIR / "year_based_error_by_crop_v1.csv", index=False, encoding="utf-8-sig")
    error_by_city.to_csv(REPORTS_DIR / "year_based_error_by_city_v1.csv", index=False, encoding="utf-8-sig")
    error_by_year.to_csv(REPORTS_DIR / "year_based_error_by_year_v1.csv", index=False, encoding="utf-8-sig")

    info = {
        "best_model": best_model_name,
        "selection_metric": "test_MAE",
        "evaluation_strategy": "Train years <= 2023, test years 2024-2025",
        "reason": (
            "Bu deÄŸerlendirme rastgele train/test yerine gelecekteki yÄ±llarÄ± test ederek "
            "modelin zaman genellemesini Ã¶lÃ§er. Model seÃ§imi MAE Ã¶nceliklidir."
        ),
        "data_file": str(DATA_PATH),
        "train_year_max": TRAIN_END_YEAR,
        "test_years": TEST_YEARS,
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "city_count_train": int(train_df["city"].nunique()),
        "city_count_test": int(test_df["city"].nunique()),
        "crop_count_train": int(train_df["crop"].nunique()),
        "crop_count_test": int(test_df["crop"].nunique()),
        "features": {
            "categorical": CATEGORICAL_FEATURES,
            "numeric": NUMERIC_FEATURES,
        },
        "target": TARGET,
        "best_metrics": results_df.iloc[0].to_dict(),
    }

    OUT_INFO.write_text(
        json.dumps(info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    joblib.dump(best_pipeline, OUT_MODEL)

    print()
    print("YÄ±l bazlÄ± model sonuÃ§larÄ±:", OUT_METRICS)
    print("En iyi model tahminleri:", OUT_PREDICTIONS)
    print("En iyi model bilgi dosyasÄ±:", OUT_INFO)
    print("Kaydedilen yÄ±l bazlÄ± en iyi model:", OUT_MODEL)

    print()
    print("Model sÄ±ralamasÄ±, MAE dÃ¼ÅŸÃ¼k olan daha iyi:")
    print(results_df)

    print("\nÃœrÃ¼n bazlÄ± yÄ±l-test hatasÄ±:")
    print(error_by_crop.head(20))

    print("\nÅehir bazlÄ± yÄ±l-test hatasÄ±:")
    print(error_by_city.head(20))

    print("\nYÄ±l bazlÄ± yÄ±l-test hatasÄ±:")
    print(error_by_year)


if __name__ == "__main__":
    main()



