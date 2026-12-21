# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 354 koşu

Brier 0.2038, ağırlıklı mutlak kalibrasyon farkı 7.94 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|17|%18.3|1|%5.9|%1.0–27.0|
|%20–30|126|%25.2|25|%19.8|%13.8–27.7|
|%30–40|86|%34.1|26|%30.2|%21.5–40.6|
|%40–50|66|%44.9|26|%39.4|%28.5–51.5|
|%50–60|37|%54.5|13|%35.1|%21.8–51.2|
|%60–70|15|%63.5|6|%40.0|%19.8–64.3|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 354 koşu

Brier 0.2052, ağırlıklı mutlak kalibrasyon farkı 4.54 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|25|%17.9|4|%16.0|%6.4–34.7|
|%20–30|147|%25.1|35|%23.8|%17.6–31.3|
|%30–40|81|%34.5|24|%29.6|%20.8–40.3|
|%40–50|56|%44.6|23|%41.1|%29.2–54.1|
|%50–60|28|%53.4|12|%42.9|%26.5–60.9|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 52 koşu

Brier 0.1883, ağırlıklı mutlak kalibrasyon farkı 9.16 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%18.0|0|%0.0|%0.0–79.3|
|%20–30|18|%25.9|2|%11.1|%3.1–32.8|
|%30–40|15|%33.4|4|%26.7|%10.9–52.0|
|%40–50|12|%45.0|6|%50.0|%25.4–74.6|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A · 52 koşu

Brier 0.1887, ağırlıklı mutlak kalibrasyon farkı 9.25 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|18|%26.1|2|%11.1|%3.1–32.8|
|%30–40|15|%33.4|4|%26.7|%10.9–52.0|
|%40–50|12|%45.0|6|%50.0|%25.4–74.6|
|%50–60|4|%52.2|2|%50.0|%15.0–85.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A_kalibre · 52 koşu

Brier 0.1871, ağırlıklı mutlak kalibrasyon farkı 5.83 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%19.0|0|%0.0|%0.0–56.2|
|%20–30|26|%25.5|5|%19.2|%8.5–37.9|
|%30–40|11|%35.5|4|%36.4|%15.2–64.6|
|%40–50|10|%43.4|5|%50.0|%23.7–76.3|
|%50–60|2|%53.7|1|%50.0|%9.5–90.5|

### B · 52 koşu

Brier 0.2000, ağırlıklı mutlak kalibrasyon farkı 4.37 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|7|%16.5|1|%14.3|%2.6–51.3|
|%20–30|19|%24.5|5|%26.3|%11.8–48.8|
|%30–40|16|%33.9|5|%31.2|%14.2–55.6|
|%40–50|9|%43.3|3|%33.3|%12.1–64.6|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 52 koşu

Brier 0.2061, ağırlıklı mutlak kalibrasyon farkı 1.97 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%16.7|1|%20.0|%3.6–62.4|
|%20–30|26|%25.7|7|%26.9|%13.7–46.1|
|%30–40|16|%34.9|6|%37.5|%18.5–61.4|
|%40–50|5|%42.8|2|%40.0|%11.8–76.9|

### D · 52 koşu

Brier 0.1825, ağırlıklı mutlak kalibrasyon farkı 11.85 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|7|%18.6|1|%14.3|%2.6–51.3|
|%20–30|23|%25.3|3|%13.0|%4.5–32.1|
|%30–40|17|%34.2|8|%47.1|%26.2–69.0|
|%40–50|5|%42.8|3|%60.0|%23.1–88.2|

### E · 52 koşu

Brier 0.1776, ağırlıklı mutlak kalibrasyon farkı 12.20 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.1|0|%0.0|%0.0–49.0|
|%20–30|26|%24.9|4|%15.4|%6.1–33.5|
|%30–40|16|%34.3|8|%50.0|%28.0–72.0|
|%40–50|6|%43.7|2|%33.3|%9.7–70.0|

### S · 52 koşu

Brier 0.1976, ağırlıklı mutlak kalibrasyon farkı 7.09 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%18.6|1|%16.7|%3.0–56.4|
|%20–30|25|%25.2|5|%20.0|%8.9–39.1|
|%30–40|16|%34.5|7|%43.8|%23.1–66.8|
|%40–50|5|%44.3|3|%60.0|%23.1–88.2|

### P · 52 koşu

Brier 0.1920, ağırlıklı mutlak kalibrasyon farkı 9.62 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.2|0|%0.0|%0.0–79.3|
|%20–30|22|%24.6|3|%13.6|%4.7–33.3|
|%30–40|15|%33.9|7|%46.7|%24.8–69.9|
|%40–50|12|%45.3|5|%41.7|%19.3–68.0|
|%50–60|2|%53.5|1|%50.0|%9.5–90.5|

### son_piyasa · 52 koşu

Brier 0.1922, ağırlıklı mutlak kalibrasyon farkı 12.42 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%17.2|0|%0.0|%0.0–79.3|
|%20–30|21|%24.4|2|%9.5|%2.7–28.9|
|%30–40|16|%33.4|8|%50.0|%28.0–72.0|
|%40–50|12|%45.3|5|%41.7|%19.3–68.0|
|%50–60|2|%53.5|1|%50.0|%9.5–90.5|
