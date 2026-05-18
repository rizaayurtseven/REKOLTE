# Data Quality Summary

## Final Kalite Kontrolü

Final veri seti:

```text
data/processed/final_agriculture_dataset_v3_complete.csv
```

PowerShell `Import-Csv` ile alınan özet:

```text
Satır sayısı: 2018
Şehir sayısı: 19
Ürün sayısı: 11
Yıl aralığı: 2014-2025
temperature_avg eksik: 0
humidity_avg eksik: 0
rainfall_total eksik: 0
N eksik: 0
pH eksik: 0
target_yield_kg_per_da eksik: 0
missing_local_P_K_source: olmamalı
```

`missing_local_P_K_source` statüsü final dosyada bulunmamaktadır.

## P_K_status Dağılımı

```text
usable_as_range: 353
usable_with_district_level_note: 240
usable: 237
classification_only_crop_area: 217
regional_distribution_only: 165
source_found_values_pending: 132
classification_only_city_soil_group: 129
classification_only_city_study: 127
missing_exact_P_K_source_candidate: 113
usable_as_range_with_unit_check: 113
classification_only_district_crop_area: 108
classification_only_district_soil_mapping: 84
```

## P/K Kalite Notu

P/K kolonları tüm şehirlerde sayısal değildir. Bazı şehirlerde değerler sayı veya aralık olarak, bazı şehirlerde sınıfsal kaynak, bazı şehirlerde bölgesel dağılım olarak tutulur.

Bu nedenle modelleme sırasında şu kolonlar birlikte değerlendirilmelidir:

```text
P
P_unit
K
K_unit
P_K_status
P_K_value_type
P_K_reference_note
```

Sayısal olmayan P/K kayıtları doğrudan sürekli değişken gibi modele verilmemelidir.

## Doğrulama Notu

Bu düzenleme sırasında mevcut terminalde `python` ve `py` komutları bulunamadığı için pipeline scriptleri Python ile çalıştırılarak doğrulanmadı. Mevcut final CSV dosyası PowerShell `Import-Csv` ile okunarak yukarıdaki kalite özeti doğrulandı. Kullanıcı kendi VS Code ortamında `src/13_create_final_dataset.py` çalıştırınca aynı kalite kontrol çıktısını terminalde görebilir.
