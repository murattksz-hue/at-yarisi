# v9 kalibrasyonu (dondurulmuş canlı tahminler)

Skill: calibration-and-ranking. Tüketici: v9 p değeri yüzde olarak gösterilir, kol olarak karşılaştırılır; liste uzunluğu/sırası BİRLEŞİK_10'dan gelir. Değer: dondurulmuş `p` (gönderilen değer). Örnek küçük, sonuçlar yön göstergesi.

## AGF'li

222 koşu, 2366 at-satırı, günler 2026-11-19 – 2026-12-02 (bölme 2026-11-26). Kazanan oranı 0.0938, ortalama p 0.0938 (oran **1.000**).

- Kalibrasyon eğimi **0.65**, sabit -0.66 (eğim <1: tahminler fazla uç; >1: fazla temkinli).
- Brier 0.0814 = güvenilirlik 0.0012 − ayrışma 0.0051 + belirsizlik 0.0850. Sabit oran tahmincisi Brier 0.0850.
- Koşu içi log-kayıp (kazananın −log p): v9 **2.1459**, sabah AGF (dondurma anı, normalize; kapanış değil, adil kıyas DEĞİL) 2.2285, eşit olasılık 2.3257.

| eşit sayılı bölme | At sayısı | Ortalama p | Gerçek oran |
|---|---|---|---|
| | 234 | 0.004 | 0.026 |
| | 239 | 0.011 | 0.025 |
| | 237 | 0.021 | 0.025 |
| | 236 | 0.034 | 0.034 |
| | 237 | 0.051 | 0.076 |
| | 237 | 0.070 | 0.076 |
| | 234 | 0.095 | 0.111 |
| | 238 | 0.132 | 0.172 |
| | 237 | 0.182 | 0.143 |
| | 237 | 0.337 | 0.249 |

| eşit genişlikli bölme | At sayısı | Ortalama p | Gerçek oran |
|---|---|---|---|
| | 1446 | 0.033 | 0.044 |
| | 515 | 0.121 | 0.150 |
| | 227 | 0.202 | 0.141 |
| | 93 | 0.289 | 0.247 |
| | 42 | 0.379 | 0.310 |
| | 21 | 0.448 | 0.381 |
| | 8 | 0.543 | 0.250 |
| | 9 | 0.626 | 0.222 |
| | 3 | 0.722 | 0.333 |
| | 2 | 0.830 | 0.500 |

Güç kalibratörü p^k (koşu içi yeniden normalize): ilk yarıda (113 koşu) en iyi k = **0.50**. İkinci yarı (109 koşu) log-kayıp: ham 2.0625 → kalibreli 2.0799; sabah AGF (dondurma anı) 2.1413.

| Alt grup | Koşu | Ort p / gerçek oran | Eğim | log-kayıp |
|---|---|---|---|---|
| ≤9 at | 78 | 1.00 | 0.63 | 1.855 |
| 10–12 at | 89 | 1.00 | 0.68 | 2.152 |
| 13+ at | 55 | 1.00 | 0.58 | 2.548 |
| Arap hip. | 34 | 1.00 | 0.29 | 2.761 |
| İstanbul/Bursa/Kocaeli | 58 | 1.00 | 0.75 | 2.077 |
| Adana/İzmir/Antalya/Ankara | 130 | 1.00 | 0.75 | 2.016 |

## AGF'siz

222 koşu, 2366 at-satırı, günler 2026-11-19 – 2026-12-02 (bölme 2026-11-26). Kazanan oranı 0.0938, ortalama p 0.0938 (oran **1.000**).

- Kalibrasyon eğimi **0.97**, sabit -0.06 (eğim <1: tahminler fazla uç; >1: fazla temkinli).
- Brier 0.0772 = güvenilirlik 0.0002 − ayrışma 0.0069 + belirsizlik 0.0850. Sabit oran tahmincisi Brier 0.0850.
- Koşu içi log-kayıp (kazananın −log p): v9 **1.9964**, sabah AGF (dondurma anı, normalize; kapanış değil, adil kıyas DEĞİL) 2.2285, eşit olasılık 2.3257.

| eşit sayılı bölme | At sayısı | Ortalama p | Gerçek oran |
|---|---|---|---|
| | 237 | 0.010 | 0.013 |
| | 233 | 0.020 | 0.017 |
| | 239 | 0.031 | 0.025 |
| | 235 | 0.043 | 0.051 |
| | 239 | 0.057 | 0.042 |
| | 237 | 0.073 | 0.097 |
| | 236 | 0.095 | 0.081 |
| | 236 | 0.126 | 0.153 |
| | 237 | 0.174 | 0.173 |
| | 237 | 0.308 | 0.287 |

| eşit genişlikli bölme | At sayısı | Ortalama p | Gerçek oran |
|---|---|---|---|
| | 1295 | 0.035 | 0.036 |
| | 607 | 0.104 | 0.110 |
| | 241 | 0.178 | 0.174 |
| | 122 | 0.252 | 0.230 |
| | 54 | 0.323 | 0.389 |
| | 22 | 0.395 | 0.182 |
| | 13 | 0.462 | 0.615 |
| | 7 | 0.539 | 0.429 |
| | 3 | 0.629 | 0.667 |
| | 2 | 0.726 | 0.500 |

Güç kalibratörü p^k (koşu içi yeniden normalize): ilk yarıda (113 koşu) en iyi k = **0.85**. İkinci yarı (109 koşu) log-kayıp: ham 1.9685 → kalibreli 1.9828; sabah AGF (dondurma anı) 2.1413.

| Alt grup | Koşu | Ort p / gerçek oran | Eğim | log-kayıp |
|---|---|---|---|---|
| ≤9 at | 78 | 1.00 | 0.93 | 1.701 |
| 10–12 at | 89 | 1.00 | 1.12 | 2.002 |
| 13+ at | 55 | 1.00 | 0.84 | 2.407 |
| Arap hip. | 34 | 1.00 | 0.86 | 2.212 |
| İstanbul/Bursa/Kocaeli | 58 | 1.00 | 1.01 | 1.990 |
| Adana/İzmir/Antalya/Ankara | 130 | 1.00 | 0.98 | 1.943 |

