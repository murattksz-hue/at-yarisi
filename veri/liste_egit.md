# Liste doğrudan eğitimi ve zaman içi kararlılık

## 1) Listeyi doğrudan eğitmek (sınama 2025–26)

Sınama 11,704 koşu. Risk sınıfı piyasa ölçüsünden (v2 geçmiş için yok); K riske/at sayısına göre. Hücre: kazanan listede olan koşu yüzdesi. Son sütun: mevcut canlı modele göre fark (puan, ± eşleşmiş SE).

| Model | Dinamik K | K=3 | K=5 | Düşük risk | Orta risk | Yüksek risk | Farkı (dinamik K) |
|---|---|---|---|---|---|---|---|
| Piyasa | 80.1 | 68.8 | 85.0 | 79.1 | 81.1 | 80.2 | -0.4 ± 0.2 |
| Mevcut canlı (28 özellik logit) | 80.5 | 68.8 | 85.6 | 79.1 | 81.0 | 81.3 | - |
| LightGBM lambdarank | 80.5 | 68.6 | 85.5 | 78.8 | 81.1 | 81.3 | -0.1 ± 0.2 |
| LightGBM rank_xendcg | 80.2 | 68.7 | 85.4 | 78.7 | 80.9 | 80.9 | -0.3 ± 0.2 |

Ortalama liste uzunluğu (sınama): 4.41 at. Koşu sayısı: düşük 3569, orta 3875, yüksek 4260.

## 2) Zaman içi kararlılık

### Yıl yıl ayrı eğitilmiş ağırlıklar (28 özellik)

| Yıl çifti | Ağırlık vektörü korelasyonu |
|---|---|
| 2022 – 2023 | +0.55 |
| 2022 – 2024 | +0.60 |
| 2022 – 2025 | +0.86 |
| 2022 – 2026 | +0.64 |
| 2023 – 2024 | +0.41 |
| 2023 – 2025 | +0.65 |
| 2023 – 2026 | +0.64 |
| 2024 – 2025 | +0.62 |
| 2024 – 2026 | +0.76 |
| 2025 – 2026 | +0.62 |

Anahtar özellikler (b, yıla göre): jk_cont, ant_cont, sahip_cont, at_cont, hp_z, kulvar_no, jup

| Özellik | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| hs_win30 | -0.05 | +0.10 | -0.02 | -0.02 | +0.00 |
| ms_nodist_long | -0.04 | -0.06 | -0.25 | -0.03 | +0.04 |
| jk_cont | +0.08 | +1.23 | +0.12 | +0.33 | +0.33 |
| ant_cont | +0.25 | +0.20 | +0.42 | +0.29 | +0.43 |
| sahip_cont | +0.42 | +0.41 | -0.05 | +0.63 | -0.03 |
| at_cont | +0.11 | +0.11 | +0.16 | +0.12 | +0.11 |
| hp_z | +0.08 | +0.07 | +0.06 | +0.08 | +0.12 |
| hp_rank | -0.11 | -0.15 | -0.13 | -0.09 | +0.09 |
| kilo_fark | -0.13 | -0.05 | -0.13 | -0.10 | -0.10 |
| kulvar_no | +0.01 | +0.08 | -0.22 | -0.15 | -0.13 |
| kgs_ilk | -0.30 | -0.64 | -0.15 | -0.34 | -0.43 |
| jup | +0.26 | +0.05 | +0.26 | +0.35 | +0.23 |

### İleri yürüyen sınama (piyasaya göre log-kayıp farkı ×1000 ve dinamik-K yakalama %)

| Sınama yılı | Sabit 2022–23 | Genişleyen pencere | Son 1 yıl | Piyasa yakalama % | Sabit | Genişleyen | Son 1 yıl |
|---|---|---|---|---|---|---|---|
| 2024 (6,279 koşu) | +7.42 ± 1.99 | +7.42 ± 1.99 | +4.80 ± 2.20 | 80.3 | 80.2 | 80.2 | 80.0 |
| 2025 (6,217 koşu) | +12.44 ± 1.91 | +13.30 ± 1.80 | +12.24 ± 1.88 | 79.9 | 80.1 | 80.3 | 80.3 |
| 2026 (5,487 koşu) | +9.62 ± 2.11 | +11.02 ± 2.04 | +8.80 ± 2.35 | 80.5 | 80.6 | 80.8 | 80.6 |
