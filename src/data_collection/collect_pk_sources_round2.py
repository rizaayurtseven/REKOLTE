from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, write_csv


OUTPUT_UPDATES = DATA_INTERIM / "p_k_updates_round2_v1.csv"


def main() -> None:
    updates = pd.DataFrame(
        [
            {
                "city": "Adana",
                "P": "33.16-42.19",
                "P_unit": "kg P2O5/da",
                "K": "308.63-369.46",
                "K_unit": "kg K2O/da",
                "P_K_value_type": "regional_land_use_average_range",
                "P_K_status": "usable_as_range",
                "P_K_source_name": "Ã‡ukurova bÃ¶lgesinde kuru tarÄ±mdan sulu tarÄ±ma geÃ§iÅŸ sonrasÄ± toprak Ã¶zellikleri Ã§alÄ±ÅŸmasÄ±",
                "P_K_source_url": "https://dergipark.org.tr/en/download/article-file/382131",
                "P_K_reference_note": "Ã‡ukurova kuru/sulu tarÄ±m topraklarÄ±. Adana iÃ§in bÃ¶lgesel Ã‡ukurova kaynaÄŸÄ± olarak aralÄ±k tutuldu.",
            },
            {
                "city": "Ankara",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "district_study_values_pending",
                "P_K_status": "source_found_values_pending",
                "P_K_source_name": "IÅŸÄ±n ve AydÄ±n, Ankara Ä°li KÄ±zÄ±lcahamam Ä°lÃ§esi Ã‡eltikÃ§i BÃ¶lgesi Ã§alÄ±ÅŸmasÄ±",
                "P_K_source_url": "https://dergipark.org.tr/en/pub/zm/article/622758",
                "P_K_reference_note": "Ã‡eltikÃ§i ovasÄ±nda P ve K analizleri yapÄ±lmÄ±ÅŸtÄ±r. SayÄ±sal ortalama tablo/PDF Ã¼zerinden ayrÄ±ca Ã§Ä±karÄ±lmalÄ±dÄ±r.",
            },
            {
                "city": "DiyarbakÄ±r",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "source_candidate_pending",
                "P_K_status": "missing_exact_P_K_source_candidate",
                "P_K_source_name": "DiyarbakÄ±r/Dicle HavzasÄ± veya KaracadaÄŸ tarÄ±m/mera toprak Ã¶zellikleri kaynak adaylarÄ±",
                "P_K_source_url": "",
                "P_K_reference_note": "DiyarbakÄ±r iÃ§in P/K sayÄ±sal ortalama gÃ¼venli ÅŸekilde Ã§Ä±karÄ±lmadÄ±. DeÄŸer uydurulmadÄ±.",
            },
            {
                "city": "EskiÅŸehir",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "classification_only_soil_group_study",
                "P_K_status": "classification_only_city_soil_group",
                "P_K_source_name": "EskiÅŸehir Ä°li Kahverengi ve Kahverengi Orman BÃ¼yÃ¼k Toprak Grubu tarÄ±m arazileri Ã§alÄ±ÅŸmasÄ±",
                "P_K_source_url": "https://dergipark.org.tr/tr/pub/ijaws/article/982684",
                "P_K_reference_note": "Kaynak P yeterli, K fazla ÅŸeklinde sÄ±nÄ±fsal bilgi verir. SayÄ±sal P/K ortalamasÄ± uydurulmadÄ±.",
            },
            {
                "city": "Malatya",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "classification_only_crop_area_study",
                "P_K_status": "classification_only_crop_area",
                "P_K_source_name": "AkÄ±n, Malatya Ä°li KayÄ±sÄ± BahÃ§elerinin Verimlilik DurumlarÄ±nÄ±n Belirlenmesi",
                "P_K_source_url": "https://dergipark.org.tr/tr/pub/bursauludagziraat/article/986678",
                "P_K_reference_note": "KayÄ±sÄ± bahÃ§esi topraklarÄ±nda P ve K sÄ±nÄ±fsal oranlarla raporlanmÄ±ÅŸtÄ±r. SayÄ±sal P/K ortalamasÄ± uydurulmadÄ±.",
            },
            {
                "city": "Ä°zmir",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "classification_only_crop_area_study",
                "P_K_status": "classification_only_crop_area",
                "P_K_source_name": "Ä°zmir KemalpaÅŸa Ä°lÃ§esi kiraz bahÃ§elerinin verimlilik durumu",
                "P_K_source_url": "https://dergipark.org.tr/tr/pub/derim/article/62636",
                "P_K_reference_note": "Kiraz bahÃ§eleri iÃ§in P/K yeterlilik bilgisi sÄ±nÄ±fsal verilmiÅŸtir. SayÄ±sal P/K ortalamasÄ± uydurulmadÄ±.",
            },
            {
                "city": "TekirdaÄŸ",
                "P": "18.1",
                "P_unit": "ppm",
                "K": "192.5",
                "K_unit": "ppm",
                "P_K_value_type": "district_average",
                "P_K_status": "usable_with_district_level_note",
                "P_K_source_name": "TekirdaÄŸ ili Malkara ve SÃ¼leymanpaÅŸa ilÃ§elerindeki bazÄ± tarÄ±m arazilerinin toprak Ã¶zellikleri Ã§alÄ±ÅŸmasÄ±",
                "P_K_source_url": "https://acikerisim.nku.edu.tr/items/b3d89008-38ac-4a7d-b414-9e55e49b7bd8",
                "P_K_reference_note": "Malkara ve SÃ¼leymanpaÅŸa ilÃ§eleri. Ortalama P=18.1 ppm, K=192.5 ppm; ilÃ§e dÃ¼zeyi kaynak olarak kullanÄ±lmalÄ±dÄ±r.",
            },
        ]
    )
    write_csv(updates, OUTPUT_UPDATES)
    print_dataset_report("P/K round2 update dosyasi", updates, output_paths=[OUTPUT_UPDATES])


if __name__ == "__main__":
    main()



