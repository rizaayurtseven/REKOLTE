from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split, KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings("ignore")


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "ml_yield_dataset_no_zero_yield_v1.csv"

REPORTS_DIR = ROOT / "reports" / "model_reports"
MODELS_DIR = ROOT / "models" / "other_models"

OUT_RANDOM_RESULTS = REPORTS_DIR / "log_target_random_split_results_v1.csv"
OUT_YEAR_RESULTS = REPORTS_DIR / "log_target_year_based_results_v1.csv"
OUT_RANDOM_PREDICTIONS = REPORTS_DIR / "log_target_random_split_predictions_v1.csv"
OUT_YEAR_PREDICTIONS = REPORTS_DIR / "log_target_year_based_predictions_v1.csv"
OUT_INFO = REPORTS_DIR / "log_target_model_info_v1.json"
OUT_MODEL = MODELS_DIR / "log_target_best_model_v1.joblib"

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
    df = df[df[TARGET] > 0].copy()

    if df.empty:
        raise ValueError("Pozitif hedef deÄŸerli veri bulunamadÄ±.")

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
        "ExtraTrees_LogTarget": ExtraTreesRegressor(
            n_estimators=700,
            random_state=42,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        ),
        "RandomForest_LogTarget": RandomForestRegressor(
            n_estimators=700,
            random_state=42,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        ),
    }


def predict_original_scale(pipeline: Pipeline, X: pd.DataFrame) -> np.ndarray:
    log_preds = pipeline.predict(X)
    preds = np.expm1(log_preds)
    preds = np.maximum(preds, 0)
    return preds


def evaluate_predictions(y_true, preds) -> dict:
    return {
        "MAE": mean_absolute_error(y_true, preds),
        "RMSE": rmse(y_true, preds),
        "R2": r2_score(y_true, preds),
    }


def run_random_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    X = df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y = df[TARGET].copy()
    y_log = np.log1p(y)

    X_train, X_test, y_train, y_test, y_log_train, y_log_test = train_test_split(
        X,
        y,
        y_log,
        test_size=0.20,
        random_state=42,
        stratify=df["crop"],
    )

    models = get_models()
    preprocessor = build_preprocessor()

    results = []
    prediction_frames = {}
    fitted = {}

    for model_name, model in models.items():
        print(f"Random split log-target model eÄŸitiliyor: {model_name}")

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model),
            ]
        )

        pipeline.fit(X_train, y_log_train)
        preds = predict_original_scale(pipeline, X_test)

        metrics = evaluate_predictions(y_test, preds)

        results.append({
            "evaluation": "random_80_20",
            "model": model_name,
            "train_rows": len(X_train),
            "test_rows": len(X_test),
            "test_MAE": metrics["MAE"],
            "test_RMSE": metrics["RMSE"],
            "test_R2": metrics["R2"],
        })

        pred_df = X_test[["city", "year", "crop"]].copy()
        pred_df["actual_yield_kg_per_da"] = y_test.values
        pred_df["predicted_yield_kg_per_da"] = preds
        pred_df["absolute_error"] = (
            pred_df["actual_yield_kg_per_da"]
            - pred_df["predicted_yield_kg_per_da"]
        ).abs()

        prediction_frames[model_name] = pred_df
        fitted[model_name] = pipeline

        print(
            f"{model_name} | "
            f"MAE: {metrics['MAE']:.2f} | "
            f"RMSE: {metrics['RMSE']:.2f} | "
            f"R2: {metrics['R2']:.3f}"
        )

    results_df = pd.DataFrame(results).sort_values("test_MAE").reset_index(drop=True)
    best_model = results_df.iloc[0]["model"]
    best_predictions = prediction_frames[best_model].sort_values(
        "absolute_error",
        ascending=False,
    ).reset_index(drop=True)

    return results_df, best_predictions, {
        "best_model_name": best_model,
        "best_pipeline": fitted[best_model],
    }


def run_year_based(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    train_df = df[df["year"] <= TRAIN_END_YEAR].copy()
    test_df = df[df["year"].isin(TEST_YEARS)].copy()

    if train_df.empty or test_df.empty:
        raise ValueError("YÄ±l bazlÄ± train/test ayrÄ±mÄ± boÅŸ dÃ¶ndÃ¼.")

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_train = train_df[TARGET].copy()
    y_train_log = np.log1p(y_train)

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_test = test_df[TARGET].copy()

    models = get_models()
    preprocessor = build_preprocessor()

    results = []
    prediction_frames = {}
    fitted = {}

    for model_name, model in models.items():
        print(f"Year-based log-target model eÄŸitiliyor: {model_name}")

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model),
            ]
        )

        pipeline.fit(X_train, y_train_log)
        preds = predict_original_scale(pipeline, X_test)

        metrics = evaluate_predictions(y_test, preds)

        results.append({
            "evaluation": "year_based_2024_2025",
            "model": model_name,
            "train_rows": len(X_train),
            "test_rows": len(X_test),
            "test_years": ",".join(str(y) for y in TEST_YEARS),
            "test_MAE": metrics["MAE"],
            "test_RMSE": metrics["RMSE"],
            "test_R2": metrics["R2"],
        })

        pred_df = X_test[["city", "year", "crop"]].copy()
        pred_df["actual_yield_kg_per_da"] = y_test.values
        pred_df["predicted_yield_kg_per_da"] = preds
        pred_df["absolute_error"] = (
            pred_df["actual_yield_kg_per_da"]
            - pred_df["predicted_yield_kg_per_da"]
        ).abs()

        prediction_frames[model_name] = pred_df
        fitted[model_name] = pipeline

        print(
            f"{model_name} | "
            f"Year MAE: {metrics['MAE']:.2f} | "
            f"RMSE: {metrics['RMSE']:.2f} | "
            f"R2: {metrics['R2']:.3f}"
        )

    results_df = pd.DataFrame(results).sort_values("test_MAE").reset_index(drop=True)
    best_model = results_df.iloc[0]["model"]
    best_predictions = prediction_frames[best_model].sort_values(
        "absolute_error",
        ascending=False,
    ).reset_index(drop=True)

    return results_df, best_predictions, {
        "best_model_name": best_model,
        "best_pipeline": fitted[best_model],
    }


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    print("Log-transform hedef model denemesi")
    print("SatÄ±r:", len(df))
    print("Åehir:", df["city"].nunique())
    print("ÃœrÃ¼n:", df["crop"].nunique())
    print("YÄ±l:", df["year"].min(), "-", df["year"].max())
    print()

    random_results, random_predictions, random_best = run_random_split(df)
    year_results, year_predictions, year_best = run_year_based(df)

    random_results.to_csv(
        OUT_RANDOM_RESULTS,
        index=False,
        encoding="utf-8-sig",
    )

    year_results.to_csv(
        OUT_YEAR_RESULTS,
        index=False,
        encoding="utf-8-sig",
    )

    random_predictions.to_csv(
        OUT_RANDOM_PREDICTIONS,
        index=False,
        encoding="utf-8-sig",
    )

    year_predictions.to_csv(
        OUT_YEAR_PREDICTIONS,
        index=False,
        encoding="utf-8-sig",
    )

    # Final seÃ§im: yÄ±l bazlÄ± MAE daha gerÃ§ekÃ§i olduÄŸu iÃ§in yÄ±l bazlÄ± en iyiyi kaydediyoruz.
    joblib.dump(year_best["best_pipeline"], OUT_MODEL)

    info = {
        "experiment": "log1p target transformation",
        "target_original": TARGET,
        "target_training": "log1p(target_yield_kg_per_da)",
        "prediction_back_transform": "expm1(prediction)",
        "main_metric": "MAE",
        "random_split_results": random_results.to_dict(orient="records"),
        "year_based_results": year_results.to_dict(orient="records"),
        "selected_model": year_best["best_model_name"],
        "selection_reason": (
            "YÄ±l bazlÄ± 2024-2025 test MAE deÄŸeri daha gerÃ§ekÃ§i deÄŸerlendirme "
            "olarak kabul edilmiÅŸtir. Bu nedenle yÄ±l bazlÄ± en iyi log-target model kaydedilmiÅŸtir."
        ),
        "baseline_reference": {
            "non_log_random_best_MAE_approx": 119.58,
            "non_log_year_based_best_MAE_approx": 168.54,
        },
    }

    OUT_INFO.write_text(
        json.dumps(info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\nRandom split log-target sonuÃ§larÄ±:")
    print(random_results)

    print("\nYear-based log-target sonuÃ§larÄ±:")
    print(year_results)

    print("\nKaydedilen log-target model:")
    print(OUT_MODEL)

    print("\nBilgi dosyasÄ±:")
    print(OUT_INFO)

    print("\nKarÅŸÄ±laÅŸtÄ±rma notu:")
    print("Non-log yÄ±l bazlÄ± ExtraTrees MAE yaklaÅŸÄ±k: 168.54")
    print("Log-target yÄ±l bazlÄ± en iyi MAE:", round(year_results.iloc[0]["test_MAE"], 2))


if __name__ == "__main__":
    main()



