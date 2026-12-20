# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 350 koşu

Brier 0.2049, ağırlıklı mutlak kalibrasyon farkı 7.68 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%18.2|1|%6.2|%1.1–28.3|
|%20–30|124|%25.2|25|%20.2|%14.0–28.1|
|%30–40|86|%34.1|26|%30.2|%21.5–40.6|
|%40–50|66|%44.9|26|%39.4|%28.5–51.5|
|%50–60|36|%54.6|13|%36.1|%22.5–52.4|
|%60–70|15|%63.5|6|%40.0|%19.8–64.3|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 350 koşu

Brier 0.2064, ağırlıklı mutlak kalibrasyon farkı 4.25 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|25|%17.9|4|%16.0|%6.4–34.7|
|%20–30|145|%25.1|35|%24.1|%17.9–31.7|
|%30–40|80|%34.5|24|%30.0|%21.1–40.8|
|%40–50|55|%44.6|23|%41.8|%29.7–55.0|
|%50–60|28|%53.4|12|%42.9|%26.5–60.9|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 50 koşu

Brier 0.1937, ağırlıklı mutlak kalibrasyon farkı 8.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|17|%25.9|2|%11.8|%3.3–34.3|
|%30–40|15|%33.4|4|%26.7|%10.9–52.0|
|%40–50|12|%45.0|6|%50.0|%25.4–74.6|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A · 50 koşu

Brier 0.1937, ağırlıklı mutlak kalibrasyon farkı 8.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|17|%25.9|2|%11.8|%3.3–34.3|
|%30–40|15|%33.4|4|%26.7|%10.9–52.0|
|%40–50|12|%45.0|6|%50.0|%25.4–74.6|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A_kalibre · 50 koşu

Brier 0.1925, ağırlıklı mutlak kalibrasyon farkı 5.18 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|2|%19.4|0|%0.0|%0.0–65.8|
|%20–30|25|%25.4|5|%20.0|%8.9–39.1|
|%30–40|11|%35.5|4|%36.4|%15.2–64.6|
|%40–50|10|%43.4|5|%50.0|%23.7–76.3|
|%50–60|2|%53.7|1|%50.0|%9.5–90.5|

### B · 50 koşu

Brier 0.2065, ağırlıklı mutlak kalibrasyon farkı 4.68 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%16.4|1|%16.7|%3.0–56.4|
|%20–30|18|%24.7|5|%27.8|%12.5–50.9|
|%30–40|16|%33.9|5|%31.2|%14.2–55.6|
|%40–50|9|%43.3|3|%33.3|%12.1–64.6|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 50 koşu

Brier 0.2113, ağırlıklı mutlak kalibrasyon farkı 3.16 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%16.7|1|%20.0|%3.6–62.4|
|%20–30|24|%25.6|7|%29.2|%14.9–49.2|
|%30–40|16|%34.9|6|%37.5|%18.5–61.4|
|%40–50|5|%42.8|2|%40.0|%11.8–76.9|

### D · 50 koşu

Brier 0.1876, ağırlıklı mutlak kalibrasyon farkı 11.42 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%18.5|1|%16.7|%3.0–56.4|
|%20–30|22|%25.3|3|%13.6|%4.7–33.3|
|%30–40|17|%34.2|8|%47.1|%26.2–69.0|
|%40–50|5|%42.8|3|%60.0|%23.1–88.2|

### E · 50 koşu

Brier 0.1829, ağırlıklı mutlak kalibrasyon farkı 11.82 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.1|0|%0.0|%0.0–49.0|
|%20–30|24|%25.2|4|%16.7|%6.7–35.9|
|%30–40|16|%34.3|8|%50.0|%28.0–72.0|
|%40–50|6|%43.7|2|%33.3|%9.7–70.0|

### S · 50 koşu

Brier 0.2037, ağırlıklı mutlak kalibrasyon farkı 6.86 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%18.3|1|%20.0|%3.6–62.4|
|%20–30|24|%25.3|5|%20.8|%9.2–40.5|
|%30–40|16|%34.5|7|%43.8|%23.1–66.8|
|%40–50|5|%44.3|3|%60.0|%23.1–88.2|

### P · 50 koşu

Brier 0.1968, ağırlıklı mutlak kalibrasyon farkı 10.22 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.2|0|%0.0|%0.0–79.3|
|%20–30|21|%24.8|3|%14.3|%5.0–34.6|
|%30–40|14|%34.0|7|%50.0|%26.8–73.2|
|%40–50|12|%45.3|5|%41.7|%19.3–68.0|
|%50–60|2|%53.5|1|%50.0|%9.5–90.5|

### son_piyasa · 50 koşu

Brier 0.1969, ağırlıklı mutlak kalibrasyon farkı 13.13 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.2|0|%0.0|%0.0–79.3|
|%20–30|20|%24.6|2|%10.0|%2.8–30.1|
|%30–40|15|%33.5|8|%53.3|%30.1–75.2|
|%40–50|12|%45.3|5|%41.7|%19.3–68.0|
|%50–60|2|%53.5|1|%50.0|%9.5–90.5|
