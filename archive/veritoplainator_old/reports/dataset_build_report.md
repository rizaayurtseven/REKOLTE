# Dataset Build Report

## Amaç

Bu repo, Türkiye'ye özgü gerçek veri kaynaklarından tarımsal verim tahmini ve karar destek sistemi için tekrar çalıştırılabilir bir veri pipeline'ı üretir.

## Ana Adımlar

1. TÜİK pivot verim dosyası `|` ayracıyla okunur, şehir ve ürün adları temizlenir, uzun formata çevrilir.
2. Yerel ürün listesi filtrelenir.
3. SoilGrids 250m v2.0 üzerinden 19 şehir için 0-30 cm üst toprak değerleri üretilir.
4. Yerel P/K kaynakları ayrı statü kolonlarıyla tutulur.
5. TÜİK verim, toprak ve iklim verileri birleştirilir.
6. Eksik iklim değerleri Open-Meteo Historical Weather API ile `city` + `year` anahtarından tamamlanır.
7. P/K kaynak statüleri round1, round2 ve round3 olarak uygulanır.
8. Final veri seti `data/processed/final_agriculture_dataset_v3_complete.csv` olarak oluşturulur.

## Çalıştırma Notu

Bu düzenleme sırasında mevcut terminalde `python` ve `py` komutları bulunamadı. Bu nedenle scriptler burada çalıştırılarak doğrulanmadı. Kullanıcı kendi VS Code/Python ortamında pipeline sırasını çalıştırmalıdır.

## Final Dosya

```text
data/processed/final_agriculture_dataset_v3_complete.csv
```
