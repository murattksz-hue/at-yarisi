# Ek sinyal deneyi

238 eğitim ve 63 kontrol koşusu. Kontrol başlangıcı 2026-12-11.
Temel LightGBM log kaybı 1.9406. Her satırda yalnızca bir özellik eklendi.
Negatif fark iyileşmedir. Bu kısa arşiv deneyi otomatik model seçimine girmez.

|Özellik|Kontrolde dolu at kaydı|Kayıp farkı|
|---|---:|---:|
|galop_400|652|+0.0009|
|galop_fark|640|+0.0011|
|antrenor_15|549|+0.0201|
|antrenor_30|573|-0.0095|
|ikili_90|227|+0.0000|
|taki_degisti|558|+0.0039|
|kilo_fark|605|-0.0127|
|pist_oran|549|-0.0132|
|mesafe_degisim|605|+0.0003|

Antrenör ve jokey eşleştirmesi ilk harf ve soyada dayanır, adaş riski vardır. Antrenör için son 30 günde birden çok eşleşme elenir. İkili ve takı geçmişi 90 günle sınırlıdır. Galop farkı son iki farklı idman günündeki 400 metre sürelerinin saniye cinsinden farkıdır. Kaynak puanı kullanılmaz.
