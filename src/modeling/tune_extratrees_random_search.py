from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings("ignore")


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

REPORTS_DIR = ROOT / "reports" / "model_reports"
MODELS_DIR = ROOT / "models" / "other_models"

OUT_RESULTS = REPORTS_DIR / "extratrees_random_search_results_v1.csv"
OUT_BEST_PARAMS = REPORTS_DIR / "extratrees_best_params_v1.json"
OUT_YEAR_TEST_PREDICTIONS = REPORTS_DIR / "extratrees_tuned_year_test_predictions_v1.csv"
OUT_MODEL = MODELS_DIR / "extratrees_tuned_model_v1.joblib"
OUT_INFO = REPORTS_DIR / "extratrees_tuning_info_v1.json"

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
            f"Veri seti bulunamadÄ±: {DATA_PATH}\n"
            "Ã–nce python src/modeling/clean_zero_yield_records.py Ã§alÄ±ÅŸtÄ±r."
        )

    df = pd.read_csv(DATA_PATH)

    required_cols = CATEGORICAL_FEATURES + NUMERIC_FEATURES + [TARGET]
    missing_cols = [c for c in required_cols if c not in df.columns]

    if missing_cols:
        raise ValueError(f"Eksik kolonlar var: {missing_cols}")

    df = df.dropna(subset=required_cols).copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype(int)

    return df


def build_pipeline() -> Pipeline:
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
        random_state=42,
        n_jobs=-1,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    return pipeline


def get_param_distributions() -> dict:
    return {
        "model__n_estimators": [300, 500, 700, 900, 1200],
        "model__max_depth": [None, 8, 12, 16, 24, 32],
        "model__min_samples_split": [2, 3, 5, 8, 10],
        "model__min_samples_leaf": [1, 2, 3, 4],
        "model__max_features": [1.0, "sqrt", "log2", 0.6, 0.8],
        "model__bootstrap": [False, True],
    }


def run_random_search(X_train, y_train) -> RandomizedSearchCV:
    pipeline = build_pipeline()

    search = RandomizedSearchCV(
        estimator=pipeline,
        param_distributions=get_param_distributions(),
        n_iter=40,
        scoring="neg_mean_absolute_error",
        cv=5,
        random_state=42,
        n_jobs=-1,
        verbose=2,
        return_train_score=True,
    )

    search.fit(X_train, y_train)

    return search


def evaluate_on_year_test(model, X_test, y_test) -> tuple[dict, np.ndarray]:
    preds = model.predict(X_test)

    metrics = {
        "year_test_MAE": mean_absolute_error(y_test, preds),
        "year_test_RMSE": rmse(y_test, preds),
        "year_test_R2": r2_score(y_test, preds),
    }

    return metrics, preds


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    train_df = df[df["year"] <= TRAIN_END_YEAR].copy()
    test_df = df[df["year"].isin(TEST_YEARS)].copy()

    if train_df.empty:
        raise ValueError("Train veri seti boÅŸ.")
    if test_df.empty:
        raise ValueError("Test veri seti boÅŸ.")

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_train = train_df[TARGET].copy()

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_test = test_df[TARGET].copy()

    print("ExtraTrees RandomizedSearchCV baÅŸlÄ±yor")
    print("Optimizasyon metriÄŸi: neg_mean_absolute_error")
    print("Ana metrik: MAE")
    print("Train yÄ±l aralÄ±ÄŸÄ±:", train_df["year"].min(), "-", train_df["year"].max())
    print("Test yÄ±llarÄ±:", sorted(test_df["year"].unique()))
    print("Train satÄ±r:", len(train_df))
    print("Test satÄ±r:", len(test_df))
    print("Deneme sayÄ±sÄ±: 40")
    print("CV fold: 5")
    print()

    search = run_random_search(X_train, y_train)

    results = pd.DataFrame(search.cv_results_)
    results = results.sort_values("rank_test_score").reset_index(drop=True)

    # Daha okunabilir metrik kolonlarÄ±
    results["mean_cv_MAE"] = -results["mean_test_score"]
    results["std_cv_MAE"] = results["std_test_score"]

    useful_cols = [
        "rank_test_score",
        "mean_cv_MAE",
        "std_cv_MAE",
        "mean_train_score",
        "std_train_score",
        "params",
    ]

    results[useful_cols].to_csv(
        OUT_RESULTS,
        index=False,
        encoding="utf-8-sig",
    )

    best_model = search.best_estimator_
    best_params = search.best_params_

    year_metrics, preds = evaluate_on_year_test(
        model=best_model,
        X_test=X_test,
        y_test=y_test,
    )

    predictions = test_df[["city", "year", "crop", TARGET]].copy()
    predictions = predictions.rename(columns={TARGET: "actual_yield_kg_per_da"})
    predictions["predicted_yield_kg_per_da"] = preds
    predictions["absolute_error"] = (
        predictions["actual_yield_kg_per_da"]
        - predictions["predicted_yield_kg_per_da"]
    ).abs()

    predictions = predictions.sort_values(
        "absolute_error",
        ascending=False,
    ).reset_index(drop=True)

    predictions.to_csv(
        OUT_YEAR_TEST_PREDICTIONS,
        index=False,
        encoding="utf-8-sig",
    )

    joblib.dump(best_model, OUT_MODEL)

    best_params_payload = {
        "best_params": best_params,
        "best_cv_MAE": float(-search.best_score_),
        "optimization_metric": "MAE",
        "scoring": "neg_mean_absolute_error",
    }

    OUT_BEST_PARAMS.write_text(
        json.dumps(best_params_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    info = {
        "experiment": "ExtraTrees RandomizedSearchCV hyperparameter tuning",
        "data_file": str(DATA_PATH),
        "train_strategy": "Train years <= 2023",
        "test_strategy": "Test years 2024-2025",
        "n_iter": 40,
        "cv": 5,
        "scoring": "neg_mean_absolute_error",
        "main_metric": "MAE",
        "best_cv_MAE": float(-search.best_score_),
        "best_params": best_params,
        "year_test_metrics": year_metrics,
        "baseline_reference": {
            "untuned_extratrees_year_test_MAE": 168.54,
            "untuned_extratrees_year_test_RMSE": 457.12,
            "untuned_extratrees_year_test_R2": 0.957,
        },
        "decision_note": (
            "Final model seÃ§imi yÄ±l bazlÄ± test MAE deÄŸerine gÃ¶re yapÄ±lmalÄ±dÄ±r. "
            "EÄŸer tuned model yÄ±l bazlÄ± test MAE deÄŸerini dÃ¼ÅŸÃ¼rÃ¼rse final model olarak deÄŸerlendirilebilir; "
            "aksi halde mevcut ExtraTrees final model korunmalÄ±dÄ±r."
        ),
    }

    OUT_INFO.write_text(
        json.dumps(info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\nRandomizedSearchCV tamamlandÄ±.")
    print("En iyi CV MAE:", round(-search.best_score_, 4))
    print("En iyi parametreler:")
    print(json.dumps(best_params, ensure_ascii=False, indent=2))

    print("\nTuned model yÄ±l bazlÄ± test sonucu:")
    print("MAE:", round(year_metrics["year_test_MAE"], 4))
    print("RMSE:", round(year_metrics["year_test_RMSE"], 4))
    print("R2:", round(year_metrics["year_test_R2"], 4))

    print("\nReferans untuned ExtraTrees yÄ±l bazlÄ± MAE: 168.54")
    if year_metrics["year_test_MAE"] < 168.54:
        print("SONUÃ‡: Tuned model yÄ±l bazlÄ± MAE aÃ§Ä±sÄ±ndan daha iyi.")
    else:
        print("SONUÃ‡: Tuned model yÄ±l bazlÄ± MAE aÃ§Ä±sÄ±ndan daha iyi deÄŸil. Mevcut final model korunmalÄ±.")

    print("\nÃ‡Ä±ktÄ±lar:")
    print("Random search sonuÃ§larÄ±:", OUT_RESULTS)
    print("Best params:", OUT_BEST_PARAMS)
    print("YÄ±l test tahminleri:", OUT_YEAR_TEST_PREDICTIONS)
    print("Tuned model:", OUT_MODEL)
    print("Info:", OUT_INFO)


if __name__ == "__main__":
    main()



