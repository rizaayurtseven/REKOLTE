# Bitirme Raporu İçin Proje Özeti

## Proje Amacı

REKOLTE - Yapay Zeka Destekli Tarımsal Karar Destek Sistemi, Türkiye’ye uygun yerel tarım ürünleri için şehir-yıl bazlı iklim ve toprak verilerini kullanarak ürün verimini tahmin etmeyi ve bu tahminlere dayalı ürün önerisi sunmayı amaçlayan bir makine öğrenmesi projesidir. Sistem, 19 şehir ve 11 yerel ürün kapsamında kg/dekar cinsinden verim tahmini üretmektedir.

Projenin temel hedefi, tarımsal üretim kararlarında veri temelli bir destek mekanizması oluşturmaktır. Bu kapsamda geçmiş ürün verim kayıtları, yıllık iklim özetleri ve temel toprak özellikleri birleştirilerek şehir, yıl ve ürün düzeyinde tahmin yapılabilen bir model geliştirilmiştir.

## Veri Kaynakları

Çalışmada birden fazla veri kaynağı kullanılmıştır. Ürün verim bilgileri TÜİK verilerinden, toprak özellikleri ISRIC SoilGrids 250m v2.0 veri kaynağından, iklim değişkenleri ise Open-Meteo Historical Weather API üzerinden elde edilmiştir. Ayrıca fosfor ve potasyum için yerel akademik kaynaklar ve TAGEM kaynakları incelenmiştir.

SoilGrids veri kaynağı P ve K değişkenlerini sağlamadığı için bu değişkenler tüm şehirlerde karşılaştırılabilir ve sayısal biçimde elde edilememiştir. Bu nedenle P/K değerleri yalnızca kaynak bulunan şehirlerde sayısal, aralık, sınıfsal veya bölgesel dağılım bilgisi olarak tutulmuş; eksik şehirler için değer uydurulmamıştır. Ana modelde N, pH, organic_carbon, cec, clay, sand ve silt değişkenleri kullanılmıştır.

## Veri Ön İşleme

Final veri setinden makine öğrenmesine uygun bir veri seti hazırlanmıştır. Başlangıç ML veri seti 2018 satırdan oluşmaktadır. Veri kalitesi kontrolünde 0 veya negatif verim değerine sahip 3 kayıt belirlenmiş ve model eğitiminden çıkarılmıştır. Böylece temiz eğitim veri seti 2015 satırdan oluşmuştur.

Veri seti 2014-2025 yıllarını, 19 şehri ve 11 yerel tarım ürününü kapsamaktadır. Model giriş değişkenleri şehir, yıl, ürün, sıcaklık ortalaması, nem ortalaması, toplam yağış ve temel toprak değişkenlerinden oluşmaktadır. Hedef değişken `target_yield_kg_per_da` olarak tanımlanmıştır.

## Modelleme Yöntemi

Modelleme aşamasında farklı regresyon algoritmaları karşılaştırılmıştır. Denenen modeller arasında DummyRegressor, RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor ve HistGradientBoostingRegressor yer almaktadır.

Model seçiminde ana metrik olarak MAE kullanılmıştır. MAE, tahmin hatasını kg/dekar cinsinden doğrudan yorumlamaya olanak verdiği için tarımsal karar destek bağlamında uygun bir ölçüttür. RMSE ve R² metrikleri destekleyici değerlendirme ölçütleri olarak raporlanmıştır.

İlk değerlendirmede veri seti %80 eğitim ve %20 test olacak şekilde ayrılmış, ürün dağılımını korumak için `crop` değişkenine göre stratify uygulanmıştır. Ek olarak 5-Fold Cross Validation yapılmıştır. Zaman genellemesini değerlendirmek için 2014-2023 yılları eğitim, 2024-2025 yılları test olarak ayrılmıştır.

## Sonuçlar

Rastgele train/test ayrımında en iyi performans ExtraTreesRegressor modeliyle elde edilmiştir. Bu model yaklaşık 119.58 kg/da test MAE, yaklaşık 334.04 kg/da test RMSE ve yaklaşık 0.975 test R² değerine ulaşmıştır. Çapraz doğrulama sonucunda CV MAE yaklaşık 133.28 kg/da, CV R² ise yaklaşık 0.968 olarak hesaplanmıştır.

Yıl bazlı testte yine ExtraTreesRegressor en başarılı model olmuştur. 2014-2023 eğitim ve 2024-2025 test ayrımında model yaklaşık 168.54 kg/da MAE, yaklaşık 457.12 kg/da RMSE ve yaklaşık 0.957 R² değerine ulaşmıştır. Yıl bazlı testte hata düzeyinin rastgele ayrımdan yüksek olması beklenen bir durumdur; çünkü model daha önce görmediği yıllar üzerinde değerlendirilmektedir.

Final model, temizlenmiş 2015 satırlık veri setinin tamamı kullanılarak eğitilmiş ve `models/final_yield_model_v1.joblib` dosyası olarak kaydedilmiştir. Ürün önerisi demosu, kullanıcıdan şehir ve yıl bilgisi alarak 11 ürün için tahmini verim üretmekte ve ürünleri tahmini kg/dekar değerine göre sıralamaktadır.

## Sınırlılıklar

Çalışmanın bazı sınırlılıkları bulunmaktadır. P/K değişkenleri tüm şehirlerde sayısal ve tutarlı biçimde bulunmadığı için ana modele dahil edilmemiştir. Bazı şehirlerde ürün kayıt sayısı düşüktür; bu nedenle özellikle Rize ve Trabzon gibi şehirlerde hata sonuçları dikkatli yorumlanmalıdır.

Model yalnızca verim tahmini yapmaktadır. Pazar fiyatı, üretim maliyeti, sulama ihtiyacı, münavebe, çiftçi tercihi ve lojistik faktörler henüz öneri mekanizmasına dahil edilmemiştir. Ayrıca Open-Meteo iklim verileri şehir koordinatı ve yıllık özet düzeyinde, SoilGrids toprak verileri ise koordinat bazlı tahmin verisi niteliğindedir. Bu değerler doğrudan laboratuvar ölçümü veya resmi şehir ortalaması olarak değerlendirilmemelidir.

## Gelecek Çalışmalar

Gelecek çalışmalarda P/K sayısal verilerinin daha fazla şehir için tamamlanması, Optuna ile hiperparametre optimizasyonu yapılması, CatBoost ve LightGBM gibi ek modellerin denenmesi planlanabilir. Ayrıca ürün bazlı ayrı modeller kurulabilir, hedef değişken için log-transform denenebilir ve ekonomik getiri ile su ihtiyacını birlikte dikkate alan çok kriterli bir ürün önerisi sistemi geliştirilebilir.

Projenin sonraki aşamalarında web arayüzü veya API geliştirilerek model çıktılarının kullanıcı dostu bir karar destek sistemine dönüştürülmesi mümkündür.
