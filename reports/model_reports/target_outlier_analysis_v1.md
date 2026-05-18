# Hedef Değişken ve Uç Değer Analizi v1

Bu rapor `target_yield_kg_per_da` değişkeninin ürün, şehir ve yıl bazında dağılımını inceler.
Amaç, model hatasının veri dağılımından mı yoksa olası veri anomalilerinden mi kaynaklandığını anlamaktır.

## Genel Özet

- Toplam satır: **2018**
- Şehir sayısı: **19**
- Ürün sayısı: **11**
- Yıl aralığı: **2014 - 2025**
- Hedef min: **0.00 kg/da**
- Hedef ortalama: **1556.50 kg/da**
- Hedef max: **10486.00 kg/da**

## Ürün Bazlı Verim Özeti

                         crop  row_count  yield_min  yield_q1  yield_median  yield_mean  yield_q3  yield_max   yield_std
                Şeker Pancarı        157     1722.0   5428.00        6149.0 6215.445860   7018.00    10486.0 1431.696109
                 Mısır (Slaj)        216     2978.0   4300.75        4800.5 4845.222222   5485.00     6496.0  771.229466
Patates (Tatlı Patates Hariç)        222      739.0   2359.00        3133.0 2963.603604   3704.25     4320.0  922.325163
                        Mısır        228       73.0    653.75         865.5  800.175439   1058.50     1273.0  325.232367
  Buğday, Durum Buğdayı Hariç        204      124.0    270.00         323.5  322.666667    383.50      550.0   77.395451
                Durum Buğdayı        166      102.0    250.25         306.5  311.234940    371.50      536.0   89.126462
                 Arpa (Diğer)        204      100.0    212.00         268.0  268.436275    317.75      563.0   88.463184
     Ayçiçeği Tohumu (Yağlık)        194      110.0    225.25         263.5  265.242268    305.75      457.0   69.071174
                  Nohut, Kuru        204       59.0    108.75         130.5  133.750000    156.00      240.0   34.528795
     Mercimek, Kuru (Kırmızı)        106        0.0     97.75         120.0  130.084906    161.00      246.0   49.209584
       Mercimek, Kuru (Yeşil)        117        0.0     96.00         112.0  115.324786    135.00      210.0   37.257915

## IQR Uç Değer Adayları

- Uç değer adayı satır sayısı: **25**

     city  year                     crop  target_yield_kg_per_da  outlier_lower_bound  outlier_upper_bound
 Tekirdağ  2014             Arpa (Diğer)                   477.0               53.375              476.375
 Tekirdağ  2019             Arpa (Diğer)                   487.0               53.375              476.375
   Edirne  2014             Arpa (Diğer)                   495.0               53.375              476.375
 Tekirdağ  2017             Arpa (Diğer)                   548.0               53.375              476.375
 Tekirdağ  2021             Arpa (Diğer)                   563.0               53.375              476.375
    Konya  2014 Ayçiçeği Tohumu (Yağlık)                   443.0              104.500              426.500
    Konya  2015 Ayçiçeği Tohumu (Yağlık)                   457.0              104.500              426.500
   Ankara  2014 Mercimek, Kuru (Kırmızı)                     0.0                2.875              255.875
  Antalya  2018   Mercimek, Kuru (Yeşil)                     0.0               37.500              193.500
   Edirne  2021   Mercimek, Kuru (Yeşil)                     0.0               37.500              193.500
    Konya  2021   Mercimek, Kuru (Yeşil)                    37.0               37.500              193.500
  Antalya  2016   Mercimek, Kuru (Yeşil)                   200.0               37.500              193.500
  Antalya  2017   Mercimek, Kuru (Yeşil)                   200.0               37.500              193.500
  Antalya  2019   Mercimek, Kuru (Yeşil)                   200.0               37.500              193.500
  Antalya  2020   Mercimek, Kuru (Yeşil)                   200.0               37.500              193.500
Gaziantep  2015   Mercimek, Kuru (Yeşil)                   200.0               37.500              193.500
Gaziantep  2014   Mercimek, Kuru (Yeşil)                   210.0               37.500              193.500
    Hatay  2021              Nohut, Kuru                   234.0               37.875              226.875
    Hatay  2024              Nohut, Kuru                   240.0               37.875              226.875
    İzmir  2024            Şeker Pancarı                  1722.0             3043.000             9403.000
    Adana  2019            Şeker Pancarı                  2088.0             3043.000             9403.000
 Tekirdağ  2018            Şeker Pancarı                  2852.0             3043.000             9403.000
    Bursa  2023            Şeker Pancarı                  9596.0             3043.000             9403.000
    Bursa  2016            Şeker Pancarı                 10005.0             3043.000             9403.000
    Bursa  2017            Şeker Pancarı                 10486.0             3043.000             9403.000

## Şeker Pancarı Detay

- Şeker pancarı satır sayısı: **157**
      city  year  target_yield_kg_per_da
     İzmir  2024                  1722.0
     Adana  2019                  2088.0
  Tekirdağ  2018                  2852.0
   Malatya  2016                  3277.0
Diyarbakır  2019                  3542.0
     Adana  2025                  3663.0
   Malatya  2022                  3702.0
    Samsun  2014                  3880.0
   Malatya  2021                  4067.0
   Malatya  2017                  4076.0
   Malatya  2025                  4323.0
     Adana  2021                  4346.0
    Edirne  2019                  4430.0
     Adana  2015                  4436.0
    Edirne  2018                  4494.0
   Malatya  2014                  4523.0
    Samsun  2018                  4610.0
Diyarbakır  2020                  4653.0
    Samsun  2016                  4654.0
    Samsun  2023                  4654.0
Diyarbakır  2021                  4732.0
    Samsun  2020                  4751.0
    Samsun  2024                  4778.0
   Malatya  2023                  4801.0
Diyarbakır  2022                  4807.0
     Adana  2020                  4889.0
    Samsun  2017                  4929.0
    Samsun  2019                  4934.0
 Şanlıurfa  2022                  4982.0
 Şanlıurfa  2018                  5112.0
   Antalya  2024                  5197.0
  Tekirdağ  2019                  5239.0
    Edirne  2014                  5247.0
     Adana  2023                  5250.0
    Samsun  2015                  5303.0
Diyarbakır  2018                  5333.0
  Tekirdağ  2014                  5363.0
    Edirne  2024                  5366.0
Diyarbakır  2024                  5386.0
 Eskişehir  2015                  5428.0
     Adana  2016                  5459.0
   Malatya  2018                  5479.0
    Samsun  2025                  5491.0
   Antalya  2019                  5505.0
   Malatya  2015                  5535.0
    Samsun  2021                  5554.0
   Antalya  2021                  5558.0
 Eskişehir  2021                  5586.0
     Adana  2018                  5593.0
 Şanlıurfa  2014                  5659.0
 Şanlıurfa  2016                  5674.0
   Malatya  2024                  5700.0
  Tekirdağ  2022                  5707.0
   Malatya  2019                  5713.0
    Edirne  2022                  5740.0
   Antalya  2018                  5745.0
    Ankara  2024                  5764.0
  Tekirdağ  2024                  5791.0
   Antalya  2023                  5794.0
 Eskişehir  2018                  5809.0
    Ankara  2021                  5832.0
    Ankara  2025                  5845.0
     Adana  2022                  5870.0
    Ankara  2014                  5873.0
   Antalya  2014                  5882.0
 Eskişehir  2014                  5935.0
    Ankara  2015                  5955.0
 Eskişehir  2024                  5962.0
    Ankara  2022                  5989.0
 Eskişehir  2022                  6010.0
   Malatya  2020                  6018.0
 Şanlıurfa  2019                  6032.0
Diyarbakır  2017                  6047.0
    Ankara  2023                  6053.0
   Antalya  2022                  6056.0
     Adana  2014                  6058.0
 Eskişehir  2019                  6065.0
   Antalya  2015                  6071.0
    Edirne  2015                  6149.0
    Samsun  2022                  6150.0
Diyarbakır  2023                  6160.0
   Antalya  2016                  6171.0
 Eskişehir  2025                  6193.0
   Antalya  2025                  6248.0
    Edirne  2020                  6250.0
 Şanlıurfa  2015                  6273.0
    Ankara  2019                  6280.0
    Ankara  2017                  6286.0
    Ankara  2018                  6308.0
  Tekirdağ  2015                  6337.0
 Gaziantep  2014                  6351.0
   Antalya  2017                  6353.0
 Eskişehir  2016                  6368.0
     Konya  2015                  6394.0
 Eskişehir  2017                  6395.0
    Edirne  2016                  6406.0
    Ankara  2020                  6425.0
     Konya  2021                  6472.0
    Ankara  2016                  6481.0
     Adana  2017                  6527.0
Diyarbakır  2025                  6567.0
 Şanlıurfa  2017                  6576.0
 Eskişehir  2020                  6642.0
     Konya  2019                  6646.0
     Konya  2014                  6689.0
     Konya  2016                  6711.0
  Tekirdağ  2023                  6749.0
 Şanlıurfa  2023                  6750.0
  Tekirdağ  2016                  6766.0
Diyarbakır  2015                  6794.0
 Gaziantep  2015                  6806.0
   Antalya  2020                  6821.0
 Eskişehir  2023                  6828.0
    Edirne  2023                  6842.0
 Şanlıurfa  2021                  6933.0
     İzmir  2025                  6940.0
     Konya  2018                  6944.0
 Gaziantep  2019                  7018.0
 Gaziantep  2022                  7033.0
     Konya  2017                  7244.0
     Bursa  2024                  7255.0
 Gaziantep  2017                  7299.0
  Tekirdağ  2021                  7315.0
 Gaziantep  2016                  7352.0
Diyarbakır  2016                  7355.0
     Konya  2022                  7404.0
  Tekirdağ  2020                  7405.0
  Tekirdağ  2017                  7469.0
  Tekirdağ  2025                  7566.0
     Konya  2025                  7606.0
 Gaziantep  2025                  7619.0
 Gaziantep  2024                  7650.0
    Edirne  2025                  7671.0
 Gaziantep  2021                  7738.0
     Bursa  2018                  7741.0
     Bursa  2014                  7827.0
     Adana  2024                  7838.0
 Gaziantep  2018                  7851.0
     Konya  2020                  7911.0
 Şanlıurfa  2025                  7920.0
    Edirne  2017                  7937.0
     Bursa  2022                  7982.0
 Gaziantep  2023                  8104.0
     Konya  2023                  8121.0
 Gaziantep  2020                  8153.0
    Edirne  2021                  8180.0
     Konya  2024                  8197.0
 Şanlıurfa  2020                  8252.0
     Bursa  2021                  8409.0
     Bursa  2019                  8569.0
     Bursa  2025                  8949.0
     Bursa  2015                  9067.0
 Şanlıurfa  2024                  9182.0
     Bursa  2020                  9340.0
     Bursa  2023                  9596.0
     Bursa  2016                 10005.0
     Bursa  2017                 10486.0

## En Kötü Tahmin Hataları ile Karşılaştırma

      city  year                          crop  actual_yield_kg_per_da  predicted_yield_kg_per_da  absolute_error
     Adana  2019                 Şeker Pancarı                  2088.0                   6029.008        3941.008
     Bursa  2017                 Şeker Pancarı                 10486.0                   8066.638        2419.362
     Adana  2025                 Şeker Pancarı                  3663.0                   5884.468        2221.468
     Bursa  2016                 Şeker Pancarı                 10005.0                   8145.444        1859.556
     Adana  2017                 Şeker Pancarı                  6527.0                   5088.618        1438.382
Diyarbakır  2016                 Şeker Pancarı                  7355.0                   6038.576        1316.424
     Aydın  2016 Patates (Tatlı Patates Hariç)                  2399.0                   3406.986        1007.986
 Şanlıurfa  2016                 Şeker Pancarı                  5674.0                   6589.794         915.794
Diyarbakır  2025                  Mısır (Slaj)                  5145.0                   4271.734         873.266
   Malatya  2014                 Şeker Pancarı                  4523.0                   5355.992         832.992
     Adana  2021                 Şeker Pancarı                  4346.0                   5076.790         730.790
   Malatya  2025 Patates (Tatlı Patates Hariç)                  2199.0                   2925.538         726.538
 Eskişehir  2021                 Şeker Pancarı                  5586.0                   6293.498         707.498
   Malatya  2023                 Şeker Pancarı                  4801.0                   5500.356         699.356
     Konya  2018                 Şeker Pancarı                  6944.0                   7612.076         668.076
     Konya  2023                 Şeker Pancarı                  8121.0                   7469.460         651.540
     Bursa  2021                 Şeker Pancarı                  8409.0                   9049.506         640.506
 Şanlıurfa  2023 Patates (Tatlı Patates Hariç)                  2689.0                   3290.266         601.266
    Ankara  2025                 Şeker Pancarı                  5845.0                   6370.900         525.900
     Bursa  2014                 Şeker Pancarı                  7827.0                   8280.272         453.272

## Yorum

Şeker pancarı, patates ve silajlık mısır gibi yüksek verimli ürünler diğer ürünlerden çok daha büyük kg/da ölçeğine sahiptir. Bu nedenle mutlak hata metriklerinde bu ürünler genel MAE üzerinde daha fazla etki yaratır. Bir sonraki modelleme aşamasında ürün bazlı hata, log-transform hedef değişken veya ürün grubu bazlı modelleme seçenekleri karşılaştırılmalıdır.