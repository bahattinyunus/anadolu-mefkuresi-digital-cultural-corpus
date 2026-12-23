[← Ana Sayfa](../README.md) | [Modül 5 Dizini](README.md) | [← Çoklu Ajan Denetim Protokolü](Coklu-Ajan-Sistemleri-ve-Otonom-AI-Denetim-Protokolu.md)

# Açık Veri Gözlemevi ve Ampirik Külliyat Protokolü

![Açık Veri Gözlemevi ve Ampirik Külliyat Protokolü](../assets/sovereign-stack-banner.jpg)

> ***"Hakikate ulaşmak isteyen akıl, bilgiyi tutarlı bir ölçütler bütünü (mizan) içinde süzmek zorundadır."*** — Bediüzzaman Said Nursi (*Muhakemat* Özü)

* **Modül:** 05 — Uygulama ve Meta-Mühendislik Atölyesi (Çalışma 35)
* **İlgili Veri Dizini:** [Açık Veri Gözlemevi (`data/README.md`)](../data/README.md)
* **Yeniden Üretim Araçları:** [fetch_external_data.py](../tools/fetch_external_data.py) · [kulliyat_cli.py](../tools/kulliyat_cli.py)

---

## 1. Neden Ampirik Veri Gözlemevi? (*İlm-i Umran* → Açık Veri)

Bir medeniyet tasavvuru yalnızca vecize, teori veya temenniyle ayakta duramaz; **İbn Haldun'un *İlm-i Umran*'ı** toplumsal ve iktisadî vakıaları sayısal ve sebep-sonuç disipliniyle okumayı emreder. Bu protokol, [İttihad-ı İslâm ve Altın Çağ Medeniyet Haritası](../03-Gelecek-Projeksiyonu-ve-Teknoloji/Ittihad-i-Islam-ve-Altin-Cag-Medeniyet-Haritasi.md) ile [Türkçe Veri Egemenliği ve Külliyat LLM Rehberi](Turkce-Veri-Egemenligi-ve-Kulliyat-LLM-Rehberi.md) çalışmalarını **canlı, doğrulanmış ve SHA-256 mühürlü açık veri setleriyle** destekler.

Temel ilkelerimiz:
1. **Tekrar Üretilebilirlik (*Determinizm*):** Her haricî veri seti tek bir sıfır bağımlılıklı Python betiğiyle (`tools/fetch_external_data.py`) kamuya açık yetkili API'lerden yeniden çekilir.
2. **Bütünlük ve İzlenebilirlik (*Emanet*):** `data/manifest.json` tüm `.json`, `.jsonl` ve `.csv` dosyalarının SHA-256 karma özetini, bayt boyutunu, kayıt sayısını ve lisansını tutar; `kulliyat_cli.py audit` ve `dataset-stats` her değişiklikte bu mührü doğrular.
3. **Çevrimdışı Dayanıklılık (*Sovereign Stack*):** Veri çekimi çevrimiçi yapılır, ancak külliyatın tüm arama, benchmark, test ve Web Portalı v6 deneyimi tamamen **yerel ve çevrimdışı** çalışır.

---

## 2. Çok Kaynaklı Açık Veri Boru Hattı (7 Yetkili Kaynak)

```mermaid
flowchart LR
    S1["World Bank API v2 (41 Ülke & 11 Gösterge)"] --> F["tools/fetch_external_data.py (Sıfır Bağımlılık)"]
    S2["Wikipedia TR/EN + Wikidata (24 Mütefekkir QID)"] --> F
    S3["Open Library API (189 Eser Kaydı)"] --> F
    S4["OpenAlex API (471 Akademik Yayın)"] --> F
    S5["Hugging Face Hub API (120 Model & 100 Veri Seti)"] --> F
    S6["arXiv Atom API (179 Güncel Makale)"] --> F
    F --> D["data/ (JSON, CSV, JSONL & manifest.json)"]
    C["Külliyat (35 Çalışma, 150 Alıntı, 130 Kavram)"] --> L["kulliyat_cli.py export-llm-corpus"]
    L --> D
    D --> P["Web Portalı v6 (Veri Gözlemevi & Akademik Arşiv)"]
    D --> CI["CI Kapısı (audit & dataset-stats & SHA-256)"]
```

| Kaynak API | Çekilen Veri Dosyası | Kayıt Hacmi | Lisans / Köken |
| :--- | :--- | :---: | :--- |
| **World Bank Open Data API v2** | `havza_ulke_verileri.json` / `.csv` | **41 egemen ülke** × 11 gösterge | `CC-BY-4.0` |
| **Wikipedia TR/EN + Wikidata + Open Library** | `mutefekkir_profilleri.json` | **24/24 QID** + **189 kitap** | `CC-BY-SA-4.0` / `CC0-1.0` |
| **OpenAlex Works API** | `akademik_bibliyografya.json` / `.csv` | **471 tekil yayın** (444 açık erişim) | `CC0-1.0` |
| **Hugging Face Hub Public API** | `turkce_ai_ekosistemi.json` / `.csv` | **120 model** + **100 veri seti** | Depo bazlı açık lisans |
| **arXiv Atom API** | `arxiv_arastirmalar.json` / `.csv` | **179 tekil ön baskı** (6 katman) | `arXiv` / `CC` |
| **Anadolu Mefkuresi Külliyatı** | `kulliyat_llm_egitim_verisi.jsonl` | **571 talimat kaydı** (NFC JSONL) | `MIT` |
| **Anadolu Mefkuresi Külliyatı** | `kulliyat_kavram_benchmark.json` | **60 test maddesi** (4 kategori) | `MIT` |

---

## 3. Ampirik Bulgular: Mavi Zırh + Yeşil Ruh (World Bank v2 Özeti)

*Ölçüm tarihi: 23 Aralık 2026 — Kaynak: `data/havza_ulke_verileri.json` (her ülke için 2015–2025 arası en güncel resmî World Bank göstergesi).*

### 3.1. İki Kanadın Stratejik Tamamlayıcılığı

| Kanat | Ülke | Toplam Nüfus | Toplam GSYH (ABD\$) | Yüzölçümü (km²) | Kişi Başı GSYH | İnternet (%) | Okuryazarlık (%) | Ar-Ge / GSYH (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Mavi Zırh** *(Türk Dünyası)* | 6 | **168.981.269** | **\$2.226,7 milyar** | 4.736.934 | **\$13.177** | **%87,1** | **%98,5** | **%1,043** |
| **Yeşil Ruh** *(İttihad-ı İslâm)* | 35 | **1.474.836.963** | **\$7.266,9 milyar** | 22.657.347 | **\$4.927** | **%64,2** | **%77,9** | **%0,595** |
| **Toplam (10 Havza)** | **41** | **1.643.818.232** | **\$9.493,5 milyar** | **27.394.281** | **\$5.775** | **%66,5** | **%80,2** | **%0,711** |

> **Ampirik Teşhis:** *Mavi Zırh* kanadı nüfusça toplamın **%10,3'ünü** oluşturmasına rağmen, toplam GSYH'nin **%23,5'ini** üretmekte ve nüfus ağırlıklı **Ar-Ge yoğunluğu (%1,04)** ile **okuryazarlık (%98,5)** oranlarında belirgin biçimde önde durmaktadır. *Yeşil Ruh* kanadı ise **1,47 milyarlık genç demografi**, **22,7 milyon km² coğrafi derinlik** ve **\$7,27 trilyonluk ekonomik hacim** sağlar. Bu tablo, külliyatın *"Mavi Zırh (teknoloji & teşkilat) + Yeşil Ruh (vicdan & kardeşlik)"* tezinin sayılarla doğrulanmış karşılığıdır.

### 3.2. On Havza Kırılımı

| Havza | Kanat | Ülke | Nüfus | GSYH (Milyar ABD\$) | Yüzölçümü (km²) | İnternet (%) | Ar-Ge (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Anadolu & Trakya (Kilit Taşı)** | Mavi Zırh | 1 | 85.878.556 | \$1.602,9 | 785.350 | %89,8 | %1,394 |
| **Kafkasya (Azerbaycan)** | Mavi Zırh | 1 | 10.243.620 | \$75,9 | 86.600 | %90,8 | %0,232 |
| **Türkistan (KAZ, UZB, TKM, KGZ)** | Mavi Zırh | 4 | 72.859.093 | \$547,9 | 3.864.984 | %83,4 | %0,131 |
| **Kuzey & Doğu Hafıza** | Mavi Zırh | — | *Tarihî/kültürel havza* | — | — | — | — |
| **Balkanlar / Rumeli** | Yeşil Ruh | 4 | 8.894.182 | \$96,7 | 105.673 | %89,5 | %0,242 |
| **Mağrip & Kuzey Afrika** | Yeşil Ruh | 5 | 224.039.205 | \$938,1 | 5.752.890 | %78,5 | %0,760 |
| **Sahel & Doğu Afrika** | Yeşil Ruh | 7 | 151.936.384 | \$163,1 | 7.361.795 | %27,2 | %0,149 |
| **Kalbgâh & Horasan** | Yeşil Ruh | 14 | 336.895.335 | \$3.270,6 | 6.240.108 | %66,4 | %0,714 |
| **Güney Asya (PAK, BGD)** | Yeşil Ruh | 2 | 430.906.453 | \$864,9 | 943.670 | %55,7 | %0,168 |
| **Nusantarya (IDN, MYS, BRN)** | Yeşil Ruh | 3 | 322.165.404 | \$1.933,4 | 2.253.211 | %80,0 | %0,459 |

---

## 4. Akademik Arşiv, Türkçe AI Kataloğu ve LLM Külliyatı

* **OpenAlex (471 Yayın, 444 Açık Erişim):** Modül dağılımı — `M01: 121`, `M02: 154`, `M03: 97`, `M05: 99`. İbn Haldun, Farabi, Nursi, Gökalp, Tanpınar, Topçu, Gaspıralı ve Şerif Mardin'den *Türkçe tokenizer adaleti*, *çoklu ajan prompt injection* ve *post-kuantum kriptografi*ye kadar gerçek hakemli ve açık erişimli kaynaklar tekilleştirilmiştir.
* **arXiv (179 Güncel Ön Baskı):** `Katman 0: Egemen Silikon` (29), `Katman 0: Post-Kuantum Kripto` (30), `Katman 1-2: Egemen Bulut & Emanet` (30), `Katman 2-3: Türkçe NLP & LLM` (30), `Katman 4: Kültürel Hizalama & Etik` (30), `Katman 4: Çoklu Ajan Güvenliği` (30).
* **Hugging Face Türkçe AI Kataloğu (220 Kaynak):** İndirme ve beğeniye göre sıralanmış **120 açık ağırlıklı Türkçe/çokdilli model** ve **100 Türkçe açık veri seti**.
* **Deterministik Türkçe LLM Külliyatı & Benchmark:** `export-llm-corpus` komutu, 35 çalışma özeti, 150 antoloji kaydı, 130 sözlük kavramı ve ters-tanım çifti, 24 mütefekkir, 10 havza + 4 Şûra halkası, 6 okuma rotası, 6 Egemenlik katmanı, `RT-01..RT-12`, `AGT-01..AGT-08`, 12 seminer haftası + 36 müzakere sorusu ve 8 bitirme projesinden **560+ NFC-normalize JSONL satırı** ile **60 maddelik değerlendirme benchmark'ı** (`kavram_sadakati`, `turkce_morfoloji_casing`, `emanet_pii`, `guvenlik_prompt_dark_pattern`) üretir.

---

## 5. CLI ve CI Kullanım Rehberi

```bash
# 1. Haricî açık verileri yeniden çek (çevrimiçi)
python tools/fetch_external_data.py

# 2. Deterministik Türkçe LLM JSONL külliyatını ve 60 maddelik benchmark'ı üret / doğrula
python tools/kulliyat_cli.py export-llm-corpus
python tools/kulliyat_cli.py export-llm-corpus --check

# 3. SHA-256 manifest, BOM ve JSON/JSONL bütünlüğünü doğrula
python tools/kulliyat_cli.py dataset-stats

# 4. Ampirik 10 Havza, Akademik Arşiv ve Türkçe AI Ekosistemi sorguları
python tools/kulliyat_cli.py havza-data --kanat mavi --sort rd
python tools/kulliyat_cli.py bibliography "Ibn Khaldun" --min-citations 50 --limit 10
python tools/kulliyat_cli.py ai-ecosystem "turkish" --kind datasets --limit 10
```

---

## 6. Bağlantılı Çalışmalar ve Uygulama Adımları

* **Altyapı Katmanı:** [Egemenlik Yığını (Sovereign Stack) Mimarisi](Egemenlik-Yigini-Sovereign-Stack-Mimarisi.md)
* **Dil & Veri Hattı:** [Türkçe Veri Egemenliği ve Külliyat LLM Rehberi](Turkce-Veri-Egemenligi-ve-Kulliyat-LLM-Rehberi.md)
* **Güvenlik Kapısı:** [AI Hizalama ve Etik Denetim Çerçevesi](AI-Hizalama-ve-Etik-Denetim-Cercevesi.md) · [Çoklu Ajan Denetim Protokolü](Coklu-Ajan-Sistemleri-ve-Otonom-AI-Denetim-Protokolu.md)
* **Medeniyet Jeopolitiği:** [İttihad-ı İslâm ve Altın Çağ Medeniyet Haritası](../03-Gelecek-Projeksiyonu-ve-Teknoloji/Ittihad-i-Islam-ve-Altin-Cag-Medeniyet-Haritasi.md)
* **Ham Veri & Şema Rehberi:** [data/README.md](../data/README.md)

### Müzakere ve Uygulama Soruları
1. Sahel & Doğu Afrika havzasındaki **%27,2** internet erişimi ile Mavi Zırh'taki **%87,1** erişim arasındaki dijital uçurum, **2. Halka (İktisat & Dijital Vakıf)** projelerinde nasıl kapatılabilir?
2. 471 OpenAlex yayınındaki **%94,3 açık erişim** oranını Türkçe yerli literatür ve klasik yazmalar için nasıl yakalarız?
3. `kulliyat_kavram_benchmark.json` içindeki 60 maddeyi kendi açık ağırlıklı Türkçe modelinizin CI boru hattına bağlamak hangi yanlış hizalama risklerini yakalar?
