# Soy mesafe uyumu testi (baba, anne, anne babası)

Eğitim 2022–2024, sınama 2025–2026 (11,687 koşu). Özellik = yavruların bu mesafe bandındaki log(A/E) eksi tüm bantlardaki log(A/E) (kısa <=1400, orta 1500–1799, uzun >=1800), yalnızca koşudan ÖNCEKİ yavrular, küçük örnek için yumuşatma (baba/anne babası k=20, bant >=100 start; anne k=5, bant >=10 start). Fark = piyasaya göre sınama log-kaybı iyileşmesi ×1000 ± SE (pozitif = iyi).

| Model | Sınama farkı | Canlı sete göre ek |
|---|---|---|
| Canlı seti (28 özellik, soy yok) | +12.28 ± 1.34 | - |
| + baba mesafe uyumu | +12.28 ± 1.34 | -0.00 ± 0.10 |
|  ↳ b: baba_mes +0.193±0.130 | |
| + anne mesafe uyumu | +12.26 ± 1.34 | -0.02 ± 0.06 |
|  ↳ b: anne_mes -0.065±0.077 | |
| + anne babası mesafe uyumu | +12.29 ± 1.34 | +0.01 ± 0.01 |
|  ↳ b: annebaba_mes -0.016±0.133 | |
| + baba + anne | +12.25 ± 1.34 | -0.02 ± 0.13 |
|  ↳ b: baba_mes +0.204±0.131, anne_mes -0.076±0.078 | |
| + baba + anne + anne babası | +12.26 ± 1.34 | -0.02 ± 0.13 |
|  ↳ b: baba_mes +0.205±0.131, anne_mes -0.075±0.079, annebaba_mes -0.005±0.135 | |
| Yalnız 3 soy özelliği | -0.02 ± 0.18 | -12.30 ± 1.35 |
