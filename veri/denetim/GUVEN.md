# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 312 koşu

Brier 0.2048, ağırlıklı mutlak kalibrasyon farkı 8.12 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|15|%18.4|1|%6.7|%1.2–29.8|
|%20–30|109|%25.1|21|%19.3|%13.0–27.7|
|%30–40|78|%34.2|25|%32.1|%22.7–43.0|
|%40–50|58|%45.0|21|%36.2|%25.1–49.1|
|%50–60|32|%55.0|12|%37.5|%22.9–54.7|
|%60–70|13|%63.9|5|%38.5|%17.7–64.5|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 312 koşu

Brier 0.2056, ağırlıklı mutlak kalibrasyon farkı 5.29 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|23|%18.0|4|%17.4|%7.0–37.1|
|%20–30|128|%25.2|31|%24.2|%17.6–32.3|
|%30–40|72|%34.6|21|%29.2|%19.9–40.5|
|%40–50|47|%44.6|17|%36.2|%24.0–50.5|
|%50–60|25|%53.5|11|%44.0|%26.7–62.9|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 29 koşu

Brier 0.1807, ağırlıklı mutlak kalibrasyon farkı 12.51 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|10|%25.6|1|%10.0|%1.8–40.4|
|%30–40|12|%32.8|3|%25.0|%8.9–53.2|
|%40–50|6|%44.9|2|%33.3|%9.7–70.0|
|%50–60|1|%56.3|1|%100.0|%20.7–100.0|

### A · 29 koşu

Brier 0.1807, ağırlıklı mutlak kalibrasyon farkı 12.51 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|10|%25.6|1|%10.0|%1.8–40.4|
|%30–40|12|%32.8|3|%25.0|%8.9–53.2|
|%40–50|6|%44.9|2|%33.3|%9.7–70.0|
|%50–60|1|%56.3|1|%100.0|%20.7–100.0|

### A_kalibre · 29 koşu

Brier 0.1764, ağırlıklı mutlak kalibrasyon farkı 5.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|18|%25.8|4|%22.2|%9.0–45.2|
|%30–40|6|%34.8|2|%33.3|%9.7–70.0|
|%40–50|4|%42.8|1|%25.0|%4.6–69.9|

### B · 29 koşu

Brier 0.1837, ağırlıklı mutlak kalibrasyon farkı 12.53 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%17.6|0|%0.0|%0.0–56.2|
|%20–30|9|%25.0|3|%33.3|%12.1–64.6|
|%30–40|10|%33.4|1|%10.0|%1.8–40.4|
|%40–50|7|%42.6|3|%42.9|%15.8–75.0|

### C · 29 koşu

Brier 0.1978, ağırlıklı mutlak kalibrasyon farkı 6.27 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%16.7|1|%33.3|%6.1–79.2|
|%20–30|15|%26.5|4|%26.7|%10.9–52.0|
|%30–40|9|%34.8|2|%22.2|%6.3–54.7|
|%40–50|2|%42.1|1|%50.0|%9.5–90.5|

### D · 29 koşu

Brier 0.1657, ağırlıklı mutlak kalibrasyon farkı 10.23 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.2|0|%0.0|%0.0–56.2|
|%20–30|13|%25.4|2|%15.4|%4.3–42.2|
|%30–40|10|%34.1|3|%30.0|%10.8–60.3|
|%40–50|3|%42.9|2|%66.7|%20.8–93.9|

### E · 29 koşu

Brier 0.1610, ağırlıklı mutlak kalibrasyon farkı 9.06 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.1|0|%0.0|%0.0–56.2|
|%20–30|13|%26.2|2|%15.4|%4.3–42.2|
|%30–40|10|%34.2|3|%30.0|%10.8–60.3|
|%40–50|3|%41.9|1|%33.3|%6.1–79.2|

### S · 29 koşu

Brier 0.1904, ağırlıklı mutlak kalibrasyon farkı 8.54 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.2|1|%25.0|%4.6–69.9|
|%20–30|13|%26.3|2|%15.4|%4.3–42.2|
|%30–40|12|%35.2|5|%41.7|%19.3–68.0|

### P · 29 koşu

Brier 0.1803, ağırlıklı mutlak kalibrasyon farkı 14.36 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|14|%24.8|2|%14.3|%4.0–39.9|
|%30–40|9|%33.4|4|%44.4|%18.9–73.3|
|%40–50|6|%45.1|1|%16.7|%3.0–56.4|

### son_piyasa · 29 koşu

Brier 0.1808, ağırlıklı mutlak kalibrasyon farkı 19.35 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|13|%24.5|1|%7.7|%1.4–33.3|
|%30–40|10|%32.8|5|%50.0|%23.7–76.3|
|%40–50|6|%45.2|1|%16.7|%3.0–56.4|
