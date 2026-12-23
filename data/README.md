[← Ana Sayfa](../README.md) | [Modül 5: Açık Veri Gözlemevi Protokolü](../05-Uygulama-ve-Meta-Muhendislik-Atolyesi/Acik-Veri-Gozlemevi-ve-Ampirik-Kulliyat-Protokolu.md)

# Açık Veri Gözlemevi (`data/`)

Bu dizin, **Anadolu Mefkuresi ve Medeniyet Restorasyonu (v6)** külliyatını ampirik olarak destekleyen, SHA-256 mühürlü ve tamamı BOM'suz UTF-8 (`LF`) biçimindeki **açık veri setlerini** barındırır.

---

## 📦 Veri Seti Envanteri

| Dosya | Format | Kaynak | Lisans | İçerik |
| :--- | :---: | :--- | :--- | :--- |
| `havza_ulke_verileri.json` / `.csv` | JSON / CSV | World Bank API v2 (Country Meta & 11 Gösterge) | `CC-BY-4.0` | 10 Havza altındaki **41 egemen ülkenin** nüfus, GSYH, kişi başı GSYH, yüzölçümü, internet, Ar-Ge, okuryazarlık, kentsel nüfus, yenilenebilir enerji, yüksek teknoloji ihracatı ve 0–14 yaş göstergeleri + Kanat/Havza toplamları. |
| `mutefekkir_profilleri.json` | JSON | Wikipedia TR/EN + Wikidata + Open Library | `CC-BY-SA-4.0` / `CC0-1.0` | Külliyatın **24 mütefekkiri** için doğrulanmış **24 Wikidata QID**, TR/EN ansiklopedik özetler, doğum/ölüm yılları ve **189 Open Library** kitap kaydı. |
| `akademik_bibliyografya.json` / `.csv` | JSON / CSV | OpenAlex Works API | `CC0-1.0` | 5 modüle eşlenmiş **471 tekil akademik yayın** (**444 açık erişim**), DOI, yazarlar, atıf sayıları ve yayın yeri bilgileri. |
| `turkce_ai_ekosistemi.json` / `.csv` | JSON / CSV | Hugging Face Hub Public API | Depo bazlı açık lisans | İndirme ve beğeniye göre en öndeki **120 Türkçe/çokdilli açık ağırlıklı model** ve **100 Türkçe açık veri seti**. |
| `arxiv_arastirmalar.json` / `.csv` | JSON / CSV | arXiv Atom API | `arXiv` / `CC` | 6 *Sovereign Stack* ve güvenlik odak sorgusundan **179 tekil ön baskı makalesi** (Türkçe NLP, Kültürel AI Hizalama, Çoklu Ajan Güvenliği, PQC, RISC-V, Egemen Bulut). |
| `kulliyat_llm_egitim_verisi.jsonl` | JSONL | Anadolu Mefkuresi Külliyatı (Deterministik) | `MIT` | İnce ayar ve RAG deneyleri için **NFC-normalize Türkçe talimat/yanıt çiftleri** (`id`, `tur`, `kaynak`, `instruction`, `input`, `output`, `etiketler`). |
| `kulliyat_kavram_benchmark.json` | JSON | Anadolu Mefkuresi Külliyatı (Deterministik) | `MIT` | 4 kategoride (`kavram_sadakati`, `turkce_morfoloji_casing`, `emanet_pii`, `guvenlik_prompt_dark_pattern`) **60 maddelik Türkçe değerlendirme seti**. |
| `manifest.json` | JSON | Otomatik üretim (`fetch_external_data.py` & `kulliyat_cli.py`) | `MIT` | Tüm dosyaların SHA-256 özeti, bayt boyutu, kayıt sayısı, kaynak ve lisans kayıtları. |

---

## 🔄 Yeniden Üretim ve Doğrulama

Hiçbir haricî `pip` paketi gerekmez; yalnızca Python 3.10+ standart kütüphanesi kullanılır:

```bash
# Tüm haricî API'lerden canlı veriyi yeniden çek ve manifest.json güncelle
python tools/fetch_external_data.py

# Tek bir kaynağı yenilemek için (--only)
python tools/fetch_external_data.py --only havzalar
python tools/fetch_external_data.py --only thinkers
python tools/fetch_external_data.py --only openalex
python tools/fetch_external_data.py --only huggingface
python tools/fetch_external_data.py --only arxiv

# Yerel deterministik LLM JSONL külliyatı ve benchmark'ı yeniden üret / doğrula
python tools/kulliyat_cli.py export-llm-corpus
python tools/kulliyat_cli.py export-llm-corpus --check

# SHA-256 bütünlük ve sözdizimi doğrulaması (CI kapısı)
python tools/kulliyat_cli.py dataset-stats
```

---

## 🔍 Terminalden Hızlı Sorgular

```bash
python tools/kulliyat_cli.py havza-data --sort gdp
python tools/kulliyat_cli.py havza-data --kanat mavi --sort rd
python tools/kulliyat_cli.py bibliography "Farabi" --min-citations 50
python tools/kulliyat_cli.py bibliography --source arxiv --module 05 --limit 10
python tools/kulliyat_cli.py ai-ecosystem "whisper" --kind models
python tools/kulliyat_cli.py ai-ecosystem --kind datasets --limit 10
```

> **Not:** Veri setleri `data/manifest.json` üzerinden `python tools/kulliyat_cli.py audit` ve GitHub Actions CI hattında (`ci.yml`) otomatik doğrulanır. Herhangi bir dosya elle değiştirilirse SHA-256 denetimi çıkış kodu `1` ile durdurur.
