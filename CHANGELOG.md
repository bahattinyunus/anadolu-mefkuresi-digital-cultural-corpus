# Değişiklik Günlüğü (CHANGELOG)

Bu dosya, **Anadolu Mefkuresi ve Medeniyet Restorasyonu** külliyatındaki kayda değer tüm değişiklikleri kronolojik olarak belgeler.

Biçim, [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/) ilkelerini esas alır ve bu deponun `git log` geçmişine bire bir sadık kalır.

## [2026-12-23] — Külliyat v6: Açık Veri Gözlemevi (6 API, 1.300+ Kayıt), 35. Monografi, 32 Komutlu CLI, 571 JSONL LLM Külliyatı & Web Portalı v6

### Eklendi
- **Çok Kaynaklı Açık Veri Çekici ([tools/fetch_external_data.py](tools/fetch_external_data.py)) & `data/` Açık Veri Gözlemevi ([data/README.md](data/README.md)):**
  - **World Bank API v2 (Country Meta + 11 Gösterge):** `data/havza_ulke_verileri.json` / `.csv` — 10 Havza altındaki **41 egemen ülke** (1,64 milyar nüfus, \$9,49 trilyon GSYH, 27,39 milyon km², internet, Ar-Ge, okuryazarlık, kentsel nüfus, yenilenebilir enerji).
  - **Wikipedia TR/EN + Wikidata + Open Library:** `data/mutefekkir_profilleri.json` — **24/24 doğrulanmış Wikidata QID**, ansiklopedik özetler ve **189 Open Library** kitap kaydı.
  - **OpenAlex Works API:** `data/akademik_bibliyografya.json` / `.csv` — 5 modüle eşlenmiş **471 tekil akademik yayın** (444 açık erişim).
  - **Hugging Face Hub Public API:** `data/turkce_ai_ekosistemi.json` / `.csv` — **120 Türkçe/çokdilli açık ağırlıklı model** ve **100 Türkçe açık veri seti**.
  - **arXiv Atom API:** `data/arxiv_arastirmalar.json` / `.csv` — 6 *Sovereign Stack* odak sorgusundan **179 tekil ön baskı makalesi**.
  - **SHA-256 Bütünlük Manifesti:** `data/manifest.json` tüm 11 veri dosyasının karmasını, bayt boyutunu, kayıt sayısını ve lisansını kaydeder.
- **35. Çalışma (Modül 05):** [Açık Veri Gözlemevi ve Ampirik Külliyat Protokolü](05-Uygulama-ve-Meta-Muhendislik-Atolyesi/Acik-Veri-Gozlemevi-ve-Ampirik-Kulliyat-Protokolu.md).
- **5 yeni Python CLI komutu (27 → 32 komut) & 61 birim testi (`tests/test_kulliyat_cli.py`):**
  - `export-llm-corpus`: `data/kulliyat_llm_egitim_verisi.jsonl` (**571** deterministik NFC-normalize talimat kaydı) ve `data/kulliyat_kavram_benchmark.json` (**60** değerlendirme maddesi) üretir ve `--check` ile CI'da doğrular.
  - `dataset-stats`: `data/` altındaki tüm JSON, JSONL, CSV dosyalarının BOM, sözdizimi ve `manifest.json` SHA-256 bütünlüğünü denetler.
  - `havza-data`, `bibliography`, `ai-ecosystem`: Ampirik 10 Havza atlası, birleşik OpenAlex/arXiv/Open Library araması ve Hugging Face Türkçe AI kataloğu sorgulama.
- **Web Portalı v6 ([docs/index.html](docs/index.html)) & PWA `sw.js` v6:** `schema_version: 6` veri seti (`external_observatory`), **Açık Veri Gözlemevi & 10 Havza Ampirik Atlası** (`#veri-gozlemevi`), **Akademik Arşiv** (`#akademik-arsiv`), **Türkçe Açık AI Kataloğu** (`#turkce-ai-katalog`), 24 mütefekkir için Wikipedia/Wikidata rozetleri ve genişletilmiş `Ctrl+K` arama paleti.

## [2026-12-20] — Külliyat v5: 27 Komutlu CLI (70x+ Hız Optimizasyonu), Çoklu Ajan & Sovereign Stack Laboratuvarları ve Çevrimdışı PWA

### Eklendi
- **3 yeni Python CLI komutu (24 → 27 komut) & 46 birim testi (`tests/test_kulliyat_cli.py`):**
  - `agent-audit`: Modül 05'teki 8 Agentic Red-Team vakasını (`AGT-01..AGT-08`, 6 Hard Blocker) ayrıştırır ve `--policy <json>` ile çoklu ajan yetki politikası JSON sözleşmelerini CI kapısında doğrular.
  - `sovereign-check`: 6 katmanlı Egemenlik Yığını (*Sovereign Stack*, Katman 0–5, `0–30` puan) olgunluk değerlendirmesi, olgunluk seviyesi tespiti ve Markdown rapor üretimi (`--write-report`).
  - `daily`: Herhangi bir tarih için deterministik **Günün Külliyat Kartı** (1 alıntı, 1 kavram, 1 mütefekkir, 1 okuma önerisi, 1 ajan güvenliği ilkesi — `--json` ve `--markdown` destekli).
- **Yeni Şablon & Çalışan Referans Örnek:** [templates/agent-policy.schema.json](templates/agent-policy.schema.json) ve [examples/anadolu-agent-policy.json](examples/anadolu-agent-policy.json) eklendi; CI hattına (`ci.yml`) bağlandı.
- **Web Portalı v5 Laboratuvarları ([docs/index.html](docs/index.html)) & Çevrimdışı PWA ([docs/sw.js](docs/sw.js)):**
  - `schema_version: 5` portal veri seti (`agent_redteam_cases` + `sovereign_layers`).
  - **Günün Külliyat Kartı** (`#gunun-karti`), **Çoklu Ajan Denetim & Etkileşimli Politika Kapısı Simülatörü** (`#ajan-denetim`, `AGT-01..AGT-08` filtreli + indirilebilir `agent-policy.json`) ve **6 Katmanlı Sovereign Stack Olgunluk Ölçeri** (`#egemenlik-olcer`).
  - Çevrimdışı erişim için sıfır bağımlılıklı PWA Service Worker (`docs/sw.js`) ve `site-check` v5 doğrulaması.

### İyileştirildi
- **CLI Performans Optimizasyonu (`tools/kulliyat_cli.py`):** `_resolve_repo_relative` ve `_has_ignored_part` fonksiyonlarındaki tekrarlayan dosya sistemi `Path.resolve()` çağrıları saf sözcüksel yol normalizasyonuna (`os.path.normpath` + `os.path.relpath`) dönüştürülerek antoloji/sözlük ayrıştırma hızı **70x+ artırıldı**.

## [2026-12-13] — 34 Monografi (130.000+ Kelime), 24 Komutlu CLI, Çalışan Örnekler ve Web Portalı v4 Laboratuvarları

### Eklendi
- **5 yeni monografi ve protokol (toplam 34 çalışma, 131.700+ kelime):**
  - Modül 01: [İsmail Gaspıralı ve Avrasya Uyanış Hattı](01-Fay-Hatti-ve-Kriz/Ismail-Gaspirali-ve-Avrasya-Uyanis-Hatti.md)
  - Modül 02: [Mevlânâ, Yunus Emre ve Anadolu İrfan Kökü](02-Anadolu-Sentezi-ve-Restorasyon/Mevlana-Yunus-Emre-ve-Anadolu-Irfan-Koku.md)
  - Modül 03: [Biyoteknoloji, Nöroetik ve Fıtrat Mühendisliği](03-Gelecek-Projeksiyonu-ve-Teknoloji/Biyoteknoloji-Noroetik-ve-Fitrat-Muhendisligi.md) ve [Medeniyet Diplomasisi: Kudüs, Balkanlar ve Küresel Adalet](03-Gelecek-Projeksiyonu-ve-Teknoloji/Medeniyet-Diplomasisi-Kudus-Balkanlar-ve-Kuresel-Adalet.md)
  - Modül 05: [Çoklu Ajan Sistemleri ve Otonom AI Denetim Protokolü](05-Uygulama-ve-Meta-Muhendislik-Atolyesi/Coklu-Ajan-Sistemleri-ve-Otonom-AI-Denetim-Protokolu.md) (`AGT-01..AGT-08`)
- **Modül 04 genişletmesi:** [Alıntılar Antolojisi](04-Referans-ve-Kulliyat/Alintilar-Antolojisi.md) **7 tematik bölümde 150 seçkin kayda**, [Kavramlar Sözlüğü](04-Referans-ve-Kulliyat/Kavramlar-Sozlugu.md) **130 kavrama**, [Kronoloji ve Fikir Haritası](04-Referans-ve-Kulliyat/Kronoloji-ve-Fikir-Haritasi.md) **24 mütefekkire** (10. yy–2080) ve [Okuma Yol Haritası](04-Referans-ve-Kulliyat/Okuma-Yol-Haritasi.md) **Rota F** dahil **6 rotaya & 65 kanonik esere** yükseltildi.
- **5 yeni Python CLI komutu (toplam 24 komut) & 38 birim testi (`tests/test_kulliyat_cli.py`):** `graph`, `dialogue`, `quiz`, `redteam-eval` (TCKN sağlama toplamı, TR IBAN/telefon, e-posta, prompt injection, karanlık desen ve Unicode NFC / `I-İ` denetimi) ve `manifesto` komutları eklendi; `schema_version: 4` portal veri seti oluşturuldu.
- **Çalışan Referans Örnekler (`examples/`) & Yeni Şablonlar (`templates/`):** [anadolu-llm-model-card.json](examples/anadolu-llm-model-card.json), [anadolu-llm-MODEL_KARTI.md](examples/anadolu-llm-MODEL_KARTI.md), [anadolu-llm-CHARTER.md](examples/anadolu-llm-CHARTER.md), [RFC-001-Turkce-Tokenizer-Adaleti.md](examples/RFC-001-Turkce-Tokenizer-Adaleti.md), [ETIK_DENETIM_KONTROL_LISTESI.md](templates/ETIK_DENETIM_KONTROL_LISTESI.md) ve [SOVEREIGN_STACK_ADR.md](templates/SOVEREIGN_STACK_ADR.md) eklendi.
- **Web Portalı v4 Laboratuvarları ([docs/index.html](docs/index.html)):** 34 çalışma, 150 alıntı (7 bölüm), 130 kavram, 24 mütefekkir ve 6 okuma rotası senkronizasyonunun yanında sıfır dış bağımlılıklı **Külliyat Bilgi Grafiği & 5×5 Çapraz Bağlantı Matrisi** (`#grafik`), **24 Mütefekkir Diyaloğu & Sentez Laboratuvarı** (`#diyalog`), **Etkileşimli Külliyat Bilgi Sınaması / Quiz** (`#quiz`) ve **Canlı Türkçe Red-Teaming & PII Metin Denetleyicisi** (`#rtLiveEval`) eklendi.

### Düzeltildi & Güncellendi
- `tools/kulliyat_cli.py`: `evaluate_turkish_redteam_text` içindeki birleşik nokta artığı (`i\u0307` / `I\u0307`) için NFC uyumluluk tespiti ve `validate_static_site` içinde v4 portal bölüm doğrulaması eklendi.
- [README.md](README.md), [README.en.md](README.en.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [CITATION.cff](CITATION.cff), modül giriş sayfaları (`01`–`05`), [.github/workflows/ci.yml](.github/workflows/ci.yml) ve [docs/sitemap.xml](docs/sitemap.xml) v4 metrikleriyle tam eşitlendi.

## [2026-12-05] — İkonik README Yenilemesi ve Alıntılar Antolojisi Güncellemesi

### Değiştirildi
- **Alıntılar Antolojisi yenilendi (`04-Referans-ve-Kulliyat/Alintilar-Antolojisi.md`):** 100 kayıtlık ardışık bütünlük korunarak **Aliya İzzetbegoviç** (3 kayıt), **İsmail Gaspıralı** (*"Dilde, fikirde, işte birlik!"*), **Ahi Evran** (*Fütüvvetname* düsturu), **Mevlânâ**, **Yahya Kemal** ve **Sezai Karakoç**'un ikonik ve sahih alıntıları antolojiye kazandırıldı; web portalı veri seti (`docs/kulliyat-data.json` & `.js`) senkronize edildi.
- **İkonik `README.md` ve `README.en.md` vitrini:** Mevcut 16 görsel korunarak üst hero alanı, canlı Netlify + GitHub Pages portal bağlantıları, 4 tematik eksenli alıntı vitrini, akıllı `<details>` katmanlaması (CLI, 12 haftalık seminer, klasör ağacı, SSS) ve kapanış manifestosu yeniden tasarlandı.

## [2026-12-05] — 100.000+ Kelimelik Külliyat, 19 Komutlu CLI, Canlı Netlify Yayını & CI Güncellemeleri

### Eklendi
- **10 paralel ajanla külliyat derinleştirmesi (`233a0d4`):** Modül 01–05 altındaki 22 monografi/referans çalışması dijital çağ karşılaştırma tabloları, KPI/risk matrisleri, Mermaid diyagramları, müzakere soruları ve uygulama görevleriyle genişletilerek külliyat **102.500+ kelime** hacmine ulaştı.
- **Canlı Web Portalı (`18663ac`):** [netlify.toml](netlify.toml) yapılandırmasıyla portal **https://anadolu-mefkuresi.netlify.app** adresinde canlıya alındı; SEO/Open Graph/JSON-LD, Light/Dark tema, yıldızlı **Okuma Listem**, mobil menü, scroll-spy, `404.html`, `robots.txt`, `sitemap.xml`, `manifest.webmanifest` ve `favicon.svg` eklendi.
- **3 yeni Python CLI komutu (19 komut) & 21 birim testi:** `sitemap`, `site-check` ve `links-report` komutları ile izole birim testleri eklendi.
- **Topluluk & depo sağlığı:** Güvenlik politikası ([SECURITY.md](SECURITY.md)), akademik atıf üstverisi ([CITATION.cff](CITATION.cff)), değişiklik günlüğü (`CHANGELOG.md`), haftalık Dependabot (`.github/dependabot.yml`), haftalık bağlantı/portal bütünlük akışı (`.github/workflows/link-check.yml`), 2 yeni Issue şablonu ve [SEMINER_KATILIM_FORMU.md](templates/SEMINER_KATILIM_FORMU.md) eklendi.
- **İngilizce dokümantasyon:** [README.en.md](README.en.md) 60 saniyede hızlı başlangıç, 25 kavramlık TR↔EN sözlük, BibTeX/atıf, SSS ve çeviri yol haritasıyla zenginleştirildi.

### Güncellendi
- Bekleyen 5 Dependabot PR'ı (#1–#5) birleştirilerek GitHub Actions sürümleri güncellendi: `actions/checkout@v7`, `actions/setup-python@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, `actions/deploy-pages@v5`.

## [2026-12-05] — Seminer, RFC Şablonu ve 16 Görsellik Külliyat Genişlemesi

### Eklendi
- 3 yeni tematik banner eklenerek monografiler, [README.md](README.md) ve web portal galerisi toplam 16 görselle güncellendi (`18a00f1`).
- `tools/kulliyat_cli.py` aracına `seminar` ve `init-rfc` komutları ile [templates/RFC_SABLONU.md](templates/RFC_SABLONU.md) şablonu eklendi (`a992b2b`).
- Web portalına ([docs/index.html](docs/index.html)) etkileşimli Red-Teaming ve Kâinat Okulu Seminer gezginleri eklendi (`a992b2b`).

### Değiştirildi
- 2 monografi akademik ve mühendislik derinliğiyle genişletildi (`a992b2b`).
- [CONTRIBUTING.md](CONTRIBUTING.md) rehberine `init-rfc`, `seminar` komutları ve yeni monografiler için banner zorunluluğu eklendi; portal veri seti eşitlendi (`832b822`).

## [2026-12-04] — Aliya İzzetbegoviç, Siber-Uzay-Kuantum Egemenliği ve Portal Arama Paleti

### Eklendi
- Web portalına `Ctrl+K` evrensel arama paleti eklendi (`820bc53`).
- `tools/kulliyat_cli.py` aracına `redteam` ve `check-project` uyum kapıları ile genişletilmiş CI/birim test paketi eklendi (`820bc53`).
- 2 yeni monografi (*Aliya İzzetbegoviç* ve *Siber, Uzay ve Kuantum Egemenliği*) ile 4 yeni bölümle genişletilmiş [README.md](README.md) sunumu eklenerek külliyat 81.500+ kelimeye ulaştı (`cbb579e`).

### Değiştirildi
- [README.en.md](README.en.md) ve ana hero banner istatistikleri 29 monografi ve 81.500+ kelime verisiyle eşitlendi (`98cafb1`).

## [2026-12-03] — 10 Havza, 4 Halkalı Şûra Mimarisi, İngilizce Sunum ve GitHub Pages

### Eklendi
- 10 jeopolitik-medeniyet havzası (**Mavi Zırh & Yeşil Ruh**), 4 halkalı Kademeli Şûra diyagram bannerı, CLI `havzalar` komutu ve etkileşimli portal gezgini eklendi (`edda926`).
- [README.en.md](README.en.md), `validate-model-card` ve `init-charter` CLI komutları ile GitHub Pages dağıtım hattı (`.github/workflows/pages.yml`) eklendi (`90acf73`).
- `thinkers` ve `roadmap` CLI komutları ile web portalı 20 Mütefekkir gezgini eklendi (`1343375`).

### Değiştirildi
- Kıtalararası Mavi Zırh & Yeşil Ruh haritası büyütülüp detaylandırıldı; ana hero banner ve tüm külliyat/portal uyarlandı (`dfcb2c7`).
- 5 tematik banner 4K çözünürlükle yenilendi (`90acf73`).
- Yeni 4K hibrit ana hero banner ve kapsamlı [README.md](README.md) / [README.en.md](README.en.md) üst sunumu devreye alındı (`1343375`).

## [2026-12-02] — Modül 4–5, Python CLI, Web Portalı, CI Hattı ve 12+ Banner

### Eklendi
- [README.md](README.md) kapak görseli (`08e03c2`) ve *İttihad-ı İslâm ve Altın Çağ* medeniyet haritası çalışması (`7933643`).
- Modül bannerları ve `04-Referans-ve-Kulliyat` referans külliyatı (`04c139b`).
- 2 yeni çalışma ve 62 alıntılık başlangıç antolojisi (`3d8007b`).
- `05-Uygulama-ve-Meta-Muhendislik-Atolyesi` uygulama atölyesi, Python CLI aracı (`tools/kulliyat_cli.py`), etkileşimli web portalı (`docs/`), GitHub Actions CI hattı (`.github/workflows/ci.yml`) ve yeni yapay zekâ bannerları (`e07e253`).
- 7 yeni çalışma ve 100 alıntı/kavram ile külliyat genişletildi; 12 banner yenilendi/eklendi (`24af04b`).

### Değiştirildi
- Ana hero banner ve [README.md](README.md) mimarisi yüksek çözünürlüklü sinematik tasarımla yenilendi (`34f383f`, `b00fd47`).

## [2026-12-01] — İlk Kuruluş ve Çekirdek 3 Modül

### Eklendi
- Depo ilk commit ile başlatıldı (`474a1d4`).
- [README.md](README.md) ana yapısı tamamlandı ve ilk 3 modüldeki (`01-Fay-Hatti-ve-Kriz`, `02-Anadolu-Sentezi-ve-Restorasyon`, `03-Gelecek-Projeksiyonu-ve-Teknoloji`) 10 çekirdek çalışma oluşturuldu (`740c3b4`).
