# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 298 koşu

Brier 0.2070, ağırlıklı mutlak kalibrasyon farkı 7.93 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|15|%18.4|1|%6.7|%1.2–29.8|
|%20–30|106|%25.1|20|%18.9|%12.6–27.4|
|%30–40|71|%34.3|25|%35.2|%25.1–46.8|
|%40–50|55|%44.9|21|%38.2|%26.5–51.4|
|%50–60|31|%55.0|11|%35.5|%21.1–53.1|
|%60–70|13|%63.9|5|%38.5|%17.7–64.5|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 298 koşu

Brier 0.2097, ağırlıklı mutlak kalibrasyon farkı 4.74 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|23|%18.0|4|%17.4|%7.0–37.1|
|%20–30|121|%25.1|31|%25.6|%18.7–34.1|
|%30–40|69|%34.7|21|%30.4|%20.8–42.1|
|%40–50|43|%44.5|16|%37.2|%24.4–52.1|
|%50–60|25|%53.5|11|%44.0|%26.7–62.9|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 15 koşu

Brier 0.2013, ağırlıklı mutlak kalibrasyon farkı 25.58 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|7|%25.8|0|%0.0|%0.0–35.4|
|%30–40|5|%33.1|3|%60.0|%23.1–88.2|
|%40–50|3|%43.6|2|%66.7|%20.8–93.9|

### A · 15 koşu

Brier 0.2013, ağırlıklı mutlak kalibrasyon farkı 25.58 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|7|%25.8|0|%0.0|%0.0–35.4|
|%30–40|5|%33.1|3|%60.0|%23.1–88.2|
|%40–50|3|%43.6|2|%66.7|%20.8–93.9|

### A_kalibre · 15 koşu

Brier 0.2064, ağırlıklı mutlak kalibrasyon farkı 13.06 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|10|%25.8|3|%30.0|%10.8–60.3|
|%30–40|3|%36.1|2|%66.7|%20.8–93.9|
|%40–50|1|%41.9|0|%0.0|%0.0–79.3|

### B · 15 koşu

Brier 0.2458, ağırlıklı mutlak kalibrasyon farkı 20.71 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|6|%25.3|3|%50.0|%18.8–81.2|
|%30–40|5|%33.9|1|%20.0|%3.6–62.4|
|%40–50|3|%42.4|2|%66.7|%20.8–93.9|

### C · 15 koşu

Brier 0.2915, ağırlıklı mutlak kalibrasyon farkı 21.02 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.6|1|%100.0|%20.7–100.0|
|%20–30|8|%27.8|4|%50.0|%21.5–78.5|
|%30–40|4|%35.0|1|%25.0|%4.6–69.9|
|%40–50|2|%42.1|1|%50.0|%9.5–90.5|

### D · 15 koşu

Brier 0.2010, ağırlıklı mutlak kalibrasyon farkı 12.50 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.2|0|%0.0|%0.0–79.3|
|%20–30|6|%25.4|1|%16.7|%3.0–56.4|
|%30–40|6|%33.7|3|%50.0|%18.8–81.2|
|%40–50|2|%40.8|1|%50.0|%9.5–90.5|

### E · 15 koşu

Brier 0.2152, ağırlıklı mutlak kalibrasyon farkı 13.62 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.4|0|%0.0|%0.0–79.3|
|%20–30|8|%27.4|2|%25.0|%7.1–59.1|
|%30–40|5|%34.8|3|%60.0|%23.1–88.2|
|%40–50|1|%41.9|0|%0.0|%0.0–79.3|

### S · 15 koşu

Brier 0.2768, ağırlıklı mutlak kalibrasyon farkı 16.40 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%18.2|1|%100.0|%20.7–100.0|
|%20–30|7|%26.9|2|%28.6|%8.2–64.1|
|%30–40|7|%35.3|4|%57.1|%25.0–84.2|

### P · 15 koşu

Brier 0.2386, ağırlıklı mutlak kalibrasyon farkı 20.92 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|7|%23.9|2|%28.6|%8.2–64.1|
|%30–40|6|%34.4|4|%66.7|%30.0–90.3|
|%40–50|2|%43.6|0|%0.0|%0.0–65.8|

### son_piyasa · 15 koşu

Brier 0.2396, ağırlıklı mutlak kalibrasyon farkı 26.17 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|6|%23.1|1|%16.7|%3.0–56.4|
|%30–40|7|%33.3|5|%71.4|%35.9–91.8|
|%40–50|2|%43.6|0|%0.0|%0.0–65.8|
