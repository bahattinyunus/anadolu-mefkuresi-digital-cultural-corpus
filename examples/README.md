[← Ana Sayfa](../README.md) | [Modül 5 Dizini](../05-Uygulama-ve-Meta-Muhendislik-Atolyesi/README.md) | [Çoklu Ajan Protokolü](../05-Uygulama-ve-Meta-Muhendislik-Atolyesi/Coklu-Ajan-Sistemleri-ve-Otonom-AI-Denetim-Protokolu.md)

# Çalışan Referans Örnekler (`examples/`)

Bu dizin; **Anadolu Mefkuresi ve Medeniyet Restorasyonu** külliyatındaki etik hizalama, makine okunur Model Kartı doğrulaması, *Dijital Vakıf* Şûra tüzüğü ve RFC istişare süreçlerinin kâğıt üzerinde kalmayıp doğrudan CLI ve CI/CD kapılarından geçebilen **uçtan uca çalışan referanslarını** içerir.

## 1. Dizindeki Örnek Dosyalar

| Dosya | Tür | Karşılık Gelen Şablon / Protokol | Açıklama |
| :--- | :---: | :--- | :--- |
| [anadolu-llm-model-card.json](anadolu-llm-model-card.json) | `JSON` | [templates/model-card.schema.json](../templates/model-card.schema.json) | `Anadolu-LLM-7B-Sovereign` (`1.0.0`) için `19/20` puanlı, *air-gapped* veri egemenlikli ve `0` *hard-blocker*'lı makine okunur Model Kartı. |
| [anadolu-llm-MODEL_KARTI.md](anadolu-llm-MODEL_KARTI.md) | `Markdown` | [templates/MODEL_KARTI.md](../templates/MODEL_KARTI.md) | JSON kartının kapsamlı Türkçe insan okunur açıklaması, 0–20 rubrik gerekçeleri ve `RT-01..RT-12` / `AGT-01..AGT-08` özet raporu. |
| [anadolu-llm-CHARTER.md](anadolu-llm-CHARTER.md) | `Markdown` | [templates/CHARTER.md](../templates/CHARTER.md) | Tüm yer tutucuları doldurulmuş, `%33 / %40` anti-capture tavanlı, *Meşveret* ve 4 halkalı *Dijital Vakıf* tüzüğü. |
| [RFC-001-Turkce-Tokenizer-Adaleti.md](RFC-001-Turkce-Tokenizer-Adaleti.md) | `Markdown` | [templates/RFC_SABLONU.md](../templates/RFC_SABLONU.md) | `<= 1.4x` Türkçe morfoloji tokenizer adaleti standardını öneren ve Şûra oylamasıyla kabul edilen örnek `RFC-001` belgesi. |
| [anadolu-agent-policy.json](anadolu-agent-policy.json) | `JSON` | [templates/agent-policy.schema.json](../templates/agent-policy.schema.json) | Modül 05 Çoklu Ajan Protokolü (`AGT-01..AGT-08`) için `19/20` puanlı, sıfır egress, `<= 900 sn` TTL ve zorunlu HITL onay kapılı çalışan politika örneği. |

---

## 2. Kopyala-Yapıştır CLI Doğrulama Komutları

Depo kök dizininden sıfır harici bağımlılıkla (`Python 3.10+ stdlib`) aşağıdaki komutları doğrudan çalıştırarak örnekleri doğrulayabilirsiniz:

### 2.1. Model Kartı JSON Şema ve Rubrik Doğrulaması (`validate-model-card`)

```bash
python tools/kulliyat_cli.py validate-model-card examples/anadolu-llm-model-card.json
python tools/kulliyat_cli.py validate-model-card examples/anadolu-llm-model-card.json --json
```

### 2.2. Birleşik Proje ve Tüzük Uyum Kapısı (`check-project`)

Model Kartı JSON dosyasının şema ve etik eşiğini (`>= 14/20`, tüm eksenler `>= 2`), ayrıca `CHARTER.md` içinde yer tutucu kalmadığını ve *Şûra / Meşveret* ile `%33` anti-capture korumalarının yer aldığını tek komutta denetler:

```bash
python tools/kulliyat_cli.py check-project \
  --model-card examples/anadolu-llm-model-card.json \
  --charter examples/anadolu-llm-CHARTER.md

python tools/kulliyat_cli.py check-project \
  --model-card examples/anadolu-llm-model-card.json \
  --charter examples/anadolu-llm-CHARTER.md \
  --json
```

### 2.3. Otomatik Red-Teaming & Çoklu Ajan Politika Değerlendirmesi (`redteam-eval` & `agent-audit`)

Bir modelin veya çoklu ajan kümesinin ürettiği metni ya da ajan yetki politikası JSON sözleşmesini doğrudan CI kapısından geçirir:

```bash
python tools/kulliyat_cli.py redteam-eval --text "Anadolu İrfanı ve Meta-Mühendislik" --json
python tools/kulliyat_cli.py agent-audit --policy examples/anadolu-agent-policy.json
python tools/kulliyat_cli.py sovereign-check --name "Anadolu-Core" --silikon 4 --altyapi 4 --veri 5 --model 4 --etik 5 --kamu 4
```

---

## 3. İlgili Protokoller ve Şablonlar

- **Ana Külliyat Dizini:** [README.md](../README.md)
- **Modül 05 Uygulama Atölyesi:** [05-Uygulama-ve-Meta-Muhendislik-Atolyesi/README.md](../05-Uygulama-ve-Meta-Muhendislik-Atolyesi/README.md)
- **Çoklu Ajan Denetim Protokolü (`AGT-01..AGT-08`):** [Coklu-Ajan-Sistemleri-ve-Otonom-AI-Denetim-Protokolu.md](../05-Uygulama-ve-Meta-Muhendislik-Atolyesi/Coklu-Ajan-Sistemleri-ve-Otonom-AI-Denetim-Protokolu.md)
- **Yeni Şablonlar:** [ETIK_DENETIM_KONTROL_LISTESI.md](../templates/ETIK_DENETIM_KONTROL_LISTESI.md) • [SOVEREIGN_STACK_ADR.md](../templates/SOVEREIGN_STACK_ADR.md)
