# Ganyan → olasılık dönüşümü karşılaştırması

Eğitim 2022–24 18,809 koşu, sınama 2025–26 11,704 koşu. Ölçü: kazananın log-kaybı (düşük iyi). Fark = ham normalizasyon − yöntem (×1000, pozitif = yöntem daha iyi) ± eşleşmiş SE.

| Yöntem | Sınama log-kaybı | Farkı (×1000) |
|---|---|---|
| Ham normalize (1/g) | 1.8206 | +0.00 ± 0.00 |
| Güç k=1.09 (eğitimde seçildi) | 1.8191 | +1.44 ± 0.62 |
| Güç k=1,05 (şimdiki) | 1.8192 | +1.40 ± 0.34 |
| Shin | 1.8336 | -13.01 ± 2.25 |
| goto_conversion fikri | 1.8437 | -23.08 ± 4.46 |

goto_conversion fikri − güç k=1,05: -24.48 ± 4.38 (pozitif = goto daha iyi).

| Yarı | goto − güç(1,05) (×1000) |
|---|---|
| 2025 ve 2026 ilk yarı | -26.37 ± 6.50 |
| sonraki yarı | -22.50 ± 5.85 |

Güç k=1,05: p<%10 atlarda kazanan/beklenen = 3082/3132 = 0.984

goto_conversion fikri: p<%10 atlarda kazanan/beklenen = 3233/3145 = 1.028

Ham: p<%10 atlarda kazanan/beklenen = 3029/3227 = 0.939
