# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 376 koşu

Brier 0.2031, ağırlıklı mutlak kalibrasyon farkı 8.26 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|19|%18.3|1|%5.3|%0.9–24.6|
|%20–30|132|%25.2|26|%19.7|%13.8–27.3|
|%30–40|92|%34.1|28|%30.4|%22.0–40.5|
|%40–50|71|%45.0|27|%38.0|%27.6–49.7|
|%50–60|39|%54.5|14|%35.9|%22.7–51.6|
|%60–70|16|%63.5|6|%37.5|%18.5–61.4|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 376 koşu

Brier 0.2055, ağırlıklı mutlak kalibrasyon farkı 4.70 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|28|%17.8|5|%17.9|%7.9–35.6|
|%20–30|151|%25.0|36|%23.8|%17.7–31.2|
|%30–40|88|%34.4|26|%29.5|%21.0–39.8|
|%40–50|62|%44.6|24|%38.7|%27.6–51.2|
|%50–60|29|%53.5|13|%44.8|%28.4–62.5|
|%60–70|12|%63.0|3|%25.0|%8.9–53.2|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 68 koşu

Brier 0.1815, ağırlıklı mutlak kalibrasyon farkı 8.00 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%17.0|0|%0.0|%0.0–56.2|
|%20–30|26|%25.8|4|%15.4|%6.1–33.5|
|%30–40|17|%33.7|4|%23.5|%9.6–47.3|
|%40–50|16|%44.8|7|%43.8|%23.1–66.8|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A · 68 koşu

Brier 0.1835, ağırlıklı mutlak kalibrasyon farkı 8.99 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.6|0|%0.0|%0.0–56.2|
|%20–30|22|%26.0|2|%9.1|%2.5–27.8|
|%30–40|20|%33.6|6|%30.0|%14.5–51.9|
|%40–50|15|%45.0|6|%40.0|%19.8–64.3|
|%50–60|6|%52.6|3|%50.0|%18.8–81.2|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A_kalibre · 68 koşu

Brier 0.1806, ağırlıklı mutlak kalibrasyon farkı 4.98 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%18.0|0|%0.0|%-0.0–43.4|
|%20–30|34|%25.5|7|%20.6|%10.3–36.8|
|%30–40|13|%35.6|4|%30.8|%12.7–57.6|
|%40–50|14|%43.6|6|%42.9|%21.4–67.4|
|%50–60|2|%53.7|1|%50.0|%9.5–90.5|

### B · 68 koşu

Brier 0.2133, ağırlıklı mutlak kalibrasyon farkı 5.13 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|14|%16.4|4|%28.6|%11.7–54.6|
|%20–30|23|%24.9|6|%26.1|%12.5–46.5|
|%30–40|21|%34.1|7|%33.3|%17.2–54.6|
|%40–50|9|%43.3|3|%33.3|%12.1–64.6|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 68 koşu

Brier 0.2186, ağırlıklı mutlak kalibrasyon farkı 6.07 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|10|%16.6|2|%20.0|%5.7–51.0|
|%20–30|31|%25.2|9|%29.0|%16.1–46.6|
|%30–40|22|%34.3|10|%45.5|%26.9–65.3|
|%40–50|5|%42.8|2|%40.0|%11.8–76.9|

### D · 68 koşu

Brier 0.1903, ağırlıklı mutlak kalibrasyon farkı 12.61 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|13|%17.1|2|%15.4|%4.3–42.2|
|%20–30|28|%25.3|4|%14.3|%5.7–31.5|
|%30–40|21|%34.1|11|%52.4|%32.4–71.7|
|%40–50|6|%42.8|4|%66.7|%30.0–90.3|

### E · 68 koşu

Brier 0.1891, ağırlıklı mutlak kalibrasyon farkı 7.90 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|8|%17.5|1|%12.5|%2.2–47.1|
|%20–30|32|%24.7|6|%18.8|%8.9–35.3|
|%30–40|22|%34.3|10|%45.5|%26.9–65.3|
|%40–50|6|%43.7|2|%33.3|%9.7–70.0|

### S · 68 koşu

Brier 0.2064, ağırlıklı mutlak kalibrasyon farkı 5.55 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|11|%18.2|2|%18.2|%5.1–47.7|
|%20–30|30|%25.1|7|%23.3|%11.8–40.9|
|%30–40|22|%34.3|10|%45.5|%26.9–65.3|
|%40–50|5|%44.3|3|%60.0|%23.1–88.2|

### P · 68 koşu

Brier 0.1925, ağırlıklı mutlak kalibrasyon farkı 11.78 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%16.6|1|%33.3|%6.1–79.2|
|%20–30|25|%24.3|3|%12.0|%4.2–30.0|
|%30–40|21|%33.7|9|%42.9|%24.5–63.5|
|%40–50|16|%44.7|5|%31.2|%14.2–55.6|
|%50–60|3|%54.8|2|%66.7|%20.8–93.9|

### son_piyasa · 68 koşu

Brier 0.1926, ağırlıklı mutlak kalibrasyon farkı 13.91 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%16.6|1|%33.3|%6.1–79.2|
|%20–30|24|%24.1|2|%8.3|%2.3–25.8|
|%30–40|22|%33.4|10|%45.5|%26.9–65.3|
|%40–50|16|%44.8|5|%31.2|%14.2–55.6|
|%50–60|3|%54.8|2|%66.7|%20.8–93.9|
