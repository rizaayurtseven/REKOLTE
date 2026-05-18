from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings("ignore")


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

REPORTS_DIR = ROOT / "reports" / "model_reports"
MODELS_DIR = ROOT / "models" / "other_models"

OUT_RESULTS = REPORTS_DIR / "advanced_models_year_based_results_v1.csv"
OUT_PREDICTIONS = REPORTS_DIR / "advanced_models_best_predictions_v1.csv"
OUT_INFO = REPORTS_DIR / "advanced_models_info_v1.json"
OUT_MODEL = MODELS_DIR / "advanced_best_model_v1.joblib"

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


def optional_import_models():
    models = {}

    # Referans model: mevcut en iyi modelimiz
    models["ExtraTrees_Reference"] = ExtraTreesRegressor(
        n_estimators=700,
        random_state=42,
        n_jobs=-1,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
    )

    try:
        from lightgbm import LGBMRegressor

        models["LightGBM"] = LGBMRegressor(
            n_estimators=1000,
            learning_rate=0.03,
            num_leaves=31,
            max_depth=-1,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
            objective="regression_l1",
            n_jobs=-1,
            verbose=-1,
        )

        print("[OK] LightGBM bulundu ve modele eklendi.")

    except ImportError:
        print("[UYARI] LightGBM kurulu deÄŸil. Kurmak iÃ§in: pip install lightgbm")

    try:
        from catboost import CatBoostRegressor

        models["CatBoost"] = CatBoostRegressor(
            iterations=1000,
            learning_rate=0.03,
            depth=6,
            loss_function="MAE",
            random_seed=42,
            verbose=False,
        )

        print("[OK] CatBoost bulundu ve modele eklendi.")

    except ImportError:
        print("[UYARI] CatBoost kurulu deÄŸil. Kurmak iÃ§in: pip install catboost")

    return models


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


def evaluate_model(model_name, pipeline, X_train, X_test, y_train, y_test):
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)

    result = {
        "model": model_name,
        "evaluation": "year_based_2024_2025",
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "test_MAE": mean_absolute_error(y_test, preds),
        "test_RMSE": rmse(y_test, preds),
        "test_R2": r2_score(y_test, preds),
    }

    return result, preds


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    train_df = df[df["year"] <= TRAIN_END_YEAR].copy()
    test_df = df[df["year"].isin(TEST_YEARS)].copy()

    if train_df.empty or test_df.empty:
        raise ValueError("Train/test yÄ±l ayrÄ±mÄ± boÅŸ dÃ¶ndÃ¼. YÄ±l deÄŸerlerini kontrol et.")

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_train = train_df[TARGET].copy()

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_test = test_df[TARGET].copy()

    print("Advanced model denemesi")
    print("Train yÄ±l:", train_df["year"].min(), "-", train_df["year"].max())
    print("Test yÄ±llarÄ±:", sorted(test_df["year"].unique()))
    print("Train satÄ±r:", len(train_df))
    print("Test satÄ±r:", len(test_df))
    print("Åehir:", df["city"].nunique())
    print("ÃœrÃ¼n:", df["crop"].nunique())
    print()

    models = optional_import_models()
    preprocessor = build_preprocessor()

    results = []
    predictions_store = {}
    fitted_pipelines = {}

    for model_name, model in models.items():
        print(f"\nModel eÄŸitiliyor: {model_name}")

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
        predictions_store[model_name] = preds
        fitted_pipelines[model_name] = pipeline

        print(
            f"{model_name} | "
            f"MAE: {result['test_MAE']:.2f} | "
            f"RMSE: {result['test_RMSE']:.2f} | "
            f"R2: {result['test_R2']:.3f}"
        )

    results_df = pd.DataFrame(results).sort_values("test_MAE").reset_index(drop=True)
    results_df.to_csv(OUT_RESULTS, index=False, encoding="utf-8-sig")

    best_model_name = results_df.iloc[0]["model"]
    best_pipeline = fitted_pipelines[best_model_name]
    best_preds = predictions_store[best_model_name]

    predictions = test_df[["city", "year", "crop", TARGET]].copy()
    predictions = predictions.rename(columns={TARGET: "actual_yield_kg_per_da"})
    predictions["predicted_yield_kg_per_da"] = best_preds
    predictions["absolute_error"] = (
        predictions["actual_yield_kg_per_da"]
        - predictions["predicted_yield_kg_per_da"]
    ).abs()

    predictions = predictions.sort_values("absolute_error", ascending=False).reset_index(drop=True)
    predictions.to_csv(OUT_PREDICTIONS, index=False, encoding="utf-8-sig")

    joblib.dump(best_pipeline, OUT_MODEL)

    info = {
        "experiment": "LightGBM / CatBoost advanced model comparison",
        "evaluation_strategy": "Train <= 2023, Test 2024-2025",
        "main_metric": "MAE",
        "baseline_reference": {
            "ExtraTrees_year_based_MAE_previous": 168.54,
            "log_target_year_based_MAE": 170.52,
        },
        "available_models_tested": results_df["model"].tolist(),
        "best_model": best_model_name,
        "best_metrics": results_df.iloc[0].to_dict(),
        "note": (
            "Bu deneyde LightGBM ve CatBoost kuruluysa denenir. "
            "Final model seÃ§imi zaman bazlÄ± test MAE deÄŸerine gÃ¶re yapÄ±lmalÄ±dÄ±r."
        ),
    }

    OUT_INFO.write_text(
        json.dumps(info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\nAdvanced model sonuÃ§larÄ±:")
    print(results_df)

    print("\nSonuÃ§ dosyasÄ±:", OUT_RESULTS)
    print("Tahmin dosyasÄ±:", OUT_PREDICTIONS)
    print("Bilgi dosyasÄ±:", OUT_INFO)
    print("Kaydedilen en iyi advanced model:", OUT_MODEL)

    print("\nKarÅŸÄ±laÅŸtÄ±rma:")
    print("Ã–nceki yÄ±l bazlÄ± ExtraTrees MAE â‰ˆ 168.54")
    print("Bu deneyde en iyi MAE:", round(results_df.iloc[0]["test_MAE"], 2))


if __name__ == "__main__":
    main()



