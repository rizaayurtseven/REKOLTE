from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]

REPORTS_DIR = ROOT / "reports"
MODEL_REPORTS_DIR = REPORTS_DIR / "model_reports"
TABLES_DIR = REPORTS_DIR / "tables"
FIGURES_DIR = REPORTS_DIR / "figures"
DATA_DIR = ROOT / "data" / "processed"

BASELINE_RESULTS = MODEL_REPORTS_DIR / "baseline_model_results_mae_no_zero_v1.csv"
BASELINE_PREDICTIONS = MODEL_REPORTS_DIR / "baseline_best_model_predictions_no_zero_v1.csv"

YEAR_RESULTS = MODEL_REPORTS_DIR / "year_based_model_results_v1.csv"
YEAR_PREDICTIONS = MODEL_REPORTS_DIR / "year_based_best_model_predictions_v1.csv"

ML_DATA = DATA_DIR / "ml_yield_dataset_no_zero_yield_v1.csv"


def ensure_dirs():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)


def save_bar_chart(df, x_col, y_col, title, xlabel, ylabel, output_path, rotate=True):
    plt.figure(figsize=(12, 6))
    plt.bar(df[x_col].astype(str), df[y_col])
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)

    if rotate:
        plt.xticks(rotation=45, ha="right")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def plot_model_mae_comparison():
    if not BASELINE_RESULTS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {BASELINE_RESULTS}")
        return

    df = pd.read_csv(BASELINE_RESULTS)
    df = df.sort_values("cv_MAE_mean")

    save_bar_chart(
        df=df,
        x_col="model",
        y_col="cv_MAE_mean",
        title="Model KarÅŸÄ±laÅŸtÄ±rmasÄ± - 5-Fold CV MAE",
        xlabel="Model",
        ylabel="CV MAE (kg/da)",
        output_path=FIGURES_DIR / "01_model_cv_mae_comparison.png",
    )


def plot_model_r2_comparison():
    if not BASELINE_RESULTS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {BASELINE_RESULTS}")
        return

    df = pd.read_csv(BASELINE_RESULTS)
    df = df.sort_values("cv_R2_mean", ascending=False)

    save_bar_chart(
        df=df,
        x_col="model",
        y_col="cv_R2_mean",
        title="Model KarÅŸÄ±laÅŸtÄ±rmasÄ± - 5-Fold CV RÂ²",
        xlabel="Model",
        ylabel="CV RÂ²",
        output_path=FIGURES_DIR / "02_model_cv_r2_comparison.png",
    )


def plot_year_based_mae_comparison():
    if not YEAR_RESULTS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {YEAR_RESULTS}")
        return

    df = pd.read_csv(YEAR_RESULTS)
    df = df.sort_values("test_MAE")

    save_bar_chart(
        df=df,
        x_col="model",
        y_col="test_MAE",
        title="YÄ±l BazlÄ± Test - Model MAE KarÅŸÄ±laÅŸtÄ±rmasÄ±",
        xlabel="Model",
        ylabel="Test MAE (kg/da)",
        output_path=FIGURES_DIR / "03_year_based_model_mae_comparison.png",
    )


def plot_error_by_crop():
    if not YEAR_PREDICTIONS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {YEAR_PREDICTIONS}")
        return

    df = pd.read_csv(YEAR_PREDICTIONS)

    crop_error = (
        df.groupby("crop")
        .agg(MAE=("absolute_error", "mean"), sample_count=("absolute_error", "size"))
        .reset_index()
        .sort_values("MAE", ascending=False)
    )

    save_bar_chart(
        df=crop_error,
        x_col="crop",
        y_col="MAE",
        title="ÃœrÃ¼n BazlÄ± MAE - YÄ±l BazlÄ± Test",
        xlabel="ÃœrÃ¼n",
        ylabel="MAE (kg/da)",
        output_path=FIGURES_DIR / "04_error_by_crop_year_test.png",
    )

    crop_error.to_csv(
        TABLES_DIR / "figure_data_error_by_crop_year_test.csv",
        index=False,
        encoding="utf-8-sig",
    )


def plot_error_by_city():
    if not YEAR_PREDICTIONS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {YEAR_PREDICTIONS}")
        return

    df = pd.read_csv(YEAR_PREDICTIONS)

    city_error = (
        df.groupby("city")
        .agg(MAE=("absolute_error", "mean"), sample_count=("absolute_error", "size"))
        .reset_index()
        .sort_values("MAE", ascending=False)
    )

    save_bar_chart(
        df=city_error,
        x_col="city",
        y_col="MAE",
        title="Åehir BazlÄ± MAE - YÄ±l BazlÄ± Test",
        xlabel="Åehir",
        ylabel="MAE (kg/da)",
        output_path=FIGURES_DIR / "05_error_by_city_year_test.png",
    )

    city_error.to_csv(
        TABLES_DIR / "figure_data_error_by_city_year_test.csv",
        index=False,
        encoding="utf-8-sig",
    )


def plot_error_by_year():
    if not YEAR_PREDICTIONS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {YEAR_PREDICTIONS}")
        return

    df = pd.read_csv(YEAR_PREDICTIONS)

    year_error = (
        df.groupby("year")
        .agg(MAE=("absolute_error", "mean"), sample_count=("absolute_error", "size"))
        .reset_index()
        .sort_values("year")
    )

    plt.figure(figsize=(8, 5))
    plt.plot(year_error["year"], year_error["MAE"], marker="o")
    plt.title("YÄ±l BazlÄ± MAE - 2024/2025 Test")
    plt.xlabel("YÄ±l")
    plt.ylabel("MAE (kg/da)")
    plt.xticks(year_error["year"])
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "06_error_by_year.png", dpi=300)
    plt.close()

    year_error.to_csv(
        TABLES_DIR / "figure_data_error_by_year.csv",
        index=False,
        encoding="utf-8-sig",
    )


def plot_actual_vs_predicted():
    if not YEAR_PREDICTIONS.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {YEAR_PREDICTIONS}")
        return

    df = pd.read_csv(YEAR_PREDICTIONS)

    actual = df["actual_yield_kg_per_da"]
    predicted = df["predicted_yield_kg_per_da"]

    min_val = min(actual.min(), predicted.min())
    max_val = max(actual.max(), predicted.max())

    plt.figure(figsize=(7, 7))
    plt.scatter(actual, predicted, alpha=0.7)
    plt.plot([min_val, max_val], [min_val, max_val], linestyle="--")
    plt.title("GerÃ§ek vs Tahmin Edilen Verim - YÄ±l BazlÄ± Test")
    plt.xlabel("GerÃ§ek Verim (kg/da)")
    plt.ylabel("Tahmin Edilen Verim (kg/da)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "07_actual_vs_predicted_year_test.png", dpi=300)
    plt.close()


def plot_average_yield_by_crop():
    if not ML_DATA.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {ML_DATA}")
        return

    df = pd.read_csv(ML_DATA)

    crop_yield = (
        df.groupby("crop")
        .agg(
            mean_yield=("target_yield_kg_per_da", "mean"),
            sample_count=("target_yield_kg_per_da", "size"),
        )
        .reset_index()
        .sort_values("mean_yield", ascending=False)
    )

    save_bar_chart(
        df=crop_yield,
        x_col="crop",
        y_col="mean_yield",
        title="ÃœrÃ¼n BazlÄ± Ortalama Verim",
        xlabel="ÃœrÃ¼n",
        ylabel="Ortalama Verim (kg/da)",
        output_path=FIGURES_DIR / "08_average_yield_by_crop.png",
    )

    crop_yield.to_csv(
        TABLES_DIR / "figure_data_average_yield_by_crop.csv",
        index=False,
        encoding="utf-8-sig",
    )


def plot_sugar_beet_by_city_year():
    if not ML_DATA.exists():
        print(f"[UYARI] Dosya bulunamadÄ±: {ML_DATA}")
        return

    df = pd.read_csv(ML_DATA)
    sugar = df[df["crop"] == "Åeker PancarÄ±"].copy()

    if sugar.empty:
        print("[UYARI] Åeker PancarÄ± verisi bulunamadÄ±.")
        return

    city_mean = (
        sugar.groupby("city")
        .agg(mean_yield=("target_yield_kg_per_da", "mean"))
        .reset_index()
        .sort_values("mean_yield", ascending=False)
    )

    save_bar_chart(
        df=city_mean,
        x_col="city",
        y_col="mean_yield",
        title="Åeker PancarÄ± - Åehir BazlÄ± Ortalama Verim",
        xlabel="Åehir",
        ylabel="Ortalama Verim (kg/da)",
        output_path=FIGURES_DIR / "09_sugar_beet_mean_yield_by_city.png",
    )

    yearly = (
        sugar.groupby("year")
        .agg(mean_yield=("target_yield_kg_per_da", "mean"))
        .reset_index()
        .sort_values("year")
    )

    plt.figure(figsize=(10, 5))
    plt.plot(yearly["year"], yearly["mean_yield"], marker="o")
    plt.title("Åeker PancarÄ± - YÄ±llara GÃ¶re Ortalama Verim")
    plt.xlabel("YÄ±l")
    plt.ylabel("Ortalama Verim (kg/da)")
    plt.xticks(yearly["year"], rotation=45)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "10_sugar_beet_mean_yield_by_year.png", dpi=300)
    plt.close()

    city_mean.to_csv(
        TABLES_DIR / "figure_data_sugar_beet_by_city.csv",
        index=False,
        encoding="utf-8-sig",
    )

    yearly.to_csv(
        TABLES_DIR / "figure_data_sugar_beet_by_year.csv",
        index=False,
        encoding="utf-8-sig",
    )


def main():
    ensure_dirs()

    plot_model_mae_comparison()
    plot_model_r2_comparison()
    plot_year_based_mae_comparison()
    plot_error_by_crop()
    plot_error_by_city()
    plot_error_by_year()
    plot_actual_vs_predicted()
    plot_average_yield_by_crop()
    plot_sugar_beet_by_city_year()

    print("GÃ¶rselleÅŸtirmeler oluÅŸturuldu.")
    print("KlasÃ¶r:", FIGURES_DIR)

    print("\nOluÅŸmasÄ± beklenen grafikler:")
    for path in sorted(FIGURES_DIR.glob("*.png")):
        print("-", path.name)


if __name__ == "__main__":
    main()

