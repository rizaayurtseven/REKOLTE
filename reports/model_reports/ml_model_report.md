# Makine Öğrenmesi Model Raporu

Bu rapor, REKOLTE projesinde geliştirilen verim tahmin modelinin veri seti, ön işleme, modelleme, değerlendirme ve sınırlılık boyutlarını akademik bir çerçevede özetlemektedir.

## 1. Veri Seti

Modelleme çalışmasında şehir, yıl ve ürün düzeyinde hazırlanmış tarımsal veri seti kullanılmıştır. Ana hedef değişken `target_yield_kg_per_da` olup ürün verimini kg/dekar cinsinden temsil eder.

Kullanılan temel veri dosyaları şunlardır:

- Final veri seti: `data/processed/final_agriculture_dataset_v3_complete.csv`
- Başlangıç ML veri seti: `data/processed/ml_yield_dataset_v1.csv`
- Temiz eğitim veri seti: `data/processed/ml_yield_dataset_no_zero_yield_v1.csv`

Başlangıç ML veri seti 2018 satırdan oluşmaktadır. Yapılan temizlik sonrasında 0 veya negatif verim değerine sahip 3 kayıt model eğitiminden çıkarılmış ve nihai eğitim veri seti 2015 satır olarak oluşturulmuştur. Veri seti 19 şehir, 11 yerel ürün ve 2014-2025 yıl aralığını kapsamaktadır.

## 2. Ön İşleme

Ön işleme aşamasında final veri setinden model eğitimine uygun ML veri seti türetilmiştir. Model giriş değişkenleri şehir, yıl, ürün, yıllık iklim özetleri ve temel toprak özelliklerinden oluşmaktadır.

Modelde kullanılan özellikler:

- Kategorik değişkenler: `city`, `crop`
- Sayısal değişkenler: `year`, `temperature_avg`, `humidity_avg`, `rainfall_total`, `N`, `pH`, `organic_carbon`, `cec`, `clay`, `sand`, `silt`

Toprak değişkenleri içinde P ve K ana modele dahil edilmemiştir. Bunun temel nedeni, SoilGrids 250m v2.0 veri kaynağının P ve K sağlamaması ve bu değişkenlerin tüm şehirler için tutarlı, sayısal ve karşılaştırılabilir biçimde elde edilememesidir. P/K bilgisi yalnızca yerel akademik veya TAGEM kaynaklarında bulunduğu ölçüde ayrı kaynak statüsü olarak değerlendirilmiştir.

## 3. Uç Değer ve 0 Verim Temizliği

Hedef değişken üzerinde uç değer analizi yapılmış, ürün ve şehir bazında olağan dışı verim kayıtları incelenmiştir. Tarımsal verim değerleri ürün türüne göre doğal olarak geniş aralıklarda değişebildiği için uç değerler doğrudan silinmemiş, önce raporlanmıştır.

Bununla birlikte, 0 veya negatif verim değerleri model eğitimi için geçerli tarımsal üretim gözlemi olarak kabul edilmemiştir. Bu kapsamda 3 kayıt eğitim veri setinden çıkarılmıştır. Temiz veri seti `ml_yield_dataset_no_zero_yield_v1.csv` adıyla kaydedilmiş ve sonraki modelleme adımlarında bu dosya kullanılmıştır.

## 4. Modelleme Yöntemi

Modelleme sürecinde farklı regresyon algoritmaları aynı veri seti üzerinde karşılaştırılmıştır. Ana performans metriği olarak MAE seçilmiştir. MAE, tahmin edilen verim ile gerçek verim arasındaki ortalama mutlak farkı kg/dekar cinsinden verdiği için yorumlanabilir ve karar destek amacıyla uygundur.

Destekleyici metrikler olarak RMSE ve R² raporlanmıştır. RMSE büyük hatalara daha duyarlı olduğu için hata dağılımının izlenmesinde, R² ise açıklanan varyans düzeyinin değerlendirilmesinde kullanılmıştır.

Denenen modeller:

- `DummyRegressor`
- `RandomForestRegressor`
- `ExtraTreesRegressor`
- `GradientBoostingRegressor`
- `HistGradientBoostingRegressor`

Rastgele train/test ayrımında eğitim/test oranı %80/%20 olarak belirlenmiş ve ürün dağılımını korumak amacıyla `crop` değişkenine göre stratify uygulanmıştır. Ayrıca 5-Fold Cross Validation ile modellerin genelleme performansı karşılaştırılmıştır.

## 5. Baseline Model Sonuçları

0 veya negatif verim kayıtları çıkarıldıktan sonra yapılan baseline model karşılaştırmasında en iyi sonuç `ExtraTreesRegressor` modeliyle elde edilmiştir.

Rastgele train/test değerlendirme sonuçları:

- En iyi model: `ExtraTreesRegressor`
- Test MAE ≈ 119.58 kg/da
- Test RMSE ≈ 334.04 kg/da
- Test R² ≈ 0.975
- CV MAE ≈ 133.28 kg/da
- CV R² ≈ 0.968

Bu sonuçlar, modelin rastgele ayrılmış test kümesinde yüksek açıklayıcılık ve düşük hata düzeyi sağladığını göstermektedir. Ancak tarımsal zaman serilerinde gelecek yıllara genelleme daha zor olduğundan, ek olarak yıl bazlı test yaklaşımı uygulanmıştır.

## 6. Yıl Bazlı Test Sonuçları

Zaman genellemesini değerlendirmek amacıyla 2014-2023 yılları eğitim, 2024-2025 yılları test olarak ayrılmıştır. Bu yaklaşım, modelin geçmiş yıllardan öğrenerek daha yeni yıllardaki verim değerlerini tahmin etme başarısını ölçmektedir.

Yıl bazlı test sonuçları:

- Eğitim yılları: 2014-2023
- Test yılları: 2024-2025
- Eğitim satır sayısı: 1676
- Test satır sayısı: 339
- En iyi model: `ExtraTreesRegressor`
- Test MAE ≈ 168.54 kg/da
- Test RMSE ≈ 457.12 kg/da
- Test R² ≈ 0.957

Yıl bazlı testte hata düzeyi rastgele train/test ayrımına göre yükselmiştir. Bu beklenen bir durumdur; çünkü model daha önce görmediği yıllara ait iklim, şehir ve ürün kombinasyonları üzerinde sınanmaktadır. Buna rağmen R² değerinin yüksek kalması, modelin genel verim desenini güçlü biçimde yakaladığını göstermektedir.

## 7. Hata Analizi

Hata analizi ürün, şehir ve yıl kırılımlarında gerçekleştirilmiştir. Bu analizler `reports/error_by_crop_v1.csv`, `reports/error_by_city_v1.csv`, `reports/error_by_year_v1.csv` ve yıl bazlı test için üretilen ilgili hata dosyaları üzerinden izlenebilir.

Ürün bazında hata, farklı ürünlerin verim ölçekleri ve varyansları nedeniyle değişmektedir. Şeker pancarı gibi yüksek kg/dekar verime sahip ürünlerde mutlak hata değerlerinin daha yüksek olması beklenebilir. Şehir bazında hata yorumlanırken kayıt sayısı dikkate alınmalıdır. Özellikle Rize ve Trabzon gibi bazı şehirlerde gözlem sayısının düşük olması, hata istatistiklerinin genellenebilirliğini sınırlar.

Yıl bazlı hata analizi, modelin 2024 ve 2025 test yıllarındaki performansını izlemek için kullanılmıştır. Gerçek ve tahmin değerlerinin birlikte görselleştirilmesi, modelin genel eğilimi yakaladığını ancak bazı yüksek verim noktalarında mutlak hataların büyüyebildiğini göstermektedir.

## 8. Final Model

Final model, temizlenmiş tüm eğitim veri seti kullanılarak eğitilmiştir. Final modelin amacı, mevcut veri kapsamı içinde şehir-yıl-ürün kombinasyonları için verim tahmini üretmek ve ürün önerisi demosuna temel sağlamaktır.

Final model bilgileri:

- Model: `ExtraTreesRegressor`
- Model dosyası: `models/final_yield_model_v1.joblib`
- Metadata dosyası: `models/final_yield_model_metadata_v1.json`
- Özellik listesi: `models/final_model_features_v1.json`
- Eğitim veri seti: `data/processed/ml_yield_dataset_no_zero_yield_v1.csv`
- Eğitim satır sayısı: 2015
- Şehir sayısı: 19
- Ürün sayısı: 11
- Yıl aralığı: 2014-2025

Final model, `src/09_crop_recommendation_demo.py` scripti aracılığıyla şehir ve yıl bazında 11 ürün için tahmini verim üretmekte ve ürünleri tahmini kg/dekar değerine göre sıralamaktadır.

## 9. Yorum ve Sınırlılıklar

Model sonuçları, şehir-yıl-ürün düzeyindeki iklim ve toprak değişkenlerinin ürün verimini tahmin etmek için anlamlı bir sinyal taşıdığını göstermektedir. Özellikle ExtraTreesRegressor, doğrusal olmayan ilişkileri ve değişkenler arası etkileşimleri yakalamada başarılı olmuştur.

Bununla birlikte, model yalnızca verim tahmini yapmaktadır. Pazar fiyatı, üretim maliyeti, sulama ihtiyacı, münavebe, hastalık riski, çiftçi tercihi ve lojistik koşullar henüz öneri mekanizmasına dahil edilmemiştir. Bu nedenle model çıktıları doğrudan nihai ekim kararı olarak değil, karar destek göstergesi olarak değerlendirilmelidir.

Toprak verileri SoilGrids kaynaklı koordinat bazlı tahmin değerleridir ve doğrudan laboratuvar ölçümü ya da resmi şehir ortalaması değildir. İklim verileri de şehir koordinatı ve yıllık özet düzeyinde kullanılmıştır. P/K değişkenleri tüm şehirlerde sayısal ve tutarlı olmadığı için ana modelde kullanılmamıştır.

Gelecek çalışmalarda P/K sayısal verilerinin kapsamının genişletilmesi, Optuna ile hiperparametre optimizasyonu, CatBoost/LightGBM modellerinin denenmesi, ürün bazlı ayrı modellerin kurulması, log-transform hedef değişken denemeleri ve ekonomik getiri ile su ihtiyacını içeren çok kriterli ürün önerisi yaklaşımı değerlendirilebilir.
