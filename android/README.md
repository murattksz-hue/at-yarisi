# AtAnaliz Android 0.17

Android 8 ve üzeri ile güncel Android System WebView gerektirir. İnternet erişimi, isteğe bağlı bildirimler ve cihaz yeniden başlatıldığında zamanlanmış kontrolü koruma izni kullanılır. APK, arayüzü ve başlangıç arşivini paketten okur. WebView içinde dosya erişimi ve harici sayfa açma kapalıdır. Kişisel hesap, GitHub anahtarı ve sunucu parolası gerekmez.

- Program, sabah tahmini, yarışa yakın model olasılıkları ve sonuçlar ana daldaki açık JSON dosyalarından okunur. Bugünün programı ekran açıkken üç dakikada bir kontrol edilir. GitHub yayın ve önbellek gecikmeleri olabilir.
- AGF sekmesi seçilen koşunun son 125 dakikasından en yeni 14 ölçümü ve hedef saat kayıtlarını listeler. İlk ve ikinci altılı ayrı gösterilir. Grafik noktaları ölçüm sırasındadır. GitHub API sınırına gelinirse kayıtlı veriler kullanılabilir.
- Takip listesi ve son açılan veri cihazda tutulur. Başlangıç paketinde 8–14 Aralık 2026 arşivi ve 15 Aralık için eBayi programı vardır. Start uyarıları yalnızca ekran açıkken uygulama içinde gösterilir.
- Günlük karne sabah, 10 dakika ve mevcutsa son 5 dakika tahminlerini ayrı değerlendirir ve her tahminde ilk üç atı yüzdeleriyle gösterir. Bugün için eBayi sonuçları uygulama açıkken kontrol edilir. Arşiv sonuçları önceliklidir. Başarı oranı veya tahmin kesinlik ifade etmez.
- Birleşen kod mevcut analizleri ve GitHub Actions kaydını değiştirmez.

## At ayrıntıları ve bildirimler

Android, bugünkü programı eBayi üzerinden kontrol eder. AGF 1 ve 2 değerleri kontrol saatiyle gösterilir. Paket kaydı çevrimdışı örnektir. TJK kayıt eşiği ve sabah tahminindeki AGF ayrı kayıtlardır.

“Jokey bildirimlerini aç” seçildiğinde ağ varsa Android yaklaşık 15 dakika aralıkla günlük programı kontrol eder. Pil yönetimi geciktirebilir. İlk kontrol başlangıç kaydıdır. Aynı gün, hipodrom, koşu ve at kodu için starttan önce görülen jokey kodu değişikliği bildirilir. Önceki yarıştaki jokey farklılığı bildirim oluşturmaz.

Mesafe profilleri derleme sırasında paketlenir. At performansı ile ırk ve pist grubundaki favori başarısı depodaki farklı mesafe sınırlarını korur. Günlük sicil ve idmanlar yayımlandığında ayrıca alınır.

## Derleme

Android SDK Platform 35, Build Tools 35.0.0 ve JDK kullanın. ANDROID_HOME, KEYSTORE ve KS_PASS ortam değişkenlerini ayarlayın. Anahtarı ve parolayı depoya eklemeyin. Sürüm yükseltmelerinde aynı imza anahtarı gerekir.

```sh
cd android
./build.sh
```

İsteğe bağlı olarak ECJ değişkeni Eclipse derleyicisinin jar dosyasına ayarlanabilir. OUTPUT farklı bir APK yolu belirler. prepare.py son yedi yarış gününü ve isteğe bağlı argüman olarak verilen eBayi program JSON dosyalarını paketler. Başlangıç verilerini güncellerken test_mobile.py içindeki örnek tarihleri de güncelleyin.

## Test

Playwright ve Chromium bulunan Linux ortamında `python3 android/test_mobile.py` çalıştırılır. Test, ağdan veri alınamadığında kayıtlı programı, takip listesini, karneyi, ayrıntı ekranını ve oran grafiklerini denetler. Fiziksel Android kurulum testi ayrıca yapılmalıdır.

Koşu riski için sırasıyla 10 dakika kaydı, günlük koşu riski ve bunlar yoksa AGF ön değerlendirmesi kullanılır. Ön risk, ilk tam altılının veya sabah AGF kaydının normalize edilmiş paylarından hesaplanır. %10 altındaki payların toplamı %19,8 üzerinde orta, %31 üzerinde yüksek sayılır. Bu toplam kazanma olasılığı değildir. At ve soy mesafe sınıfları mesafe_profil verilerinden ayrı gösterilir.

AGF Değişimi ilk geçerli altılı için dondurulmuş tahmindeki normalize AGF payını kullanır. İki altılıya giren koşularda ikinci altılı için ve tahmin bulunmadığında eBayi TAM sabah kaydı ayrıca etiketlenir. Hedefler starttan 60, 30, 10 ve 5 dakika öncedir. Hedef anından itibaren beş dakika içinde alınan ilk ölçüm gerçek saatiyle gösterilir. Son 10 dakikada önceki 10 dakika içindeki ilk ölçüme göre en az 2 puan artış işaretlenir. AGF payı yatırılan para tutarını göstermez.

0.9 açılışta ve Android uygulaması öne geldiğinde programı, sonuçları, tahminleri ve veri/mobil/guncel.json dosyasını denetler. Bağlantı kesilirse kayıtlı sürüm belirtilir. Son eğitim tarihi ve kapsanan koşu sayısı Program ve Karne ekranlarındadır. Arşiv ve sürpriz adayları yalnızca yarış öncesinde üretildiyse, gün, saat, atlar ve bilinen jokeyler eşleşiyorsa gösterilir. Eşleşen 10 dakika kaydı varsa karma aday %80 mevcut ve %20 arşiv payıyla hesaplanır. Bu sıralamalar canlı tahmini değiştirmez.

### Deneysel form ve stil
`python3 prepare_style.py Tum-atlar.csv At-profilleri.csv` ile tarihli yarış ve video verilerini paketle. Ardından `node test_form.cjs Form-test.csv` ile önceki tarihleri kullanarak 10 dakika tahminini, formu ve form ile stili karşılaştır. Sonuçlar uygulamanın Karne bölümünde ayrı puanlanır. Video verileri paketleme anındaki gözlemlerdir. Aynı günün yarışları geçmişe katılmaz. Tek erken lider veya birden fazla erken lider karşısında geç atak gözlemi başına en fazla iki kez 0,04 log ağırlığı eklenir. Katsayılar deneyseldir.

`python3 race_positions.py /workspace/shared/downloads --watch` mevcut pilot/log.tsv ve 4 saniyelik görüntü şeritlerinden her koşan atı Tum-atlar.csv dosyasına ekler. Renkli yayın tablosunun ilk on konumu ve 1–18 numara renkleri desteklenir. Görünmeyen konumlar bilinmez. İlk dört uygun karede en az üç gözlem varsa medyan sıra erken konumu belirler. Son üç kare ile önceki dört karede en az ikişer gözlem varsa medyan farkı en az üç olan ilerlemeler geç atak adayı sayılır. Öncelik erken liderlerdedir. Metre ve gerçek hız ölçülmez. Deneysel puan için en az iki yarışta ve yeterli ölçümlerin en az yarısında aynı eğilim aranır. Yeni video bulguları uygulamaya paket yenilenince geçer.

AGF takibi her hipodromun ilk startından 60 dakika önce tüm koşular için başlar. Android ekranı açık ve güncel tarih seçiliyken 60, 30, 10, 5 ve 1 dakika hedeflerinde program yeniden sorgulanır. Her ölçüm gerçek okuma dakikasıyla saklanır. Arşivde bulunmayan zamanlar doldurulmaz. Sabah referansı korunur.
