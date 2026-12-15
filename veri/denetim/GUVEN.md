# Tahmin güvenilirliği

Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.

Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.

## Yarış öncesi 10 dakika arşivi

A mevcut birleşik model, P piyasa tahminidir.

### A · 283 koşu

Brier 0.2073, ağırlıklı mutlak kalibrasyon farkı 7.98 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|15|%18.4|1|%6.7|%1.2–29.8|
|%20–30|99|%25.1|20|%20.2|%13.5–29.2|
|%30–40|66|%34.4|22|%33.3|%23.2–45.3|
|%40–50|52|%45.0|19|%36.5|%24.8–50.1|
|%50–60|31|%55.0|11|%35.5|%21.1–53.1|
|%60–70|13|%63.9|5|%38.5|%17.7–64.5|
|%70–80|4|%75.8|2|%50.0|%15.0–85.0|
|%80–90|3|%83.3|2|%66.7|%20.8–93.9|

### P · 283 koşu

Brier 0.2082, ağırlıklı mutlak kalibrasyon farkı 5.25 yüzde puan.

|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|
|---|---:|---:|---:|---:|---:|
|%10–20|23|%18.0|4|%17.4|%7.0–37.1|
|%20–30|114|%25.2|29|%25.4|%18.3–34.1|
|%30–40|63|%34.8|17|%27.0|%17.6–39.0|
|%40–50|41|%44.6|16|%39.0|%25.7–54.3|
|%50–60|25|%53.5|11|%44.0|%26.7–62.9|
|%60–70|11|%63.1|3|%27.3|%9.7–56.6|
|%70–80|5|%76.0|3|%60.0|%23.1–88.2|
|%80–90|1|%82.8|1|%100.0|%20.7–100.0|

## Son 5 dakika canlı kayıtları

Henüz puanlanabilir canlı tahmin yok.
