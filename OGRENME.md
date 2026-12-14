# Yarış öncesi tahmin ve öğrenme

GitHub Actions içindeki mevcut kayıt döngüsü bu işleri yürütür. Eski 10 dakika tahmini korunur. Yeni sistemin kullanacağı sıralı seçimler [canlı listelerde](veri/ogrenme/canli), sonuçlar [günlük karnelerde](veri/ogrenme/karne) oluşur. Günlük dosya adı YYYY-AA-GG.md olur. Sistem bahis oynamaz.

## Akış

1. Sabah analizinin idman dosyası varsa saklanır. Önceki tarihli son 400 metre galop süresi, kilo, jokey değişimi, apranti, handikap, önceki sıralama, pist sicili ve mesafe değişimi değerlendirilir.
2. Plana göre 60, 30, 15, 10 ve 5 dakika kala alınan eBayi görüntüleri kullanılır. Her pencere için en yakın kayıt seçilir (en çok 3 dakika erken veya 2 dakika geç). Gerçek dakika JSON içinde saklanır. Gelecekten veri taşınmaz. Eksik değerler boş kalır. AGF değişimi, ganyan düşüşü, en sert düşüş, favori değişimi ve AGF ile normalize ters ganyan farkı ölçülür.
3. Son 5 dakikada her koşu bir kez yazılır. Kaynak tahminin görüntüsü en fazla 20 dakika önce alınmış olmalıdır. Hesaplama planlanan başlangıca yetişmezse tahmin geçersizdir. JSON'daki olasılık dizileri aynı kayıttaki rows sırasını izler. Liste uzunluğu mevcut risk kuralını izler.
4. Sonuç kontrolünden sonra ve gün sonunda para_takip.csv ile eşleştirilir. Tek kazanan ve doğrulanmış katılımcılar gerekir. Koşmayan atlar elenir, derecesiz atlar katılımcı olarak kalır. Rapor favori ve seçim hatalarını, sürprizlerin ortak özelliklerini, risk sınıfına göre gerçekleşme ve Brier skorunu gösterir. Brier değeri kayıtlı sürpriz olasılığını ölçer. Maliyet ve brüt dönüş, kapanış ganyanıyla ilk tercihe 1 TL simülasyonudur.
5. Her 7 günde yeni sürüm hazırlanır. İlk eğitimde en az 12 farklı gün gerekir. Son 4 gün sınama, önceki 3 gün ağırlık ayarı, daha eski günler eğitim içindir. Canlı kayıt varsa dondurulan özellikler kullanılır. Diğer yarışlar için başlangıçtan 4 dakika önceki arşiv yeniden kurulur. Bu arşiv sonuçları canlı kanıt sayılmaz.
6. Her sürüm kendi eğitim örneklerini ve ağırlıklarını saklar. Tahmin sırasında aynı ayarlarla bu örneklerden modeller yeniden kurulur. Yeni sonuçlar eski sürümün eğitimini değiştirmez.

## Modeller ve seçim

|Kod|Yöntem|
|---|---|
|A|Mevcut BİRLEŞİK_10|
|P|Mevcut 10 dakika piyasası|
|son_piyasa|Tüm atlarda veri bulunan son 5 veya 10 dakika AGF, yoksa ters ganyan veya P|
|B|CatBoost|
|C|LightGBM|
|D|Piyasa ve hareket verili LightGBM|
|taban|Hareket değişkenleri çıkarılmış LightGBM kontrolü|
|S|Genel C ile en az 50 eğitim koşusu bulunan aile, ırk ve pist uzmanlarının ortalaması|
|E|A, B, C, D ve S için ağırlıklı ortalama. Ağırlıklar ayar kümesindeki ortalama log kaybın −10 katının softmax değerleridir.|

Maiden, Handikap, Şartlı ve Grup dahil aileler, Arap ve İngiliz, kum, çim ve sentetik için eşik ayrı uygulanır. Küçük bölümlerde genel model kullanılır. TEST.md içindeki değişken kontrolü, tek bir özelliğin değerleri atlar arasında kaydırılınca oluşan kayıp farkını gösterir. İlişkili değişkenler ve küçük örnekler nedeniyle bu farklar neden kanıtı değildir.

Yeni adayın A ve iki piyasa ölçümünden daha düşük log kayıp göstermesi gerekir. Kontrol kümesinde en az 40, aynı sürümün yarış öncesi canlı kayıtlarında en az 50 eşli koşu ve her aşamada en az 4 farklı gün aranır. Günlük ortalama iyileşme 0,005 ve iki standart hata toplamını geçmelidir. Bu bir seçim kuralıdır, istatistiksel garanti sağlamaz. Canlı aşamada aktif model de geçilmelidir. En düşük kayıplı uygun aday ertesi gün yeni listenin aktif modeli olur. Aksi halde önceki seçim korunur. Eski 10 dakika raporu bu seçimden bağımsızdır.

## Yerel kullanım

```sh
python3 -m pip install numpy pytest -r requirements-ogrenme.txt
python3 -m pytest tests -q
python3 scripts/ogrenme.py egit 2026-12-14
```

Mevcut sürüm yeniden yazılmaz. Canlı tahmin için plan otomatik olarak `canli YYYY-AA-GG 'Hipodrom|No'`, sonuç kontrolünde `rapor YYYY-AA-GG`, gün sonunda iş akışı `gece YYYY-AA-GG` çağırır. Eğitim ve karar yalnızca gün sonunda yapılır.

[İlk geriye dönük test](veri/ogrenme/surum/2026-12-14/TEST.md) 244 koşu içerir. Sadece iki koşuda uygun 5 dakika görüntüsü vardı. Galop etkisi ölçülemedi. Yeni kayıtlar yeterli olana kadar bu iki sinyalin katkısı belirsizdir.

## Geçmiş kayıtlar ve günlük veri denetimi

[Veri denetimi](veri/denetim/arsiv.md) 26 Kasım–14 Aralık 2026 arşivini kapsar. [Ek sinyal deneyi](veri/denetim/SINYAL.md) özellikleri ayrı ayrı karşılaştırır. Önceden dondurulan sürüm ve tahminler korunur. Yeni veriler sonraki haftalık eğitime girer.

- Sonuçlar eBayi günlük tam sonuç kayıtlarından tarih, hipodrom, koşu ve ad kontrolüyle tamamlanır. İlk sıra kayıtlarıyla çelişen yarışlar dışarıda kalır. İlk ganyan değerleri ayrı tutulur. 27 Kasım Bursa 4 için değişen altı değer TJK sonuç CSV'si ile ayrıca doğrulandı.
- Tahminden sonra koşmayan at varsa kalan olasılıklar puanlama için yeniden ölçeklenir. Bu koşular canlı model seçimine ve getiri hesabına katılmaz. Şanlıurfa 14 Aralık 2. koşuda iki birinci olduğu için tek kazanan eğitimine alınmaz.
- 26 ve 27 Kasım eksik sicil dosyaları ilk UTC program CSV'leri, sabah tahminleri ve önceki günlerin at geçmişiyle yeniden üretildi. Eşsiz ülke eki farklılıkları aynı yarış içinde eşleştirilir.
- Pegadrom'da geçmiş bir koşunun sayfası daha sonraki idmanları içerebilir. Yalnızca yarış gününden önceki idmanlar kabul edilir. Güncel puan kullanılmaz. 400 metre süresi saniye cinsindendir. Geriye dönük veri, o gün canlı kaydedilmiş tahmin yerine geçmez.
- Kayıt planı 120, 90, 60, 45, 30, 20, 15, 12, 10, 5, 3 ve 1 dakika kala çalışmayı hedefler. Saatlerin gerçekleşmesi çalıştırıcının zamanlamasına bağlıdır. 3 ve 1 dakika kayıtları 5 dakika önce dondurulmuş bir tahmine eklenmez.
- Gün sonu görevinde bugün ve dün tekrar kontrol edilir. Eksik galop atları için sayfalar tekrar denenir. Günlük raporlar veri/denetim altında tarihle yazılır. Kaynağa erişilemezse mevcut dosya korunur.

Yerel rapor ve bağımsız deney için aşağıdaki komutlar kullanılabilir. İndirmeyi açmak için ilk komuta `--sonuc --galop` eklenebilir.

```sh
python3 scripts/veri_denetim.py arsiv
python3 scripts/ek_sinyal.py 2026-12-14
```

## Olasılık kalibrasyonu

[Kalibrasyon raporu](veri/denetim/KALIBRASYON.md) ilk 175 yarışta log kaybı en aza indiren üssü seçer (0,50–1,50 arası, 0,05 adımlarla). Sonraki 108 yarış kontrol içindir. İlk katsayı ve tarih sınırları veri/denetim/kalibrasyon.json içinde sabitlenir. Gece çalışan scripts/olcum.py canlı kayıtları ayrıca puanlar.

A aktifken, her koşuda A_kalibre olasılıkları ham A ile birlikte kaydedilir. Canlı tabloda ilk tercihin aktif olasılığı ve aday değeri ayrı gösterilir. Sıralama ve risk listesi uzunluğu korunur. En az dört farklı günde 50 eşli yarış gereklidir. Hem arşiv hem canlı kontrolde ilk tercih Brier skoru ve tüm koşunun log kaybı düşerse kalibrasyon ertesi gün A için etkinleşir. Canlı koşullar sonradan sağlanmazsa ham olasılıklara dönülür. Yeni bir model A'nın yerini alırsa A katsayısı ona uygulanmaz.
