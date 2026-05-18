from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]

REPORTS_DIR = ROOT / "reports"
MODEL_REPORTS_DIR = REPORTS_DIR / "model_reports"
FIGURES_DIR = REPORTS_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# GÄ°RÄ°Å DOSYALARI
# -----------------------------
YEAR_RESULTS_PATH = MODEL_REPORTS_DIR / "year_based_model_results_v1.csv"
FEATURE_IMPORTANCE_PATH = MODEL_REPORTS_DIR / "feature_importance_grouped_v1.csv"

# -----------------------------
# Ã‡IKIÅ DOSYALARI
# -----------------------------
OUT_FIG_1 = FIGURES_DIR / "03_year_based_model_mae_comparison.png"
OUT_FIG_2 = FIGURES_DIR / "11_feature_importance_grouped.png"


def make_year_based_mae_chart():
    """
    Åekil 1:
    Zaman bazlÄ± test senaryosunda model MAE karÅŸÄ±laÅŸtÄ±rmasÄ±
    - Dikey yerine yatay bar chart
    - Model isimleri dÃ¼z okunur
    - 'Model' eksen etiketi kaldÄ±rÄ±lÄ±r
    """
    df = pd.read_csv(YEAR_RESULTS_PATH)

    # sadece gerekli kolonlar
    df = df[["model", "test_MAE"]].copy()
    df = df.sort_values("test_MAE", ascending=True)

    plt.figure(figsize=(10, 6))
    plt.barh(df["model"], df["test_MAE"])

    # deÄŸerleri barlarÄ±n sonuna yaz
    for i, value in enumerate(df["test_MAE"]):
        plt.text(value + 1.5, i, f"{value:.2f}", va="center")

    plt.title("YÄ±l BazlÄ± Test - Model MAE KarÅŸÄ±laÅŸtÄ±rmasÄ±")
    plt.xlabel("Test MAE (kg/da)")
    plt.ylabel("")  # Model yazÄ±sÄ±nÄ± kaldÄ±rÄ±yoruz
    plt.tight_layout()
    plt.savefig(OUT_FIG_1, dpi=300, bbox_inches="tight")
    plt.close()

    print("Åekil 1 oluÅŸturuldu:", OUT_FIG_1)


def make_grouped_feature_importance_chart():
    """
    Åekil 2:
    GruplanmÄ±ÅŸ feature importance grafiÄŸi
    - crop Ã§ok baskÄ±n olduÄŸu iÃ§in broken axis kullanÄ±lÄ±r
    - bÃ¶ylece hem crop gÃ¶rÃ¼nÃ¼r hem kÃ¼Ã§Ã¼k Ã¶nem skorlarÄ± okunur
    """
    df = pd.read_csv(FEATURE_IMPORTANCE_PATH)

    # kolon isimlerini gÃ¼venli hale getir
    # beklenen kolonlar: feature_group, total_importance
    df = df[["feature_group", "total_importance"]].copy()
    df = df.sort_values("total_importance", ascending=False).reset_index(drop=True)

    labels = df["feature_group"]
    values = df["total_importance"]

    # broken axis iÃ§in 2 satÄ±rlÄ± eksen
    fig, (ax_top, ax_bottom) = plt.subplots(
        2, 1,
        figsize=(12, 8),
        sharex=True,
        gridspec_kw={"height_ratios": [2, 3]}
    )

    # aynÄ± barlar iki eksende de Ã§izilir
    ax_top.bar(labels, values)
    ax_bottom.bar(labels, values)

    # Ã¼st eksen: sadece crop kÄ±smÄ±nÄ± gÃ¶sterecek
    ax_top.set_ylim(0.85, 0.95)

    # alt eksen: kÃ¼Ã§Ã¼k Ã¶nem skorlarÄ±nÄ± daha net gÃ¶sterecek
    ax_bottom.set_ylim(0.00, 0.035)

    # baÅŸlÄ±k ve etiketler
    ax_top.set_title("GruplanmÄ±ÅŸ Feature Importance - Final ExtraTrees Modeli", fontsize=14)
    ax_bottom.set_ylabel("Toplam Ã–nem Skoru")
    ax_bottom.set_xlabel("Ã–zellik Grubu")

    # x etiketlerini biraz eÄŸik bÄ±rakabiliriz ama Ã§ok daha okunur olacak
    ax_bottom.tick_params(axis="x", rotation=45)

    # Ã¼st eksende x etiketlerini gizle
    ax_top.tick_params(axis="x", which="both", bottom=False, labelbottom=False)

    # iki eksen arasÄ±ndaki Ã§izgileri gizle
    ax_top.spines["bottom"].set_visible(False)
    ax_bottom.spines["top"].set_visible(False)

    # kÄ±rÄ±k eksen iÅŸaretleri
    d = 0.008
    kwargs = dict(transform=ax_top.transAxes, color="k", clip_on=False)
    ax_top.plot((-d, +d), (-d, +d), **kwargs)
    ax_top.plot((1 - d, 1 + d), (-d, +d), **kwargs)

    kwargs.update(transform=ax_bottom.transAxes)
    ax_bottom.plot((-d, +d), (1 - d, 1 + d), **kwargs)
    ax_bottom.plot((1 - d, 1 + d), (1 - d, 1 + d), **kwargs)

    # deÄŸerleri yaz
    # top axis -> crop iÃ§in
    for i, value in enumerate(values):
        if value >= 0.85:
            ax_top.text(i, value + 0.002, f"{value:.3f}", ha="center", va="bottom", fontsize=9)
        else:
            ax_bottom.text(i, value + 0.0007, f"{value:.3f}", ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    plt.savefig(OUT_FIG_2, dpi=300, bbox_inches="tight")
    plt.close()

    print("Åekil 2 oluÅŸturuldu:", OUT_FIG_2)


def main():
    if not YEAR_RESULTS_PATH.exists():
        raise FileNotFoundError(f"Dosya bulunamadÄ±: {YEAR_RESULTS_PATH}")

    if not FEATURE_IMPORTANCE_PATH.exists():
        raise FileNotFoundError(f"Dosya bulunamadÄ±: {FEATURE_IMPORTANCE_PATH}")

    make_year_based_mae_chart()
    make_grouped_feature_importance_chart()

    print("\nTÃ¼m gÃ¶rseller yeniden oluÅŸturuldu.")


if __name__ == "__main__":
    main()

