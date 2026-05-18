# Data Sources

## TÜİK Pivot Verim Verisi

Ham dosya:

```text
data/raw/pivot (1).csv
```

Bu dosya `|` ayracıyla okunur. Şehir adları temizlenir, ürün adları `metric_crop_raw` içinden korunarak çıkarılır ve uzun formata çevrilir.

## ISRIC SoilGrids 250m v2.0

Script:

```text
src/03_fetch_soilgrids_19_cities.py
```

SoilGrids değişkenleri:

```text
phh2o, nitrogen, soc, cec, clay, sand, silt
```

Derinlikler:

```text
0-5 cm, 5-15 cm, 15-30 cm
```

Bu katmanlar kalınlık ağırlıklı ortalanarak yaklaşık 0-30 cm üst toprak değeri üretir.

Önemli: SoilGrids P ve K sağlamaz. P/K hiçbir aşamada SoilGrids'ten üretilmez.

`soilgrids_raw_json/` final raw veri klasörüne alınmaz. Büyük ara çıktı olarak `archive/` veya `.gitignore` kapsamında tutulur. Reproducibility için `src/03_fetch_soilgrids_19_cities.py` yeterlidir.

## Open-Meteo Historical Weather API

Script:

```text
src/06_fill_missing_climate_openmeteo.py
```

Kullanılan yıllık özetler:

```text
temperature_avg
humidity_avg
rainfall_total
```

Merge anahtarı:

```text
city
year
```

`season` kullanılmaz.

## Yerel P/K Kaynakları

P/K değerleri yalnızca yerel akademik, TAGEM ilişkili veya kurumsal kaynaklardan gelmiştir. Kaynak yoksa değer uydurulmamıştır.

Örnek kaynak kümeleri:

```text
Türkiye Tarım Toprakları Veri Tabanı / TAGEM / Özyazıcı ve ark. 2013
Yerel DergiPark akademik P-K kaynakları
```

`Toprak Veri Tabanı.pdf` bu repo kopyasında bulunmuyorsa pipeline durmaz. Kullanıcı kaynak dosyayı arşivlemek isterse `data/raw/` içine ekleyebilir.

## Eski Referans Dosyası

`Crop_recommendation.csv` final pipeline raw dosyası değildir. Eski Kaggle/literatür denemesi olarak `archive/reference_old/` altında tutulur.
