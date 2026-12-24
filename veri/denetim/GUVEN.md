# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 391 koşu

Brier 0.2030, ağırlıklı mutlak kalibrasyon farkı 8.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|19|%18.3|1|%5.3|%0.9–24.6|
|%20–30|136|%25.2|26|%19.1|%13.4–26.5|
|%30–40|98|%34.2|29|%29.6|%21.5–39.3|
|%40–50|74|%45.0|29|%39.2|%28.9–50.6|
|%50–60|39|%54.5|14|%35.9|%22.7–51.6|
|%60–70|17|%63.5|6|%35.3|%17.3–58.7|
|%70–80|5|%75.0|2|%40.0|%11.8–76.9|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 391 koşu

Brier 0.2053, ağırlıklı mutlak kalibrasyon farkı 5.09 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|30|%17.9|5|%16.7|%7.3–33.6|
|%20–30|155|%25.0|36|%23.2|%17.3–30.5|
|%30–40|93|%34.4|28|%30.1|%21.7–40.1|
|%40–50|65|%44.6|25|%38.5|%27.6–50.6|
|%50–60|29|%53.5|13|%44.8|%28.4–62.5|
|%60–70|12|%63.0|3|%25.0|%8.9–53.2|
|%70–80|6|%75.5|3|%50.0|%18.8–81.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 79 koşu

Brier 0.1838, ağırlıklı mutlak kalibrasyon farkı 7.72 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%17.5|0|%0.0|%0.0–49.0|
|%20–30|29|%25.8|4|%13.8|%5.5–30.6|
|%30–40|22|%33.9|7|%31.8|%16.4–52.7|
|%40–50|17|%44.6|7|%41.2|%21.6–64.0|
|%50–60|5|%52.8|2|%40.0|%11.8–76.9|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A · 79 koşu

Brier 0.1861, ağırlıklı mutlak kalibrasyon farkı 9.19 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.6|0|%0.0|%0.0–56.2|
|%20–30|25|%25.8|2|%8.0|%2.2–25.0|
|%30–40|24|%33.9|7|%29.2|%14.9–49.2|
|%40–50|18|%44.9|8|%44.4|%24.6–66.3|
|%50–60|6|%52.6|3|%50.0|%18.8–81.2|
|%60–70|3|%61.7|1|%33.3|%6.1–79.2|

### A_kalibre · 79 koşu

Brier 0.1830, ağırlıklı mutlak kalibrasyon farkı 6.74 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%18.2|0|%0.0|%0.0–39.0|
|%20–30|37|%25.6|7|%18.9|%9.5–34.2|
|%30–40|18|%35.3|7|%38.9|%20.3–61.4|
|%40–50|15|%43.4|6|%40.0|%19.8–64.3|
|%50–60|3|%54.1|1|%33.3|%6.1–79.2|

### B · 79 koşu

Brier 0.2134, ağırlıklı mutlak kalibrasyon farkı 6.89 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|15|%16.4|4|%26.7|%10.9–52.0|
|%20–30|27|%24.8|8|%29.6|%15.9–48.5|
|%30–40|26|%34.0|8|%30.8|%16.5–50.0|
|%40–50|10|%43.0|3|%30.0|%10.8–60.3|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 79 koşu

Brier 0.2170, ağırlıklı mutlak kalibrasyon farkı 6.16 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|11|%16.4|2|%18.2|%5.1–47.7|
|%20–30|37|%25.4|11|%29.7|%17.5–45.8|
|%30–40|25|%34.1|11|%44.0|%26.7–62.9|
|%40–50|6|%43.1|2|%33.3|%9.7–70.0|

### D · 79 koşu

Brier 0.1923, ağırlıklı mutlak kalibrasyon farkı 9.88 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|14|%17.1|2|%14.3|%4.0–39.9|
|%20–30|34|%25.1|6|%17.6|%8.3–33.5|
|%30–40|24|%34.0|12|%50.0|%31.4–68.6|
|%40–50|7|%42.5|4|%57.1|%25.0–84.2|

### E · 79 koşu

Brier 0.1910, ağırlıklı mutlak kalibrasyon farkı 7.68 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|8|%17.5|1|%12.5|%2.2–47.1|
|%20–30|38|%24.7|7|%18.4|%9.2–33.4|
|%30–40|27|%34.6|12|%44.4|%27.6–62.7|
|%40–50|6|%43.7|2|%33.3|%9.7–70.0|

### S · 79 koşu

Brier 0.2085, ağırlıklı mutlak kalibrasyon farkı 3.07 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|11|%18.2|2|%18.2|%5.1–47.7|
|%20–30|37|%25.1|10|%27.0|%15.4–43.0|
|%30–40|25|%34.3|10|%40.0|%23.4–59.3|
|%40–50|6|%45.2|3|%50.0|%18.8–81.2|

### P · 79 koşu

Brier 0.1939, ağırlıklı mutlak kalibrasyon farkı 12.29 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%16.8|1|%25.0|%4.6–69.9|
|%20–30|28|%24.6|3|%10.7|%3.7–27.2|
|%30–40|25|%33.6|11|%44.0|%26.7–62.9|
|%40–50|19|%44.9|6|%31.6|%15.4–54.0|
|%50–60|3|%54.8|2|%66.7|%20.8–93.9|

### son_piyasa · 79 koşu

Brier 0.1940, ağırlıklı mutlak kalibrasyon farkı 14.12 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%16.9|1|%25.0|%4.6–69.9|
|%20–30|27|%24.5|2|%7.4|%2.1–23.4|
|%30–40|26|%33.4|12|%46.2|%28.8–64.5|
|%40–50|19|%45.0|6|%31.6|%15.4–54.0|
|%50–60|3|%54.8|2|%66.7|%20.8–93.9|
