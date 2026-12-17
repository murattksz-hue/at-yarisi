# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 319 koşu

Brier 0.2040, ağırlıklı mutlak kalibrasyon farkı 7.73 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%18.2|1|%6.2|%1.1–28.3|
|%20–30|112|%25.1|22|%19.6|%13.3–28.0|
|%30–40|79|%34.1|25|%31.6|%22.4–42.5|
|%40–50|58|%45.0|21|%36.2|%25.1–49.1|
|%50–60|33|%54.9|13|%39.4|%24.7–56.3|
|%60–70|14|%63.7|6|%42.9|%21.4–67.4|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 319 koşu

Brier 0.2053, ağırlıklı mutlak kalibrasyon farkı 4.91 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|24|%18.0|4|%16.7|%6.7–35.9|
|%20–30|131|%25.1|32|%24.4|%17.9–32.4|
|%30–40|73|%34.5|21|%28.8|%19.7–40.0|
|%40–50|48|%44.7|18|%37.5|%25.2–51.6|
|%50–60|26|%53.4|12|%46.2|%28.8–64.5|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 31 koşu

Brier 0.1817, ağırlıklı mutlak kalibrasyon farkı 14.54 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|10|%25.6|1|%10.0|%1.8–40.4|
|%30–40|12|%32.8|3|%25.0|%8.9–53.2|
|%40–50|6|%44.9|2|%33.3|%9.7–70.0|
|%50–60|2|%53.9|2|%100.0|%34.2–100.0|
|%60–70|1|%60.3|1|%100.0|%20.7–100.0|

### A · 31 koşu

Brier 0.1817, ağırlıklı mutlak kalibrasyon farkı 14.54 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|10|%25.6|1|%10.0|%1.8–40.4|
|%30–40|12|%32.8|3|%25.0|%8.9–53.2|
|%40–50|6|%44.9|2|%33.3|%9.7–70.0|
|%50–60|2|%53.9|2|%100.0|%34.2–100.0|
|%60–70|1|%60.3|1|%100.0|%20.7–100.0|

### A_kalibre · 31 koşu

Brier 0.1822, ağırlıklı mutlak kalibrasyon farkı 4.96 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|1|%19.9|0|%0.0|%0.0–79.3|
|%20–30|18|%25.8|4|%22.2|%9.0–45.2|
|%30–40|6|%34.8|2|%33.3|%9.7–70.0|
|%40–50|5|%43.0|2|%40.0|%11.8–76.9|
|%50–60|1|%53.6|1|%100.0|%20.7–100.0|

### B · 31 koşu

Brier 0.1970, ağırlıklı mutlak kalibrasyon farkı 15.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%17.6|0|%0.0|%0.0–56.2|
|%20–30|10|%24.9|4|%40.0|%16.8–68.7|
|%30–40|10|%33.4|1|%10.0|%1.8–40.4|
|%40–50|7|%42.6|3|%42.9|%15.8–75.0|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 31 koşu

Brier 0.2090, ağırlıklı mutlak kalibrasyon farkı 5.52 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%16.7|1|%33.3|%6.1–79.2|
|%20–30|15|%26.5|4|%26.7|%10.9–52.0|
|%30–40|10|%34.7|3|%30.0|%10.8–60.3|
|%40–50|3|%43.0|2|%66.7|%20.8–93.9|

### D · 31 koşu

Brier 0.1800, ağırlıklı mutlak kalibrasyon farkı 10.94 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.2|0|%0.0|%0.0–56.2|
|%20–30|13|%25.4|2|%15.4|%4.3–42.2|
|%30–40|12|%34.7|5|%41.7|%19.3–68.0|
|%40–50|3|%42.9|2|%66.7|%20.8–93.9|

### E · 31 koşu

Brier 0.1740, ağırlıklı mutlak kalibrasyon farkı 7.98 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.1|0|%0.0|%0.0–56.2|
|%20–30|13|%26.2|2|%15.4|%4.3–42.2|
|%30–40|11|%33.9|4|%36.4|%15.2–64.6|
|%40–50|4|%43.8|2|%50.0|%15.0–85.0|

### S · 31 koşu

Brier 0.2041, ağırlıklı mutlak kalibrasyon farkı 7.33 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%18.2|1|%25.0|%4.6–69.9|
|%20–30|14|%26.4|3|%21.4|%7.6–47.6|
|%30–40|12|%35.2|5|%41.7|%19.3–68.0|
|%40–50|1|%47.7|1|%100.0|%20.7–100.0|

### P · 31 koşu

Brier 0.1850, ağırlıklı mutlak kalibrasyon farkı 13.28 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|14|%24.8|2|%14.3|%4.0–39.9|
|%30–40|9|%33.4|4|%44.4|%18.9–73.3|
|%40–50|7|%45.5|2|%28.6|%8.2–64.1|
|%50–60|1|%52.1|1|%100.0|%20.7–100.0|

### son_piyasa · 31 koşu

Brier 0.1855, ağırlıklı mutlak kalibrasyon farkı 17.94 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%20–30|13|%24.5|1|%7.7|%1.4–33.3|
|%30–40|10|%32.8|5|%50.0|%23.7–76.3|
|%40–50|7|%45.5|2|%28.6|%8.2–64.1|
|%50–60|1|%52.1|1|%100.0|%20.7–100.0|
