# AtAnaliz Android 0.1

Android 8 ve üzeri ile güncel Android System WebView gerektirir. İlk sürüm sadece internet izni ister. APK, arayüzü ve başlangıç arşivini paketten okur. WebView içinde dosya erişimi ve harici sayfa açma kapalıdır. Kişisel hesap, GitHub anahtarı ve sunucu parolası gerekmez.

- Program, sabah tahmini, yarışa yakın model olasılıkları ve sonuçlar ana daldaki açık JSON dosyalarından okunur. Bugünün programı ekran açıkken üç dakikada bir kontrol edilir. GitHub yayın ve önbellek gecikmeleri olabilir.
- AGF sekmesi seçilen koşunun son 125 dakikasından en yeni 14 ölçümü listeler. İlk ve ikinci altılı ayrı gösterilir. Grafik noktaları ölçüm sırasındadır. GitHub API sınırına gelinirse kayıtlı veriler kullanılabilir.
- Takip listesi ve son açılan veri cihazda tutulur. Başlangıç paketinde 8–14 Aralık 2026 arşivi ve 15 Aralık için eBayi programı vardır. Start uyarıları yalnızca ekran açıkken uygulama içinde gösterilir.
- Günlük karne arşivdeki 10 dakika tahminini değerlendirir. Başarı oranı veya tahmin kesinlik ifade etmez.
- Birleşen kod mevcut analizleri ve GitHub Actions kaydını değiştirmez.

## Derleme

Android SDK Platform 35, Build Tools 35.0.0 ve JDK kullanın. ANDROID_HOME, KEYSTORE ve KS_PASS ortam değişkenlerini ayarlayın. Anahtarı ve parolayı depoya eklemeyin. Sürüm yükseltmelerinde aynı imza anahtarı gerekir.

```sh
cd android
./build.sh
```

İsteğe bağlı olarak ECJ değişkeni Eclipse derleyicisinin jar dosyasına ayarlanabilir. OUTPUT farklı bir APK yolu belirler. prepare.py son yedi yarış gününü ve isteğe bağlı argüman olarak verilen eBayi program JSON dosyalarını paketler. Başlangıç verilerini güncellerken test_mobile.py içindeki örnek tarihleri de güncelleyin.

## Test

Playwright ve Chromium bulunan Linux ortamında `python3 android/test_mobile.py` çalıştırılır. Test, ağdan veri alınamadığında kayıtlı programı, takip listesini, karneyi, ayrıntı ekranını ve oran grafiklerini denetler. Fiziksel Android kurulum testi ayrıca yapılmalıdır.
