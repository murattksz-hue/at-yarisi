# Çarpanları birlikte eğitme testi

Eğitim 2022–2024 (176,441 at, 18,809 koşu), sınama 2025–2026 (114,435 at, 11,638 koşu). Ölçü: sınamada piyasaya göre kazananın log-kaybı farkı, koşu başına ×1000, ± eşleşmiş SE. Pozitif = piyasadan iyi. Ağırlıklar yalnız eğitim döneminde bulundu (ileri bakış yok).

| Model | Sınama farkı (×1000) |
|---|---|
| Mevcut sabit çarpanlar (HS+MS+AP+JK) | +5.70 ± 0.79 |
| Eğitilmiş: bayraklar (jokey bayrağı) | +6.51 ± 1.00 |
| Eğitilmiş: bayraklar + sürekli jokey (jk_cont), bayrak yok | +6.73 ± 1.00 |
| Eğitilmiş: tüm 14 özellik | +6.86 ± 1.01 |
| Eğitilmiş: tüm 14 + piyasa üssü | +7.11 ± 1.05 |
| Yalnız jokey (jk_hi, jk_lo, jk_cont) | +4.85 ± 0.68 |
| Yalnız jokey bayrakları (jk_hi, jk_lo) | +4.51 ± 0.64 |

## Eğitilmiş ağırlıklar (tüm 14 özellik; b = log-çarpan, çarpan = exp(b); eğitim dönemi)

| Özellik | b | SE | çarpan |
|---|---|---|---|
| hs_win30 | +0.061 | 0.030 | ×1.063 |
| hs_top50 | +0.076 | 0.023 | ×1.079 |
| hs_nowin | -0.081 | 0.025 | ×0.922 |
| ms_win30 | +0.100 | 0.032 | ×1.105 |
| ms_top50_only | +0.045 | 0.028 | ×1.046 |
| ms_nodist_long | -0.194 | 0.056 | ×0.824 |
| ms_nowin_long | -0.074 | 0.036 | ×0.929 |
| ms_kisa_kotu | -0.035 | 0.072 | ×0.965 |
| ms_kisa_iyi | +0.073 | 0.034 | ×1.076 |
| ap_hand | -0.014 | 0.043 | ×0.986 |
| ap_agir | -0.207 | 0.052 | ×0.813 |
| jk_hi | +0.041 | 0.028 | ×1.042 |
| jk_lo | +0.000 | 0.036 | ×1.000 |
| jk_cont | +0.674 | 0.162 | ×1.962 |

Karşılaştırma için mevcut sabit çarpanlar: hs_win30 ×1,08, hs_top50 ×1,12, hs_nowin ×0,93, ms_win30 ×1,06, ms_top50_only ×1,04, ms_nodist_long ×0,87, ms_nowin_long ×0,92, ms_kisa_kotu ×0,90, ms_kisa_iyi ×1,05, ap_hand ×0,94, ap_agir ×0,85, jk_hi ×1,08, jk_lo ×0,90.

## Eğitilmiş (14 özellik) ile mevcut sabit çarpanlar arasındaki fark (sınama, koşu başına ×1000)

Eğitilmiş − sabit: +1.16 ± 0.45 (pozitif = eğitilmiş daha iyi).

| Sınama yarısı | Sabit çarpanlar | Eğitilmiş (14) |
|---|---|---|
| 2025 ve 2026 ilk yarı (<2025-12-15) | +5.81 ± 1.09 | +7.17 ± 1.38 |
| sonraki yarı (>=2025-12-15) | +5.58 ± 1.14 | +6.53 ± 1.49 |

## Tüm veriyle (2022–2026) yeniden eğitilmiş ağırlıklar (canlıda kullanılırsa bunlar; sınama yok)

| Özellik | b | SE | çarpan |
|---|---|---|---|
| hs_win30 | +0.054 | 0.023 | ×1.056 |
| hs_top50 | +0.090 | 0.018 | ×1.095 |
| hs_nowin | -0.085 | 0.020 | ×0.919 |
| ms_win30 | +0.094 | 0.025 | ×1.099 |
| ms_top50_only | +0.035 | 0.022 | ×1.035 |
| ms_nodist_long | -0.142 | 0.042 | ×0.868 |
| ms_nowin_long | -0.030 | 0.028 | ×0.970 |
| ms_kisa_kotu | -0.061 | 0.057 | ×0.941 |
| ms_kisa_iyi | +0.058 | 0.027 | ×1.060 |
| ap_hand | +0.027 | 0.034 | ×1.028 |
| ap_agir | -0.192 | 0.043 | ×0.826 |
| jk_hi | +0.056 | 0.022 | ×1.058 |
| jk_lo | -0.028 | 0.030 | ×0.972 |
| jk_cont | +0.670 | 0.134 | ×1.954 |
