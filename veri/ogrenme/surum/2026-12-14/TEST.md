# Kronolojik kontrol · 2026-12-14

Puanlanan koşu sayısı **54**

|Model|N|İlk 1|İlk 3|İlk 5|Sürpriz ilk 3|Log kayıp|Piyasadan fark|Maliyet / brüt dönüş (TL)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|A|54|24.1%|66.7%|83.3%|1/16|1.9061|-0.0142|54 / 29.80|
|B|54|24.1%|63.0%|79.6%|3/16|1.9399|+0.0197|54 / 33.40|
|C|54|22.2%|53.7%|79.6%|2/16|2.0005|+0.0803|54 / 26.20|
|D|54|24.1%|59.3%|79.6%|1/16|2.0315|+0.1113|54 / 28.35|
|E|54|24.1%|55.6%|77.8%|0/16|1.9538|+0.0336|54 / 29.55|
|P|54|25.9%|57.4%|83.3%|1/16|1.9203|+0.0000|54 / 31.65|
|S|54|24.1%|55.6%|74.1%|3/16|1.9981|+0.0778|54 / 31.60|
|irk=Arap|19|21.1%|57.9%|78.9%|0/4|2.0628|+0.1390|19 / 10.75|
|irk=İngiliz|35|20.0%|51.4%|77.1%|3/12|2.0601|+0.1418|35 / 13.05|
|pist=Kum|37|29.7%|64.9%|78.4%|0/9|1.9172|+0.0935|37 / 29.30|
|son_piyasa|54|25.9%|57.4%|83.3%|1/16|1.9193|-0.0009|54 / 31.65|
|taban|54|31.5%|63.0%|79.6%|3/16|1.9354|+0.0151|54 / 46.15|

Her koşuda ilk seçime 1 TL varsayımı. Kesin ganyan yoksa maliyete de katılmaz.
Negatif fark piyasadan daha düşük kayıp gösterir. Sürpriz eşiği piyasa olasılığının %10 altında olmasıdır.

## Risk ve hatalar

- düşük (8) beklenen %14.5, gerçekleşen %0.0, Brier 0.023
- orta (17) beklenen %22.2, gerçekleşen %35.3, Brier 0.232
- yüksek (29) beklenen %33.6, gerçekleşen %34.5, Brier 0.231

İlk üç dışında kalan 24 kazananın grupları (grup içi kaçan / toplam)

- irk=İngiliz 16/35
- pist=Kum 14/37
- aile=Handikap 11/23
- aile=Şartlı 10/16
- pist=Sentetik 10/17
- irk=Arap 8/19
- aile=Maiden (kazanmamışlar) 3/9

## Sürpriz kazananlar

- hp için diğer atların ortalamasından fark -0.259 (11 koşu)
- kilo için diğer atların ortalamasından fark -0.210 (16 koşu)
- jokey_degisti için diğer atların ortalamasından fark +0.089 (13 koşu)
- agf_artis için diğer atların ortalamasından fark +0.002 (16 koşu)
- g_dusus için diğer atların ortalamasından fark -0.029 (16 koşu)
- ani_dusus için diğer atların ortalamasından fark -0.064 (16 koşu)

## Koşu incelemesi

Sırasıyla kazanan ve modelin ilk tercihi için gözlenen farklar. Nedensellik göstermez.

- 2026-12-11 Bursa 1 · ÇUBUKLU (1. sıra), seçim ÇUBUKLU (1.), piyasa favorisi ÇUBUKLU (1.)
- 2026-12-11 Bursa 2 · ROGER KING (4. sıra), seçim SELLY SU (4.), piyasa favorisi STEEL HUNTER (11.)
  - ROGER KING / SELLY SU · P 0.104 / 0.13, hp 41 / 40, jokey O.YILDIZ / C.ALTUN, kilo 54.5 / 54, pist_oran 0.5 / 0, agf_artis 0.0025 / -0.0009, g_dusus 0.511 / -0.929, uyumsuzluk -0.0247 / 0.027
  - ROGER KING / STEEL HUNTER · P 0.104 / 0.173, jokey O.YILDIZ / MAH.TURAN, pist_oran 0.5 / 0.125, agf_artis 0.0025 / -0.0059, g_dusus 0.511 / 0.0656, uyumsuzluk -0.0247 / 0.0914
- 2026-12-11 Bursa 4 · CROWN JEWEL (1. sıra), seçim CROWN JEWEL (1.), piyasa favorisi CROWN JEWEL (1.)
- 2026-12-11 Bursa 5 · AL SEHER (1. sıra), seçim AL SEHER (1.), piyasa favorisi AL SEHER (1.)
- 2026-12-11 Bursa 6 · BORN HERO (1. sıra), seçim BORN HERO (1.), piyasa favorisi BORN HERO (1.)
- 2026-12-11 Bursa 7 · GOLDEN RHYTHM (3. sıra), seçim SURPRISE ME (4.), piyasa favorisi SURPRISE ME (4.)
  - GOLDEN RHYTHM / SURPRISE ME · P 0.146 / 0.256, jokey A.YILDIZ / O.YILDIZ, mesafe_degisim -100 / 0, g_dusus 0.563 / 0.138, uyumsuzluk 0.0685 / 0.0565
- 2026-12-11 İzmir 1 · MIO ZIO (1. sıra), seçim MIO ZIO (1.), piyasa favorisi MIO ZIO (1.)
- 2026-12-11 İzmir 2 · KIVILCIM ATEŞİ (6. sıra), seçim ERGEN (7.), piyasa favorisi ERGEN (7.)
  - KIVILCIM ATEŞİ / ERGEN · P 0.114 / 0.192, hp 68 / 71, jokey S.AKŞIN AP / K.YILMAZ AP, kilo 57 / 61, pist_oran 0.171 / 0.222, mesafe_degisim -400 / 200, agf_artis 0.008 / -0.0104, g_dusus 0.318 / 0.419, uyumsuzluk -0.0712 / 0.0151
- 2026-12-11 İzmir 3 · SHADOW (2. sıra), seçim SENORNO (2.), piyasa favorisi SENORNO (2.)
  - SHADOW / SENORNO · P 0.187 / 0.551, hp 24 / 27, jokey Y.GÖKÇE AP / M.M.BİLGİN, kilo 54 / 57, agf_artis 0.0194 / -0.0428, g_dusus -0.0541 / 0.216, uyumsuzluk 0.069 / 0.205
- 2026-12-11 İzmir 4 · NORTHERN SHOT (5. sıra), seçim ENGİNTRON (4.), piyasa favorisi ENGİNTRON (4.)
  - NORTHERN SHOT / ENGİNTRON · P 0.0446 / 0.315, hp 69 / 85, jokey B.BÜLBÜL AP / M.ÇİÇEK, kilo 54 / 56, pist_oran 0.192 / 0.13, mesafe_degisim 100 / 200, agf_artis 0.0014 / -0.0019, g_dusus -0.636 / -0.378, uyumsuzluk 0.0019 / 0.093
- 2026-12-11 İzmir 5 · EDİZBARIŞ (6. sıra), seçim ÇAĞDAŞ ALAÇAT (6.), piyasa favorisi ÇAĞDAŞ ALAÇAT (6.)
  - EDİZBARIŞ / ÇAĞDAŞ ALAÇAT · P 0.0872 / 0.263, jokey Y.Ş.GÜMÜŞ / Y.GÖKÇE, kilo 61.5 / 59.5, pist_oran 0.167 / 0.145, mesafe_degisim 600 / 100, g_dusus 0.043 / 0.158, uyumsuzluk -0.0694 / 0.0448
- 2026-12-11 İzmir 6 · GOLDEN CITY (2. sıra), seçim EMPEROR (2.), piyasa favorisi GOLDEN CITY (1.)
  - GOLDEN CITY / EMPEROR · hp 56 / 54, jokey N.AVCİ / M.M.BİLGİN, kilo 59.5 / 58.5, pist_oran 0.25 / 0.2, mesafe_degisim 200 / 0, g_dusus -1.05 / -0.0625, uyumsuzluk 0.243 / -0.00745
- 2026-12-11 İzmir 7 · ROSİLDA (1. sıra), seçim ROSİLDA (1.), piyasa favorisi ROSİLDA (1.)
- 2026-12-12 Adana 2 · SERDENİZ (1. sıra), seçim SERDENİZ (1.), piyasa favorisi SERDENİZ (1.)
- 2026-12-12 Adana 3 · MARCO KING (1. sıra), seçim MARCO KING (1.), piyasa favorisi MARCO KING (1.)
- 2026-12-12 Adana 4 · SCHATZ (5. sıra), seçim DOLCE MARE (6.), piyasa favorisi DOLCE MARE (6.)
  - SCHATZ / DOLCE MARE · P 0.0952 / 0.196, hp 58 / 66, jokey MÜS.ÇELİK / V.ABİŞ, kilo 55.5 / 59.5, mesafe_degisim -600 / 100, agf_artis 0.0014 / -0.0134, g_dusus -1.63 / 0.718, uyumsuzluk -0.034 / 0.0152
- 2026-12-12 Adana 5 · LHERARY (8. sıra), seçim DIAMOND CHILD (2.), piyasa favorisi DIAMOND CHILD (2.)
  - LHERARY / DIAMOND CHILD · P 0.0178 / 0.57, jokey MÜS.ÇELİK / V.ABİŞ, agf_artis -0.00055 / 0.0137, g_dusus 0.763 / 0, uyumsuzluk 0.00733 / -0.0949
- 2026-12-12 Adana 6 · ÜNAL GÖZ (2. sıra), seçim BOZALAN (7.), piyasa favorisi BOZALAN (7.)
  - ÜNAL GÖZ / BOZALAN · P 0.125 / 0.281, hp 53 / 46, jokey İ.AKYAVUZ / V.ABİŞ, kilo 59.5 / 56, mesafe_degisim 100 / -100, agf_artis 0.00045 / -0.00085, g_dusus 0.148 / 0.606, uyumsuzluk 0.00377 / 0.0527
- 2026-12-12 Adana 7 · BLACK AS NIGHT (4. sıra), seçim ROLLER DEĞİŞTİ (2.), piyasa favorisi MYSTIC RUNNER (5.)
  - BLACK AS NIGHT / ROLLER DEĞİŞTİ · P 0.0881 / 0.223, jokey M.G.ARSLAN / M.AKYAVUZ, pist_oran 1 / 0.333, g_dusus 0.407 / 0.538, uyumsuzluk 0.00112 / -0.0343
  - BLACK AS NIGHT / MYSTIC RUNNER · P 0.0881 / 0.253, hp 40 / 44, jokey M.G.ARSLAN / V.ABİŞ, kilo 56 / 58, pist_oran 1 / 0.25, mesafe_degisim 0 / -100, g_dusus 0.407 / -0.923, uyumsuzluk 0.00112 / 0.0677
- 2026-12-12 İstanbul 1 · ELYSIUM (6. sıra), seçim NORTH BRIDE (2.), piyasa favorisi NORTH BRIDE (2.)
  - ELYSIUM / NORTH BRIDE · P 0.0633 / 0.508, jokey A.KURŞUN / H.KARATAŞ, kilo 57 / 59, agf_artis 0.0094 / -0.0448, g_dusus -0.0326 / 0.027, uyumsuzluk 0.000968 / 0.12
- 2026-12-12 Adana 8 · MYNEMOSYNE (5. sıra), seçim AUTHORION (7.), piyasa favorisi AUTHORION (7.)
  - MYNEMOSYNE / AUTHORION · P 0.089 / 0.447, jokey M.AKYAVUZ / V.ABİŞ, kilo 55 / 57, g_dusus 0.26 / 0.407, uyumsuzluk 0.0115 / 0.203
- 2026-12-12 İstanbul 2 · AÇAKIZ (5. sıra), seçim ZİNAMIN (5.), piyasa favorisi IĞDIR KIZI (3.)
  - AÇAKIZ / ZİNAMIN · P 0.141 / 0.165, hp 57 / 61, jokey A.YILDIZ / E.AKPINAR AP, kilo 60 / 59, mesafe_degisim 0 / 700, agf_artis 0.0036 / -0.0107, g_dusus 0.0934 / 0.618, uyumsuzluk 0.0574 / -0.0177
  - AÇAKIZ / IĞDIR KIZI · P 0.141 / 0.228, hp 57 / 59, jokey A.YILDIZ / Y.GÖKÇE AP, kilo 60 / 61, pist_oran 0 / 0.136, mesafe_degisim 0 / 700, agf_artis 0.0036 / -0.0061, g_dusus 0.0934 / -0.646, uyumsuzluk 0.0574 / 0.0987
- 2026-12-12 Adana 9 · TAKEACHANCEONME (2. sıra), seçim SPRINT MASTER (7.), piyasa favorisi SPRINT MASTER (7.)
  - TAKEACHANCEONME / SPRINT MASTER · P 0.199 / 0.261, hp 40 / 35, jokey M.A.SOLMAZ / V.ABİŞ, kilo 56 / 53.5, pist_oran 0.5 / 0, mesafe_degisim 100 / 0, g_dusus 0.594 / 0.572, uyumsuzluk 0.133 / 0.0366
- 2026-12-12 İstanbul 4 · ŞENALPTUĞ (2. sıra), seçim SARAFİM (3.), piyasa favorisi SARAFİM (3.)
  - ŞENALPTUĞ / SARAFİM · P 0.164 / 0.313, hp 100 / 91, jokey A.YILDIZ / H.KARATAŞ, kilo 59 / 56, pist_oran 0.4 / 0.125, agf_artis -0.00235 / -0.0072, g_dusus 0.302 / 0.457, uyumsuzluk 0.0576 / 0.0296
- 2026-12-12 İstanbul 5 · ROYAL SPLENDOR (2. sıra), seçim IMAGINE OF YAZ (2.), piyasa favorisi IMAGINE OF YAZ (2.)
  - ROYAL SPLENDOR / IMAGINE OF YAZ · P 0.206 / 0.373, jokey G.ÖZÇELİK / O.ÖZTÜRK, agf_artis 0.0314 / -0.0294, g_dusus 0.234 / 0.208, uyumsuzluk 0.13 / 0.00514
- 2026-12-12 İstanbul 6 · YARGIÇ (5. sıra), seçim LIVE YOUR FREEDOM (7.), piyasa favorisi LIVE YOUR FREEDOM (7.)
  - YARGIÇ / LIVE YOUR FREEDOM · P 0.125 / 0.225, hp 62 / 78, jokey B.BÜLBÜL AP / H.KARATAŞ, kilo 49.5 / 58.5, pist_oran 0.167 / 0.333, mesafe_degisim -100 / 200, agf_artis 0.00095 / -0.0006, g_dusus -0.811 / 0.682, uyumsuzluk 0.0217 / 0.0913
- 2026-12-12 İstanbul 7 · BATURALP CAN (1. sıra), seçim BATURALP CAN (1.), piyasa favorisi BATURALP CAN (1.)
- 2026-12-12 İstanbul 8 · DIAMOND BROTHERS (6. sıra), seçim SONG RISING (5.), piyasa favorisi SONG RISING (5.)
  - DIAMOND BROTHERS / SONG RISING · P 0.14 / 0.281, hp 89 / 84, jokey G.ÖZÇELİK / H.KARATAŞ, kilo 60 / 57, pist_oran 0.222 / 0.158, mesafe_degisim 0 / -600, g_dusus 0.312 / 0.869, uyumsuzluk -0.022 / -0.105
- 2026-12-12 İstanbul 9 · HULUSİBEY (7. sıra), seçim ÖZGÜR (5.), piyasa favorisi ÖZGÜR (5.)
  - HULUSİBEY / ÖZGÜR · P 0.0789 / 0.348, hp 42 / 62, jokey E.AKPINAR AP / A.KURŞUN, kilo 56 / 60, pist_oran 0 / 0.2, mesafe_degisim -300 / -100, g_dusus -0.183 / 0.512, uyumsuzluk 0.00208 / 0.0165
- 2026-12-13 İzmir 1 · ZİYA KARDEŞLER (1. sıra), seçim ZİYA KARDEŞLER (1.), piyasa favorisi ZİYA KARDEŞLER (1.)
- 2026-12-13 İzmir 2 · WIN LIKE A MAN (2. sıra), seçim LADY RIVELYA (2.), piyasa favorisi LADY RIVELYA (2.)
  - WIN LIKE A MAN / LADY RIVELYA · P 0.321 / 0.501, hp 49 / 51, jokey M.M.BİLGİN / N.AVCİ, kilo 59 / 60, pist_oran 0.25 / 0.667, mesafe_degisim 0 / -200, agf_artis 0.0293 / -0.0353, g_dusus 0.268 / 0.0189, uyumsuzluk -0.141 / 0.235
- 2026-12-13 İzmir 3 · BLUE REFLECTION (4. sıra), seçim APOLLO MAXIMUS (5.), piyasa favorisi APOLLO MAXIMUS (5.)
  - BLUE REFLECTION / APOLLO MAXIMUS · P 0.0786 / 0.27, hp 71 / 67, jokey B.M.MIRIK / N.AVCİ, kilo 61.5 / 58.5, pist_oran 0.25 / 0.364, agf_artis 0.0025 / -0.0093, g_dusus 0.321 / 0.253, uyumsuzluk -0.0179 / 0.0339
- 2026-12-13 İzmir 4 · TATLI TEBESSÜM (1. sıra), seçim TATLI TEBESSÜM (1.), piyasa favorisi TATLI TEBESSÜM (1.)
- 2026-12-13 İzmir 5 · GÜRSELHAN (4. sıra), seçim SANCAR EFESİ (4.), piyasa favorisi SANCAR EFESİ (4.)
  - GÜRSELHAN / SANCAR EFESİ · P 0.128 / 0.223, hp 52 / 48, jokey B.BÜLBÜL / HA.GÖKÇE, kilo 62 / 58.5, pist_oran 0.0952 / 0, mesafe_degisim -100 / -200, agf_artis 0.00015 / -0.00105, g_dusus -0.463 / 0.31, uyumsuzluk 0.0502 / 0.0953
- 2026-12-13 İzmir 6 · SALGUR (3. sıra), seçim KORGÜN (3.), piyasa favorisi KORGÜN (3.)
  - SALGUR / KORGÜN · P 0.18 / 0.237, hp 80 / 63, jokey N.AVCİ / H.KARATAŞ, pist_oran 0.15 / 0, mesafe_degisim 100 / -100, g_dusus 0.459 / -0.931, uyumsuzluk 0.0624 / -0.0116
- 2026-12-13 Adana 1 · STAR WIZARD (4. sıra), seçim OTTANTOTTO (4.), piyasa favorisi FALCON POWER (3.)
  - STAR WIZARD / OTTANTOTTO · P 0.0455 / 0.185, hp 40 / 39, jokey Y.CENGİZ / İ.KATI, kilo 59.5 / 59, mesafe_degisim 0 / -200, agf_artis 0.0104 / -0.0163, g_dusus 0.0504 / -0.349, uyumsuzluk -0.0105 / 0.0611
  - STAR WIZARD / FALCON POWER · P 0.0455 / 0.217, jokey Y.CENGİZ / M.AKYAVUZ, mesafe_degisim 0 / -100, agf_artis 0.0104 / -0.0167, g_dusus 0.0504 / -0.159, uyumsuzluk -0.0105 / 0.154
- 2026-12-13 İzmir 7 · PERFECT WHITE (7. sıra), seçim SHINE AGAIN (6.), piyasa favorisi SMYRNA POWER (2.)
  - PERFECT WHITE / SHINE AGAIN · P 0.0923 / 0.208, hp 37 / 52, jokey R.KETME AP / Ö.F.ÖZEN, kilo 55 / 58, pist_oran 0.0588 / 0.4, mesafe_degisim 100 / 400, g_dusus -0.188 / 0.369, uyumsuzluk -0.0541 / 0.0705
  - PERFECT WHITE / SMYRNA POWER · P 0.0923 / 0.283, hp 37 / 50, jokey R.KETME AP / K.YILMAZ AP, kilo 55 / 57, pist_oran 0.0588 / 0.105, mesafe_degisim 100 / 600, g_dusus -0.188 / -0.24, uyumsuzluk -0.0541 / 0.0585
- 2026-12-13 Adana 2 · BELİNAY TAY (3. sıra), seçim VEKOMA LIGHT (6.), piyasa favorisi VEKOMA LIGHT (6.)
  - BELİNAY TAY / VEKOMA LIGHT · P 0.169 / 0.52, jokey M.S.ÇELİK / A.ÇELİK, kilo 57 / 59, mesafe_degisim 100 / 200, agf_artis -0.0028 / -0.0314, g_dusus 0.0526 / 0.5, uyumsuzluk 0.0586 / 0.0705
- 2026-12-13 İzmir 8 · SHINDINDINE (6. sıra), seçim KINIK (3.), piyasa favorisi KINIK (3.)
  - SHINDINDINE / KINIK · P 0.0318 / 0.63, jokey B.ÇETİN AP / İ.SOYAD, kilo 53 / 57, mesafe_degisim 0 / -200, g_dusus -0.672 / 0.19, uyumsuzluk -0.000552 / 0.223
- 2026-12-13 Adana 3 · KIZILCAHAMAM BEYİ (3. sıra), seçim LAMBERHURST (2.), piyasa favorisi LAMBERHURST (2.)
  - KIZILCAHAMAM BEYİ / LAMBERHURST · P 0.192 / 0.24, hp 84 / 89, jokey MÜS.ÇELİK / V.ABİŞ, kilo 61 / 60, pist_oran 0.467 / 0.304, mesafe_degisim 100 / -100, g_dusus 0.234 / -0.261, uyumsuzluk 0.0682 / 0.0379
- 2026-12-13 Adana 4 · ÇİĞDEMLİ (8. sıra), seçim GÜLEYCANOĞLU (2.), piyasa favorisi UMUTSER (3.)
  - ÇİĞDEMLİ / GÜLEYCANOĞLU · P 0.0706 / 0.151, hp 27 / 59, jokey M.BAYIR / M.AKYAVUZ, kilo 50 / 61.5, mesafe_degisim 200 / 600, agf_artis 0.0048 / -0.0035, g_dusus -0.143 / -0.638, uyumsuzluk -0.002 / 0.00467
  - ÇİĞDEMLİ / UMUTSER · P 0.0706 / 0.191, hp 27 / 48, jokey M.BAYIR / V.ABİŞ, kilo 50 / 56, mesafe_degisim 200 / 300, agf_artis 0.0048 / -0.00155, g_dusus -0.143 / 0.57, uyumsuzluk -0.002 / -0.0136
- 2026-12-13 Adana 5 · FRÜHLİNG (6. sıra), seçim MYTHICAL MAN (2.), piyasa favorisi MYTHICAL MAN (2.)
  - FRÜHLİNG / MYTHICAL MAN · P 0.0846 / 0.346, hp 38 / 62, jokey MÜS.ÇELİK / A.SÖZEN, kilo 54 / 55, pist_oran 0 / 0.1, agf_artis 0 / -0.0017, g_dusus 0.13 / 0.269, uyumsuzluk -0.0312 / 0.0628
- 2026-12-14 Bursa 1 · AL SAROUT (4. sıra), seçim SANDUHAN (4.), piyasa favorisi SANDUHAN (4.)
  - AL SAROUT / SANDUHAN · P 0.104 / 0.343, hp 68 / 88, jokey Y.GÖKÇE AP / Ö.YILDIRIM, kilo 58 / 57, pist_oran 0.3 / 0, mesafe_degisim -200 / 0
- 2026-12-14 Bursa 3 · ZENG (6. sıra), seçim OĞUL ÇINAR (2.), piyasa favorisi OĞUL ÇINAR (2.)
  - ZENG / OĞUL ÇINAR · P 0.115 / 0.17, hp 63 / 76, jokey M.BAĞ AP / O.ÖZTÜRK, kilo 53 / 59.5, pist_oran 0.2 / 0.208, agf_artis 0.0014 / -0.0044, g_dusus 0.392 / 0.697, uyumsuzluk -0.0471 / 0.0124
- 2026-12-14 Bursa 4 · SHADOW GENIUS (1. sıra), seçim SHADOW GENIUS (1.), piyasa favorisi SHADOW GENIUS (1.)
- 2026-12-14 Bursa 6 · TIME TO VICTORY (5. sıra), seçim INVINCIBLE STAR (5.), piyasa favorisi HOLD ON TO LIFE (3.)
  - TIME TO VICTORY / INVINCIBLE STAR · P 0.0596 / 0.273, jokey O.YILDIZ / K.TOKAÇOĞLU, mesafe_degisim -300 / -200, g_dusus -0.455 / 0.52, uyumsuzluk -0.0646 / 0.0412
  - TIME TO VICTORY / HOLD ON TO LIFE · P 0.0596 / 0.29, jokey O.YILDIZ / MAHS.TURAN, kilo 57 / 60, mesafe_degisim -300 / -200, g_dusus -0.455 / -0.64, uyumsuzluk -0.0646 / 0.121
- 2026-12-14 Bursa 7 · GÜMBÜR BABA (2. sıra), seçim ARDENSOY (8.), piyasa favorisi ARDENSOY (8.)
  - GÜMBÜR BABA / ARDENSOY · P 0.158 / 0.33, hp 58 / 54, jokey A.MEH.ALTIN / A.YILDIZ, kilo 58.5 / 56.5, pist_oran 0.2 / 0.4, g_dusus 0.533 / -0.0192, uyumsuzluk 0.0485 / 0.0796
- 2026-12-14 Şanlıurfa 1 · KÜÇÜK BOZTEPE (2. sıra), seçim MUCİZE HAN (2.), piyasa favorisi MUCİZE HAN (2.)
  - KÜÇÜK BOZTEPE / MUCİZE HAN · P 0.143 / 0.344, hp 60 / 95, jokey F.YARDIMCI / İ.AKYAVUZ, kilo 59 / 62, pist_oran 0.119 / 0.0556, mesafe_degisim 0 / 200, agf_artis -0.0004 / -0.0359, g_dusus -0.733 / 0.676, uyumsuzluk 0.0563 / -0.0447
- 2026-12-14 Şanlıurfa 3 · EGALİTE (2. sıra), seçim STAR SONN (4.), piyasa favorisi STAR SONN (4.)
  - EGALİTE / STAR SONN · P 0.113 / 0.412, jokey A.AKDEMİR / F.YARDIMCI, pist_oran 0 / 0.333, mesafe_degisim -300 / -200, agf_artis 0.0084 / -0.00705, g_dusus -0.0408 / 0.77, uyumsuzluk -0.023 / 0.116
- 2026-12-14 Şanlıurfa 4 · TEZGAHTAR NEBAHAT (3. sıra), seçim YELİN (6.), piyasa favorisi YELİN (6.)
  - TEZGAHTAR NEBAHAT / YELİN · P 0.145 / 0.196, hp 53 / 38, jokey Y.CENGİZ / A.H.BAYAR, kilo 57 / 52, pist_oran 0.15 / 0, mesafe_degisim -400 / 0, agf_artis 0.0055 / -0.00505, g_dusus -0.119 / -0.5, uyumsuzluk 0.0542 / 0.0896
- 2026-12-14 Şanlıurfa 5 · UĞUR MELEĞİ (1. sıra), seçim UĞUR MELEĞİ (1.), piyasa favorisi UĞUR MELEĞİ (1.)
- 2026-12-14 Şanlıurfa 6 · LION OF THE NORTH (3. sıra), seçim WILD FALCON (5.), piyasa favorisi WILD FALCON (5.)
  - LION OF THE NORTH / WILD FALCON · P 0.155 / 0.327, hp 44 / 37, jokey A.AKDEMİR / İ.AKYAVUZ, kilo 60 / 57, pist_oran 0.333 / 0.2, mesafe_degisim 100 / -100, g_dusus 0.38 / -1.02, uyumsuzluk 0.00525 / 0.194
- 2026-12-14 Şanlıurfa 7 · DOĞANIN ASLANI (2. sıra), seçim MİRAÇHAT (3.), piyasa favorisi MİRAÇHAT (3.)
  - DOĞANIN ASLANI / MİRAÇHAT · P 0.17 / 0.438, hp 31 / 24, jokey İ.KATAR / R.DOĞAN, kilo 59 / 57, g_dusus 0.082 / 0.301, uyumsuzluk 0.0458 / 0.198
- 2026-12-14 Şanlıurfa 8 · SUPER CHIRON (8. sıra), seçim LORD OF THE BLACK (2.), piyasa favorisi LORD OF THE BLACK (2.)
  - SUPER CHIRON / LORD OF THE BLACK · P 0.0795 / 0.177, hp 85 / 76, jokey S.KAPLAN / A.AKDEMİR, pist_oran 0.25 / 0.185, mesafe_degisim -300 / 100, g_dusus -0.35 / 0.633, uyumsuzluk -0.00454 / -0.0373

## Özellik kontrolü

LightGBM'de her özelliği sırayla koşu içinde bir at kaydırınca log kayıptaki değişim. Negatif değer zarara işaret edebilir.

- A +0.0847
- P +0.0674
- v9 +0.0477
- h2h -0.0083
- kilo +0.0001
- hp -0.0106
- jokey_degisti -0.0022
- apranti +0.0033
- ort_sira_8 +0.0138
- mesafe_degisim -0.0116
- mesafe +0.0000
- pist_oran +0.0017
- galop ölçülmedi
- alan +0.0000
- agf60 -0.0094
- g60 +0.0111
- agf30 +0.0063
- g30 +0.0027
- agf15 -0.0037
- g15 -0.0119
- agf10 -0.0113
- g10 -0.0202
- agf5 +0.0000
- g5 +0.0000
- agf_artis +0.0166
- g_dusus +0.0124
- uyumsuzluk -0.0147
- favori_degisti +0.0000
- ani_dusus +0.0054
