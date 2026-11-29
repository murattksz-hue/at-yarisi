# Eğitim testleri 4–8

Eğitim 2022–2024, sınama 2025–2026 (114,435 at). Log-kayıp farkları ×1000, ± eşleşmiş SE; pozitif = daha iyi.

Referans: 18 özellikli eğitilmiş çarpan, piyasaya göre +8.54 ± 1.11.

## 8) Dinlenme süresi (KGS), koşu sırası

| Grup | At | Kazanma | A/E |
|---|---|---|---|
| KGS ≤14 gün | 136,348 | 14,096 | 1.01 (z +1.1) |
| KGS 15–28 | 88,604 | 10,669 | 1.01 (z +1.3) |
| KGS 29–60 | 29,421 | 2,889 | 0.98 (z -1.3) |
| KGS 61–120 | 12,162 | 903 | 0.95 (z -1.6) |
| KGS >120 | 8,673 | 549 | 0.90 (z -2.4) |
| ilk koşu (geçmiş yok) | 15,668 | 1,341 | 0.94 (z -2.3) |
| koşu 1–2 | 61,977 | 7,093 | 1.00 (z +0.0) |
| koşu 3–6 | 133,539 | 14,188 | 1.00 (z +0.0) |
| koşu 7+ | 95,360 | 9,166 | 1.00 (z +0.0) |

18 özellik + KGS grupları + koşu sırası: piyasaya göre +9.43 ± 1.17, 18 özelliğe göre +0.88 ± 0.40.

## 5) v9 tarzı özelliklerle birleşik logit

v9'un tam yeniden eğitimi (aygır/kulvar/hava tabloları, program dizinleri) ayrı altyapı gerektirir; burada v9'un özellik ailesinden at_gecmisi'nde olanlar (HP farkı, HP sırası, kilo farkı, iç kulvar, kulvar no) 18 özelliğe eklendi.

18 + v9 tarzı (HP z, HP sırası, kilo farkı, iç kulvar, kulvar): piyasaya göre +10.65 ± 1.28, 18 özelliğe göre +2.11 ± 0.66.

18 + KGS + koşu sırası + v9 tarzı birlikte: piyasaya göre +11.58 ± 1.34, 18 özelliğe göre +3.04 ± 0.79.

## 4) Risk modeli v3

Hedef: kazananın, çarpanlı olasılığa (18 özellik, eğitim ağırlıkları) göre ilk K dışından gelmesi. Özellikler: mevcut v2 özellikleri; v3 ayrıca çarpanlı dağılım özellikleri (ilk at payı, ilk 3 payı, entropi, p<%10 payı, piyasadan KL, en büyük çarpan, belirgin çarpanlı at sayısı). Sınama AUC'si (2025–2026):

| Hedef | Piyasa p<%10 payı tek başına | v2 özellikleri | v3 (v2 + çarpanlı dağılım) |
|---|---|---|---|
| ilk 3 dışı (taban %31) | 0.5979 | 0.6555 | 0.6604 |
| ilk 4 dışı (taban %22) | 0.6344 | 0.6792 | 0.6825 |
| ilk 5 dışı (taban %15) | 0.6764 | 0.7154 | 0.7116 |

## 6) Liste uzunluğu eğrisi (sınama, çarpanlı sıralamaya göre)

Risk sınıfı canlıdaki kural (piyasa ölçüsü ve v2 sınıfından riskli olan). Kapsama = kazananın ilk K içinde olma oranı.

| Grup | Koşu | K=3 | K=4 | K=5 | K=6 | K=7 | Mevcut kural K |
|---|---|---|---|---|---|---|---|
| düşük | 2058 | %83 | %92 | %97 | %99 | %100 | 3 (%83) |
| orta | 3991 | %74 | %84 | %91 | %95 | %98 | 4 (%84) |
| yüksek | 5589 | %60 | %69 | %77 | %84 | %89 | 5 (%77) |
| düşük, 5-8 at | 1895 | %84 | %92 | %97 | %99 | %100 | 3 (%84) |
| orta, 5-8 at | 2057 | %74 | %85 | %92 | %96 | %99 | 4 (%85) |
| yüksek, 5-8 at | 430 | %66 | %76 | %85 | %92 | %98 | 5 (%85) |
| düşük, 9-11 at | 153 | %76 | %87 | %96 | %97 | %97 | 3 (%76) |
| orta, 9-11 at | 1598 | %75 | %83 | %90 | %94 | %97 | 4 (%83) |
| yüksek, 9-11 at | 2285 | %62 | %73 | %81 | %87 | %92 | 5 (%81) |
| orta, 12-14 at | 313 | %71 | %81 | %90 | %92 | %95 | 4 (%81) |
| yüksek, 12-14 at | 2021 | %57 | %67 | %74 | %81 | %85 | 5 (%74) |
| yüksek, 15+ at | 853 | %54 | %64 | %71 | %76 | %82 | 5 (%71) |

Hedef kapsama için gereken en küçük K (sınama, sınıf × at sayısı, >=150 koşu):

| Grup | %75 | %80 | %85 | %90 |
|---|---|---|---|---|
| düşük, 5-8 at | 3 | 3 | 4 | 4 |
| orta, 5-8 at | 4 | 4 | 5 | 5 |
| yüksek, 5-8 at | 4 | 5 | 5 | 6 |
| düşük, 9-11 at | 3 | 4 | 4 | 5 |
| orta, 9-11 at | 4 | 4 | 5 | 5 |
| yüksek, 9-11 at | 5 | 5 | 6 | 7 |
| orta, 12-14 at | 4 | 4 | 5 | 6 |
| yüksek, 12-14 at | 6 | 6 | 7 | 8 |
| yüksek, 15+ at | 6 | 7 | 8 | 10 |

## 7) Altılı geriye dönük test (sınama dönemi, aynı hipodromda 1–6 ve son 6 koşu penceresi)

2496 pencere. İsabet = 6 koşunun kazananı da listede (çarpanlı sıralama, ilk K). Kolon = listelerin çarpımı; maliyet 1,25 TL/kolon. Ödeme verisi yok: getiri endeksi = isabet edilen pencerelerde 6 kazananın piyasa ters olasılıkları çarpımı toplamı / toplam kolon (ödeme ≈ ganyan çarpımı varsayımı, ölçek sabiti sadeleşir; yalnızca stratejiler arasında göreli; mevcut kural = 100).

| Strateji | İsabet | Ortalama kolon | Ortalama maliyet (TL) | İsabet başına maliyet (TL) | Getiri endeksi |
|---|---|---|---|---|---|
| mevcut kural (3/4/5) | %27.7 (691/2496) | 6,913 | 8,641 | 31,213 | 100 |
| dinamik (80% hedef tablosu) | %32.0 (798/2496) | 11,680 | 14,600 | 45,666 | 107 |
| sabit 3 | %10.0 (249/2496) | 729 | 911 | 9,134 | 120 |
| sabit 4 | %22.5 (562/2496) | 4,096 | 5,120 | 22,739 | 107 |
| sabit 5 | %38.0 (949/2496) | 15,625 | 19,531 | 51,370 | 94 |
| kural + 1 (12+ at) | %31.7 (791/2496) | 10,630 | 13,288 | 41,930 | 106 |
| kural + 1 (yüksek) ve 12+ at +1 | %38.3 (956/2496) | 20,493 | 25,616 | 66,881 | 102 |

