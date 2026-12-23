#!/usr/bin/env python3
"""Anadolu Mefkuresi Külliyatı v6 — Çok Kaynaklı Açık Veri Çekici (Sıfır Haricî Bağımlılık).

Desteklenen Kamuya Açık API'ler:
  1. REST Countries v3.1 (40 egemen ülke coğrafya/kimlik verisi)
  2. World Bank API v2 (10 makro/teknoloji/demografi göstergesi, 2015-2025 en güncel)
  3. TR & EN Wikipedia REST API + Wikidata API (24 mütefekkir doğrulama & QID)
  4. Open Library API (24 mütefekkirin gerçek kitap kayıtları)
  5. OpenAlex API (5 modül için 400-550+ yüksek atıflı akademik yayın)
  6. Hugging Face Hub API (Türkçe açık ağırlıklı modeller ve veri setleri)
  7. arXiv Atom API (6 Sovereign Stack / AI / PQC / Türkçe NLP odak sorgusu)
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

# Windows konsollarında Türkçe UTF-8 çıktısını garanti altına al
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
USER_AGENT = (
    "AnadoluMefkuresiCorpusBot/6.0 "
    "(https://github.com/bahattinyunus/anadolu-mefkuresi-digital-cultural-corpus)"
)

# 10 Havza -> 40 egemen ülke (ISO3) eşlemesi
HAVZA_COUNTRY_MAP: tuple[dict[str, Any], ...] = (
    {
        "id": "mavi-anadolu",
        "kanat": "mavi",
        "kanat_adi": "Mavi Zırh",
        "ad": "Anadolu & Trakya (Kilit Taşı)",
        "codes": ["TUR"],
        "not": "",
    },
    {
        "id": "mavi-kafkasya",
        "kanat": "mavi",
        "kanat_adi": "Mavi Zırh",
        "ad": "Kafkasya",
        "codes": ["AZE"],
        "not": "",
    },
    {
        "id": "mavi-turkistan",
        "kanat": "mavi",
        "kanat_adi": "Mavi Zırh",
        "ad": "Türkistan",
        "codes": ["KAZ", "UZB", "TKM", "KGZ"],
        "not": "",
    },
    {
        "id": "mavi-kuzey-dogu",
        "kanat": "mavi",
        "kanat_adi": "Mavi Zırh",
        "ad": "Kuzey & Doğu Hafıza",
        "codes": [],
        "not": (
            "Kırım, İdil-Ural (Tataristan & Başkurdistan) ve Doğu Türkistan; egemen ülke "
            "istatistik toplamına çifte sayım olmaması için eklenmeyen kültürel-tarihî hafıza havzasıdır."
        ),
    },
    {
        "id": "yesil-balkanlar",
        "kanat": "yesil",
        "kanat_adi": "Yeşil Ruh",
        "ad": "Balkanlar / Rumeli",
        "codes": ["BIH", "ALB", "MKD", "XKX"],
        "not": "",
    },
    {
        "id": "yesil-magrip",
        "kanat": "yesil",
        "kanat_adi": "Yeşil Ruh",
        "ad": "Mağrip & Kuzey Afrika",
        "codes": ["MAR", "DZA", "TUN", "LBY", "EGY"],
        "not": "",
    },
    {
        "id": "yesil-sahel-dogu-afrika",
        "kanat": "yesil",
        "kanat_adi": "Yeşil Ruh",
        "ad": "Sahel & Doğu Afrika",
        "codes": ["MRT", "MLI", "NER", "TCD", "SDN", "SOM", "DJI"],
        "not": "",
    },
    {
        "id": "yesil-kalbgah-horasan",
        "kanat": "yesil",
        "kanat_adi": "Yeşil Ruh",
        "ad": "Kalbgâh & Horasan",
        "codes": [
            "SAU", "PSE", "JOR", "SYR", "LBN", "IRQ", "ARE",
            "QAT", "KWT", "OMN", "BHR", "YEM", "IRN", "AFG",
        ],
        "not": "",
    },
    {
        "id": "yesil-guney-asya",
        "kanat": "yesil",
        "kanat_adi": "Yeşil Ruh",
        "ad": "Güney Asya",
        "codes": ["PAK", "BGD"],
        "not": "",
    },
    {
        "id": "yesil-nusantarya",
        "kanat": "yesil",
        "kanat_adi": "Yeşil Ruh",
        "ad": "Nusantarya (Güneydoğu Asya)",
        "codes": ["IDN", "MYS", "BRN"],
        "not": "",
    },
)

WORLD_BANK_INDICATORS: tuple[tuple[str, str, str], ...] = (
    ("SP.POP.TOTL", "population", "Nüfus"),
    ("NY.GDP.MKTP.CD", "gdp_usd", "GSYH (ABD$)"),
    ("NY.GDP.PCAP.CD", "gdp_per_capita_usd", "Kişi başı GSYH (ABD$)"),
    ("AG.SRF.TOTL.K2", "surface_area_km2", "Yüzölçümü (km²)"),
    ("IT.NET.USER.ZS", "internet_users_pct", "İnternet kullanıcı oranı (%)"),
    ("GB.XPD.RSDV.GD.ZS", "rd_pct_gdp", "Ar-Ge harcaması (% GSYH)"),
    ("SE.ADT.LITR.ZS", "literacy_pct", "Okuryazarlık (%)"),
    ("SP.URB.TOTL.IN.ZS", "urban_pct", "Kentsel nüfus (%)"),
    ("EG.FEC.RNEW.ZS", "renewable_energy_pct", "Yenilenebilir enerji (%)"),
    ("TX.VAL.TECH.MF.ZS", "high_tech_exports_pct", "Yüksek teknoloji ihracatı (%)"),
    ("SP.POP.0014.TO.ZS", "youth_0_14_pct", "0–14 yaş genç nüfus (%)"),
)

# 24 mütefekkir -> TR/EN Wikipedia başlık ve Open Library arama sorgusu
THINKER_SOURCES: tuple[dict[str, str], ...] = (
    {"id": "ibn-haldun", "ad": "İbn Haldun", "tr": "İbn_Haldun", "en": "Ibn_Khaldun", "ol": "Ibn Khaldun"},
    {"id": "ahmet-cevdet-pasa", "ad": "Ahmet Cevdet Paşa", "tr": "Ahmed_Cevdet_Paşa", "en": "Ahmed_Cevdet_Pasha", "ol": "Ahmed Cevdet Pasa"},
    {"id": "yusuf-akcura", "ad": "Yusuf Akçura", "tr": "Yusuf_Akçura", "en": "Yusuf_Akçura", "ol": "Yusuf Akcura"},
    {"id": "cemil-meric", "ad": "Cemil Meriç", "tr": "Cemil_Meriç", "en": "Cemil_Meriç", "ol": "Cemil Meric"},
    {"id": "ahmet-hamdi-tanpinar", "ad": "Ahmet Hamdi Tanpınar", "tr": "Ahmet_Hamdi_Tanpınar", "en": "Ahmet_Hamdi_Tanpınar", "ol": "Ahmet Hamdi Tanpinar"},
    {"id": "ziya-gokalp", "ad": "Ziya Gökalp", "tr": "Ziya_Gökalp", "en": "Ziya_Gökalp", "ol": "Ziya Gokalp"},
    {"id": "mumtaz-turhan", "ad": "Mümtaz Turhan", "tr": "Mümtaz_Turhan", "en": "Mümtaz_Turhan", "ol": "Mumtaz Turhan"},
    {"id": "serif-mardin", "ad": "Şerif Mardin", "tr": "Şerif_Mardin", "en": "Şerif_Mardin", "ol": "Serif Mardin"},
    {"id": "mehmet-akif-ersoy", "ad": "Mehmet Akif Ersoy", "tr": "Mehmet_Âkif_Ersoy", "en": "Mehmet_Akif_Ersoy", "ol": "Mehmet Akif Ersoy"},
    {"id": "said-nursi", "ad": "Bediüzzaman Said Nursi", "tr": "Said_Nursî", "en": "Said_Nursî", "ol": "Said Nursi"},
    {"id": "erol-gungor", "ad": "Erol Güngör", "tr": "Erol_Güngör", "en": "Erol_Güngör", "ol": "Erol Gungor"},
    {"id": "nurettin-topcu", "ad": "Nurettin Topçu", "tr": "Nurettin_Topçu", "en": "Nurettin_Topçu", "ol": "Nurettin Topcu"},
    {"id": "seyyid-ahmet-arvasi", "ad": "Seyyid Ahmet Arvasi", "tr": "Seyyid_Ahmet_Arvasi", "en": "Seyyid_Ahmet_Arvasi", "ol": "Seyyid Ahmet Arvasi"},
    {"id": "kemal-tahir", "ad": "Kemal Tahir", "tr": "Kemal_Tahir", "en": "Kemal_Tahir", "ol": "Kemal Tahir"},
    {"id": "sabri-ulgener", "ad": "Sabri F. Ülgener", "tr": "Sabri_Ülgener", "en": "Sabri_Ülgener", "ol": "Sabri Ulgener"},
    {"id": "necip-fazil-kisakurek", "ad": "Necip Fazıl Kısakürek", "tr": "Necip_Fazıl_Kısakürek", "en": "Necip_Fazıl_Kısakürek", "ol": "Necip Fazil Kisakurek"},
    {"id": "sezai-karakoc", "ad": "Sezai Karakoç", "tr": "Sezai_Karakoç", "en": "Sezai_Karakoç", "ol": "Sezai Karakoc"},
    {"id": "yahya-kemal-beyatli", "ad": "Yahya Kemal Beyatlı", "tr": "Yahya_Kemal_Beyatlı", "en": "Yahya_Kemal_Beyatlı", "ol": "Yahya Kemal Beyatli"},
    {"id": "turgut-cansever", "ad": "Turgut Cansever", "tr": "Turgut_Cansever", "en": "Turgut_Cansever", "ol": "Turgut Cansever"},
    {"id": "saban-teoman-durali", "ad": "Şaban Teoman Duralı", "tr": "Teoman_Duralı", "en": "Teoman_Duralı", "ol": "Teoman Durali"},
    {"id": "farabi", "ad": "Farabi", "tr": "Farabi", "en": "Al-Farabi", "ol": "Al-Farabi"},
    {"id": "mevlana", "ad": "Mevlânâ Celâleddîn-i Rûmî", "tr": "Mevlânâ_Celâleddîn-i_Rûmî", "en": "Rumi", "ol": "Rumi Jalal al-Din"},
    {"id": "ismail-gaspirali", "ad": "İsmail Gaspıralı", "tr": "İsmail_Gaspıralı", "en": "Ismail_Gasprinsky", "ol": "Ismail Gaspirali"},
    {"id": "aliya-izzetbegovic", "ad": "Aliya İzzetbegoviç", "tr": "Aliya_İzzetbegoviç", "en": "Alija_Izetbegović", "ol": "Alija Izetbegovic"},
)

OPENALEX_QUERIES: tuple[tuple[str, str, str], ...] = (
    ('"Ibn Khaldun" asabiyyah', "02", "İbn Haldun & Umran"),
    ('"Al-Farabi" "virtuous city"', "02", "Farabi & Erdemli Şehir"),
    ('"Mevlana" Rumi Anatolia', "02", "Mevlânâ & Anadolu İrfanı"),
    ('"Yunus Emre" Turkish poetry', "02", "Yunus Emre & Gönül Dili"),
    ('"Ziya Gokalp" sociology', "01", "Gökalp & Kültür Sosyolojisi"),
    ('"Said Nursi"', "01", "Said Nursi & İman-Akıl"),
    ('"Mehmet Akif Ersoy"', "01", "Mehmet Akif & Safahat"),
    ('"Ismail Gaspirali" Jadidism', "01", "Gaspıralı & Cedidizm"),
    ('"Serif Mardin" "center-periphery"', "01", "Merkez-Çevre Sosyolojisi"),
    ('"Ahmet Hamdi Tanpinar"', "02", "Tanpınar & Hafıza"),
    ('"Nurettin Topcu"', "02", "Nurettin Topçu & İsyan Ahlakı"),
    ('"Alija Izetbegovic"', "02", "Aliya & Üçüncü Yol"),
    ('"Ottoman waqf" ahilik', "02", "Vakıf & Ahîlik İktisadı"),
    ('"Turgut Cansever" architecture', "03", "Cansever & Medeniyet Şehirciliği"),
    ('"Turkish" "large language model" tokenization', "05", "Türkçe LLM & Morfoloji"),
    ('"AI alignment" "cultural values" ethics', "05", "Kültürel AI Hizalama"),
    ('"multi-agent" LLM "prompt injection" security', "05", "Çoklu Ajan Güvenliği"),
    ('"post-quantum cryptography" "ML-KEM" OR "ML-DSA"', "05", "Post-Kuantum Kriptografi"),
    ('"RISC-V" "hardware security"', "03", "Egemen Silikon & RISC-V"),
    ('"Islamic finance" waqf digital', "03", "Adil Finans & Dijital Vakıf"),
    ('"neuroethics" "brain-computer interface"', "03", "Biyoteknoloji & Nöroetik"),
    ('"Ottoman" modernization Tanzimat', "01", "Tanzimat & Modernleşme"),
)

ARXIV_QUERIES: tuple[tuple[str, str, str], ...] = (
    ('all:"Turkish" AND (cat:cs.CL OR cat:cs.AI)', "Katman 2-3: Türkçe NLP & LLM", "05"),
    ('(all:"AI alignment" OR all:"cultural values") AND cat:cs.CY', "Katman 4: Kültürel Hizalama & Etik", "05"),
    ('all:"prompt injection" AND all:"agent" AND (cat:cs.CR OR cat:cs.AI)', "Katman 4: Çoklu Ajan Güvenliği", "05"),
    ('(all:"ML-KEM" OR all:"ML-DSA" OR all:"post-quantum cryptography") AND cat:cs.CR', "Katman 0: Post-Kuantum Kripto", "05"),
    ('all:"RISC-V" AND all:"security" AND (cat:cs.CR OR cat:cs.AR)', "Katman 0: Egemen Silikon", "03"),
    ('all:"sovereign cloud" OR (all:"federated learning" AND all:"privacy" AND cat:cs.CR)', "Katman 1-2: Egemen Bulut & Emanet", "05"),
)


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _http_get(url: str, timeout: int = 15, retries: int = 2, accept: str = "application/json") -> bytes:
    """Nazik User-Agent ve exponential backoff ile HTTP GET yapar."""
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (404, 400):
                raise
            if attempt < retries:
                time.sleep(0.8 * (2 ** attempt))
    assert last_exc is not None
    raise last_exc


def _http_get_json(url: str, timeout: int = 15, retries: int = 2) -> Any:
    raw = _http_get(url, timeout=timeout, retries=retries, accept="application/json")
    return json.loads(raw.decode("utf-8"))


def _write_json(path: Path, payload: Any) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    raw = text.encode("utf-8")
    path.write_bytes(raw)
    return len(raw)


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            cleaned = {}
            for key in fieldnames:
                val = row.get(key)
                if isinstance(val, (list, tuple)):
                    cleaned[key] = "; ".join(str(x) for x in val)
                elif val is None:
                    cleaned[key] = ""
                else:
                    cleaned[key] = val
            writer.writerow(cleaned)
    return path.stat().st_size


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _clean_text(value: str | None, max_len: int = 0) -> str:
    if not value:
        return ""
    cleaned = re.sub(r"\s+", " ", str(value)).strip()
    if max_len > 0 and len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def compute_havza_rollups(countries: list[dict[str, Any]]) -> dict[str, Any]:
    """Ülke listesinden 10 Havza ve 2 Kanat (Mavi Zırh / Yeşil Ruh) özet toplamlarını hesaplar."""

    def _agg(subset: list[dict[str, Any]]) -> dict[str, Any]:
        total_pop = 0
        total_gdp = 0.0
        total_area = 0.0
        net_num = 0.0
        net_den = 0
        rd_num = 0.0
        rd_den = 0
        lit_num = 0.0
        lit_den = 0
        urb_num = 0.0
        urb_den = 0
        for c in subset:
            ind = c.get("indicators") or {}
            pop = (ind.get("population") or {}).get("value") or c.get("rest_population") or 0
            if isinstance(pop, (int, float)) and pop > 0:
                total_pop += int(round(pop))
            gdp = (ind.get("gdp_usd") or {}).get("value")
            if isinstance(gdp, (int, float)) and gdp > 0:
                total_gdp += float(gdp)
            area = c.get("area_km2")
            if isinstance(area, (int, float)) and area > 0:
                total_area += float(area)
            net_v = (ind.get("internet_users_pct") or {}).get("value")
            if isinstance(net_v, (int, float)) and isinstance(pop, (int, float)) and pop > 0:
                net_num += float(net_v) * float(pop)
                net_den += int(round(pop))
            rd_v = (ind.get("rd_pct_gdp") or {}).get("value")
            if isinstance(rd_v, (int, float)) and isinstance(gdp, (int, float)) and gdp > 0:
                rd_num += float(rd_v) * float(gdp)
                rd_den += float(gdp)
            lit_v = (ind.get("literacy_pct") or {}).get("value")
            if isinstance(lit_v, (int, float)) and isinstance(pop, (int, float)) and pop > 0:
                lit_num += float(lit_v) * float(pop)
                lit_den += int(round(pop))
            urb_v = (ind.get("urban_pct") or {}).get("value")
            if isinstance(urb_v, (int, float)) and isinstance(pop, (int, float)) and pop > 0:
                urb_num += float(urb_v) * float(pop)
                urb_den += int(round(pop))

        return {
            "ulke_sayisi": len(subset),
            "toplam_nufus": total_pop,
            "toplam_gsyh_usd": round(total_gdp, 2),
            "toplam_yuzolcumu_km2": round(total_area, 1),
            "kisi_basi_gsyh_usd": round(total_gdp / total_pop, 2) if total_pop > 0 else None,
            "agirlikli_internet_pct": round(net_num / net_den, 2) if net_den > 0 else None,
            "agirlikli_arge_pct": round(rd_num / rd_den, 3) if rd_den > 0 else None,
            "agirlikli_okuryazarlik_pct": round(lit_num / lit_den, 2) if lit_den > 0 else None,
            "agirlikli_kentsel_pct": round(urb_num / urb_den, 2) if urb_den > 0 else None,
        }

    havzalar_summary: list[dict[str, Any]] = []
    for hz in HAVZA_COUNTRY_MAP:
        subset = [c for c in countries if c.get("havza_id") == hz["id"]]
        entry = {
            "id": hz["id"],
            "kanat": hz["kanat"],
            "kanat_adi": hz["kanat_adi"],
            "ad": hz["ad"],
            "not": hz["not"],
            **_agg(subset),
        }
        havzalar_summary.append(entry)

    mavi = [c for c in countries if c.get("kanat") == "mavi"]
    yesil = [c for c in countries if c.get("kanat") == "yesil"]

    return {
        "kanatlar": {
            "mavi": _agg(mavi),
            "yesil": _agg(yesil),
            "toplam": _agg(countries),
        },
        "havzalar": havzalar_summary,
    }


def dedupe_openalex_works(works: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """OpenAlex yayınlarını `openalex_id` üzerinden tekilleştirir ve atıf sayısına göre sıralar."""
    by_id: dict[str, dict[str, Any]] = {}
    for w in works:
        oid = str(w.get("openalex_id") or "").strip()
        if not oid:
            continue
        existing = by_id.get(oid)
        if existing is None:
            by_id[oid] = dict(w)
        else:
            if (w.get("cited_by_count") or 0) > (existing.get("cited_by_count") or 0):
                existing["cited_by_count"] = w.get("cited_by_count")
            # Tema bilgisini koru/zenginleştir
            if w.get("theme") and w["theme"] not in (existing.get("themes") or []):
                existing.setdefault("themes", [existing.get("theme", "")]).append(w["theme"])
    result = list(by_id.values())
    for item in result:
        if "themes" in item:
            item["themes"] = [t for t in item["themes"] if t]
    result.sort(key=lambda x: (-(x.get("cited_by_count") or 0), -(x.get("year") or 0), x.get("title", "")))
    return result


def parse_arxiv_atom_xml(xml_text: str, sovereign_layer: str, module: str) -> list[dict[str, Any]]:
    """arXiv Atom XML yanıtını yapılandırılmış makale listesine dönüştürür."""
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    root = ET.fromstring(xml_text)
    items: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ns):
        raw_id = (entry.findtext("atom:id", "", ns) or "").strip()
        if not raw_id:
            continue
        arxiv_id = raw_id.rsplit("/", 1)[-1]
        # Sürüm ekini temizle (ör. 2401.12345v2 -> 2401.12345)
        arxiv_id_clean = re.sub(r"v\d+$", "", arxiv_id)
        title = _clean_text(entry.findtext("atom:title", "", ns))
        summary = _clean_text(entry.findtext("atom:summary", "", ns), max_len=400)
        published = (entry.findtext("atom:published", "", ns) or "")[:10]
        authors = [
            _clean_text(a.findtext("atom:name", "", ns))
            for a in entry.findall("atom:author", ns)
        ]
        authors = [a for a in authors if a][:8]
        prim_el = entry.find("arxiv:primary_category", ns)
        primary_cat = prim_el.attrib.get("term", "") if prim_el is not None else ""
        abs_url = f"https://arxiv.org/abs/{arxiv_id_clean}"
        pdf_url = f"https://arxiv.org/pdf/{arxiv_id_clean}.pdf"
        for link_el in entry.findall("atom:link", ns):
            if link_el.attrib.get("title") == "pdf" and link_el.attrib.get("href"):
                pdf_url = link_el.attrib["href"]
        items.append(
            {
                "arxiv_id": arxiv_id_clean,
                "title": title,
                "authors": authors,
                "published": published,
                "primary_category": primary_cat,
                "sovereign_layer": sovereign_layer,
                "module": module,
                "summary": summary,
                "abs_url": abs_url,
                "pdf_url": pdf_url,
            }
        )
    return items


def fetch_havza_countries() -> dict[str, Any]:
    """World Bank API v2 ülke meta verisi + 11 makro/teknoloji/coğrafya göstergesini çeker."""
    print("[1/5] 10 Havza & 41 ülke (World Bank Country Meta + 11 gösterge) çekiliyor...")
    code_to_havza: dict[str, dict[str, Any]] = {}
    all_codes: list[str] = []
    for hz in HAVZA_COUNTRY_MAP:
        for code in hz["codes"]:
            all_codes.append(code)
            code_to_havza[code] = hz

    wb_codes_param = ";".join(all_codes)

    # World Bank ülke meta verisi (ad, başkent, ISO2, bölge, gelir grubu, koordinat)
    wb_meta_by_code: dict[str, dict[str, Any]] = {}
    try:
        meta_url = f"https://api.worldbank.org/v2/country/{wb_codes_param}?format=json&per_page=100"
        meta_payload = _http_get_json(meta_url, timeout=20)
        if isinstance(meta_payload, list) and len(meta_payload) >= 2 and isinstance(meta_payload[1], list):
            for entry in meta_payload[1]:
                cid = entry.get("id")
                if cid:
                    wb_meta_by_code[cid] = entry
    except Exception as exc:
        print(f"  [UYARI] World Bank ülke meta hatası: {exc}")

    # World Bank toplu çağrıları (gösterge başına 1 istek)
    wb_data_by_code: dict[str, dict[str, dict[str, Any]]] = {c: {} for c in all_codes}
    wb_errors: list[str] = []

    def _fetch_wb_indicator(spec: tuple[str, str, str]) -> tuple[str, str, dict[str, dict[str, Any]], str | None]:
        ind_code, key, label = spec
        url = (
            f"https://api.worldbank.org/v2/country/{wb_codes_param}/indicator/{ind_code}"
            "?format=json&per_page=2500&date=2015:2025"
        )
        try:
            payload = _http_get_json(url, timeout=20)
            latest: dict[str, dict[str, Any]] = {}
            if isinstance(payload, list) and len(payload) >= 2 and isinstance(payload[1], list):
                for row in payload[1]:
                    iso3 = row.get("countryiso3code")
                    val = row.get("value")
                    yr_raw = row.get("date")
                    if not iso3 or val is None or not yr_raw:
                        continue
                    try:
                        yr = int(yr_raw)
                    except ValueError:
                        continue
                    prev = latest.get(iso3)
                    if prev is None or yr > prev["year"]:
                        latest[iso3] = {"value": round(float(val), 4), "year": yr, "indicator": ind_code}
            return key, label, latest, None
        except Exception as exc:
            return key, label, {}, f"{ind_code}: {exc}"

    with ThreadPoolExecutor(max_workers=5) as ex:
        for key, _label, latest, err in ex.map(_fetch_wb_indicator, WORLD_BANK_INDICATORS):
            if err:
                wb_errors.append(err)
                print(f"  [UYARI] World Bank {err}")
            for iso3, info in latest.items():
                if iso3 in wb_data_by_code:
                    wb_data_by_code[iso3][key] = info

    countries: list[dict[str, Any]] = []
    for code in all_codes:
        hz = code_to_havza[code]
        meta = wb_meta_by_code.get(code) or {}
        wb_ind = wb_data_by_code.get(code, {})
        area_val = (wb_ind.get("surface_area_km2") or {}).get("value")
        lat_raw = meta.get("latitude") or ""
        lng_raw = meta.get("longitude") or ""
        try:
            lat_f: float | None = float(lat_raw) if lat_raw != "" else None
        except ValueError:
            lat_f = None
        try:
            lng_f: float | None = float(lng_raw) if lng_raw != "" else None
        except ValueError:
            lng_f = None
        name_val = meta.get("name") or ("Kosovo" if code == "XKX" else code)
        countries.append(
            {
                "iso3": code,
                "iso2": meta.get("iso2Code", ""),
                "name_common": name_val,
                "name_official": name_val,
                "havza_id": hz["id"],
                "havza_ad": hz["ad"],
                "kanat": hz["kanat"],
                "kanat_adi": hz["kanat_adi"],
                "capital": meta.get("capitalCity", ""),
                "region": (meta.get("region") or {}).get("value", ""),
                "income_level": (meta.get("incomeLevel") or {}).get("value", ""),
                "area_km2": area_val,
                "rest_population": (wb_ind.get("population") or {}).get("value"),
                "lat": lat_f,
                "lng": lng_f,
                "indicators": wb_ind,
            }
        )

    summary = compute_havza_rollups(countries)
    payload = {
        "schema_version": "1.0.0",
        "generated_at": _now_iso(),
        "sources": [
            {"name": "World Bank Open Data API v2 (Country Meta & Indicators)", "url": "https://data.worldbank.org/", "license": "CC-BY-4.0"},
        ],
        "indicators_meta": [
            {"id": ind, "key": key, "label": label} for ind, key, label in WORLD_BANK_INDICATORS
        ],
        "country_count": len(countries),
        "warnings": wb_errors,
        "summary": summary,
        "countries": countries,
    }
    _write_json(DATA_DIR / "havza_ulke_verileri.json", payload)

    csv_rows: list[dict[str, Any]] = []
    for c in countries:
        ind = c["indicators"]
        row: dict[str, Any] = {
            "iso3": c["iso3"],
            "iso2": c["iso2"],
            "name_common": c["name_common"],
            "havza_id": c["havza_id"],
            "kanat": c["kanat"],
            "capital": c["capital"],
            "region": c["region"],
            "income_level": c["income_level"],
            "area_km2": c["area_km2"],
        }
        for _code, key, _label in WORLD_BANK_INDICATORS:
            entry = ind.get(key) or {}
            row[key] = entry.get("value")
            row[f"{key}_year"] = entry.get("year")
        csv_rows.append(row)

    csv_fields = ["iso3", "iso2", "name_common", "havza_id", "kanat", "capital", "region", "income_level", "area_km2"]
    for _code, key, _label in WORLD_BANK_INDICATORS:
        csv_fields.extend([key, f"{key}_year"])
    _write_csv(DATA_DIR / "havza_ulke_verileri.csv", csv_fields, csv_rows)

    tot = summary["kanatlar"]["toplam"]
    print(
        f"  -> {len(countries)} ülke kaydedildi | Toplam nüfus: {tot['toplam_nufus']:,} | "
        f"GSYH: ${tot['toplam_gsyh_usd']:,.0f} | Yüzölçümü: {tot['toplam_yuzolcumu_km2']:,.0f} km²"
    )
    return payload


def _fetch_single_thinker(spec: dict[str, str]) -> dict[str, Any]:
    tr_title = urllib.parse.quote(spec["tr"])
    en_title = urllib.parse.quote(spec["en"])
    tr_wiki: dict[str, Any] = {}
    en_wiki: dict[str, Any] = {}
    wikidata_id = ""
    ol_books: list[dict[str, Any]] = []
    errors: list[str] = []

    try:
        d_tr = _http_get_json(f"https://tr.wikipedia.org/api/rest_v1/page/summary/{tr_title}", timeout=15)
        tr_wiki = {
            "title": d_tr.get("title", ""),
            "description": _clean_text(d_tr.get("description", "")),
            "extract": _clean_text(d_tr.get("extract", ""), max_len=650),
            "url": (d_tr.get("content_urls") or {}).get("desktop", {}).get("page", ""),
            "thumbnail_url": (d_tr.get("thumbnail") or {}).get("source", ""),
            "wikibase_item": d_tr.get("wikibase_item", ""),
        }
        if tr_wiki["wikibase_item"]:
            wikidata_id = tr_wiki["wikibase_item"]
    except Exception as exc:
        errors.append(f"tr_wiki: {exc}")

    try:
        d_en = _http_get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{en_title}", timeout=15)
        en_wiki = {
            "title": d_en.get("title", ""),
            "description": _clean_text(d_en.get("description", "")),
            "extract": _clean_text(d_en.get("extract", ""), max_len=650),
            "url": (d_en.get("content_urls") or {}).get("desktop", {}).get("page", ""),
            "thumbnail_url": (d_en.get("thumbnail") or {}).get("source", ""),
            "wikibase_item": d_en.get("wikibase_item", ""),
        }
        if not wikidata_id and en_wiki["wikibase_item"]:
            wikidata_id = en_wiki["wikibase_item"]
    except Exception as exc:
        errors.append(f"en_wiki: {exc}")

    try:
        q = urllib.parse.quote(spec["ol"])
        ol_data = _http_get_json(f"https://openlibrary.org/search.json?q={q}&limit=8", timeout=15)
        for doc in (ol_data.get("docs") or [])[:8]:
            key = doc.get("key", "")
            ol_books.append(
                {
                    "title": _clean_text(doc.get("title", "")),
                    "authors": (doc.get("author_name") or [])[:4],
                    "first_publish_year": doc.get("first_publish_year"),
                    "edition_count": doc.get("edition_count") or 0,
                    "publishers": (doc.get("publisher") or [])[:3],
                    "languages": (doc.get("language") or [])[:4],
                    "url": f"https://openlibrary.org{key}" if key else "",
                }
            )
    except Exception as exc:
        errors.append(f"openlibrary: {exc}")

    return {
        "id": spec["id"],
        "ad": spec["ad"],
        "wikidata_id": wikidata_id,
        "tr_wiki": tr_wiki,
        "en_wiki": en_wiki,
        "wikidata": {},
        "openlibrary_count": len(ol_books),
        "openlibrary_books": ol_books,
        "warnings": errors,
    }


def _extract_wikidata_year(claims: dict[str, Any], prop: str) -> int | None:
    arr = claims.get(prop) or []
    for statement in arr:
        mainsnak = statement.get("mainsnak") or {}
        datavalue = mainsnak.get("datavalue") or {}
        val = datavalue.get("value") or {}
        time_str = val.get("time") if isinstance(val, dict) else ""
        if isinstance(time_str, str):
            m = re.match(r"([+-])(\d{4})-", time_str)
            if m:
                yr = int(m.group(2))
                return -yr if m.group(1) == "-" else yr
    return None


def fetch_thinker_profiles() -> dict[str, Any]:
    """24 mütefekkir için TR/EN Wikipedia, Wikidata ve Open Library profillerini çeker."""
    print("[2/5] 24 mütefekkir profili (Wikipedia TR/EN + Wikidata + Open Library) çekiliyor...")
    profiles_by_id: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures = [ex.submit(_fetch_single_thinker, spec) for spec in THINKER_SOURCES]
        for fut in as_completed(futures):
            prof = fut.result()
            profiles_by_id[prof["id"]] = prof

    # Toplu Wikidata doğrulaması
    qids = sorted({p["wikidata_id"] for p in profiles_by_id.values() if p.get("wikidata_id")})
    if qids:
        try:
            wd_url = (
                "https://www.wikidata.org/w/api.php?action=wbgetentities"
                f"&ids={'|'.join(qids)}&languages=tr|en&props=labels|descriptions|claims&format=json"
            )
            wd_data = _http_get_json(wd_url, timeout=20)
            entities = wd_data.get("entities") or {}
            for p in profiles_by_id.values():
                qid = p.get("wikidata_id")
                ent = entities.get(qid) if qid else None
                if isinstance(ent, dict):
                    labels = ent.get("labels") or {}
                    descs = ent.get("descriptions") or {}
                    claims = ent.get("claims") or {}
                    p["wikidata"] = {
                        "id": qid,
                        "url": f"https://www.wikidata.org/wiki/{qid}",
                        "label_tr": (labels.get("tr") or {}).get("value", ""),
                        "label_en": (labels.get("en") or {}).get("value", ""),
                        "description_tr": (descs.get("tr") or {}).get("value", ""),
                        "description_en": (descs.get("en") or {}).get("value", ""),
                        "birth_year": _extract_wikidata_year(claims, "P569"),
                        "death_year": _extract_wikidata_year(claims, "P570"),
                    }
        except Exception as exc:
            print(f"  [UYARI] Wikidata toplu doğrulama hatası: {exc}")

    ordered_profiles = [profiles_by_id[spec["id"]] for spec in THINKER_SOURCES]
    total_books = sum(p["openlibrary_count"] for p in ordered_profiles)
    verified_wd = sum(1 for p in ordered_profiles if p.get("wikidata_id"))
    payload = {
        "schema_version": "1.0.0",
        "generated_at": _now_iso(),
        "sources": [
            {"name": "Wikipedia REST API (TR/EN)", "url": "https://tr.wikipedia.org/api/rest_v1/", "license": "CC-BY-SA-4.0"},
            {"name": "Wikidata API", "url": "https://www.wikidata.org/", "license": "CC0-1.0"},
            {"name": "Open Library Search API", "url": "https://openlibrary.org/", "license": "CC0-1.0 / Open"},
        ],
        "thinker_count": len(ordered_profiles),
        "wikidata_verified_count": verified_wd,
        "total_openlibrary_books": total_books,
        "profiles": ordered_profiles,
    }
    _write_json(DATA_DIR / "mutefekkir_profilleri.json", payload)
    print(f"  -> {len(ordered_profiles)} profil | {verified_wd} Wikidata QID | {total_books} Open Library kitabı")
    return payload


def _fetch_openalex_query(spec: tuple[str, str, str]) -> tuple[list[dict[str, Any]], str | None]:
    query, module, theme = spec
    encoded = urllib.parse.quote(query)
    url = f"https://api.openalex.org/works?search={encoded}&sort=cited_by_count:desc&per-page=25"
    try:
        data = _http_get_json(url, timeout=20)
        results: list[dict[str, Any]] = []
        for w in data.get("results") or []:
            oid = (w.get("id") or "").rsplit("/", 1)[-1]
            if not oid:
                continue
            authors = []
            for a in (w.get("authorships") or [])[:6]:
                name = ((a.get("author") or {}).get("display_name") or "").strip()
                if name:
                    authors.append(name)
            ploc = w.get("primary_location") or {}
            src = ploc.get("source") or {}
            oa = w.get("open_access") or {}
            results.append(
                {
                    "openalex_id": oid,
                    "doi": w.get("doi") or "",
                    "title": _clean_text(w.get("display_name") or w.get("title") or ""),
                    "year": w.get("publication_year"),
                    "authors": authors,
                    "venue": _clean_text(src.get("display_name") or ""),
                    "cited_by_count": int(w.get("cited_by_count") or 0),
                    "is_oa": bool(oa.get("is_oa")),
                    "oa_url": oa.get("oa_url") or ploc.get("landing_page_url") or w.get("id") or "",
                    "module": module,
                    "theme": theme,
                    "themes": [theme],
                    "type": w.get("type") or "",
                }
            )
        return results, None
    except Exception as exc:
        return [], f"{theme} ({query}): {exc}"


def fetch_openalex_bibliography() -> dict[str, Any]:
    """OpenAlex API üzerinden 5 modül için yüksek atıflı akademik bibliyografya çeker."""
    print(f"[3/5] OpenAlex akademik bibliyografya ({len(OPENALEX_QUERIES)} sorgu) çekiliyor...")
    raw_works: list[dict[str, Any]] = []
    errors: list[str] = []
    for idx, spec in enumerate(OPENALEX_QUERIES):
        works, err = _fetch_openalex_query(spec)
        raw_works.extend(works)
        if err:
            errors.append(err)
            print(f"  [UYARI] OpenAlex {err}")
        if idx < len(OPENALEX_QUERIES) - 1:
            time.sleep(0.35)

    deduped = dedupe_openalex_works(raw_works)
    by_mod: dict[str, int] = {}
    for w in deduped:
        m = w.get("module") or "00"
        by_mod[m] = by_mod.get(m, 0) + 1

    payload = {
        "schema_version": "1.0.0",
        "generated_at": _now_iso(),
        "sources": [{"name": "OpenAlex Works API", "url": "https://openalex.org/", "license": "CC0-1.0"}],
        "query_count": len(OPENALEX_QUERIES),
        "raw_count": len(raw_works),
        "work_count": len(deduped),
        "oa_count": sum(1 for w in deduped if w.get("is_oa")),
        "module_counts": dict(sorted(by_mod.items())),
        "warnings": errors,
        "works": deduped,
    }
    _write_json(DATA_DIR / "akademik_bibliyografya.json", payload)
    _write_csv(
        DATA_DIR / "akademik_bibliyografya.csv",
        ["openalex_id", "doi", "title", "year", "authors", "venue", "cited_by_count", "is_oa", "oa_url", "module", "theme"],
        deduped,
    )
    print(f"  -> {len(deduped)} tekil OpenAlex yayını ({payload['oa_count']} açık erişim) | Modüller: {payload['module_counts']}")
    return payload


def _extract_hf_license(tags: list[str]) -> str:
    for t in tags:
        if isinstance(t, str) and t.startswith("license:"):
            return t.split(":", 1)[1]
    return ""


def fetch_huggingface_ecosystem() -> dict[str, Any]:
    """Hugging Face Hub API üzerinden Türkçe açık ağırlıklı modeller ve veri setlerini çeker."""
    print("[4/5] Hugging Face Türkçe AI ekosistemi (modeller & veri setleri) çekiliyor...")
    errors: list[str] = []

    model_urls = [
        "https://huggingface.co/api/models?search=turkish&sort=downloads&direction=-1&limit=100",
        "https://huggingface.co/api/models?filter=tr&sort=downloads&direction=-1&limit=100",
    ]
    dataset_urls = [
        "https://huggingface.co/api/datasets?search=turkish&sort=downloads&direction=-1&limit=100",
        "https://huggingface.co/api/datasets?filter=language:tr&sort=downloads&direction=-1&limit=100",
    ]

    models_map: dict[str, dict[str, Any]] = {}
    for url in model_urls:
        try:
            items = _http_get_json(url, timeout=20)
            if isinstance(items, list):
                for m in items:
                    mid = m.get("id") or m.get("modelId")
                    if not mid:
                        continue
                    tags = [t for t in (m.get("tags") or []) if isinstance(t, str)]
                    rec = {
                        "id": mid,
                        "kind": "model",
                        "author": mid.split("/", 1)[0] if "/" in mid else "",
                        "pipeline_tag": m.get("pipeline_tag") or "",
                        "downloads": int(m.get("downloads") or 0),
                        "likes": int(m.get("likes") or 0),
                        "license": _extract_hf_license(tags),
                        "tags": tags[:8],
                        "last_modified": (m.get("lastModified") or "")[:10],
                        "url": f"https://huggingface.co/{mid}",
                    }
                    prev = models_map.get(mid)
                    if prev is None or rec["downloads"] > prev["downloads"]:
                        models_map[mid] = rec
        except Exception as exc:
            errors.append(f"hf_models: {exc}")
            print(f"  [UYARI] HF model hatası: {exc}")

    datasets_map: dict[str, dict[str, Any]] = {}
    for url in dataset_urls:
        try:
            items = _http_get_json(url, timeout=20)
            if isinstance(items, list):
                for d in items:
                    did = d.get("id")
                    if not did:
                        continue
                    tags = [t for t in (d.get("tags") or []) if isinstance(t, str)]
                    rec = {
                        "id": did,
                        "kind": "dataset",
                        "author": did.split("/", 1)[0] if "/" in did else "",
                        "pipeline_tag": "",
                        "downloads": int(d.get("downloads") or 0),
                        "likes": int(d.get("likes") or 0),
                        "license": _extract_hf_license(tags),
                        "tags": tags[:8],
                        "last_modified": (d.get("lastModified") or "")[:10],
                        "url": f"https://huggingface.co/datasets/{did}",
                    }
                    prev = datasets_map.get(did)
                    if prev is None or rec["downloads"] > prev["downloads"]:
                        datasets_map[did] = rec
        except Exception as exc:
            errors.append(f"hf_datasets: {exc}")
            print(f"  [UYARI] HF dataset hatası: {exc}")

    models = sorted(models_map.values(), key=lambda x: (-x["downloads"], -x["likes"], x["id"]))[:120]
    datasets = sorted(datasets_map.values(), key=lambda x: (-x["downloads"], -x["likes"], x["id"]))[:100]

    payload = {
        "schema_version": "1.0.0",
        "generated_at": _now_iso(),
        "sources": [{"name": "Hugging Face Hub Public API", "url": "https://huggingface.co/api/", "license": "Per-repository"}],
        "model_count": len(models),
        "dataset_count": len(datasets),
        "total_count": len(models) + len(datasets),
        "warnings": errors,
        "models": models,
        "datasets": datasets,
    }
    _write_json(DATA_DIR / "turkce_ai_ekosistemi.json", payload)
    _write_csv(
        DATA_DIR / "turkce_ai_ekosistemi.csv",
        ["id", "kind", "author", "pipeline_tag", "downloads", "likes", "license", "tags", "last_modified", "url"],
        models + datasets,
    )
    print(f"  -> {len(models)} Türkçe model + {len(datasets)} Türkçe veri seti kaydedildi")
    return payload


def fetch_arxiv_papers() -> dict[str, Any]:
    """arXiv Atom API üzerinden 6 odak sorgu için güncel araştırmaları çeker."""
    print(f"[5/5] arXiv araştırmaları ({len(ARXIV_QUERIES)} sorgu) çekiliyor...")
    papers_by_id: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for idx, (query, layer, module) in enumerate(ARXIV_QUERIES):
        encoded = urllib.parse.quote(query)
        url = (
            f"https://export.arxiv.org/api/query?search_query={encoded}"
            "&start=0&max_results=30&sortBy=submittedDate&sortOrder=descending"
        )
        try:
            xml_bytes = _http_get(url, timeout=25, accept="application/atom+xml")
            parsed = parse_arxiv_atom_xml(xml_bytes.decode("utf-8", errors="replace"), layer, module)
            for p in parsed:
                aid = p["arxiv_id"]
                if aid and aid not in papers_by_id:
                    papers_by_id[aid] = p
        except Exception as exc:
            errors.append(f"{layer}: {exc}")
            print(f"  [UYARI] arXiv hatası ({layer}): {exc}")
        if idx < len(ARXIV_QUERIES) - 1:
            time.sleep(0.5)

    papers = sorted(papers_by_id.values(), key=lambda x: (x.get("published", ""), x.get("arxiv_id", "")), reverse=True)
    by_layer: dict[str, int] = {}
    for p in papers:
        ly = p.get("sovereign_layer") or "Diğer"
        by_layer[ly] = by_layer.get(ly, 0) + 1

    payload = {
        "schema_version": "1.0.0",
        "generated_at": _now_iso(),
        "sources": [{"name": "arXiv Atom API", "url": "https://arxiv.org/", "license": "arXiv / CC"}],
        "query_count": len(ARXIV_QUERIES),
        "paper_count": len(papers),
        "layer_counts": dict(sorted(by_layer.items())),
        "warnings": errors,
        "papers": papers,
    }
    _write_json(DATA_DIR / "arxiv_arastirmalar.json", payload)
    _write_csv(
        DATA_DIR / "arxiv_arastirmalar.csv",
        ["arxiv_id", "title", "authors", "published", "primary_category", "sovereign_layer", "module", "abs_url", "pdf_url"],
        papers,
    )
    print(f"  -> {len(papers)} tekil arXiv makalesi kaydedildi")
    return payload


def _count_file_records(path: Path) -> int:
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    if suffix == ".csv":
        with path.open("r", encoding="utf-8", newline="") as fh:
            return max(0, sum(1 for _ in csv.reader(fh)) - 1)
    if suffix == ".json":
        obj = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(obj, list):
            return len(obj)
        if isinstance(obj, dict):
            for key in ("countries", "profiles", "works", "papers", "items", "entries"):
                if isinstance(obj.get(key), list):
                    return len(obj[key])
            if isinstance(obj.get("models"), list) or isinstance(obj.get("datasets"), list):
                return len(obj.get("models") or []) + len(obj.get("datasets") or [])
    return 0


DATASET_REGISTRY: tuple[tuple[str, str, str], ...] = (
    ("havza_ulke_verileri.json", "World Bank API v2 (Country Meta & 11 Indicators)", "CC-BY-4.0"),
    ("havza_ulke_verileri.csv", "World Bank API v2 (Country Meta & 11 Indicators)", "CC-BY-4.0"),
    ("mutefekkir_profilleri.json", "Wikipedia TR/EN + Wikidata + Open Library", "CC-BY-SA-4.0 / CC0-1.0"),
    ("akademik_bibliyografya.json", "OpenAlex Works API", "CC0-1.0"),
    ("akademik_bibliyografya.csv", "OpenAlex Works API", "CC0-1.0"),
    ("turkce_ai_ekosistemi.json", "Hugging Face Hub Public API", "Per-repository"),
    ("turkce_ai_ekosistemi.csv", "Hugging Face Hub Public API", "Per-repository"),
    ("arxiv_arastirmalar.json", "arXiv Atom API", "arXiv / CC"),
    ("arxiv_arastirmalar.csv", "arXiv Atom API", "arXiv / CC"),
    ("kulliyat_llm_egitim_verisi.jsonl", "Anadolu Mefkuresi Külliyatı (Deterministik)", "MIT"),
    ("kulliyat_kavram_benchmark.json", "Anadolu Mefkuresi Külliyatı (Deterministik)", "MIT"),
)


def build_and_write_manifest(data_dir: Path = DATA_DIR) -> dict[str, Any]:
    """data/ altındaki tüm kayıtlı veri setleri için SHA-256 ve meta veri manifesti yazar."""
    files_meta: list[dict[str, Any]] = []
    total_bytes = 0
    for filename, source, license_name in DATASET_REGISTRY:
        fpath = data_dir / filename
        if not fpath.is_file():
            continue
        size = fpath.stat().st_size
        total_bytes += size
        files_meta.append(
            {
                "file": filename,
                "sha256": _sha256_file(fpath),
                "bytes": size,
                "records": _count_file_records(fpath),
                "source": source,
                "license": license_name,
                "format": fpath.suffix.lstrip(".").lower(),
            }
        )

    manifest = {
        "schema_version": "1.0.0",
        "generated_at": _now_iso(),
        "file_count": len(files_meta),
        "total_bytes": total_bytes,
        "total_records": sum(f["records"] for f in files_meta if f["format"] in ("json", "jsonl")),
        "files": files_meta,
    }
    _write_json(data_dir / "manifest.json", manifest)
    print(f"[MANIFEST] {len(files_meta)} dosya | {total_bytes:,} bayt | {manifest['total_records']:,} JSON/JSONL kaydı")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Anadolu Mefkuresi v6 Çok Kaynaklı Açık Veri Çekici")
    parser.add_argument(
        "--only",
        choices=("all", "havzalar", "thinkers", "openalex", "huggingface", "arxiv", "manifest"),
        default="all",
        help="Çalıştırılacak veri çekim adımı (varsayılan: all).",
    )
    args = parser.parse_args(argv)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    target = args.only

    if target in ("all", "havzalar"):
        fetch_havza_countries()
    if target in ("all", "thinkers"):
        fetch_thinker_profiles()
    if target in ("all", "openalex"):
        fetch_openalex_bibliography()
    if target in ("all", "huggingface"):
        fetch_huggingface_ecosystem()
    if target in ("all", "arxiv"):
        fetch_arxiv_papers()

    build_and_write_manifest(DATA_DIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
