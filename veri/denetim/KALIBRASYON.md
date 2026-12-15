# Olasılık kalibrasyonu

A modelinin her olasılığı 0.85 kuvvetine yükseltilip koşu toplamı 1 olacak şekilde bölünür. Sıralama değişmez.

Ayar için 2026-12-08 öncesindeki 175 koşu kullanıldı. Sonraki arşiv kontrolü 2026-12-08 – 2026-12-14 arasındadır.

Brier ilk tercihin kazanma hatasını, log kayıp kazanana verilen olasılığın hatasını ölçer. Son sütun 10 puanlık dilimlerin ağırlıklı mutlak farkıdır. Üç ölçüde de düşük değer daha iyidir.

|Küme|Model|Koşu|Brier|Log kayıp|Dilim farkı (puan)|
|---|---|---:|---:|---:|---:|
|Arşiv|A|108|0.20726|2.02248|10.51|
|Arşiv|A_kalibre|108|0.19601|1.99702|6.40|
|Canlı|A|15|0.20134|1.83491|25.58|
|Canlı|A_kalibre|15|0.20642|1.84196|13.06|

Canlı karşılaştırma için 15 koşu birikti.
Henüz aktif tahminlere uygulanmıyor.

Arşivde ve en az dört günde kaydedilmiş 50 canlı koşuda hem Brier hem log kayıp azaldığında A için ertesi gün etkinleşir. Her gece aynı koşullar yeniden kontrol edilir. Diğer modellerin olasılıkları korunur.

## Arşiv kontrolünde ilk tercihler

### A · 108 koşu

Brier 0.2073, ağırlıklı mutlak kalibrasyon farkı 10.51 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|7|%18.9|1|%14.3|%2.6–51.3|
|%20–30|40|%24.9|8|%20.0|%10.5–34.8|
|%30–40|27|%34.8|9|%33.3|%18.6–52.2|
|%40–50|14|%45.6|4|%28.6|%11.7–54.6|
|%50–60|12|%55.6|3|%25.0|%8.9–53.2|
|%60–70|4|%62.8|1|%25.0|%4.6–69.9|
|%70–80|2|%73.7|1|%50.0|%9.5–90.5|
|%80–90|2|%83.0|1|%50.0|%9.5–90.5|

### A_kalibre · 108 koşu

Brier 0.1960, ağırlıklı mutlak kalibrasyon farkı 6.40 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|12|%18.1|2|%16.7|%4.7–44.8|
|%20–30|46|%24.3|10|%21.7|%12.3–35.6|
|%30–40|23|%33.8|7|%30.4|%15.6–50.9|
|%40–50|15|%44.8|5|%33.3|%15.2–58.3|
|%50–60|8|%53.3|2|%25.0|%7.1–59.1|
|%60–70|2|%64.4|1|%50.0|%9.5–90.5|
|%70–80|2|%76.3|1|%50.0|%9.5–90.5|
