from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import joblib


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = ROOT / "models" / "final_yield_model_v1.joblib"
OUT_DETAILED = ROOT / "reports" / "model_reports" / "feature_importance_detailed_v1.csv"
OUT_GROUPED = ROOT / "reports" / "model_reports" / "feature_importance_grouped_v1.csv"
OUT_FIGURE = ROOT / "reports" / "figures" / "11_feature_importance_grouped.png"


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model dosyasÄ± bulunamadÄ±: {MODEL_PATH}\n"
            "Ã–nce python src/modeling/train_final_model.py Ã§alÄ±ÅŸtÄ±r."
        )

    return joblib.load(MODEL_PATH)


def clean_feature_name(feature_name: str) -> str:
    """
    Pipeline feature isimlerini daha okunabilir hale getirir.
    Ã–rnek:
    num__rainfall_total -> rainfall_total
    cat__city_Konya -> city=Konya
    cat__crop_MÄ±sÄ±r -> crop=MÄ±sÄ±r
    """

    if feature_name.startswith("num__"):
        return feature_name.replace("num__", "")

    if feature_name.startswith("cat__city_"):
        return "city=" + feature_name.replace("cat__city_", "")

    if feature_name.startswith("cat__crop_"):
        return "crop=" + feature_name.replace("cat__crop_", "")

    return feature_name


def get_feature_group(clean_name: str) -> str:
    """
    One-hot feature'larÄ± ana gruplara toplar.
    """

    if clean_name.startswith("city="):
        return "city"

    if clean_name.startswith("crop="):
        return "crop"

    return clean_name


def main():
    model_pipeline = load_model()

    preprocessor = model_pipeline.named_steps["preprocessor"]
    model = model_pipeline.named_steps["model"]

    if not hasattr(model, "feature_importances_"):
        raise ValueError(
            "Bu model feature_importances_ desteklemiyor. "
            "ExtraTrees/RandomForest gibi aÄŸaÃ§ tabanlÄ± model gerekli."
        )

    raw_feature_names = preprocessor.get_feature_names_out()
    importances = model.feature_importances_

    detailed = pd.DataFrame({
        "raw_feature": raw_feature_names,
        "feature": [clean_feature_name(f) for f in raw_feature_names],
        "importance": importances,
    })

    detailed["feature_group"] = detailed["feature"].apply(get_feature_group)

    detailed = detailed.sort_values(
        "importance",
        ascending=False
    ).reset_index(drop=True)

    grouped = (
        detailed
        .groupby("feature_group", as_index=False)
        .agg(
            total_importance=("importance", "sum"),
            feature_count=("importance", "size")
        )
        .sort_values("total_importance", ascending=False)
        .reset_index(drop=True)
    )

    OUT_DETAILED.parent.mkdir(parents=True, exist_ok=True)
    OUT_FIGURE.parent.mkdir(parents=True, exist_ok=True)

    detailed.to_csv(OUT_DETAILED, index=False, encoding="utf-8-sig")
    grouped.to_csv(OUT_GROUPED, index=False, encoding="utf-8-sig")

    top_grouped = grouped.head(15)

    plt.figure(figsize=(12, 6))
    plt.bar(top_grouped["feature_group"], top_grouped["total_importance"])
    plt.title("GruplanmÄ±ÅŸ Feature Importance - Final ExtraTrees Modeli")
    plt.xlabel("Ã–zellik Grubu")
    plt.ylabel("Toplam Ã–nem Skoru")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(OUT_FIGURE, dpi=300)
    plt.close()

    print("Feature importance analizi tamamlandÄ±.")
    print("DetaylÄ± Ã§Ä±ktÄ±:", OUT_DETAILED)
    print("GruplanmÄ±ÅŸ Ã§Ä±ktÄ±:", OUT_GROUPED)
    print("Grafik:", OUT_FIGURE)

    print("\nEn Ã¶nemli 20 detay Ã¶zellik:")
    print(detailed.head(20).to_string(index=False))

    print("\nGruplanmÄ±ÅŸ Ã¶nem sÄ±ralamasÄ±:")
    print(grouped.to_string(index=False))


if __name__ == "__main__":
    main()


