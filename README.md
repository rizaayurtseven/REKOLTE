# REKOLTE

REKOLTE, Türkiye'ye özgü iklim, toprak ve TÜİK verim verileriyle ürün verimi tahmini ve ürün önerisi yapan makine öğrenmesi tabanlı tarımsal karar destek sistemidir.

## Proje Amacı

Bu projenin amacı, 19 şehirde 11 yerel ürün için geçmiş verim kayıtlarını, yıllık iklim özetlerini ve temel toprak özelliklerini birlikte kullanarak kg/dekar bazında verim tahmini üretmek ve şehir-yıl bazlı ürün önerisi sunmaktır.

## Kullanılan Veri Kaynakları

- TÜİK Bitkisel Üretim İstatistikleri
- ISRIC SoilGrids 250m v2.0
- Open-Meteo Historical Weather API
- Yerel akademik/TAGEM/DergiPark P/K kaynakları

Not: SoilGrids doğrudan P ve K sağlamadığı için P/K bilgileri yalnızca yerel kaynak bulunan durumlarda ayrı kaynak dosyalarında izlenmiştir. Ana model girdilerine P ve K dahil edilmemiştir.

## Veri Erişimi ve Gizlilik

Bu repoda gerçek ham veri setleri, ara işlenmiş veri dosyaları, final CSV/XLSX veri setleri ve eğitilmiş model dosyaları paylaşılmamaktadır.

Proje kapsamında kullanılan veri kaynakları:
- TÜİK Bitkisel Üretim İstatistikleri
- ISRIC SoilGrids 250m v2.0
- Open-Meteo Historical Weather API
- Yerel akademik / TAGEM / DergiPark tabanlı P/K kaynakları

Gerçek veri dosyaları telif, kaynak doğruluğu, yeniden dağıtım ve akademik kullanım gerekçeleri nedeniyle repoya dahil edilmemiştir. Public repoda yalnızca kaynak kodlar, proje yapısı, örnek veri formatı, grafikler ve makale/rapor çıktıları paylaşılmaktadır.

Kodların beklediği veri formatını göstermek amacıyla `data/sample/sample_ml_yield_dataset_format.csv` dosyası eklenmiştir. Bu dosya gerçek veri değildir; yalnızca kolon yapısını göstermek için oluşturulmuş örnek/sahte veridir.

## Veri Seti Özeti

- Şehir sayısı: 19
- Yerel ürün sayısı: 11
- Yıl aralığı: 2014-2025
- Başlangıç ML satırı: 2018
- Temizlenen 0/negatif verim kaydı: 3
- Temiz ML satırı: 2015
- Örnek format dosyası: `data/sample/sample_ml_yield_dataset_format.csv`

## Kullanılan Model Girdileri

- `city`
- `year`
- `crop`
- `temperature_avg`
- `humidity_avg`
- `rainfall_total`
- `N`
- `pH`
- `organic_carbon`
- `cec`
- `clay`
- `sand`
- `silt`

## Hedef Değişken

- `target_yield_kg_per_da`

## Modelleme Süreci

- Random split: %80 eğitim, %20 test
- 5-Fold CV
- Zaman bazlı test: 2014-2023 eğitim, 2024-2025 test
- Ana metrik: MAE
- Destekleyici metrikler: RMSE ve R²

## En İyi Model

- Model: `ExtraTreesRegressor`
- Rastgele test MAE: 119.58 kg/da
- Zaman bazlı test MAE: 168.54 kg/da
- Zaman bazlı R²: 0.957

Eğitilmiş model dosyaları public repoda paylaşılmamaktadır. Modeli yeniden üretmek için gerçek veri setlerinin local ortamda ilgili klasörlere yerleştirilmesi gerekir.

## Denenen Ek Deneyler

- Log-transform denendi, final modele alınmadı.
- LightGBM/CatBoost denendi, MAE açısından ExtraTrees gerisinde kaldı.
- RandomizedSearchCV ile tuning denendi, zaman bazlı testte daha kötü çıktığı için final default ExtraTrees korundu.
- Feature importance analizi yapıldı.

## Proje Nasıl Çalıştırılır?

Bağımlılıkları kurmak için:

```bash
pip install -r requirements.txt
```

Not: Tam model eğitimi için gerekli gerçek veri dosyaları public repoda bulunmaz. Kodları tam veriyle çalıştırmak için veri dosyalarının local ortamda `data/processed/` ve ilgili alt klasörlere manuel olarak yerleştirilmesi gerekir.

Önerilen çalışma sırası:

```bash
python src/data_processing/prepare_ml_dataset.py
python src/modeling/clean_zero_yield_records.py
python src/modeling/train_baseline_models_no_zero.py
python src/analysis/evaluate_model_errors.py
python src/analysis/analyze_target_outliers.py
python src/modeling/train_year_based_test.py
python src/modeling/train_final_model.py
python src/analysis/feature_importance_analysis.py
python src/visualization/generate_visualizations.py
python src/demo/crop_recommendation_demo.py --city Konya --year 2025
```

## Ürün Önerisi Demosu Nasıl Çalıştırılır?

Final model ve temiz ML veri seti local ortamda hazır olduktan sonra:

```bash
python src/demo/crop_recommendation_demo.py --city Konya --year 2025
```

## Proje Yapısı

```text
REKOLTE/
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   └── sample/
├── models/
│   └── other_models/
├── reports/
│   ├── figures/
│   ├── tables/
│   ├── model_reports/
│   └── paper/
├── src/
│   ├── data_collection/
│   ├── data_processing/
│   ├── modeling/
│   ├── analysis/
│   ├── visualization/
│   └── demo/
├── notebooks/
├── README.md
├── requirements.txt
└── .gitignore
```

## Sınırlılıklar

- P/K değerleri tüm şehirlerde sayısal ve karşılaştırılabilir olmadığı için ana modele dahil edilmemiştir.
- Model şehir-yıl düzeyinde çalışır; ilçe, parsel ve çiftçi uygulaması düzeyindeki farkları temsil etmez.
- Open-Meteo verileri şehir koordinatı ve yıllık özet düzeyindedir.
- SoilGrids değerleri model tabanlı toprak tahminleridir; doğrudan laboratuvar ölçümü değildir.
- Model verim tahmini yapar; fiyat, maliyet, sulama, münavebe ve pazar riski henüz karar fonksiyonuna dahil değildir.

## Gelecek Çalışmalar

- P/K verilerinin daha fazla şehir için sayısallaştırılması
- Parsel/ilçe düzeyinde daha ayrıntılı toprak ve iklim girdileri
- Ürün bazlı ayrı modellerin karşılaştırılması
- Ekonomik getiri ve su ihtiyacıyla çok kriterli ürün önerisi
- Web arayüzü veya API geliştirme
