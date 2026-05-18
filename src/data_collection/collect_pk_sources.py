from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, print_dataset_report, write_csv


OUTPUT_CANDIDATES = DATA_INTERIM / "p_k_source_candidates_v2.csv"
OUTPUT_UPDATES = DATA_INTERIM / "p_k_updates_round1_v2.csv"


def main() -> None:
    candidates = pd.DataFrame(
        [
            {
                "city": "Bursa",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "value_type": "city_study_pending_extraction",
                "source_name": "BaÅŸar (2001), Bursa Ä°li TopraklarÄ±nÄ±n Verimlilik DurumlarÄ±nÄ±n Toprak Analizleri ile Ä°ncelenmesi",
                "source_quality": "high",
                "soil_data_level": "city_study",
                "sample_info": "1018 toprak Ã¶rneÄŸi",
                "status": "source_found_values_pending",
                "note": "Bursa ili iÃ§in gÃ¼Ã§lÃ¼ kaynak. SayÄ±sal P/K ortalamasÄ± Ã§Ä±karÄ±lmadÄ±ÄŸÄ± iÃ§in ayrÄ± update dosyasÄ±nda sÄ±nÄ±fsal olarak tutulur.",
            },
            {
                "city": "Mersin",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "value_type": "district_crop_area_pending_extraction",
                "source_name": "Mersin ili Tarsus ilÃ§esi portakal bahÃ§elerinin yaprak ve toprak Ã¶rnekleri ile beslenme durumunun belirlenmesi",
                "source_quality": "medium_high",
                "soil_data_level": "district_crop_area_study",
                "sample_info": "15 bahÃ§e, 0-30 ve 30-60 cm derinlikten 30 toprak Ã¶rneÄŸi",
                "status": "source_found_values_pending",
                "note": "Mersin/Tarsus portakal bahÃ§eleri dÃ¼zeyindedir. Åehir geneli deÄŸildir.",
            },
            {
                "city": "Antalya",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "value_type": "greenhouse_crop_area_pending_extraction",
                "source_name": "Antalya ili Kepez ilÃ§esinde karanfil yetiÅŸtirilen sera topraklarÄ±nÄ±n beslenme durumlarÄ±",
                "source_quality": "medium",
                "soil_data_level": "greenhouse_crop_area_study",
                "sample_info": "Sera toprak Ã¶rnekleri; P ve K analizleri mevcut",
                "status": "source_found_values_pending",
                "note": "Antalya iÃ§in kullanÄ±lÄ±rken sera/karanfil alanÄ± olduÄŸu aÃ§Ä±kÃ§a belirtilmelidir.",
            },
            {
                "city": "AydÄ±n",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "value_type": "district_alluvial_soil_pending_extraction",
                "source_name": "AydÄ±n Efeler Ä°lÃ§esindeki AlÃ¼viyal TopraklarÄ±n Verimlilik DurumlarÄ± ve HaritalanmasÄ±",
                "source_quality": "high",
                "soil_data_level": "district_soil_mapping_study",
                "sample_info": "Efeler ilÃ§esi alÃ¼viyal topraklarÄ±; verimlilik haritalama Ã§alÄ±ÅŸmasÄ±",
                "status": "source_found_values_pending",
                "note": "GÃ¼ncel ve gÃ¼Ã§lÃ¼ kaynak. SayÄ±sal ortalama Ã§Ä±karÄ±lmadÄ±ÄŸÄ± iÃ§in sÄ±nÄ±fsal not tutulur.",
            },
        ]
    )

    updates = pd.DataFrame(
        [
            {
                "city": "Bursa",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "classification_percentage",
                "P_K_status": "classification_only_city_study",
                "P_K_source_name": "BaÅŸar (2001), Bursa Ä°li TopraklarÄ±nÄ±n Verimlilik DurumlarÄ±nÄ±n Toprak Analizleri ile Ä°ncelenmesi",
                "P_K_source_url": "https://acikerisim.uludag.edu.tr/bitstreams/06d9f5d0-26d0-4ac7-a731-9de9d8bbd940/download",
                "P_K_reference_note": "Bursa ili genelinden 1018 toprak Ã¶rneÄŸi. Kaynakta alÄ±nabilir P ve alÄ±nabilir K sÄ±nÄ±fsal oranlarla raporlanmÄ±ÅŸtÄ±r. SayÄ±sal ortalama uydurulmadÄ±.",
            },
            {
                "city": "Mersin",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "classification_percentage",
                "P_K_status": "classification_only_district_crop_area",
                "P_K_source_name": "Mersin ili Tarsus ilÃ§esi portakal bahÃ§elerinin yaprak ve toprak Ã¶rnekleri ile beslenme durumunun belirlenmesi",
                "P_K_source_url": "https://dergipark.org.tr/en/download/article-file/2921540",
                "P_K_reference_note": "Tarsus ilÃ§esinde portakal bahÃ§esi dÃ¼zeyinde sÄ±nÄ±fsal P/K yeterlilik bilgisi vardÄ±r. SayÄ±sal ortalama uydurulmadÄ±.",
            },
            {
                "city": "Antalya",
                "P": "",
                "P_unit": "",
                "K": "170-1100",
                "K_unit": "mg/kg_or_ppm_check_required",
                "P_K_value_type": "greenhouse_crop_area_range",
                "P_K_status": "usable_as_range_with_unit_check",
                "P_K_source_name": "Antalya Ä°li Kepez Ä°lÃ§esinde Karanfil YetiÅŸtirilen Sera TopraklarÄ±nÄ±n BazÄ± Verimlilik DurumlarÄ±nÄ±n Belirlenmesi",
                "P_K_source_url": "https://zfdergi.ege.edu.tr/edergiziraat/2016_cilt53/s4/03.pdf",
                "P_K_reference_note": "Kepez/Antalya karanfil sera topraklarÄ±. K iÃ§erikleri 170-1100 aralÄ±ÄŸÄ±nda tutuldu; birim PDF tablosundan doÄŸrulanmalÄ±dÄ±r. P boÅŸ bÄ±rakÄ±ldÄ±.",
            },
            {
                "city": "AydÄ±n",
                "P": "",
                "P_unit": "",
                "K": "",
                "K_unit": "",
                "P_K_value_type": "soil_mapping_classification",
                "P_K_status": "classification_only_district_soil_mapping",
                "P_K_source_name": "AtatanÄ±r ve Alp (2025), AydÄ±n Efeler Ä°lÃ§esindeki AlÃ¼viyal TopraklarÄ±n Verimlilik DurumlarÄ± ve HaritalanmasÄ±",
                "P_K_source_url": "https://dergipark.org.tr/tr/download/article-file/4681515",
                "P_K_reference_note": "AydÄ±n/Efeler alÃ¼viyal topraklarÄ±. Fosforun fazla olduÄŸu sÄ±nÄ±fsal olarak belirtilir; sayÄ±sal P/K ortalamasÄ± uydurulmadÄ±.",
            },
        ]
    )

    write_csv(candidates, OUTPUT_CANDIDATES)
    write_csv(updates, OUTPUT_UPDATES)
    print_dataset_report("P/K round1 update dosyalari", updates, output_paths=[OUTPUT_CANDIDATES, OUTPUT_UPDATES])


if __name__ == "__main__":
    main()



