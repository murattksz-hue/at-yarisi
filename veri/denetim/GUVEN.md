# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 329 koşu

Brier 0.2056, ağırlıklı mutlak kalibrasyon farkı 7.31 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%18.2|1|%6.2|%1.1–28.3|
|%20–30|118|%25.2|24|%20.3|%14.1–28.5|
|%30–40|79|%34.1|25|%31.6|%22.4–42.5|
|%40–50|61|%44.9|23|%37.7|%26.6–50.3|
|%50–60|34|%54.8|13|%38.2|%23.9–55.0|
|%60–70|14|%63.7|6|%42.9|%21.4–67.4|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 329 koşu

Brier 0.2073, ağırlıklı mutlak kalibrasyon farkı 4.20 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|24|%18.0|4|%16.7|%6.7–35.9|
|%20–30|137|%25.0|34|%24.8|%18.3–32.7|
|%30–40|73|%34.5|21|%28.8|%19.7–40.0|
|%40–50|52|%44.6|21|%40.4|%28.2–53.9|
|%50–60|26|%53.4|12|%46.2|%28.8–64.5|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 37 koşu

Brier 0.1880, ağırlıklı mutlak kalibrasyon farkı 9.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|14|%26.0|2|%14.3|%4.0–39.9|
|%30–40|12|%32.8|3|%25.0|%8.9–53.2|
|%40–50|7|%45.4|3|%42.9|%15.8–75.0|
|%50–60|3|%52.7|2|%66.7|%20.8–93.9|
|%60–70|1|%60.3|1|%100.0|%20.7–100.0|

### A · 37 koşu

Brier 0.1880, ağırlıklı mutlak kalibrasyon farkı 9.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|14|%26.0|2|%14.3|%4.0–39.9|
|%30–40|12|%32.8|3|%25.0|%8.9–53.2|
|%40–50|7|%45.4|3|%42.9|%15.8–75.0|
|%50–60|3|%52.7|2|%66.7|%20.8–93.9|
|%60–70|1|%60.3|1|%100.0|%20.7–100.0|

### A_kalibre · 37 koşu

Brier 0.1880, ağırlıklı mutlak kalibrasyon farkı 3.71 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|22|%25.5|5|%22.7|%10.1–43.4|
|%30–40|6|%34.8|2|%33.3|%9.7–70.0|
|%40–50|7|%43.2|3|%42.9|%15.8–75.0|
|%50–60|1|%53.6|1|%100.0|%20.7–100.0|

### B · 37 koşu

Brier 0.2153, ağırlıklı mutlak kalibrasyon farkı 8.76 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%16.2|1|%20.0|%3.6–62.4|
|%20–30|11|%24.9|4|%36.4|%15.2–64.6|
|%30–40|13|%33.3|3|%23.1|%8.2–50.3|
|%40–50|7|%42.6|3|%42.9|%15.8–75.0|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 37 koşu

Brier 0.2221, ağırlıklı mutlak kalibrasyon farkı 6.72 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%16.7|1|%33.3|%6.1–79.2|
|%20–30|19|%25.9|6|%31.6|%15.4–54.0|
|%30–40|12|%35.0|4|%33.3|%13.8–60.9|
|%40–50|3|%43.0|2|%66.7|%20.8–93.9|

### D · 37 koşu

Brier 0.1891, ağırlıklı mutlak kalibrasyon farkı 11.14 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.5|1|%25.0|%4.6–69.9|
|%20–30|16|%24.8|2|%12.5|%3.5–36.0|
|%30–40|14|%34.5|6|%42.9|%21.4–67.4|
|%40–50|3|%42.9|2|%66.7|%20.8–93.9|

### E · 37 koşu

Brier 0.1788, ağırlıklı mutlak kalibrasyon farkı 7.31 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.1|0|%0.0|%0.0–56.2|
|%20–30|17|%25.3|3|%17.6|%6.2–41.0|
|%30–40|13|%33.8|5|%38.5|%17.7–64.5|
|%40–50|4|%43.8|2|%50.0|%15.0–85.0|

### S · 37 koşu

Brier 0.2070, ağırlıklı mutlak kalibrasyon farkı 8.47 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.2|1|%25.0|%4.6–69.9|
|%20–30|19|%25.7|4|%21.1|%8.5–43.3|
|%30–40|13|%34.9|6|%46.2|%23.2–70.9|
|%40–50|1|%47.7|1|%100.0|%20.7–100.0|

### P · 37 koşu

Brier 0.1911, ağırlıklı mutlak kalibrasyon farkı 10.70 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|18|%24.6|3|%16.7|%5.8–39.2|
|%30–40|9|%33.4|4|%44.4|%18.9–73.3|
|%40–50|9|%45.2|3|%33.3|%12.1–64.6|
|%50–60|1|%52.1|1|%100.0|%20.7–100.0|

### son_piyasa · 37 koşu

Brier 0.1915, ağırlıklı mutlak kalibrasyon farkı 14.61 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|17|%24.3|2|%11.8|%3.3–34.3|
|%30–40|10|%32.8|5|%50.0|%23.7–76.3|
|%40–50|9|%45.2|3|%33.3|%12.1–64.6|
|%50–60|1|%52.1|1|%100.0|%20.7–100.0|
