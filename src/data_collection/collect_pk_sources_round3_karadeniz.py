from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, write_csv


OUTPUT_UPDATES = DATA_INTERIM / "p_k_updates_round3_karadeniz_v1.csv"


def main() -> None:
    rows = []
    for city in ["Rize", "Samsun", "Trabzon"]:
        rows.append(
            {
                "city": city,
                "P": "",
                "P_unit": "regional_distribution kg P2O5/da",
                "K": "",
                "K_unit": "regional_distribution mg/kg",
                "P_K_value_type": "regional_distribution_only",
                "P_K_status": "regional_distribution_only",
                "P_K_source_name": "TÃ¼rkiye TarÄ±m TopraklarÄ± Veri TabanÄ± / Ã–zyazÄ±cÄ± ve ark. (2013), Orta ve DoÄŸu Karadeniz BÃ¶lgesi",
                "P_K_source_url": "uploaded: Toprak Veri TabanÄ±.pdf",
                "P_K_reference_note": "Kaynak Orta ve DoÄŸu Karadeniz BÃ¶lgesi iÃ§in alÄ±nabilir fosfor ve potasyum sÄ±nÄ±f daÄŸÄ±lÄ±mlarÄ± vermektedir. Åehir bazlÄ± ortalama verilmediÄŸi iÃ§in P/K sayÄ±sal deÄŸer atanmadÄ±.",
            }
        )

    updates = pd.DataFrame(rows)
    write_csv(updates, OUTPUT_UPDATES)
    print_dataset_report("P/K round3 Karadeniz update dosyasi", updates, output_paths=[OUTPUT_UPDATES])


if __name__ == "__main__":
    main()



