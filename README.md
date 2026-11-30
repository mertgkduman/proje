# Kaynaklı siyasi parti arşivi

[Parti kartlarını aç](https://mertgkduman.github.io/proje/arastirma/) · [Konuya göre karşılaştır](https://mertgkduman.github.io/proje/arastirma/karsilastirma/)

Kartlar ve konu sayfaları sürümün SQLite veritabanından üretilir. Hafif sayfalar tam rapordaki kaynaklara ve eski bağlantılara erişim sağlar. Mevcut GitHub Pages ağacında ilgili sürümün `report.html.gz` dosyası yer almalıdır. Aşağıdaki komut Python 3.11 veya üstüyle çalışır.

```sh
python3 src/okur/uret.py ARSIV_DIZINI/releases/SURUM_KIMLIGI PAGES_DIZINI/arastirma --yayin 'v1.0 · 29 Kasım 2026'
```

## Bulgu düzeltmesi ve yeniden üretim

Yeni belge ve sürümleri etkin çalışma alanına mevcut `capture` ve `record` komutlarıyla ekleyin. Belge kaydını, özgün içeriği, sürümü, atfı, pasajı ve ilgili bulgu bağlantılarını sırayla kaydedin. Bağımsız dosya bulgusunu düzeltmek için tarih, gerekçe, yeni metin ve pasaj kimliklerini içeren JSON dosyasını kullanın. Aynı düzeltme girdisini yeniden çalıştırmak tek kaydı korur.

```sh
python3 src/arsiv.py revise-finding --workspace CALISMA_DIZINI --input DUZELTME.json
python3 src/arsiv.py publish --workspace CALISMA_DIZINI --refresh
```

Karşılaştırma alanlarına, kimlik kartına veya yapılandırılmış uygulama kayıtlarına bağlı bulgular için ilgili mevcut revizyon akışını kullanın.

GitHub Release paketlerinden çıkarılmış bir sürümün HTML'sini SQLite ve kaynak kopyalarından yeniden üretin. Komut veritabanını ve JSON'u karşılaştırır, HTML'nin SHA-256 özetini doğrular ve aynı dizine `rebuilt-index.html` yazar.

v1.0 sürümü için Faz 4 temel arşivini çıkarın ve 123 KiB boyutundaki v1.0 paketini bu tabana uygulayın. Geri yükleme adımları ve SHA-256 dosyası GitHub sürümünde yer alır. [Faz 4 temel arşivi](https://github.com/mertgkduman/proje/releases/tag/data-archive-20261127-phase04) · [v1.0 veri paketi](https://github.com/mertgkduman/proje/releases/tag/data-archive-20261129-v1.0)

```sh
python3 src/arsiv.py rebuild-report --data ARSIV_DIZINI --release SURUM_KIMLIGI
```

[Arşiv kataloğu](https://mertgkduman.github.io/proje/arsiv/)


16 Kasım 2026 güncellemesi: Faz 3 kullanıcı kabulü 6/6 tamamlandı. Güncel `9003e475ee5d49b29a1310c0bfe2007d` sürümü dokuz parti dosyası ve tüzük/program karşılaştırmalarını yayımlar. [3. Faz Doğrulama sekmesi](https://mertgkduman.github.io/proje/releases/9003e475ee5d49b29a1310c0bfe2007d/index.html#phase-03-verification), altı kontrol başlığını 13 gerçek örnek, alıntı/özet ve karşılaştırma–parti dosyası–kaynak bağlantılarıyla gösterir. Kullanıcı kabulü ile ajan tarafından hazırlanan sunum metinlerinin kökeni ayrı kaydedilir. Önceki sürümler ve kaynak baytları korunur; yeni sürüm standart yayın API’sinin normal, Faz 1, Faz 2 ve tam Faz 3 denetimlerinden geçti. [GitHub Pages dağıtımı](https://github.com/mertgkduman/proje/actions/runs/43974051475) başarılıdır.

Önceki yayın notları tarihleriyle aşağıda korunur.

11 Kasım 2026 düzeltmesi: yayımlanan `e0467880febd44068d476a448e09608f` sürümü kuruluş gerekçesini, üyelik/yönetim kurallarını, program vaatlerini ve atıflı faaliyet/mali haberleri öne çıkarır. [Tüzük arşivi](https://mertgkduman.github.io/proje/views/5ad0d30f04d349ca9c6e55a913f9d4b1/index.html) ve [program arşivi](https://mertgkduman.github.io/proje/views/bb13963f4a7945c12f748e1c4f1e1aba/index.html) ayrı pasif belgelerdir. Logo, font ve stiller yereldir; yalnız dekoratif SVG doku efekti kaldırılmıştır. Sicil bilgileri ve yöntem kapalı ayrıntılardadır. Kamu sürümünde TİP tracer aşamasındadır.

Yerel Faz 2 çıktısı: [dokuz partinin güncel raporu](data/releases/ac4b8fdec02f4a9ebb666036ed251683/index.html). Yeni Parti, TİP, DEM, İYİ Parti, Yeni Yol, DBP, EMEP, Saadet ve Demokrat Parti aynı beş başlık altında açılır; kuruluş kartları, kronoloji, tüzük/program kopyaları ve kaynak sürümleri birlikte görülebilir. Üretici 15, `PHASE2_AUDIT_OK` denetiminden geçen üretici 14 sürümünün aynı verilerini kullanır; yayın sırasında faz 1, dokuz parti ve sürüm zinciri denetimleri yapılmıştır. Söylem–uygulama ve mali araştırmanın sonraki fazlara ait bölümleri “Henüz incelenmedi” görünür. Sekiz ayrı parti tesliminin makbuzları `data/deliveries/02-03-tip.json`–`02-10-demokrat.json` arasındadır. Bu yerel sürüm GitHub Pages'e dağıtılmadı.

GitHub Pages, `gh-pages` dalındaki sürümlü HTML raporunu ve raporda bağlantısı verilen kaynak kopyalarını sunar. Yeni bir yerel sürümü çevrimiçi yayımlamak için bu dalı yeni rapor ve kaynak kopyalarıyla güncelleyin.

Arşiv komutları Python 3 ve standart kitaplık ile yerelde çalışır. PDF pasajlarının denetimi ayrıca Poppler-glib, GObject, GLib ve Poppler'ın Cairo dahil yerel çalışma zamanı bağımlılıklarını gerektirir. Örneğin Debian/Ubuntu üzerinde dağıtımın `libpoppler-glib8`, `libglib2.0-0` ve `libcairo2` paketleri gereklidir (paket adları sürüme göre değişebilir). `python3 -c "import ctypes.util; print({n: ctypes.util.find_library(n) for n in ('poppler-glib','gobject-2.0','glib-2.0','cairo')})"` ile keşfi kontrol edin; gerçek yükleme ve bağımlılık kontrolü audit sırasında yapılır. Ağdan kaynak alma işlemi yalnız açıkça çalıştırıldığında yapılır; testler kaydedilmiş kaynağı kullanır.

1. `python3 src/arsiv.py capture --url https://www.yargitaycb.gov.tr/sipar/365 --kind html` kaynak baytlarını `data/objects` altında özetiyle saklar ve kayıt alanlarını JSON olarak döndürür. `--out DIR` ayrı bir nesne kökü seçer.
2. `python3 src/arsiv.py workspace --scratch /tmp` tek yazıcı kilidini alır, geçerli doğrulanmış snapshot'tan yerel çalışma dizini oluşturur ve dizini yazdırır. Çalışan SQLite için yerel dosya sistemi gerekir.
3. Her satırı `python3 src/arsiv.py record --workspace DIZIN --kind party --input -` ile stdin üzerinden JSON vererek yazın. Türler arasında `party`, `document`, `document_version`, `passage`, `finding`, `finding_evidence`, `scope_party`, `scope_observation`, `scope_exclusion`, `identity_observation`, `person`, `membership`, `parliamentary_group`, `group_membership`, `event_date` ve `accounting_period` vardır. İlişkili üst kayıtları önce girin; kaynak ilişkileri zorunludur. Bilinmeyen belge tarihi için `date_precision: "unknown"` ve `date_unknown_reason` sağlayın.
4. Kapsam ve kaynaklı gözlemler tamamlandığında `python3 src/arsiv.py freeze --workspace DIZIN --tbmm-version tbmm-scope-v1` ile kesimi sabitleyin. Önceden dondurulmuş çalışma alanında bu adım aynı kesimi korur.
5. İlk pilotta `python3 src/arsiv.py publish --workspace DIZIN`, Faz 2'nin sıralı teslimlerinde `--party PARTI` kapalı snapshot, JSON ve HTML'yi doğrulayıp atomik işaretçiyi değiştirir. Tamamlanmış dokuz dosyalı tabanı güncellemek için `python3 src/arsiv.py publish --workspace DIZIN --refresh` kullanın. `python3 src/arsiv.py audit --release current --phase 2` dokuz dosyanın kabulünde `PHASE2_AUDIT_OK` verir.
6. `python3 src/arsiv.py serve --host 127.0.0.1 --port 8000` sonrasında `data/current.json` içindeki release kimliğiyle `http://127.0.0.1:8000/releases/KIMLIK/index.html` açılabilir. Sunucu yalnız loopback adresine bağlanır.

JSON ve HTML yalnız snapshot'tan türetilir; elle düzenlenmez. `python3 tests/run.py` tüm testleri, `python3 tests/run.py --pattern test_publication.py` seçili testleri çalıştırır; sıfır test başarı değildir. Tarayıcı testi Chrome/Chromium'u veya `BROWSER_BIN` ile verilen çalıştırılabilir dosyayı kullanır.

Yeni kanıtla açık eşleşme adayını çözmek için `python3 src/arsiv.py resolve-candidate --workspace DIZIN --candidate ADAY --match ESLESME --input -` komutuna `missing_id`, `resolved_at`, `passage_id` ve `reason` içeren JSON verin. Geçiş ve çözüm kaydı atomiktir; önceki eksik kaydı korunur.

Bilinen mali tutar için pasajda kategori, örgüt kapsamı ve tutara bitişik para birimi bulunmalı; `financial` kimliğine bağlı gerekçeli `review` kaydı önce yazılmalıdır. `amount` kanonik ondalık metindir (ör. `1234.56`); kaynakta kullanılan sayı biçimi `number_format: "tr"` (ör. `1.234,56`) veya `number_format: "canonical"` (ör. `1234.56`) olarak açıkça kaydedilir. Örneğin `1.000` bu iki biçimde sırasıyla bin ve birdir; biçim kaynaktan belirlenemiyorsa tutar bilinmiyor olarak kaydedilmelidir. Bu biçimsel kontroller kaynak yorumunun maddi doğruluğunu garanti etmez; insan incelemesi gereklidir.

Taşıma ve kurtarma için `data/current.json`, `data/releases/` ve `data/objects/` dizinlerini birlikte koruyun. Yeni çalışma alanı geçerli kapalı SQLite snapshot'ından açılır; uygulama dosyaları ve sürümlü rapor üreticileri de korunmalıdır. Önce audit çalıştırın. Özgün HTML indirme içindir; yeni sürümlü pasif arşiv görünümü sayfanın statik düzenini yerel varlıklarla gösterir. Eski kaçışlanmış kopyalar denetim uyumluluğu için korunur.

Yeni yayınların kimlik denetimi Yargıtay sicil adresinin anahtarı, parti ve tarih alanlarıyla uyuşmasını zorunlu tutar. `identity_validation_version` manifest alanı bulunmayan eski, değişmez sürümler tarihsel uyumlulukla denetlenir; bunların kimlik verileri yeni kurala göre onaylanmış sayılmaz. Eski sürümden yeni yayın yapılırken sıkı denetim her zaman uygulanır. TBMM parti kimliği ile Yargıtay sicil kimliği farklı sistemlerin tanımlayıcılarıdır; bunların eşleşmesi ilgili sicil ve TBMM kaynaklarıyla izlenir. Parti yayınları için sicil alan adı kanıtı aranmaz.

Yeni Parti'nin https://yenipartiyiz.biz/parti-tuzugu ve /parti-programi yayınları D-13 uyarınca parti yayınları olarak doğrudan derlenir. Haberler yayıncıya ve beyan sahibine atfedilir. Ön seçim üyelerin oylamasını anlatır; nihai kongre seçimi ayrı olaydır. Kesim 2026-11-10T14:38:46.154751+00:00; kaynak erişimi olay veya hesap dönemi yerine geçmez. Otomatik audit arşiv/veri bütünlüğünü denetler; kaynak iddiasını hükme bağlamaz.

Kapsam ve kaynaklı gözlemler yazıldıktan sonra `python3 src/arsiv.py freeze --workspace DIZIN --tbmm-version tbmm-scope-v1` ilk doğrulanmış TBMM yakalamasının UTC erişim anını kesim olarak kaydeder. Aynı komut aynı sonucu döndürür; kesimi değiştirmek için ayrıca yakalanmış ve kapsam gözlemine bağlanmış TBMM kaydıyla `--method-version 2` gibi yeni ve ardışık yöntem sürümü gerekir. Kuruluş günü dahildir. Kesim gününde yalnız takvim günü bilinen olay belirsizdir; daha sonra erişilen kaynak, önceki bir olayı belgeleyebilir. Belge, olay, hesap dönemi, erişim ve doğrulama tarihleri birbirlerinin yerine kullanılmaz. Tamamlanmamış bir dönemden yıllık tutar türetilmez.

Yayın başarısızsa `audit --release current` ile son sürümü doğrulayın, ardından yeni workspace oluşturup kayıtları yeniden uygulayın. `.staging` altında kalan dizinler yayınlanmamış adaylardır; etkin yazıcı bulunmadığını doğruladıktan sonra içeriğini inceleyip ayrı ayrı silebilirsiniz. `.write.lock` dosyasını yalnızca içindeki makine ve PID için sahibinin öldüğü bağımsız olarak kanıtlandığında silin; yaşına bakarak silmeyin. İşaretçi değişmişse önce yeni sürümü denetleyin. Ham HTML `.bin` olarak saklanır ve yerel sunucu tarafından indirme olarak sunulur; eski okunabilir kopya kaçışlanmıştır; yeni views dizinleri scriptsiz, yerel varlıklı belge görünümüdür.

## Faz 2 yerel dosya teslimi

Bir dosya girdisini `python3 src/arsiv.py dossier-check --input DOSYA.json` ile kontrol edin; yeni çalışma alanına `python3 src/arsiv.py dossier-load --workspace DIZIN --input DOSYA.json` ile yükleyin. Ara teslim için `python3 src/arsiv.py publish --workspace DIZIN --party tip --stage tracer` ve ardından `python3 src/arsiv.py audit --release current --phase 2 --party tip --stage tracer` kullanın. Tam dosya için aynı komutlarda `--stage complete` seçilir; sıra ve tamamlanma denetimleri uygulanır.

`python3 src/arsiv.py delivery-receipt --release current --party tip --out data/deliveries/YENI.json --previous data/deliveries/02-01-tip-tracer.json` ayrı makbuz üretir; `python3 src/arsiv.py receipt-check --input data/deliveries/YENI.json` zinciri ve yayını denetler. Makbuzun `report_path` ve `report_url` alanları yerel raporu, `added_content` eklenen içeriği, `important_gaps` araştırma sınırlarını, `source_versions` kaynak sürümlerini, `previous_receipt` önceki teslimi gösterir. `completed_prefix` tracer aşamasında büyümez.

Sekiz sıralı teslim tamamlandığında yeni workspace üzerinde `publish --workspace DIZIN --refresh` kullanılır. Bu yol tamamlanmış parti sırasını ve son teslim künyesini korur; yeni parti veya makbuz üretmez. `--party` ile birlikte kullanılamaz; eksik teslim dizisini tamamlanmış gibi göstermez. Önceki kayıtlar, kaynak kopyaları ve yayınlar yerinde değiştirilmez.

HTML metinlerinde UTF-8 ile dosyanın meta/BOM bildiriminden belirlenen kodlamalar desteklenir. UTF-8 dışı kodlama yalnız HTTP başlığında bulunuyorsa mevcut kayıt şeması bu bilgiyi kalıcı saklayamaz; yeni yakalama açık hata verir. Özgün baytlar değiştirilmez ve bilinmeyen kodlama tahmin edilmez.

Workspace migration işleminden önce SQLite yedeği çalışma dizinine alınır; hata veya traceback durumunda çıktıyı inceleyip geçerli sürümü audit edin ve kayıtları yeni workspace üzerinde yeniden uygulayın. Kilidi yalnız yukarıdaki sahiplik kontrolünden sonra kaldırın. Tarihsel renderer dosyalarını ve eski yayın baytlarını koruyun: audit her sürümü kendi renderer'ı ile yeniden üretir. Otomatik bütünlük kontrolleri kaynağın anlamının ve araştırma yeterliliğinin insan tarafından incelenmesinin yerine geçmez.

Yerel karşılaştırma raporu `data/releases/<current.json içindeki release_id>/index.html` dosyasındadır. Karşılaştırma satırından aynı parti dosyasına ve geri, kaynak bağlantısından ise ilgili belge ve yerel arşivine gidilebilir. İncelenen kapsamda açık ifade bulunmaması, belgeye ulaşılamaması veya belgenin bulunamamasıyla aynı şey değildir; kapsam ve araştırma kaydı bağlantıları bu sınırı gösterir.

Yeni karşılaştırma paketini yüklemeden önce `python3 src/arsiv.py comparison-check --input PAKET.json --inventory ENVANTER.json`, ardından çalışma alanına `python3 src/arsiv.py comparison-load --workspace DIZIN --input PAKET.json --inventory ENVANTER.json` kullanın. `python3 src/arsiv.py audit --release current --phase 3 --stage partial` kısmi denetimdir; tam karşılaştırma kabulü için `--stage complete` gerekir. Yerel değişiklikler tamamlandıktan sonra `publish --workspace DIZIN --refresh` yeni değişmez sürüm oluşturur; eski renderer, stil ve raporlar değiştirilmez. Gezinti kabulü `python3 tests/run.py --pattern test_comparison_navigation.py` ile gerçek Chromium gerektirir. Kaynak anlamının son incelemesi ve kullanıcı kabulü ayrı aşamada sürer; bu yerel rapor kamuya yeni bir yayın yapmaz.

Yeni sözlük eşlemeleri karşılaştırma sözleşmesi 3 ve satır soyu sözleşmesi 1 kullanır. Ekleme yoluyla oluşturulan soy tabloları eski satırı yeni satırlarına bağlar; değişen konu, farklı konuya taşıma ve yerine geçirme için yazarın yeni tanım, koşul ve gerçek pasaj/kapsam/eksik kaydı kararını saklar. Denetim dokuz parti kapsamını ve ilişkileri doğrular. Önceki sözleşme 1–2 snapshot'ları ve mekanik eşlemeleri geçmişe dönük yeniden onaylanmış sayılmaz; özgün şema ve manifestleriyle okunur.

Yeni sözlük sürümü için `python3 src/arsiv.py comparison-reconcile --workspace DIZIN --taxonomy SOZLUK.json --inventory ENVANTER.json --input GERI_TARAMA.json` ile açık eşleme ve yeni anlam kararları birlikte uygulanır. Rapor bağlantıları hedef kimliğini URL için kodlar; parti dosyası ve karşılaştırma arasındaki satır bağlantıları konunun Tüzük veya Program alanına gider. Saklanan kimlikler değişmez.

## Kaynak derleme kararı — 11 Kasım 2026

Bu çalışma parti yayınlarını, haberleri ve sosyal paylaşımları açık atıfla bir araya getirir. Yayıncı, varsa yazar, bilinen yayın tarihi ve adres korunur; sosyal kaynakta hesap/yazar, tarih ve kalıcı adres gerekir. Beyan ve iddia söyleyene atfedilir. Alan adı için sicil kanıtı, tarihsel yürürlük kanıtı veya her kaynakta insan kabulü kullanım ön koşulu değildir. Sicil kimliği iddiası gerçek sicille tutarlı kalır; bilinmeyen tarih ve hesap dönemi uydurulmaz. Yeni Parti'nin resmî sitesi kullanıcının açık kararıyla https://yenipartiyiz.biz; tüzük /parti-tuzugu, program /parti-programi adresidir.

Okur önce neden kurulduğunu, ne söylediğini/vaat ettiğini/yaptığını ve finansman/harcamaları görür. Yöntem ve geçmiş girişimler kapalı ayrıntılardadır. Özgün kaynak baytları korunur; HTML belgeler için yerel varlıklarla pasif arşiv görünümü eklenir. Alıntı siyah ve tırnak içinde, kaynaklı özet koyu mavidir. Politika sürümü 2, şema 5 ve renderer 13 önceki değişmez sürümleri değiştirmez.
