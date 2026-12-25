# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 402 koşu

Brier 0.2036, ağırlıklı mutlak kalibrasyon farkı 8.96 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|19|%18.3|1|%5.3|%0.9–24.6|
|%20–30|139|%25.2|27|%19.4|%13.7–26.8|
|%30–40|103|%34.3|30|%29.1|%21.2–38.5|
|%40–50|75|%45.0|29|%38.7|%28.5–50.0|
|%50–60|40|%54.4|14|%35.0|%22.1–50.5|
|%60–70|18|%63.4|6|%33.3|%16.3–56.3|
|%70–80|5|%75.0|2|%40.0|%11.8–76.9|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 402 koşu

Brier 0.2038, ağırlıklı mutlak kalibrasyon farkı 5.63 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|30|%17.9|5|%16.7|%7.3–33.6|
|%20–30|159|%25.0|36|%22.6|%16.8–29.7|
|%30–40|98|%34.4|29|%29.6|%21.5–39.3|
|%40–50|66|%44.6|25|%37.9|%27.1–49.9|
|%50–60|30|%53.6|13|%43.3|%27.4–60.8|
|%60–70|12|%63.0|3|%25.0|%8.9–53.2|
|%70–80|6|%75.5|3|%50.0|%18.8–81.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

### aktif · 89 koşu

Brier 0.1820, ağırlıklı mutlak kalibrasyon farkı 9.64 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%17.5|0|%0.0|%0.0–49.0|
|%20–30|31|%25.6|4|%12.9|%5.1–28.9|
|%30–40|28|%34.0|8|%28.6|%15.3–47.1|
|%40–50|18|%44.6|7|%38.9|%20.3–61.4|
|%50–60|6|%53.2|2|%33.3|%9.7–70.0|
|%60–70|2|%61.1|1|%50.0|%9.5–90.5|

### A · 89 koşu

Brier 0.1873, ağırlıklı mutlak kalibrasyon farkı 11.47 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|3|%18.6|0|%0.0|%0.0–56.2|
|%20–30|27|%25.7|2|%7.4|%2.1–23.4|
|%30–40|29|%34.6|8|%27.6|%14.7–45.7|
|%40–50|19|%44.9|8|%42.1|%23.1–63.7|
|%50–60|7|%52.6|3|%42.9|%15.8–75.0|
|%60–70|4|%61.8|1|%25.0|%4.6–69.9|

### A_kalibre · 89 koşu

Brier 0.1813, ağırlıklı mutlak kalibrasyon farkı 7.33 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|6|%18.2|0|%0.0|%0.0–39.0|
|%20–30|39|%25.4|7|%17.9|%9.0–32.7|
|%30–40|24|%35.0|8|%33.3|%18.0–53.3|
|%40–50|16|%43.5|6|%37.5|%18.5–61.4|
|%50–60|4|%54.4|1|%25.0|%4.6–69.9|

### B · 89 koşu

Brier 0.2048, ağırlıklı mutlak kalibrasyon farkı 6.31 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|16|%16.5|4|%25.0|%10.2–49.5|
|%20–30|30|%25.0|8|%26.7|%14.2–44.4|
|%30–40|31|%34.1|9|%29.0|%16.1–46.6|
|%40–50|11|%43.2|3|%27.3|%9.7–56.6|
|%50–60|1|%54.4|1|%100.0|%20.7–100.0|

### C · 89 koşu

Brier 0.2148, ağırlıklı mutlak kalibrasyon farkı 5.41 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|12|%16.5|3|%25.0|%8.9–53.2|
|%20–30|41|%25.4|12|%29.3|%17.6–44.5|
|%30–40|29|%33.9|11|%37.9|%22.7–56.0|
|%40–50|7|%43.5|2|%28.6|%8.2–64.1|

### D · 89 koşu

Brier 0.1965, ağırlıklı mutlak kalibrasyon farkı 8.43 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|15|%17.1|3|%20.0|%7.0–45.2|
|%20–30|42|%25.3|8|%19.0|%10.0–33.3|
|%30–40|24|%34.0|12|%50.0|%31.4–68.6|
|%40–50|8|%42.7|4|%50.0|%21.5–78.5|

### E · 89 koşu

Brier 0.1854, ağırlıklı mutlak kalibrasyon farkı 8.42 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|9|%17.6|1|%11.1|%2.0–43.5|
|%20–30|42|%24.9|7|%16.7|%8.3–30.6|
|%30–40|31|%34.4|13|%41.9|%26.4–59.2|
|%40–50|7|%44.4|2|%28.6|%8.2–64.1|

### S · 89 koşu

Brier 0.2058, ağırlıklı mutlak kalibrasyon farkı 2.51 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|12|%18.4|2|%16.7|%4.7–44.8|
|%20–30|43|%25.3|12|%27.9|%16.7–42.7|
|%30–40|27|%34.4|10|%37.0|%21.5–55.8|
|%40–50|7|%45.5|3|%42.9|%15.8–75.0|

### P · 89 koşu

Brier 0.1904, ağırlıklı mutlak kalibrasyon farkı 11.21 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%16.8|1|%25.0|%4.6–69.9|
|%20–30|31|%24.6|3|%9.7|%3.3–24.9|
|%30–40|30|%33.9|12|%40.0|%24.6–57.7|
|%40–50|20|%45.0|6|%30.0|%14.5–51.9|
|%50–60|4|%55.4|2|%50.0|%15.0–85.0|

### son_piyasa · 89 koşu

Brier 0.1906, ağırlıklı mutlak kalibrasyon farkı 12.85 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|4|%16.9|1|%25.0|%4.6–69.9|
|%20–30|30|%24.5|2|%6.7|%1.8–21.3|
|%30–40|31|%33.7|13|%41.9|%26.4–59.2|
|%40–50|20|%45.0|6|%30.0|%14.5–51.9|
|%50–60|4|%55.4|2|%50.0|%15.0–85.0|
