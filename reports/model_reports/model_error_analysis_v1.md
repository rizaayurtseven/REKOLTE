# Model Hata Analizi v1

Bu rapor, baseline aşamasında MAE önceliğiyle seçilen en iyi modelin test seti tahmin hatalarını özetler.

## Genel Hata Özeti

- Test örnek sayısı: **404**
- Genel MAE: **119.97 kg/da**
- Medyan mutlak hata: **36.04 kg/da**
- En yüksek mutlak hata: **3941.01 kg/da**

## En yüksek hataya sahip ürünler

| crop | sample_count | MAE | median_absolute_error | max_absolute_error | actual_yield_mean | predicted_yield_mean |
| --- | --- | --- | --- | --- | --- | --- |
| Şeker Pancarı | 31 | 743.06 | 453.27 | 3941.01 | 6268.77 | 6480.88 |
| Patates (Tatlı Patates Hariç) | 45 | 197.05 | 169.82 | 1007.99 | 2863.96 | 2922.09 |
| Mısır (Slaj) | 43 | 152.74 | 119.1 | 873.27 | 4746.81 | 4743.83 |
| Mısır | 46 | 56.13 | 40.05 | 206.52 | 790.76 | 801.31 |
| Durum Buğdayı | 33 | 45.66 | 32.86 | 151.59 | 297.0 | 325.43 |
| Arpa (Diğer) | 41 | 40.04 | 32.02 | 155.41 | 263.95 | 255.95 |
| Buğday, Durum Buğdayı Hariç | 41 | 35.02 | 28.56 | 102.54 | 297.34 | 306.04 |
| Mercimek, Kuru (Kırmızı) | 21 | 33.61 | 23.78 | 86.84 | 126.71 | 125.24 |
| Ayçiçeği Tohumu (Yağlık) | 39 | 28.0 | 17.53 | 92.04 | 273.15 | 278.02 |
| Mercimek, Kuru (Yeşil) | 23 | 25.2 | 13.42 | 142.95 | 126.87 | 115.62 |

## En yüksek hataya sahip şehirler

| city | sample_count | MAE | median_absolute_error | max_absolute_error | actual_yield_mean | predicted_yield_mean |
| --- | --- | --- | --- | --- | --- | --- |
| Adana | 23 | 407.7 | 52.08 | 3941.01 | 2092.43 | 2363.12 |
| Bursa | 30 | 224.47 | 34.24 | 2419.36 | 2497.17 | 2401.36 |
| Malatya | 19 | 182.7 | 36.0 | 832.99 | 1742.11 | 1868.09 |
| Trabzon | 12 | 157.37 | 130.44 | 369.74 | 1652.67 | 1613.83 |
| Diyarbakır | 21 | 156.53 | 43.28 | 1316.42 | 1199.05 | 1070.22 |
| Antalya | 15 | 125.89 | 103.9 | 360.28 | 2263.73 | 2287.41 |
| Ankara | 30 | 103.37 | 59.64 | 525.9 | 1677.17 | 1696.49 |
| Şanlıurfa | 25 | 102.5 | 27.18 | 915.79 | 999.44 | 1073.99 |
| Konya | 35 | 101.25 | 40.5 | 668.08 | 2146.2 | 2166.2 |
| Eskişehir | 21 | 90.1 | 29.83 | 707.5 | 1597.76 | 1660.12 |

## Yıl bazlı hata

| year | sample_count | MAE | median_absolute_error | max_absolute_error | actual_yield_mean | predicted_yield_mean |
| --- | --- | --- | --- | --- | --- | --- |
| 2017 | 32 | 175.7 | 30.6 | 2419.36 | 2004.59 | 1881.13 |
| 2019 | 35 | 171.78 | 26.89 | 3941.01 | 1698.06 | 1819.5 |
| 2016 | 41 | 169.25 | 24.05 | 1859.56 | 1510.83 | 1507.74 |
| 2025 | 41 | 164.81 | 40.46 | 2221.47 | 1627.2 | 1706.0 |
| 2021 | 32 | 159.25 | 61.32 | 730.79 | 1888.5 | 1981.73 |
| 2023 | 32 | 121.39 | 43.57 | 699.36 | 1769.34 | 1762.07 |
| 2014 | 33 | 113.41 | 44.79 | 832.99 | 1481.18 | 1554.43 |
| 2020 | 27 | 91.23 | 51.13 | 399.96 | 1769.3 | 1770.32 |
| 2018 | 29 | 70.79 | 26.52 | 668.08 | 1291.79 | 1344.0 |
| 2022 | 32 | 64.92 | 41.4 | 360.28 | 1052.22 | 1081.9 |
| 2015 | 40 | 55.56 | 26.17 | 337.34 | 1195.03 | 1180.97 |
| 2024 | 30 | 53.23 | 45.44 | 195.43 | 1108.53 | 1104.86 |

## En yüksek 20 tahmin hatası

| city | year | crop | actual_yield_kg_per_da | predicted_yield_kg_per_da | absolute_error |
| --- | --- | --- | --- | --- | --- |
| Adana | 2019 | Şeker Pancarı | 2088.0 | 6029.01 | 3941.01 |
| Bursa | 2017 | Şeker Pancarı | 10486.0 | 8066.64 | 2419.36 |
| Adana | 2025 | Şeker Pancarı | 3663.0 | 5884.47 | 2221.47 |
| Bursa | 2016 | Şeker Pancarı | 10005.0 | 8145.44 | 1859.56 |
| Adana | 2017 | Şeker Pancarı | 6527.0 | 5088.62 | 1438.38 |
| Diyarbakır | 2016 | Şeker Pancarı | 7355.0 | 6038.58 | 1316.42 |
| Aydın | 2016 | Patates (Tatlı Patates Hariç) | 2399.0 | 3406.99 | 1007.99 |
| Şanlıurfa | 2016 | Şeker Pancarı | 5674.0 | 6589.79 | 915.79 |
| Diyarbakır | 2025 | Mısır (Slaj) | 5145.0 | 4271.73 | 873.27 |
| Malatya | 2014 | Şeker Pancarı | 4523.0 | 5355.99 | 832.99 |
| Adana | 2021 | Şeker Pancarı | 4346.0 | 5076.79 | 730.79 |
| Malatya | 2025 | Patates (Tatlı Patates Hariç) | 2199.0 | 2925.54 | 726.54 |
| Eskişehir | 2021 | Şeker Pancarı | 5586.0 | 6293.5 | 707.5 |
| Malatya | 2023 | Şeker Pancarı | 4801.0 | 5500.36 | 699.36 |
| Konya | 2018 | Şeker Pancarı | 6944.0 | 7612.08 | 668.08 |
| Konya | 2023 | Şeker Pancarı | 8121.0 | 7469.46 | 651.54 |
| Bursa | 2021 | Şeker Pancarı | 8409.0 | 9049.51 | 640.51 |
| Şanlıurfa | 2023 | Patates (Tatlı Patates Hariç) | 2689.0 | 3290.27 | 601.27 |
| Ankara | 2025 | Şeker Pancarı | 5845.0 | 6370.9 | 525.9 |
| Bursa | 2014 | Şeker Pancarı | 7827.0 | 8280.27 | 453.27 |

## Not

Bu analiz rastgele train/test ayrımıyla oluşan test seti üzerindedir. Daha gerçekçi değerlendirme için sonraki aşamada yıl bazlı veya şehir bazlı ayrık test stratejileri uygulanmalıdır.