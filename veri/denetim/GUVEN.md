# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 362 koşu

Brier 0.2034, ağırlıklı mutlak kalibrasyon farkı 8.01 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|17|%18.3|1|%5.9|%1.0–27.0|
|%20–30|128|%25.2|25|%19.5|%13.6–27.2|
|%30–40|89|%34.1|27|%30.3|%21.8–40.5|
|%40–50|69|%44.9|27|%39.1|%28.5–50.9|
|%50–60|37|%54.5|13|%35.1|%21.8–51.2|
|%60–70|15|%63.5|6|%40.0|%19.8–64.3|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 362 koşu

Brier 0.2046, ağırlıklı mutlak kalibrasyon farkı 4.67 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|26|%18.0|4|%15.4|%6.1–33.5|
|%20–30|147|%25.1|35|%23.8|%17.6–31.3|
|%30–40|85|%34.4|25|%29.4|%20.8–39.8|
|%40–50|59|%44.6|24|%40.7|%29.1–53.4|
|%50–60|28|%53.4|12|%42.9|%26.5–60.9|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 56 koşu

Brier 0.1892, ağırlıklı mutlak kalibrasyon farkı 8.85 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%18.0|0|%0.0|%0.0–79.3|
|%20–30|21|%26.1|3|%14.3|%5.0–34.6|
|%30–40|16|%33.7|4|%25.0|%10.2–49.5|
|%40–50|12|%45.0|6|%50.0|%25.4–74.6|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A · 56 koşu

Brier 0.1899, ağırlıklı mutlak kalibrasyon farkı 7.74 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|19|%26.2|2|%10.5|%2.9–31.4|
|%30–40|17|%33.4|5|%29.4|%13.3–53.1|
|%40–50|13|%44.8|6|%46.2|%23.2–70.9|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A_kalibre · 56 koşu

Brier 0.1881, ağırlıklı mutlak kalibrasyon farkı 5.41 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%19.0|0|%0.0|%0.0–56.2|
|%20–30|29|%25.6|6|%20.7|%9.8–38.4|
|%30–40|12|%35.7|4|%33.3|%13.8–60.9|
|%40–50|10|%43.4|5|%50.0|%23.7–76.3|
|%50–60|2|%53.7|1|%50.0|%9.5–90.5|

### B · 56 koşu

Brier 0.2003, ağırlıklı mutlak kalibrasyon farkı 3.87 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|10|%16.6|2|%20.0|%5.7–51.0|
|%20–30|20|%24.7|5|%25.0|%11.2–46.9|
|%30–40|16|%33.9|5|%31.2|%14.2–55.6|
|%40–50|9|%43.3|3|%33.3|%12.1–64.6|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 56 koşu

Brier 0.2052, ağırlıklı mutlak kalibrasyon farkı 2.70 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|7|%16.7|1|%14.3|%2.6–51.3|
|%20–30|27|%25.5|8|%29.6|%15.9–48.5|
|%30–40|17|%34.7|6|%35.3|%17.3–58.7|
|%40–50|5|%42.8|2|%40.0|%11.8–76.9|

### D · 56 koşu

Brier 0.1856, ağırlıklı mutlak kalibrasyon farkı 11.34 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|10|%17.9|2|%20.0|%5.7–51.0|
|%20–30|24|%25.4|3|%12.5|%4.3–31.0|
|%30–40|17|%34.2|8|%47.1|%26.2–69.0|
|%40–50|5|%42.8|3|%60.0|%23.1–88.2|

### E · 56 koşu

Brier 0.1789, ağırlıklı mutlak kalibrasyon farkı 10.09 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%18.1|0|%0.0|%-0.0–43.4|
|%20–30|28|%24.7|5|%17.9|%7.9–35.6|
|%30–40|17|%34.0|8|%47.1|%26.2–69.0|
|%40–50|6|%43.7|2|%33.3|%9.7–70.0|

### S · 56 koşu

Brier 0.1962, ağırlıklı mutlak kalibrasyon farkı 5.36 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|7|%18.4|1|%14.3|%2.6–51.3|
|%20–30|27|%25.1|6|%22.2|%10.6–40.8|
|%30–40|17|%34.4|7|%41.2|%21.6–64.0|
|%40–50|5|%44.3|3|%60.0|%23.1–88.2|

### P · 56 koşu

Brier 0.1937, ağırlıklı mutlak kalibrasyon farkı 9.82 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.2|0|%0.0|%0.0–79.3|
|%20–30|22|%24.6|3|%13.6|%4.7–33.3|
|%30–40|18|%33.4|8|%44.4|%24.6–66.3|
|%40–50|13|%45.1|5|%38.5|%17.7–64.5|
|%50–60|2|%53.5|1|%50.0|%9.5–90.5|

### son_piyasa · 56 koşu

Brier 0.1939, ağırlıklı mutlak kalibrasyon farkı 12.41 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.2|0|%0.0|%0.0–79.3|
|%20–30|21|%24.4|2|%9.5|%2.7–28.9|
|%30–40|19|%33.1|9|%47.4|%27.3–68.3|
|%40–50|13|%45.2|5|%38.5|%17.7–64.5|
|%50–60|2|%53.5|1|%50.0|%9.5–90.5|
