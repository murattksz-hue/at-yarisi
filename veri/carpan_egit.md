# Çarpanları birlikte eğitme testi

Eğitim 2022–2024 (176,441 at, 18,809 koşu), sınama 2025–2026 (114,587 at, 11,654 koşu). Ölçü: sınamada piyasaya göre kazananın log-kaybı farkı, koşu başına ×1000, ± eşleşmiş SE. Pozitif = piyasadan iyi. Ağırlıklar yalnız eğitim döneminde bulundu (ileri bakış yok).

| Model | Sınama farkı (×1000) |
|---|---|
| Mevcut sabit çarpanlar (HS+MS+AP+JK) | +5.73 ± 0.79 |
| Eğitilmiş: eski 14 özellik | +6.89 ± 1.01 |
| + antrenör A/E | +7.43 ± 1.04 |
| + sahip A/E | +7.57 ± 1.05 |
| + antrenör ve sahip A/E | +7.91 ± 1.07 |
| + atın kendi A/E | +7.96 ± 1.07 |
| + jokey-at uyumu | +6.82 ± 1.03 |
| + atın kendi A/E ve jokey-at uyumu | +7.85 ± 1.08 |
| Eğitilmiş: tüm 18 özellik | +8.60 ± 1.11 |
| Eğitilmiş: tüm 18 + piyasa üssü | +8.82 ± 1.14 |
| Canlı seti: jokey-at hariç 27 özellik (+ HP z, HP sırası, kilo farkı, kulvar, KGS) | +11.76 ± 1.33 |
| Yalnız yeni 4 özellik (antrenör, sahip, at, jokey-at) | +2.25 ± 0.60 |
| Yalnız jokey (jk_hi, jk_lo, jk_cont) | +4.88 ± 0.68 |

## Eğitilmiş ağırlıklar (tüm 18 özellik; b = log-çarpan, çarpan = exp(b); eğitim dönemi)

| Özellik | b | SE | çarpan |
|---|---|---|---|
| hs_win30 | +0.024 | 0.030 | ×1.024 |
| hs_top50 | +0.089 | 0.023 | ×1.093 |
| hs_nowin | -0.032 | 0.026 | ×0.969 |
| ms_win30 | +0.062 | 0.032 | ×1.064 |
| ms_top50_only | +0.055 | 0.028 | ×1.057 |
| ms_nodist_long | -0.204 | 0.056 | ×0.815 |
| ms_nowin_long | -0.039 | 0.037 | ×0.962 |
| ms_kisa_kotu | -0.056 | 0.072 | ×0.946 |
| ms_kisa_iyi | +0.083 | 0.034 | ×1.087 |
| ap_hand | -0.024 | 0.043 | ×0.977 |
| ap_agir | -0.229 | 0.052 | ×0.795 |
| jk_hi | +0.039 | 0.028 | ×1.040 |
| jk_lo | +0.000 | 0.036 | ×1.000 |
| jk_cont | +0.661 | 0.162 | ×1.937 |
| ant_cont | +0.271 | 0.091 | ×1.311 |
| sahip_cont | +0.252 | 0.102 | ×1.287 |
| at_cont | +0.120 | 0.024 | ×1.127 |
| jokeyat_cont | +0.036 | 0.023 | ×1.037 |

Karşılaştırma için mevcut sabit çarpanlar: hs_win30 ×1,08, hs_top50 ×1,12, hs_nowin ×0,93, ms_win30 ×1,06, ms_top50_only ×1,04, ms_nodist_long ×0,87, ms_nowin_long ×0,92, ms_kisa_kotu ×0,90, ms_kisa_iyi ×1,05, ap_hand ×0,94, ap_agir ×0,85, jk_hi ×1,08, jk_lo ×0,90.

## Eğitilmiş (18 özellik) ile mevcut sabit çarpanlar arasındaki fark (sınama, koşu başına ×1000)

Eğitilmiş − sabit: +2.88 ± 0.67 (pozitif = eğitilmiş daha iyi).

| Sınama yarısı | Sabit çarpanlar | Eğitilmiş (18) |
|---|---|---|
| 2025 ve 2026 ilk yarı (<2025-12-16) | +5.87 ± 1.09 | +9.44 ± 1.52 |
| sonraki yarı (>=2025-12-16) | +5.57 ± 1.14 | +7.72 ± 1.64 |

## Tüm veriyle (2022–2026) yeniden eğitilmiş ağırlıklar (canlıda kullanılırsa bunlar; sınama yok)

| Özellik | b | SE | çarpan |
|---|---|---|---|
| hs_win30 | +0.018 | 0.024 | ×1.018 |
| hs_top50 | +0.104 | 0.018 | ×1.110 |
| hs_nowin | -0.036 | 0.020 | ×0.965 |
| ms_win30 | +0.058 | 0.025 | ×1.060 |
| ms_top50_only | +0.047 | 0.022 | ×1.048 |
| ms_nodist_long | -0.152 | 0.042 | ×0.859 |
| ms_nowin_long | +0.005 | 0.028 | ×1.005 |
| ms_kisa_kotu | -0.085 | 0.057 | ×0.919 |
| ms_kisa_iyi | +0.066 | 0.027 | ×1.068 |
| ap_hand | +0.018 | 0.034 | ×1.018 |
| ap_agir | -0.213 | 0.043 | ×0.808 |
| jk_hi | +0.055 | 0.022 | ×1.056 |
| jk_lo | -0.028 | 0.030 | ×0.972 |
| jk_cont | +0.663 | 0.134 | ×1.940 |
| ant_cont | +0.291 | 0.072 | ×1.337 |
| sahip_cont | +0.288 | 0.079 | ×1.334 |
| at_cont | +0.125 | 0.019 | ×1.133 |
| jokeyat_cont | +0.019 | 0.018 | ×1.019 |
