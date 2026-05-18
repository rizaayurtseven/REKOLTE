from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    HistGradientBoostingRegressor,
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split, KFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings("ignore")


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

REPORTS_DIR = ROOT / "reports" / "model_reports"
MODELS_DIR = ROOT / "models" / "other_models"

OUT_METRICS = REPORTS_DIR / "baseline_model_results_mae_no_zero_v1.csv"
OUT_BEST_PREDICTIONS = REPORTS_DIR / "baseline_best_model_predictions_no_zero_v1.csv"
OUT_BEST_INFO = REPORTS_DIR / "baseline_best_model_info_no_zero_v1.json"
OUT_BEST_MODEL = MODELS_DIR / "baseline_best_model_no_zero_v1.joblib"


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


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"\nTemiz ML veri seti bulunamadÄ±:\n{DATA_PATH}\n\n"
            "Ã–nce ÅŸu scripti Ã§alÄ±ÅŸtÄ±r:\n"
            "python src/modeling/clean_zero_yield_records.py"
        )

    df = pd.read_csv(DATA_PATH)

    required_cols = CATEGORICAL_FEATURES + NUMERIC_FEATURES + [TARGET]
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Eksik kolonlar var: {missing_cols}")

    df = df.dropna(subset=required_cols).copy()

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

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )

    return preprocessor


def get_models() -> dict:
    return {
        "Dummy_Mean": DummyRegressor(strategy="mean"),

        "RandomForest": RandomForestRegressor(
            n_estimators=500,
            random_state=42,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        ),

        "ExtraTrees": ExtraTreesRegressor(
            n_estimators=500,
            random_state=42,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        ),

        "GradientBoosting_MAE": GradientBoostingRegressor(
            random_state=42,
            n_estimators=300,
            learning_rate=0.05,
            max_depth=3,
            loss="absolute_error",
        ),

        "HistGradientBoosting_MAE": HistGradientBoostingRegressor(
            random_state=42,
            loss="absolute_error",
            learning_rate=0.05,
            max_iter=500,
            max_leaf_nodes=31,
        ),
    }


def evaluate_holdout(model_name, pipeline, X_train, X_test, y_train, y_test):
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)

    return {
        "model": model_name,
        "test_MAE": mean_absolute_error(y_test, preds),
        "test_RMSE": rmse(y_test, preds),
        "test_R2": r2_score(y_test, preds),
    }, preds


def evaluate_cv(model_name, pipeline, X, y):
    cv = KFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    scoring = {
        "MAE": "neg_mean_absolute_error",
        "RMSE": "neg_root_mean_squared_error",
        "R2": "r2",
    }

    scores = cross_validate(
        pipeline,
        X,
        y,
        cv=cv,
        scoring=scoring,
        n_jobs=-1,
        return_train_score=False,
    )

    return {
        "model": model_name,
        "cv_MAE_mean": -scores["test_MAE"].mean(),
        "cv_MAE_std": scores["test_MAE"].std(),
        "cv_RMSE_mean": -scores["test_RMSE"].mean(),
        "cv_RMSE_std": scores["test_RMSE"].std(),
        "cv_R2_mean": scores["test_R2"].mean(),
        "cv_R2_std": scores["test_R2"].std(),
    }


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    X = df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y = df[TARGET].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=df["crop"],
    )

    print("Veri Ã¶zeti - 0 verimler Ã§Ä±karÄ±lmÄ±ÅŸ")
    print("SatÄ±r:", len(df))
    print("Åehir:", df["city"].nunique())
    print("ÃœrÃ¼n:", df["crop"].nunique())
    print("YÄ±l:", df["year"].min(), "-", df["year"].max())
    print("Train satÄ±r:", len(X_train))
    print("Test satÄ±r:", len(X_test))
    print()

    preprocessor = build_preprocessor()
    models = get_models()

    all_results = []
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

        holdout_result, preds = evaluate_holdout(
            model_name,
            pipeline,
            X_train,
            X_test,
            y_train,
            y_test,
        )

        cv_result = evaluate_cv(
            model_name,
            pipeline,
            X,
            y,
        )

        result = {
            **holdout_result,
            **{k: v for k, v in cv_result.items() if k != "model"},
        }

        all_results.append(result)
        prediction_store[model_name] = preds
        fitted_pipelines[model_name] = pipeline

        print(
            f"{model_name} | "
            f"Test MAE: {result['test_MAE']:.2f} | "
            f"CV MAE: {result['cv_MAE_mean']:.2f} Â± {result['cv_MAE_std']:.2f} | "
            f"Test RMSE: {result['test_RMSE']:.2f} | "
            f"Test R2: {result['test_R2']:.3f}"
        )

    results_df = pd.DataFrame(all_results)
    results_df = results_df.sort_values(
        "cv_MAE_mean",
        ascending=True,
    ).reset_index(drop=True)

    results_df.to_csv(
        OUT_METRICS,
        index=False,
        encoding="utf-8-sig",
    )

    best_model_name = results_df.iloc[0]["model"]
    best_pipeline = fitted_pipelines[best_model_name]

    best_predictions = pd.DataFrame(
        {
            "city": X_test["city"].values,
            "year": X_test["year"].values,
            "crop": X_test["crop"].values,
            "actual_yield_kg_per_da": y_test.values,
            "predicted_yield_kg_per_da": prediction_store[best_model_name],
        }
    )

    best_predictions["absolute_error"] = (
        best_predictions["actual_yield_kg_per_da"]
        - best_predictions["predicted_yield_kg_per_da"]
    ).abs()

    best_predictions = best_predictions.sort_values(
        "absolute_error",
        ascending=False,
    ).reset_index(drop=True)

    best_predictions.to_csv(
        OUT_BEST_PREDICTIONS,
        index=False,
        encoding="utf-8-sig",
    )

    best_info = {
        "best_model": best_model_name,
        "selection_metric": "cv_MAE_mean",
        "reason": (
            "Model seÃ§imi MAE Ã¶ncelikli yapÄ±lmÄ±ÅŸtÄ±r. "
            "0 veya negatif verim kayÄ±tlarÄ± Ã§Ä±karÄ±lmÄ±ÅŸtÄ±r. "
            "RMSE ve R2 yalnÄ±zca destekleyici metrik olarak raporlanmÄ±ÅŸtÄ±r."
        ),
        "data_file": str(DATA_PATH),
        "row_count": int(len(df)),
        "city_count": int(df["city"].nunique()),
        "crop_count": int(df["crop"].nunique()),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "categorical_features": CATEGORICAL_FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "target": TARGET,
        "best_metrics": results_df.iloc[0].to_dict(),
    }

    OUT_BEST_INFO.write_text(
        json.dumps(best_info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    joblib.dump(best_pipeline, OUT_BEST_MODEL)

    print()
    print("SonuÃ§ dosyasÄ±:", OUT_METRICS)
    print("En iyi model tahmin dosyasÄ±:", OUT_BEST_PREDICTIONS)
    print("En iyi model bilgi dosyasÄ±:", OUT_BEST_INFO)
    print("Kaydedilen en iyi model:", OUT_BEST_MODEL)

    print()
    print("Model sÄ±ralamasÄ±, MAE dÃ¼ÅŸÃ¼k olan daha iyi:")
    print(results_df)


if __name__ == "__main__":
    main()



