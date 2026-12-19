# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 339 koşu

Brier 0.2047, ağırlıklı mutlak kalibrasyon farkı 7.29 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%18.2|1|%6.2|%1.1–28.3|
|%20–30|121|%25.2|24|%19.8|%13.7–27.8|
|%30–40|82|%34.1|26|%31.7|%22.6–42.4|
|%40–50|65|%44.9|25|%38.5|%27.6–50.6|
|%50–60|34|%54.8|13|%38.2|%23.9–55.0|
|%60–70|14|%63.7|6|%42.9|%21.4–67.4|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 339 koşu

Brier 0.2064, ağırlıklı mutlak kalibrasyon farkı 4.15 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|24|%18.0|4|%16.7|%6.7–35.9|
|%20–30|142|%25.1|34|%23.9|%17.7–31.6|
|%30–40|76|%34.5|23|%30.3|%21.1–41.3|
|%40–50|54|%44.6|22|%40.7|%28.7–54.0|
|%50–60|26|%53.4|12|%46.2|%28.8–64.5|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 45 koşu

Brier 0.1890, ağırlıklı mutlak kalibrasyon farkı 8.08 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|16|%26.1|2|%12.5|%3.5–36.0|
|%30–40|14|%32.9|4|%28.6|%11.7–54.6|
|%40–50|11|%45.2|5|%45.5|%21.3–72.0|
|%50–60|3|%52.7|2|%66.7|%20.8–93.9|
|%60–70|1|%60.3|1|%100.0|%20.7–100.0|

### A · 45 koşu

Brier 0.1890, ağırlıklı mutlak kalibrasyon farkı 8.08 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|16|%26.1|2|%12.5|%3.5–36.0|
|%30–40|14|%32.9|4|%28.6|%11.7–54.6|
|%40–50|11|%45.2|5|%45.5|%21.3–72.0|
|%50–60|3|%52.7|2|%66.7|%20.8–93.9|
|%60–70|1|%60.3|1|%100.0|%20.7–100.0|

### A_kalibre · 45 koşu

Brier 0.1900, ağırlıklı mutlak kalibrasyon farkı 7.46 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|25|%25.4|5|%20.0|%8.9–39.1|
|%30–40|9|%35.4|3|%33.3|%12.1–64.6|
|%40–50|9|%42.9|5|%55.6|%26.7–81.1|
|%50–60|1|%53.6|1|%100.0|%20.7–100.0|

### B · 45 koşu

Brier 0.2101, ağırlıklı mutlak kalibrasyon farkı 5.90 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%16.4|1|%16.7|%3.0–56.4|
|%20–30|16|%24.6|5|%31.2|%14.2–55.6|
|%30–40|14|%33.5|4|%28.6|%11.7–54.6|
|%40–50|8|%42.8|3|%37.5|%13.7–69.4|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 45 koşu

Brier 0.2139, ağırlıklı mutlak kalibrasyon farkı 3.90 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%16.8|1|%25.0|%4.6–69.9|
|%20–30|22|%25.5|6|%27.3|%13.2–48.2|
|%30–40|15|%34.9|6|%40.0|%19.8–64.3|
|%40–50|4|%43.4|2|%50.0|%15.0–85.0|

### D · 45 koşu

Brier 0.1859, ağırlıklı mutlak kalibrasyon farkı 13.17 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%18.3|1|%20.0|%3.6–62.4|
|%20–30|20|%25.3|2|%10.0|%2.8–30.1|
|%30–40|16|%34.4|8|%50.0|%28.0–72.0|
|%40–50|4|%42.6|2|%50.0|%15.0–85.0|

### E · 45 koşu

Brier 0.1763, ağırlıklı mutlak kalibrasyon farkı 11.34 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.1|0|%0.0|%0.0–49.0|
|%20–30|21|%25.1|3|%14.3|%5.0–34.6|
|%30–40|15|%33.9|7|%46.7|%24.8–69.9|
|%40–50|5|%43.7|2|%40.0|%11.8–76.9|

### S · 45 koşu

Brier 0.1996, ağırlıklı mutlak kalibrasyon farkı 9.19 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%18.3|1|%20.0|%3.6–62.4|
|%20–30|22|%25.5|4|%18.2|%7.3–38.5|
|%30–40|15|%34.7|7|%46.7|%24.8–69.9|
|%40–50|3|%45.3|2|%66.7|%20.8–93.9|

### P · 45 koşu

Brier 0.1933, ağırlıklı mutlak kalibrasyon farkı 12.46 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|21|%24.8|3|%14.3|%5.0–34.6|
|%30–40|12|%33.6|6|%50.0|%25.4–74.6|
|%40–50|11|%45.2|4|%36.4|%15.2–64.6|
|%50–60|1|%52.1|1|%100.0|%20.7–100.0|

### son_piyasa · 45 koşu

Brier 0.1934, ağırlıklı mutlak kalibrasyon farkı 15.69 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|20|%24.6|2|%10.0|%2.8–30.1|
|%30–40|13|%33.1|7|%53.8|%29.1–76.8|
|%40–50|11|%45.2|4|%36.4|%15.2–64.6|
|%50–60|1|%52.1|1|%100.0|%20.7–100.0|
