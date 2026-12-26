# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 419 koşu

Brier 0.2043, ağırlıklı mutlak kalibrasyon farkı 8.06 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|22|%18.4|1|%4.5|%0.8–21.8|
|%20–30|143|%25.3|28|%19.6|%13.9–26.8|
|%30–40|109|%34.3|34|%31.2|%23.3–40.4|
|%40–50|78|%44.9|31|%39.7|%29.6–50.8|
|%50–60|40|%54.4|14|%35.0|%22.1–50.5|
|%60–70|19|%63.7|7|%36.8|%19.1–59.0|
|%70–80|5|%75.0|2|%40.0|%11.8–76.9|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 419 koşu

Brier 0.2059, ağırlıklı mutlak kalibrasyon farkı 4.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|33|%17.9|6|%18.2|%8.6–34.4|
|%20–30|162|%25.0|36|%22.2|%16.5–29.2|
|%30–40|105|%34.4|34|%32.4|%24.2–41.8|
|%40–50|69|%44.5|27|%39.1|%28.5–50.9|
|%50–60|30|%53.6|13|%43.3|%27.4–60.8|
|%60–70|13|%63.2|4|%30.8|%12.7–57.6|
|%70–80|6|%75.5|3|%50.0|%18.8–81.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 103 koşu

Brier 0.1890, ağırlıklı mutlak kalibrasyon farkı 6.38 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%17.6|0|%0.0|%0.0–39.0|
|%20–30|37|%25.7|6|%16.2|%7.7–31.1|
|%30–40|31|%33.8|10|%32.3|%18.6–49.9|
|%40–50|20|%44.2|9|%45.0|%25.8–65.8|
|%50–60|6|%53.2|2|%33.3|%9.7–70.0|
|%60–70|3|%61.5|2|%66.7|%20.8–93.9|

### A · 103 koşu

Brier 0.1916, ağırlıklı mutlak kalibrasyon farkı 8.91 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|5|%19.0|0|%0.0|%-0.0–43.4|
|%20–30|31|%26.0|3|%9.7|%3.3–24.9|
|%30–40|34|%34.6|11|%32.4|%19.1–49.2|
|%40–50|21|%44.9|10|%47.6|%28.3–67.6|
|%50–60|7|%52.6|3|%42.9|%15.8–75.0|
|%60–70|5|%63.3|2|%40.0|%11.8–76.9|

### A_kalibre · 103 koşu

Brier 0.1885, ağırlıklı mutlak kalibrasyon farkı 6.14 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|8|%18.1|0|%0.0|%0.0–32.4|
|%20–30|45|%25.5|9|%20.0|%10.9–33.8|
|%30–40|27|%34.7|10|%37.0|%21.5–55.8|
|%40–50|18|%43.2|8|%44.4|%24.6–66.3|
|%50–60|4|%54.4|1|%25.0|%4.6–69.9|
|%60–70|1|%62.4|1|%100.0|%20.7–100.0|

### B · 103 koşu

Brier 0.2102, ağırlıklı mutlak kalibrasyon farkı 3.02 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|19|%16.9|5|%26.3|%11.8–48.8|
|%20–30|35|%25.3|9|%25.7|%14.2–42.1|
|%30–40|34|%34.2|11|%32.4|%19.1–49.2|
|%40–50|14|%43.6|6|%42.9|%21.4–67.4|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 103 koşu

Brier 0.2053, ağırlıklı mutlak kalibrasyon farkı 2.34 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|13|%16.3|3|%23.1|%8.2–50.3|
|%20–30|46|%25.2|12|%26.1|%15.6–40.3|
|%30–40|34|%33.8|12|%35.3|%21.5–52.1|
|%40–50|10|%43.6|5|%50.0|%23.7–76.3|

### D · 103 koşu

Brier 0.1998, ağırlıklı mutlak kalibrasyon farkı 7.65 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%16.8|3|%18.8|%6.6–43.0|
|%20–30|51|%25.2|11|%21.6|%12.5–34.6|
|%30–40|26|%34.2|13|%50.0|%32.1–67.9|
|%40–50|9|%42.8|5|%55.6|%26.7–81.1|
|%50–60|1|%52.2|1|%100.0|%20.7–100.0|

### E · 103 koşu

Brier 0.1889, ağırlıklı mutlak kalibrasyon farkı 7.17 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|10|%17.4|1|%10.0|%1.8–40.4|
|%20–30|50|%24.9|9|%18.0|%9.8–30.8|
|%30–40|33|%34.4|14|%42.4|%27.2–59.2|
|%40–50|9|%44.0|4|%44.4|%18.9–73.3|
|%50–60|1|%51.8|1|%100.0|%20.7–100.0|

### S · 103 koşu

Brier 0.2086, ağırlıklı mutlak kalibrasyon farkı 4.20 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|14|%18.3|2|%14.3|%4.0–39.9|
|%20–30|49|%25.4|14|%28.6|%17.8–42.4|
|%30–40|30|%34.4|11|%36.7|%21.9–54.5|
|%40–50|10|%44.7|6|%60.0|%31.3–83.2|

### P · 103 koşu

Brier 0.1939, ağırlıklı mutlak kalibrasyon farkı 11.31 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%17.5|1|%16.7|%3.0–56.4|
|%20–30|34|%24.6|3|%8.8|%3.0–23.0|
|%30–40|36|%33.9|16|%44.4|%29.5–60.4|
|%40–50|22|%44.8|8|%36.4|%19.7–57.0|
|%50–60|4|%55.4|2|%50.0|%15.0–85.0|
|%60–70|1|%65.8|1|%100.0|%20.7–100.0|

### son_piyasa · 103 koşu

Brier 0.1941, ağırlıklı mutlak kalibrasyon farkı 12.73 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%17.5|1|%16.7|%3.0–56.4|
|%20–30|33|%24.5|2|%6.1|%1.7–19.6|
|%30–40|37|%33.7|17|%45.9|%31.0–61.6|
|%40–50|22|%44.8|8|%36.4|%19.7–57.0|
|%50–60|4|%55.4|2|%50.0|%15.0–85.0|
|%60–70|1|%65.8|1|%100.0|%20.7–100.0|
