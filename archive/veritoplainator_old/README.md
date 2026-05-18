# Yapay Zeka Destekli Tarımsal Karar Destek Sistemi

Bu proje, Türkiye'ye özgü gerçek veri prensibiyle hazırlanmış tarımsal karar destek veri pipeline'ıdır. Sentetik veri, ürün bazlı ideal NPK tablosu veya uydurma değer kullanılmaz.

Final veri seti:

```text
data/processed/final_agriculture_dataset_v3_complete.csv
```

## Veri Kaynakları

- TÜİK pivot verim verisi
- ISRIC SoilGrids 250m v2.0
- Open-Meteo Historical Weather API
- Türkiye Tarım Toprakları Veri Tabanı / TAGEM / Özyazıcı ve ark. 2013
- Yerel DergiPark ve akademik P-K kaynakları

`Crop_recommendation.csv` final pipeline raw kaynağı değildir. Eski Kaggle/literatür denemesi olarak `archive/reference_old/` altında tutulur ve final veri üretiminde kullanılmaz.

`Toprak Veri Tabanı.pdf` bu repo kopyasında bulunmuyorsa pipeline durmaz. Kaynağı arşivlemek isteyen kullanıcı dosyayı `data/raw/` içine ekleyebilir; Karadeniz P/K statüsü sayısal değer üretmeden bölgesel dağılım notu olarak tutulmuştur.

## Bilimsel Uyarılar

- SoilGrids P/K sağlamaz.
- P/K değerleri yalnızca yerel kaynak varsa sayısal olarak yazılmıştır.
- Kaynak yoksa P/K uydurulmamıştır.
- Bazı şehirlerde P/K sınıfsal veya bölgesel dağılım olarak tutulmuştur.
- `P_K_status`, `P_K_value_type`, `P_K_reference_note` kolonları bu yüzden önemlidir.
- Modelleme aşamasında P/K kolonları tüm şehirlerde sayısal olmadığı için dikkatli kullanılmalıdır.
- Ana hedef değişken `target_yield_kg_per_da` olmalıdır.
- Model optimizasyonunda MAE öncelikli olacaktır, RMSE ikincil metrik olarak kalacaktır.

## Pipeline Sırası

```bash
python src/01_clean_tuik_pivot_yield.py
python src/02_filter_local_crops.py
python src/03_fetch_soilgrids_19_cities.py
python src/04_merge_yield_with_soil.py
python src/05_merge_initial_climate.py
python src/06_fill_missing_climate_openmeteo.py
python src/07_create_pk_updates_round1.py
python src/08_apply_pk_updates_round1.py
python src/09_create_pk_updates_round2.py
python src/10_apply_pk_updates_round2.py
python src/11_create_pk_updates_round3_karadeniz.py
python src/12_apply_pk_updates_round3.py
python src/13_create_final_dataset.py
```

Her script terminalden tek tek çalıştırılabilir. Scriptlerin en üstünde input/output path değişkenleri bulunur ve pathler `pathlib.Path` ile yönetilir.

## Klasör Yapısı

```text
data/raw/        Ham kaynak dosyaları
data/interim/    Ara pipeline çıktıları
data/processed/  Final veri seti
src/             Tekrar çalıştırılabilir pipeline scriptleri
reports/         Veri kaynakları ve kalite raporları
notebooks/       Opsiyonel EDA notebook alanı
archive/         Eski, deneysel veya pipeline dışı dosyalar
```

## Kurulum

```bash
pip install -r requirements.txt
```

Bu düzenleme sırasında mevcut terminalde `python` ve `py` komutları bulunamadığı için scriptler burada çalıştırılarak doğrulanmadı. Dosyalar VS Code veya Python kurulu başka bir terminalde çalıştırılmak üzere hazırlandı.

## Beklenen Final Özet

- 2018 satır
- 19 şehir
- 11 yerel ürün
- 2014-2025 yıl aralığı
- `temperature_avg` eksik: 0
- `humidity_avg` eksik: 0
- `rainfall_total` eksik: 0
- `N` eksik: 0
- `pH` eksik: 0
- `target_yield_kg_per_da` eksik: 0
- `missing_local_P_K_source` olmamalı
