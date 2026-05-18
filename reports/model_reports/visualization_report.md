# Görselleştirme Raporu

Bu rapor, REKOLTE projesinde model performansını, hata dağılımlarını ve ürün verim desenlerini incelemek amacıyla üretilen görselleri özetlemektedir. Görseller `reports/figures/` klasörü altında yer almaktadır.

## 1. Model CV MAE Karşılaştırması

Bu grafik, baseline regresyon modellerinin 5-Fold Cross Validation sürecindeki ortalama MAE değerlerini karşılaştırır. MAE değeri düşük olan modeller, kg/dekar cinsinden daha düşük ortalama mutlak hata üretmektedir.

![Model CV MAE karşılaştırması](figures/01_model_cv_mae_comparison.png)

## 2. Model CV R² Karşılaştırması

Bu grafik, modellerin çapraz doğrulama sürecindeki ortalama R² değerlerini göstermektedir. R² değeri modelin hedef değişkendeki varyansı açıklama gücünü destekleyici bir metrik olarak sunar.

![Model CV R2 karşılaştırması](figures/02_model_cv_r2_comparison.png)

## 3. Yıl Bazlı Model MAE Karşılaştırması

Bu grafik, 2014-2023 eğitim ve 2024-2025 test ayrımıyla yapılan zaman bazlı değerlendirmede modellerin MAE değerlerini karşılaştırır. Bu değerlendirme, modelin gelecek yıllara genelleme başarısını ölçmek için önemlidir.

![Yıl bazlı model MAE karşılaştırması](figures/03_year_based_model_mae_comparison.png)

## 4. Ürün Bazlı MAE

Bu grafik, yıl bazlı test sonuçlarında ürünlere göre ortalama mutlak hata değerlerini gösterir. Ürünlerin doğal verim ölçekleri farklı olduğundan, yüksek kg/dekar üreten ürünlerde mutlak hata değerleri daha yüksek gözlenebilir.

![Ürün bazlı MAE](figures/04_error_by_crop_year_test.png)

## 5. Şehir Bazlı MAE

Bu grafik, yıl bazlı test sonuçlarında şehir bazında ortalama mutlak hata dağılımını göstermektedir. Şehir bazlı yorum yapılırken her şehirdeki kayıt sayısı ve ürün çeşitliliği dikkate alınmalıdır.

![Şehir bazlı MAE](figures/05_error_by_city_year_test.png)

## 6. Yıl Bazlı MAE

Bu grafik, test yılları olan 2024 ve 2025 için hata düzeylerini karşılaştırır. Böylece modelin farklı yıllardaki performans istikrarı değerlendirilebilir.

![Yıl bazlı MAE](figures/06_error_by_year.png)

## 7. Gerçek vs Tahmin Değerleri

Bu scatter grafik, yıl bazlı test kümesinde gerçek verim değerleri ile model tahminlerini karşılaştırır. Noktaların diyagonal çizgiye yakınlığı, tahmin başarısının görsel bir göstergesidir.

![Gerçek vs tahmin scatter grafiği](figures/07_actual_vs_predicted_year_test.png)

## 8. Ürün Bazlı Ortalama Verim

Bu grafik, veri setindeki ürünlerin ortalama kg/dekar verim düzeylerini gösterir. Ürünler arası verim ölçeği farklarını anlamak, hata metriklerinin yorumlanması için önemlidir.

![Ürün bazlı ortalama verim](figures/08_average_yield_by_crop.png)

## 9. Şeker Pancarı Şehir Bazlı Ortalama Verim

Bu grafik, şeker pancarı için şehir bazında ortalama verim değerlerini göstermektedir. Şeker pancarı yüksek verim ölçeğine sahip bir ürün olduğu için şehirler arası farkların görsel olarak incelenmesi önemlidir.

![Şeker pancarı şehir bazlı ortalama verim](figures/09_sugar_beet_mean_yield_by_city.png)

## 10. Şeker Pancarı Yıl Bazlı Ortalama Verim

Bu grafik, şeker pancarı veriminin yıllara göre ortalama değişimini göstermektedir. Yıl bazlı dalgalanmalar iklim, üretim koşulları ve veri kapsamı ile birlikte değerlendirilmelidir.

![Şeker pancarı yıl bazlı ortalama verim](figures/10_sugar_beet_mean_yield_by_year.png)
