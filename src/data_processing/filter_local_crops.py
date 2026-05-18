from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, read_csv, write_csv


INPUT_CLEAN = DATA_INTERIM / "tuik_yield_from_pivot_clean_v1.csv"
OUTPUT_LOCAL = DATA_INTERIM / "tuik_yield_local_crops_v1.csv"
OUTPUT_EXCLUDED = DATA_INTERIM / "tuik_yield_excluded_crops_v1.csv"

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


def main() -> None:
    df = read_csv(INPUT_CLEAN)
    local = df[df["crop_detail"].isin(LOCAL_CROPS)].copy()
    excluded = df[~df["crop_detail"].isin(LOCAL_CROPS)].copy()

    write_csv(local, OUTPUT_LOCAL)
    write_csv(excluded, OUTPUT_EXCLUDED)

    print_dataset_report(
        "Yerel urun filtreleme",
        local,
        input_paths=[INPUT_CLEAN],
        output_paths=[OUTPUT_LOCAL, OUTPUT_EXCLUDED],
    )
    print("Kullanilan yerel urunler:")
    for crop in sorted(local["crop_detail"].dropna().unique()):
        print(f"- {crop}")


if __name__ == "__main__":
    main()




