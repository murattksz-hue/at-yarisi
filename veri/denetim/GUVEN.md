# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 434 koşu

Brier 0.2088, ağırlıklı mutlak kalibrasyon farkı 6.84 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|24|%18.5|2|%8.3|%2.3–25.8|
|%20–30|146|%25.3|30|%20.5|%14.8–27.8|
|%30–40|112|%34.3|37|%33.0|%25.0–42.2|
|%40–50|81|%44.9|33|%40.7|%30.7–51.6|
|%50–60|42|%54.4|15|%35.7|%23.0–50.8|
|%60–70|21|%63.8|8|%38.1|%20.8–59.1|
|%70–80|5|%75.0|2|%40.0|%11.8–76.9|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 434 koşu

Brier 0.2102, ağırlıklı mutlak kalibrasyon farkı 4.08 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|34|%17.9|7|%20.6|%10.3–36.8|
|%20–30|167|%25.0|39|%23.4|%17.6–30.3|
|%30–40|107|%34.4|35|%32.7|%24.6–42.1|
|%40–50|73|%44.5|29|%39.7|%29.3–51.2|
|%50–60|31|%53.6|14|%45.2|%29.2–62.2|
|%60–70|15|%63.2|5|%33.3|%15.2–58.3|
|%70–80|6|%75.5|3|%50.0|%18.8–81.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 116 koşu

Brier 0.2069, ağırlıklı mutlak kalibrasyon farkı 3.91 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|7|%17.7|0|%0.0|%0.0–35.4|
|%20–30|41|%25.8|10|%24.4|%13.8–39.3|
|%30–40|34|%33.9|12|%35.3|%21.5–52.1|
|%40–50|23|%44.5|11|%47.8|%29.2–67.0|
|%50–60|8|%54.3|3|%37.5|%13.7–69.4|
|%60–70|3|%61.5|2|%66.7|%20.8–93.9|

### A · 116 koşu

Brier 0.2071, ağırlıklı mutlak kalibrasyon farkı 8.17 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%19.2|0|%0.0|%0.0–39.0|
|%20–30|33|%26.0|5|%15.2|%6.7–30.9|
|%30–40|37|%34.4|14|%37.8|%24.1–53.9|
|%40–50|24|%44.9|12|%50.0|%31.4–68.6|
|%50–60|9|%53.0|4|%44.4|%18.9–73.3|
|%60–70|7|%63.8|3|%42.9|%15.8–75.0|

### A_kalibre · 116 koşu

Brier 0.2064, ağırlıklı mutlak kalibrasyon farkı 5.34 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|9|%18.1|0|%0.0|%0.0–29.9|
|%20–30|49|%25.6|13|%26.5|%16.2–40.3|
|%30–40|30|%34.7|12|%40.0|%24.6–57.7|
|%40–50|21|%43.7|10|%47.6|%28.3–67.6|
|%50–60|6|%55.4|2|%33.3|%9.7–70.0|
|%60–70|1|%62.4|1|%100.0|%20.7–100.0|

### B · 116 koşu

Brier 0.2224, ağırlıklı mutlak kalibrasyon farkı 4.67 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|20|%17.0|5|%25.0|%11.2–46.9|
|%20–30|39|%25.3|12|%30.8|%18.6–46.4|
|%30–40|39|%34.3|14|%35.9|%22.7–51.6|
|%40–50|17|%43.5|8|%47.1|%26.2–69.0|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 116 koşu

Brier 0.2163, ağırlıklı mutlak kalibrasyon farkı 4.72 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|15|%16.3|3|%20.0|%7.0–45.2|
|%20–30|50|%25.2|15|%30.0|%19.1–43.8|
|%30–40|37|%34.0|15|%40.5|%26.3–56.5|
|%40–50|14|%43.5|6|%42.9|%21.4–67.4|

### D · 116 koşu

Brier 0.2079, ağırlıklı mutlak kalibrasyon farkı 6.69 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|19|%16.7|4|%21.1|%8.5–43.3|
|%20–30|56|%25.2|13|%23.2|%14.1–35.8|
|%30–40|29|%34.5|15|%51.7|%34.4–68.6|
|%40–50|10|%42.7|5|%50.0|%23.7–76.3|
|%50–60|2|%53.3|1|%50.0|%9.5–90.5|

### E · 116 koşu

Brier 0.2089, ağırlıklı mutlak kalibrasyon farkı 7.92 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|11|%17.4|1|%9.1|%1.6–37.7|
|%20–30|54|%24.9|12|%22.2|%13.2–34.9|
|%30–40|38|%34.2|19|%50.0|%34.8–65.2|
|%40–50|12|%44.3|5|%41.7|%19.3–68.0|
|%50–60|1|%51.8|1|%100.0|%20.7–100.0|

### S · 116 koşu

Brier 0.2226, ağırlıklı mutlak kalibrasyon farkı 7.83 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%18.0|2|%12.5|%3.5–36.0|
|%20–30|54|%25.4|18|%33.3|%22.2–46.6|
|%30–40|35|%34.8|15|%42.9|%28.0–59.1|
|%40–50|11|%44.6|6|%54.5|%28.0–78.7|

### P · 116 koşu

Brier 0.2086, ağırlıklı mutlak kalibrasyon farkı 8.14 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%17.5|1|%16.7|%3.0–56.4|
|%20–30|38|%24.5|6|%15.8|%7.4–30.4|
|%30–40|38|%33.9|17|%44.7|%30.1–60.3|
|%40–50|26|%44.8|10|%38.5|%22.4–57.5|
|%50–60|5|%55.2|3|%60.0|%23.1–88.2|
|%60–70|3|%64.1|2|%66.7|%20.8–93.9|

### son_piyasa · 116 koşu

Brier 0.2088, ağırlıklı mutlak kalibrasyon farkı 9.40 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%17.5|1|%16.7|%3.0–56.4|
|%20–30|37|%24.4|5|%13.5|%5.9–28.0|
|%30–40|39|%33.7|18|%46.2|%31.6–61.4|
|%40–50|26|%44.8|10|%38.5|%22.4–57.5|
|%50–60|5|%55.2|3|%60.0|%23.1–88.2|
|%60–70|3|%63.9|2|%66.7|%20.8–93.9|
