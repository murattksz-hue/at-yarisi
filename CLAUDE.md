# at-yarisi: Claude için proje notları

Türkiye at yarışları (TJK): her koşuyu kaydet, koşudan önce tahmin yap, sonucu ölç, hatalarımızdan öğren. **Önce `ANALIZ_INDEKSI.md` oku** (tüm analizler ve sonuçları tek tabloda; geri çekilen/geçersiz bulgular işaretli). Ayrıntılı bulgular `BILGI.md` (tarihli bölümler), bekleyen testler `YAPILACAK_TESTLER.md`.

## Kullanıcı tercihleri (uy)
- **Kısa ve net Türkçe**, laf kalabalığı yok. Telefondan adım adım yönlendir. Belirsizliği açıkça söyle.
- **Repoyu bozma.** Canlı sisteme (`agf_plan.py`, `agf_kayit.py`, `.github/workflows/kayit.yml`) dokunmadan önce onay al; değişiklikten sonra sahte saatle dene (`PLAN_DENEME=1 PLAN_SIMDI=...`).
- **KURAL (kullanıcı koydu, kupon):** kalabalık ve riskli koşuya (açık koşu riski yüksek, çok at) daha ÇOK at, düşük riskli koşuya az at. Kupon kurarken önce risk sınıfı ve liste uzunluğu (3/4/5), kolon sayısı sonra. TEK AT yalnızca açık koşu riski DÜŞÜK sınıfta VE piyasa favori payı >=%50 iken (kullanıcı kuralı 27.11; İzmir 4'te %37'lik Canvelo tek at yatıp 30 kolonu birden yaktı); aksi halde en az 2 at, orta ve yüksek riskte liste. Riskli koşuya ASLA tek at koyma, kupon ayarı gerekse bile (kullanıcı tekrar vurguladı 27.11). Bütçe yetmezse altılıdan vazgeç, daha kısa bahis öner. Bunu ihlal etme, gerekçe yazma, uzatma.
- **KURAL (risk sınıfı, kullanıcı koydu 27.11):** her öneri/kupon öncesi koşunun risk sınıfını tüm analizlerle belirle (AGF riski `tahmin_10dk` sınıfı + `kosu_riski_modeli.py` + çeşit/at sayısı). Ölçüler çelişirse DAHA RİSKLİ olanı al. Hatasız ayırt etmek mümkün değil (AUC ~0,66), bunu söylemeden kesinmiş gibi sunma.
- **KURAL (AGF ile v9 ayrışırsa, 27.11):** atı listeden ÇIKARMA, EKLE. AGF'nin yükselttiği at gelir, v9'un tuttuğu at da kalır. "AGF'ye uy" kararı test edilmedi (Bursa 5'te Sinoplu Merve çıkarılıp Havzalı konmuş, Sinoplu 2., Havzalı 6. bitirdi). Liste uzunluğu risk sınıfına göre kalır, ayrışma için ek kolon gerekirse bütçeyi değil riski öncele.
- **KURAL (doğrulama, 28.11):** kupon sonucu, günlük özet ve analiz cümlesi yazmadan önce her ayağı/koşuyu/sayıyı kaynak veriden yeniden oku, hafızadan yazma. Kupon için `scripts/kupon_degerlendir.py` çıktısı kullan; rapor öncesi `analysis-qa-checklist` uygula. (27.11'de kupon özetinde ayaklar atlanmış, favori tanımı karışmıştı.)
- Terim: "sürpriz" yerine **"gözden kaçan kazanan"** (ganyan ≥10 ya da AGF <%10), koşu için **"açık koşu riski"**.
- Bota kapalı sitelerden (Cloudflare 403, ör. agftablosu) veri çekme, korumayı aşma. Şartı yasaklayan sitelerden (yenibeygir) otomatik çekim yok; yalnızca elle, seyrek, tek istek. Anahtarları sohbete yazdırma (`request_credential`).
- Sonuçlar `BILGI.md`'ye tarihli bölüm olarak yazılır, her iş commit+push edilir (branch `ccr-3087f440-aokn7a`). `Co-Authored-By` satırı eklenir.
- Repo public, lisans yok (tüm hakları saklıdır, README'de).

## Günlük akış (otomatik, GitHub Actions + cron-job.org)
1. 07:55 TR cron-job.org Actions'ı tetikler (`kayit.yml` → `scripts/agf_plan.py` zincirli döngü). Veri `veri/agf_kayit/<gün>/`.
2. AGF ilk yayın kısmi gelir; **TAM** = altılıdaki her koşuda atların ≥%90'ının AGF'si dolu (`agf_tam.py`). Dondurma **TAM+15 dk** sonra, en son dolu görüntüyle (v9 AGF'li/AGF'siz → `veri/tahminler/`).
3. Her koşu için görüntüler −60, −30, −12, −10, −3 dk (`para_takip.csv`). **−12 dk'da** `tahmin_10dk.py` (BİRLEŞİK_10 = piyasa + baş-başa; liste uzunluğu riske göre **3/4/5 at, at sayısına göre dinamik (29.11): düşük riskte 9+ at 4, yüksek riskte 12–14 at 6, 15+ at 7**; risk sınıfı piyasa ölçüsü ve v2 modelinden riskli olandır, 28.11'den itibaren) ve `son_dakika_ozet.py` (`veri/tahminler_10dk/`, `veri/son_dakika/`).
3a. **Çarpanlar (29.11'den itibaren EĞİTİLMİŞ, kullanıcı onayı):** `tahmin_10dk.py` BİRLEŞİK_10'a 28 özellikli birleşik çarpanı uygular (29.11 akşamı: v9 tarzı HP z, HP sırası, kilo farkı, kulvar no, KGS grupları ve jokey yükselişi jup eklendi, sınamada +8,54 → +11,76; jup ek +0,52): hipodrom sicili (hs_*), mesafe sicili (ms_*), apranti (ap_*), jokey A/E (jk_hi, jk_lo, jk_cont), antrenör A/E (ant_cont), sahip A/E (sahip_cont), atın kendi A/E'si (at_cont), HP/kilo/kulvar (hp_z, hp_rank, kilo_fark, kulvar_ic, kulvar_no), dinlenme süresi (kgs_*), jokey değiştiyse yeni−önceki jokey genel A/E farkı (jup). Ağırlıklar `veri/carpan_agirliklar.json` 'canli_agirlik' (`carpan_egit.py`, 2022–2026 tüm veri; sınamada 2025–26: sabit çarpanlar +5,70, eğitilmiş 18 özellik +8,54 ×1000 log-kayıp farkı). skor = log(piyasa)+0,5 h2h + Σ b·x. Jokey, antrenör, sahip ve at tabloları `jokey_ae.py` (günlük, agf_plan adım 2b) ile `veri/jokey_ae/jokey_ae.json`; antrenör program kısaltması SOYAD|İLKHARF ile eşlenir, sahip tam ad, at ad. Zemin geçişi (ZG) ve jokey-at uyumu katkı vermedi, kullanılmaz. Ağırlıkları ayda bir yenile: `python3 scripts/carpan_egit.py`, çıktıyı commit et. v2 risk modeli SABİT: `veri/kosu_riski/v2_model.json` (ağaçlar düz JSON, saf Python tahmin; canlıda lightgbm/eğitim gerekmez, Actions yalnız numpy kurar). Yenilemek için elle `python3 scripts/kosu_riski_v2.py egit` (lightgbm ister, ayda bir; 26 Aralık değerlendirmesinde yap), çıktıyı commit et.
3b. **Hipodrom sicili (27.11, kullanıcı onayı):** v9 dondurma sonrası günde bir kez `hipodrom_sicil.py` → `veri/hipodrom_sicil/<gün>.md` (koşacak her atın bu hipodromda start/galibiyet/ilk 3). Gün sonu `gozden_kacan_ozellik.py` sicil özelliklerini de analiz eder. `tahmin_10dk.py` (BİRLEŞİK_10) sicil çarpanı uygular (>=3 start: galibiyet oranı >=%30 ×1,08; ilk 3 oranı >=%50 ×1,12; hiç galibiyet yok ×0,93), `son_dakika_ozet.py` kartlarında "Hip. sicil (start/gal/ilk3)" sütunu vardır (veri `veri/hipodrom_sicil/<gün>.json`; yoksa çarpan 1).
3c. **Mesafe sicili (28.11, kullanıcı talimatı: HER analize at uzun/kısa mesafe durumu girer):** `hipodrom_sicil.py` her atın bugünkü mesafe ±200 m (start/gal/ilk 3), uzun (>=1900 m) ve kısa (<=1500 m) sicilini `veri/hipodrom_sicil/<gün>_mesafe.json` ve .md'ye yazar; `tahmin_10dk.py` atlar çıktısına `mesafe_sicil` koyar, `son_dakika_ozet.py` kartlarında "Mesafe sicili ±200 m" ve "Uzun / Kısa" sütunları vardır. Her tahmin/liste açıklamasında atların uzun-kısa durumu ayrıca kontrol edilip yazılır (liste çarpanı henüz yok, testi gerekir). **Mesafe tipi (28.11):** `mesafe_tipi.py` (günde bir kez, `agf_plan.py` adım 2b'de `hipodrom_sicil.py`'den önce) atın, babasının ve anne babasının kısa (<=1400) / orta (1500-1799) / uzun (>=1800) tipini tüm sonuçlardan öğrenir (`veri/mesafe_profil/`); kartlarda "Mesafe tipi (at / baba / anne / anne babası)" sütunu vardır (anne tipi 2.12'de eklendi, `anne_tipi.csv`; kullanıcı kuralı: tahmin üretirken baba VE anne birlikte analiz edilir, soy mesafe uyumu çarpan olarak test edildi ve katkı vermedi, bu yüzden açıklama/analiz amaçlı, çarpan değil). Her tahmin açıklamasında atların mesafe tipi ve soyu yazılır. 
3d. **Analiz listesi (28.11, kullanıcı listesi):** `son_dakika_ozet.py` her koşu için mevcut kart (bölüm 0) + 16 bölümlü (eski ve yeni analizler birleşik) `veri/analiz_listesi/<gün>/<hip>_<koşu>.md` yazar (çim/kum tablosu, zemin geçişi, kilo avantajı, hipodrom sicili, soy mesafe tipi, mesafe değişimi, zemin tercihi, para giriş/çıkış, AGF yükselen/düşen, sabah-öğle AGF, jokey değişimi, grup HP dengesi, jokey genel/hipodrom A/E). Liste: `ANALIZ_LISTESI.md`. En üstte "Koşu riski" bölümü (geçmiş koşulardan öğrenilmiş: v2 modeli + piyasa riski + segment oranları, riskli olan alınır; `veri/kosu_riski/`). Veri günlük `hipodrom_sicil.py` ile `<gün>_analiz.json`. Her tahmin açıklamasında bu liste kullanılır, atlanmaz.
3e. **Hava takibi (3.12, kullanıcı talimatı):** `canli_takip.py` her koşu sonrası kontrolde `hava_kayit.py`'yi çağırır (hata akışı bozmaz); biten her koşu için hava durumu, sıcaklık, nem, kum/çim pist durumu ve kazanan (süpriz G/A10 işareti) `veri/agf_kayit/hava_takip.csv`'ye eklenir (bir koşu bir kez; 19.11–3.12 geçmişi gün sonu okumasıyla dolduruldu). Hava bilgisi koşu başına değil, o anki hipodrom okumasıdır. Her süpriz analizinde hava durumuna da bakılır.
4. Koşu sonrası: `canli_takip.py`, `kazanan_profil.py`, `para_takip.py`, `surpriz_ayri.py`. Gün sonu: `puan_10dk.py` (SONUC.md, sonuc_ganyan.csv), `hata_raporu.py`, `kosu_tipi_*`, `soy_tercih.py`, `gozden_kacan_ozellik.py`.
5. Elle: yenibeygir "Blt" (Bülten Ortalama Puanı; altılı koşularda sabah AGF'ye döner): `scripts/yenibeygir_blt_kayit.py`.

## Veri
- `veri/at_gecmisi/<yıl>/<gün>.csv.gz`: 2020-01 → bugün (ebayi sonuçları; `at_gecmisi.py kur .gunluk/ebayi`), `veri/arsiv/ebayi` ham JSON. Kaynaklar: TJK CSV (medya-cdn, `?t=` önbellek atlatır), ebayi.org JSON (`/s/d/sonuclar/<YYYYMMDD>/full/<HIP>.json`).
- Türkiye hipodromları: Adana, Ankara, Antalya, Bursa, Diyarbakır, Elazığ, İstanbul, İzmir, Kocaeli, Şanlıurfa.

## Ders: sızıntı
- Sonuç dosyaları **bitiş sırasında** dizili. `argsort/sorted` ile HP sırası vb. hesaplarken **eşitlikte sıra yok**: sıra = 1 + kesin büyük olan sayısı (26.11'de bu hata "HP ilk 3, getiri %127" bulgusunu üretmişti, geri çekildi). Çok güzel sonuç çıkarsa önce sızıntı ara.
- Python betiği yazarken f-string içindeki tek tırnak (`A/E'si`) sözdizimini bozar; push'tan önce `ast.parse` ile tüm betikleri kontrol et.
- `python3 -I` script dizinini sys.path'e koymaz (`sys.path.insert(0, scripts)`).

## Bilinen bulgular (özet)
- Piyasa (kapanış ganyan/AGF) iyi kalibre; uzun atlar (p<%10) piyasada fazla fiyatlı (A/E 0,93). Mesafe/baba/anne profili, jokey değişimi, HP ilk 3 piyasanın ötesinde bilgi vermedi. Düzeltilmiş uzun at artık-modeli küçük ama anlamlı (+0,0013 log-kayıp), ROI yine negatif (en iyi %10: −%9).
- Liste kuralı (geçmiş): düşük risk K3 %77, orta K4 %81, yüksek K5 %76. 26.11: 14/14.

## Bekleyenler
- **Kullanıcı Çarşamba (2 Aralık) sabahına kadar yok (29.11 akşamı kota bitiyor):** koşu kaydı GitHub Actions + cron-job.org ile kendi kendine sürer (AGF/ganyan, −12 dk tahmin, sonuç, sürpriz, gün sonu raporları; çarpanlar ve v2 sabit dosya, günlük `jokey_ae.py`). Geri döndüğünde: Actions son çalışmaları başarılı mı, her gün `veri/tahminler_10dk/<gün>.json` ve `veri/agf_kayit/<gün>/SURPRIZ.md` oluşmuş mu, `SONUC.md` günlük puan, hata raporları. Elle iş gerekmez; ağırlıkları ayda bir yenile (Aralık sonu).
- ≥300 canlı koşuda: BİRLEŞİK_10 / v9 / piyasa karşılaştırması; 💰 (aşırı hareket ayrı grup), Blt–AGF, çeşit/hipodrom bazlı kol seçimi (YAPILACAK_TESTLER.md B grubu).
- 26 Aralık 10:00 TR: 1 aylık değerlendirme (zamanlı hatırlatma kuruldu).
- Test: `python3 -m pytest tests -q` (61); sözdizimi: `python3 -I -c "import ast,glob;[ast.parse(open(p).read()) for p in glob.glob('scripts/*.py')]"`; tarama: `bash scripts/kor_hata_tara.sh`.

## Araçlar (claude-plugins-official)
- `.claude/settings.json` marketplace'i ve şu plugin'leri açar: claude-md-management, hookify, code-review, pr-review-toolkit, code-simplifier, session-report, security-guidance, pyright-lsp (yeni oturumda yüklenir; onay istenirse kabul et).
- `.claude/skills/root-cause-investigation/` (nimrodfisher/data-analytics-skills, MIT; 27.11 kuruldu): beklenmeyen sonucun (gözden kaçan kazanan, tutmayan kupon) nedenini sistematik arama; betik yalnızca csv okur.
- `.claude/skills/analysis-qa-checklist/` ve `data-quality-audit/` (nimrodfisher, MIT; 27.11 kuruldu): analizi paylaşmadan önce kalite kontrol listesi ve etiket/veri hatası denetimi (Arap etiketi, HP sızıntısı tipi hataları yakalamak için). Betikler yalnızca pandas, ağ yok.
- `.claude/skills/` altında obra/superpowers skilleri (MIT; 27.11 kuruldu): brainstorming, systematic-debugging, test-driven-development, writing-plans, executing-plans, requesting/receiving-code-review, verification-before-completion, using-git-worktrees, dispatching-parallel-agents, subagent-driven-development, finishing-a-development-branch, writing-skills, diagnosing-superpowers, using-superpowers. **SessionStart kancası kurulmadı** (using-superpowers her yanıtta skill zorunlu kılar, kullanıcının "söylenenden fazlasını yapma" kuralıyla çakışır). Kullanıcı kuralları skill talimatlarının önündedir: yalnızca söyleneni yap, kısa konuş. brainstorming yerel sunucu (server.cjs) başlatır, kullanıcı istemeden çalıştırma.
- `.claude/skills/` altında pitcany/statistical-agent-skills (MIT; 27.11 kuruldu): leakage-auditor, calibration-and-ranking, model-evaluation, statistical-reviewer, time-series-forecasting, experiment-design, causal-inference, bayesian-modeling, production-ml-review, statistical-proof-review, adtech-value-optimization ve **statistical-data-quality-audit** (adı çakışmasın diye yeniden adlandırıldı; nimrodfisher'ın `data-quality-audit`'i ayrı kalır). Komutlar `.claude/commands/` (/audit-leakage, /review-calibration, /review-forecast, /stat-review vb.). Rapor şablonu `.claude/skills/_pitcany-templates/review-report.md`. aleknitka/agent-critical-thinking-skills (MIT; 27.11): fallacy-bias-spotting, evidence-appraisal, bayesian-updating, decision-analysis, calibration-forecasting, steelman-red-team, argument-mapping, socratic-elenchus, thinking-router (çevrimdışı betikler). Skill talimatları kullanıcı kurallarının altındadır: yalnızca söyleneni yap, kısa konuş. Okunup kurulmadı: copyleftdev/superforecasting-skills-pack (görünmez karakter filigranı), TerryFYL, romainsimon, polymarket-brier.
- `.claude/hookify.*.local.md` kuralları: canlı betik/CSV düzenleme uyarısı, eşitlikte sıralama sızıntı uyarısı, push öncesi kontrol hatırlatması, bota kapalı sitelere (agftablosu, agftahmin, liderform) istek **engeli**.

## task-observer (oturum gözlemleri → skill iyileştirmeleri)
Skill: `.claude/skills/task-observer/` (CC-BY-4.0, kaynak rebelytics/one-skill-to-rule-them-all). Gözlemler `skill-observations/` içinde (çalışma kökü `/home/user/at-yarisi`, skill `skill-observations/` alt klasörünü kendisi ekler), **her oturum sonunda commit+push** edilir (public repo: kişisel bilgi/anahtar yazma). Yanıtlarda gözlem raporu **tek satır**, laf kalabalığı yok. Aktivasyon `SessionStart` kancasıyla da zorlanır (`.claude/hooks/task-observer-start.sh`, `.claude/settings.json`); sorun çıkarsa `settings.json`'dan `hooks` bölümünü silmek yeter.

```text
(task-observer activation block — template of v3.12.0)
Before the first tool call of any session, the first turn after a
compaction included, and before writing or proposing a plan, invoke the
task-observer skill AND run its Session Start Protocol: loading alone
activates nothing, and a harness note not to re-execute earlier skills does
not cover this protocol. The first call is one batch: an `ls` of the
workspace path below, the skill load and its per-skill lookup. A host that
requires its plan call first puts it in that batch, the protocol as its
first item, revised after the scan. Every turn with a tool call counts,
however simple it looks. Report a step you did not run in one line before
the answer when the user can act on it; every skipped step is recorded in
session-starts.log, which the user can read. If the skill does not resolve,
tell the user in your first reply, never only in a log, naming the probe
(the skill listing, or the directory on disk); re-check the listing on
every later turn with a tool call and run the protocol the first time it
resolves. On disk but unlisted, or refused ("Unknown skill"): read its
SKILL.md directly and run the protocol; that is the activation, said once.

After each task, list this session's observation records and append, in the
same turn, a one-line summary of that listing to checkpoints.log (ids and
titles, or "none logged" plus one line per user correction and per
incident, each with why it is not an observation), never from memory. The
reply names what was logged, or says nothing was logged, in one line;
details are in checkpoints.log. It catches a skill that never ran.

The task-observer workspace for this project is:
  /home/user/at-yarisi
Every path the skill uses derives from that root, never from the working
directory. A subagent dispatched by a session that runs this protocol does
not run it and does not write to the log; it reports its findings to its
caller.
```

```text
The user's repositories live under:
  /home/user
Runs that cannot write here or get an approval answered write their output to:
  none
Findings about these skills also arrive through:
  none
```
