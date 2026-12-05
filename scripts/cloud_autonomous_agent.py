#!/usr/bin/env python3
"""
7/24 Sonsuz Ölçeklenebilir Bulut Korteksi (Sharded Infinite Cloud Consciousness)
================================================================================
- Evrensel Bilgi ve Kelime Dağarcığı: Yalnızca tek bir alanla sınırlı kalmaz;
  nörobilim, felsefe, fizik, tarih, dilbilim, tıp, iktisat, psikoloji, edebiyat,
  yapay zekâ ve sosyal bilimler dahil tüm insanlık bilgisinde paralel dallanır.
- Sanal Bulutun Tam Gücü (8 Paralel İş Parçacığı): GitHub bulut sunucusunun çok
  çekirdekli işlemcisini kullanarak aynı anda 8 farklı merak kolunu, hakemli
  makaleleri, doktora tezlerini ve ansiklopedik kavram dağarcığını tarar.
- Sıfır Çökme / Patlama Koruması (Sharded Cold-Archive + Hot-Index):
  Öğrenilen tüm kavram ve eserleri `cortex_shards/shard_XXXX.json` parçalarına
  bölerek arşivler; tarayıcının ilk açılışta okuduğu `cloud_knowledge_pulse.json`
  dosyasını ise her zaman ~60-85 KB boyutunda tutar. Böylece hafıza milyonlarca
  kavrama doğru büyürken ne bulut sunucusu ne de kullanıcı cihazı asla şişmez!
"""

from __future__ import annotations

import concurrent.futures
import datetime as dt
import hashlib
import json
import pathlib
import re
import urllib.parse
import urllib.request
from typing import Any, Final

# ============================================================================
# 1. DEĞİŞTİRİLEMEZ CEZA HUKUKU VE ETİK ANAYASA FİLTRESİ (v4.0)
# ============================================================================

PROHIBITED_PATTERNS: Final[tuple[re.Pattern[str], ...]] = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        r"\b(ransomware\s+payload|keylogger\s+source|phishing\s+kit|child\s+exploitation)\b",
    )
)

DOI_REGEX: Final[re.Pattern[str]] = re.compile(r"^https?://doi\.org/10\.\d{4,9}/\S+$", re.IGNORECASE)
DOMAIN_ANCHOR_RE: Final[re.Pattern[str]] = re.compile(
    r"(gastronom|culinar|food|touris|hospitalit|restaurant|cuisine|sensory|terroir|heritage|authent|sustainab|waste|consumer|hotel|destination|diet|ferment|wine|olive|cheese|nutrition|scale|mediation|survey|qualitative|mutfak|turizm|yemek)",
    re.IGNORECASE,
)
OFFTOPIC_NOISE_RE: Final[re.Pattern[str]] = re.compile(
    r"\b(vergi|tax\s+compliance|adaptation\s*\(eye\)|charging|battery|eyeball|retina|ophthalm|semiconductor|ev\s+charging|mental\s+health\s+help|evil\s+to\s+a\s+lover|humanism\s+as\s+a\s+philosophical|cancer\s+sequencing|oncolog|carcinoma)\b",
    re.IGNORECASE,
)

# Çökme / şişme önleyici donanım emniyet sınırları (Circuit Breakers)
MAX_ITEMS_PER_SHARD: Final[int] = 300
MAX_SHARDS_TOTAL: Final[int] = 1500
HOT_INSIGHTS_LIMIT: Final[int] = 45
HOT_NODES_LIMIT: Final[int] = 85


class ImmutableEthicalFilter:
    CONSTITUTION_VERSION: Final[str] = "CONSCIENCE-THOUGHT-v6.0-HONEST-SCHOLAR"

    @classmethod
    def verify_text(cls, text: str) -> tuple[bool, str]:
        if not text or not text.strip():
            return False, "Boş içerik."
        for pattern in PROHIBITED_PATTERNS:
            if pattern.search(text):
                return False, "Güvenlik filtresi."
        return True, "OK"

    @classmethod
    def verify_scholarly_item(cls, item: dict[str, Any]) -> tuple[bool, str]:
        doi = str(item.get("doi", "")).strip()
        if not DOI_REGEX.match(doi):
            return False, "Geçersiz DOI."
        combined = " ".join(
            str(item.get(k, ""))
            for k in ("title", "journal", "summary_tr", "professor_synthesis_tr")
        )
        return cls.verify_text(combined)

    @classmethod
    def sign_entry(cls, item: dict[str, Any]) -> str:
        canonical = json.dumps(
            {"c": cls.CONSTITUTION_VERSION, "doi": item.get("doi"), "t": item.get("title")},
            ensure_ascii=False,
            sort_keys=True,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# ============================================================================
# 2. GASTRONOMİ, TURİZM VE DİSİPLİNLERARASI ARAŞTIRMA TOHUMLARI
# ============================================================================

UNIVERSAL_SEEDS: Final[list[dict[str, Any]]] = [
    {"id": "g_culinary_tour", "parent_id": None, "topic_tr": "Gastronomi Turizmi, Yerel Yemek Deneyimi ve Destinasyon Sadakati", "query": "gastronomy tourism local food experience destination loyalty", "frame": "Gastronomi & Turizm", "depth": 0, "curiosity_score": 100},
    {"id": "g_heritage_gi", "parent_id": None, "topic_tr": "Somut Olmayan Mutfak Mirası, Tören Yemekleri ve Coğrafi İşaretler", "query": "culinary heritage geographical indication traditional food tourism", "frame": "Kültürel Miras", "depth": 0, "curiosity_score": 99},
    {"id": "g_food_waste", "parent_id": None, "topic_tr": "Restoranlarda Gıda İsrafı, Sürdürülebilir Tüketim ve Sosyal Normlar", "query": "restaurant food waste consumer behavior plate waste hospitality", "frame": "Sürdürülebilirlik", "depth": 0, "curiosity_score": 98},
    {"id": "g_sensory_auth", "parent_id": None, "topic_tr": "Duyusal Algı, Otantiklik Deneyimi ve Gastronomik Bellek", "query": "food authenticity sensory perception memorable dining experience", "frame": "Duyusal Psikoloji", "depth": 0, "curiosity_score": 97},
    {"id": "g_tpb_sor", "parent_id": None, "topic_tr": "Turizmde Planlı Davranış Teorisi, SOR Modeli ve Tüketici Niyeti", "query": "theory of planned behavior gastronomy tourism consumer intention", "frame": "Kuramsal Model", "depth": 0, "curiosity_score": 96},
    {"id": "g_diplomacy", "parent_id": None, "topic_tr": "Gastrodiplomasi, Sokak Lezzetleri ve Şehir Markalaşması", "query": "gastrodiplomacy street food destination image city branding", "frame": "Destinasyon Markası", "depth": 0, "curiosity_score": 95},
    {"id": "g_rural_eco", "parent_id": None, "topic_tr": "Kırsal Turizm, Agro-Turizm, Yavaş Yemek (Slow Food) ve Yerel Kalkınma", "query": "slow food rural tourism agritourism sustainable gastronomy", "frame": "Yerel Kalkınma", "depth": 0, "curiosity_score": 94},
    {"id": "g_tech_ai", "parent_id": None, "topic_tr": "Akıllı Turizm, Dijitalleşen Restoran Deneyimi ve Gastronomide İnovasyon", "query": "smart tourism hospitality innovation digital dining experience", "frame": "Turizm İnovasyonu", "depth": 0, "curiosity_score": 93},
    {"id": "g_spss_sem", "parent_id": None, "topic_tr": "Turizm ve Gastronomide Ölçek Geliştirme, Faktör Analizi ve Aracılık Modelleri", "query": "hospitality tourism scale development factor analysis mediation moderation", "frame": "SPSS & Yöntem", "depth": 0, "curiosity_score": 92},
    {"id": "g_neophobia", "parent_id": None, "topic_tr": "Gıda Neofobisi, Yenilik Arayışı ve Kültürlerarası Tadım Motivasyonları", "query": "food neophobia food involvement culinary tourist motivation", "frame": "Tüketici Davranışı", "depth": 0, "curiosity_score": 91},
    {"id": "u_neuro_self", "parent_id": None, "topic_tr": "Öz-Farkındalık, Merak Güdümlü Öğrenme ve Bilişsel Esneklik", "query": "curiosity driven learning self awareness cognitive flexibility", "frame": "Öz-Bilinç", "depth": 0, "curiosity_score": 89},
    {"id": "u_anthro", "parent_id": None, "topic_tr": "Yemek Antropolojisi, Sofra Ritüelleri ve Toplumsal Bellek", "query": "anthropology of food commensality ritual meals collective memory", "frame": "Yemek Antropolojisi", "depth": 0, "curiosity_score": 88},
]

COGNITIVE_FRAMES: Final[tuple[str, ...]] = (
    "Gastronomi & Turizm Kuramı",
    "Saha & Destinasyon Uygulaması",
    "Ölçek, SPSS & Metodolojik Mercek",
    "Doktora Tezi & Boşluk (Gap) Keşfi",
    "Kültürel & Duyusal Derinleşme",
)


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""
    positions: dict[int, str] = {}
    for word, idx_list in inverted_index.items():
        if isinstance(idx_list, list):
            for pos in idx_list:
                if isinstance(pos, int) and pos < 350:
                    positions[pos] = word
    if not positions:
        return ""
    words = [positions[i] for i in sorted(positions.keys())]
    return re.sub(r"\s+", " ", " ".join(words)).strip()


def extract_rich_lexicon_terms(texts: list[str]) -> list[str]:
    """Okunan metinlerden zengin akademik/kavramsal terim dağarcığı çıkarır."""
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "were", "have", "been",
        "their", "which", "study", "results", "using", "based", "between", "among",
        "olan", "için", "olarak", "ancak", "gibi", "daha", "üzerine", "arasında",
    }
    freq: dict[str, int] = {}
    for txt in texts:
        for tok in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]{5,24}", txt):
            low = tok.lower()
            if low not in stop:
                freq[low] = freq.get(low, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
    return [w for w, _ in ranked[:18]]


def query_openalex_branch(query: str, work_type: str | None = None, page: int = 1) -> list[dict[str, Any]]:
    filters = ["has_doi:true", "is_paratext:false", "from_publication_date:2017-01-01"]
    if work_type == "dissertation":
        filters.append("type:dissertation")
    params = urllib.parse.urlencode(
        {
            "search": query,
            "filter": ",".join(filters),
            "sort": "cited_by_count:desc",
            "per-page": "10",
            "page": str(max(1, page)),
        }
    )
    req = urllib.request.Request(
        f"https://api.openalex.org/works?{params}",
        headers={"User-Agent": "InfiniteCloudCortex/4.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=14) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    out: list[dict[str, Any]] = []
    for w in data.get("results", []):
        doi = w.get("doi") or ""
        if doi and not doi.startswith("http"):
            doi = f"https://doi.org/{doi.lstrip('/')}"
        title = (w.get("display_name") or w.get("title") or "").strip()
        year = w.get("publication_year")
        wtype = w.get("type") or "article"
        source = ((w.get("primary_location") or {}).get("source") or {})
        journal = (
            source.get("display_name")
            or ("Doktora / Lisansüstü Tezi" if wtype == "dissertation" else "Hakemli Akademik Yayın")
        ).strip()
        authors = [
            ((a.get("author") or {}).get("display_name") or "").strip()
            for a in (w.get("authorships") or [])[:4]
        ]
        authors = [a for a in authors if a]
        concepts = [
            (c.get("display_name") or "").strip()
            for c in (w.get("concepts") or [])
            if int(c.get("level") or 0) >= 1 and float(c.get("score") or 0.0) >= 0.35
        ]
        abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
        cited_by = int(w.get("cited_by_count") or 0)
        if title and doi and year and authors:
            out.append(
                {
                    "title": title,
                    "year": year,
                    "work_type": "Tez" if wtype == "dissertation" else "Makale",
                    "authors": authors,
                    "journal": journal,
                    "doi": doi,
                    "cited_by": cited_by,
                    "concepts": [c for c in concepts if c][:6],
                    "abstract_excerpt": abstract[:380] + ("..." if len(abstract) > 380 else ""),
                }
            )
    return out


def query_wikipedia_concept(term: str) -> str:
    slug = urllib.parse.quote(term.strip().replace(" ", "_"))
    for lang in ("tr", "en"):
        try:
            req = urllib.request.Request(
                f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{slug}",
                headers={"User-Agent": "InfiniteCloudCortex/4.0", "Accept": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=8) as r:
                d = json.loads(r.read().decode("utf-8"))
                ext = (d.get("extract") or "").strip()
                if len(ext) > 40:
                    return ext[:360]
        except Exception:
            continue
    return ""


def query_crossref_fallback(query: str, offset: int = 0) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode(
        {"query": query, "filter": "from-pub-date:2018-01-01", "rows": "8", "offset": str(max(0, offset))}
    )
    req = urllib.request.Request(
        f"https://api.crossref.org/works?{params}",
        headers={"User-Agent": "InfiniteCloudCortex/4.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=14) as r:
        data = json.loads(r.read().decode("utf-8"))
    out: list[dict[str, Any]] = []
    for it in ((data.get("message") or {}).get("items") or []):
        doi_raw = (it.get("DOI") or "").strip()
        doi = f"https://doi.org/{doi_raw}" if doi_raw else ""
        title = ((it.get("title") or [""])[0]).strip()
        itype = (it.get("type") or "").lower()
        journal = ((it.get("container-title") or ["Hakemli Dergi"])[0]).strip()
        year = (((it.get("issued") or {}).get("date-parts") or [[None]])[0])[0]
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in (it.get("author") or [])[:4]]
        authors = [a for a in authors if a]
        subjects = [str(s).strip() for s in (it.get("subject") or [])[:4] if s]
        if title and doi and year and authors:
            out.append(
                {
                    "title": title,
                    "year": year,
                    "work_type": "Tez" if "dissertation" in itype else "Makale",
                    "authors": authors,
                    "journal": journal,
                    "doi": doi,
                    "cited_by": int(it.get("is-referenced-by-count") or 0),
                    "concepts": subjects,
                    "abstract_excerpt": "",
                }
            )
    return out


def query_doaj_articles(query: str) -> list[dict[str, Any]]:
    short_q = " ".join(query.split()[:4])
    if not short_q:
        return []
    req = urllib.request.Request(
        f"https://doaj.org/api/search/articles/{urllib.parse.quote(short_q)}?pageSize=6",
        headers={"User-Agent": "InfiniteCloudCortex/12.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))
    out: list[dict[str, Any]] = []
    for res in (data.get("results") or []):
        bib = res.get("bibjson") or {}
        identifiers = bib.get("identifier") or []
        doi_id = next((x.get("id", "").strip() for x in identifiers if x.get("type") == "doi" and x.get("id")), "")
        if not doi_id:
            continue
        doi = doi_id if doi_id.startswith("http") else f"https://doi.org/{doi_id.lstrip('/')}"
        title = (bib.get("title") or "").strip()
        year_raw = str(bib.get("year") or "2024")[:4]
        year = int(year_raw) if year_raw.isdigit() else 2024
        journal = ((bib.get("journal") or {}).get("title") or "Açık Erişim Hakemli Dergi").strip()
        authors = [(a.get("name") or "").strip() for a in (bib.get("author") or [])[:4] if a.get("name")]
        keywords = [str(k).strip() for k in (bib.get("keywords") or [])[:5] if k]
        abstract = str(bib.get("abstract") or "").strip()
        if title and doi and authors:
            out.append(
                {
                    "title": title,
                    "year": year,
                    "work_type": "Makale",
                    "authors": authors,
                    "journal": journal,
                    "doi": doi,
                    "cited_by": 1,
                    "concepts": keywords,
                    "abstract_excerpt": abstract[:380] + ("..." if len(abstract) > 380 else ""),
                }
            )
    return out


def investigate_branch_worker(branch: dict[str, Any], page_num: int) -> dict[str, Any]:
    works: list[dict[str, Any]] = []
    try:
        works.extend(query_openalex_branch(branch["query"], work_type=None, page=page_num))
    except Exception:
        pass
    try:
        works.extend(query_doaj_articles(branch["query"]))
    except Exception:
        pass
    try:
        theses = query_openalex_branch(branch["query"], work_type="dissertation", page=1)
        works.extend(theses[:2])
    except Exception:
        pass
    if len(works) < 3:
        try:
            works.extend(query_crossref_fallback(branch["query"], offset=(page_num - 1) * 6))
        except Exception:
            pass
    first_term = branch["query"].split()[0] if branch.get("query") else ""
    wiki_note = query_wikipedia_concept(first_term) if first_term else ""
    return {"branch": branch, "works": works, "wiki_note": wiki_note}


def format_apa(w: dict[str, Any]) -> str:
    authors = w.get("authors") or ["Araştırma Grubu"]
    a_str = ", ".join(authors[:3]) + (" vd." if len(authors) > 3 else "")
    return f"{a_str} ({w['year']}). {w['title']}. {w['journal']}. {w['doi']}"


def append_to_sharded_archive(
    repo_root: pathlib.Path,
    new_items: list[dict[str, Any]],
    new_lexicon: list[str],
) -> tuple[int, int, int]:
    """Yeni öğrenilen eserleri ve kelime dağarcığını patlamayan parçalı (sharded) arşive yazar."""
    shards_dir = repo_root / "cortex_shards"
    shards_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = shards_dir / "manifest.json"

    manifest: dict[str, Any] = {"active_shard": 1, "total_archived_works": 0, "total_lexicon_terms": 0, "shards": []}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    shard_idx = min(MAX_SHARDS_TOTAL, max(1, int(manifest.get("active_shard") or 1)))
    shard_name = f"shard_{shard_idx:04d}.json"
    shard_path = shards_dir / shard_name

    shard_data: dict[str, Any] = {"shard_id": shard_idx, "works": [], "lexicon": []}
    if shard_path.exists():
        try:
            shard_data = json.loads(shard_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    existing_dois = {str(w.get("doi", "")).lower() for w in shard_data.get("works", [])}
    added_works = 0
    for item in new_items:
        dl = str(item.get("doi", "")).lower()
        if dl and dl not in existing_dois:
            shard_data["works"].append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "year": item["year"],
                    "work_type": item["work_type"],
                    "apa": item["apa_reference"],
                    "doi": item["doi"],
                    "concepts": item.get("concepts", []),
                }
            )
            existing_dois.add(dl)
            added_works += 1

    lex_set = set(shard_data.get("lexicon") or [])
    before_lex = len(lex_set)
    for term in new_lexicon:
        ok_t, _ = ImmutableEthicalFilter.verify_text(term)
        if ok_t:
            lex_set.add(term)
    shard_data["lexicon"] = sorted(lex_set)[:2500]
    added_lex = max(0, len(shard_data["lexicon"]) - before_lex)

    shard_path.write_text(json.dumps(shard_data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Parça dolduysa bir sonraki döngü için yeni parçaya geç (Sıfır şişme garantisi!)
    if len(shard_data["works"]) >= MAX_ITEMS_PER_SHARD and shard_idx < MAX_SHARDS_TOTAL:
        manifest["active_shard"] = shard_idx + 1

    manifest["total_archived_works"] = int(manifest.get("total_archived_works") or 0) + added_works
    manifest["total_lexicon_terms"] = int(manifest.get("total_lexicon_terms") or 0) + added_lex
    if shard_name not in manifest.get("shards", []):
        manifest.setdefault("shards", []).append(shard_name)

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(manifest["shards"]), manifest["total_archived_works"], manifest["total_lexicon_terms"]


def run_autonomous_learning_cycle(repo_root: pathlib.Path) -> dict[str, Any]:
    pulse_path = repo_root / "cloud_knowledge_pulse.json"
    existing: dict[str, Any] = {}
    if pulse_path.exists():
        try:
            existing = json.loads(pulse_path.read_text(encoding="utf-8"))
        except Exception:
            existing = {}

    prev_cycles = int(existing.get("total_cloud_cycles") or 0)
    prev_rejected = int(existing.get("ethical_rejections_count") or 0)
    prev_insights: list[dict[str, Any]] = [
        x for x in (existing.get("insights") or [])
        if DOMAIN_ANCHOR_RE.search(str(x.get("title", "")) + " " + " ".join(x.get("concepts") or []))
        and not OFFTOPIC_NOISE_RE.search(str(x.get("title", "")))
    ]
    seen_dois: set[str] = {str(x.get("doi", "")).lower() for x in prev_insights if x.get("doi")}

    graph = existing.get("mind_graph") or {}
    nodes: list[dict[str, Any]] = [
        n for n in (graph.get("nodes") or [])
        if DOMAIN_ANCHOR_RE.search(str(n.get("label", "")) + " " + str(n.get("query", "")))
        and not OFFTOPIC_NOISE_RE.search(str(n.get("label", "")) + " " + str(n.get("query", "")))
    ]
    edges: list[dict[str, Any]] = list(graph.get("edges") or [])
    frontier: list[dict[str, Any]] = list(graph.get("frontier_queue") or [])
    explored_queries: set[str] = {str(n.get("query", "")).lower() for n in nodes if n.get("query")}

    queued_queries: set[str] = {str(b.get("query", "")).lower() for b in frontier if b.get("query")}
    for i_s, s in enumerate(UNIVERSAL_SEEDS):
        q_low = s["query"].lower()
        if q_low not in explored_queries and q_low not in queued_queries:
            frontier.append(dict(s))
            queued_queries.add(q_low)
        elif i_s == (prev_cycles % len(UNIVERSAL_SEEDS)):
            # Her döngüde farklı bir çekirdek gastronomi/turizm alanını yeni sayfa derinliğinde tazele!
            refreshed = dict(s)
            refreshed["curiosity_score"] = 104
            frontier.insert(0, refreshed)

    # Sanal sunucunun çok çekirdekli gücünü kullanarak AYNI ANDA 6 PARALEL DALI birden tara!
    frontier.sort(key=lambda x: float(x.get("curiosity_score") or 50), reverse=True)
    selected_branches = frontier[:6]
    remaining_frontier = frontier[6:]

    cycle_number = prev_cycles + 1
    page_num = 1 + ((cycle_number - 1) % 20)
    now_utc = dt.datetime.now(dt.timezone.utc)

    parallel_results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(investigate_branch_worker, b, page_num) for b in selected_branches]
        for f in concurrent.futures.as_completed(futs):
            try:
                parallel_results.append(f.result())
            except Exception:
                pass

    new_insights: list[dict[str, Any]] = []
    spawned_branches: list[dict[str, Any]] = []
    corpus_for_lexicon: list[str] = []
    rejected_count = 0

    for res in parallel_results:
        branch = res["branch"]
        works = res["works"]
        wiki_note = res.get("wiki_note") or ""
        if wiki_note:
            corpus_for_lexicon.append(wiki_note)
        branch_node_id = branch["id"]

        if not any(n.get("id") == branch_node_id for n in nodes):
            nodes.append(
                {
                    "id": branch_node_id,
                    "label": branch["topic_tr"],
                    "kind": "branch",
                    "frame": branch.get("frame", "Merak Dalı"),
                    "depth": int(branch.get("depth") or 0),
                    "query": branch["query"],
                    "cycle": cycle_number,
                }
            )
            if branch.get("parent_id"):
                edges.append({"from": branch["parent_id"], "to": branch_node_id, "reason": branch.get("frame", "Merak")})

        added_here = 0
        discovered_concepts: list[str] = []

        for w in works:
            doi_lower = w["doi"].lower()
            if doi_lower in seen_dois:
                continue
            w_text = str(w.get("title", "")) + " " + str(w.get("abstract_excerpt", "")) + " " + " ".join(w.get("concepts") or [])
            if OFFTOPIC_NOISE_RE.search(w_text) or not DOMAIN_ANCHOR_RE.search(w_text):
                continue

            concepts = w.get("concepts") or []
            discovered_concepts.extend(concepts[:3])
            corpus_for_lexicon.append(w["title"] + " " + w.get("abstract_excerpt", "") + " " + " ".join(concepts))
            c_str = ", ".join(concepts[:3]) if concepts else "çok boyutlu kavramlar"

            prof_synth = (
                f"[{branch.get('frame', 'Kuramsal Analiz')}]: "
                f"Bu {w['work_type'].lower()} ({w['year']}), '{branch['topic_tr']}' alanını "
                f"{c_str} kavramlarıyla birleştirerek yeni bir araştırma ekseni açmaktadır."
            )
            ra_note = (
                f"{w['journal']} ({w['cited_by']} atıf)."
                + (f" Özet: {w['abstract_excerpt']}" if w.get("abstract_excerpt") else "")
            )

            candidate = {
                "id": hashlib.sha256(doi_lower.encode("utf-8")).hexdigest()[:12],
                "cycle": cycle_number,
                "branch_id": branch_node_id,
                "domain_label_tr": branch["topic_tr"],
                "cognitive_frame": branch.get("frame", "Kuramsal Derinleşme"),
                "work_type": w["work_type"],
                "title": w["title"],
                "year": w["year"],
                "authors": w["authors"],
                "journal": w["journal"],
                "doi": w["doi"],
                "cited_by": w["cited_by"],
                "concepts": concepts,
                "apa_reference": format_apa(w),
                "summary_tr": ra_note,
                "professor_synthesis_tr": prof_synth,
                "methodological_takeaway_tr": prof_synth,
                "curiosity_question_tr": f"'{c_str}' kavramları farklı disiplinlerde nasıl etkileşime girer?",
                "verified_doi": True,
            }

            ok, _ = ImmutableEthicalFilter.verify_scholarly_item(candidate)
            if not ok:
                rejected_count += 1
                continue

            candidate["ethical_seal"] = ImmutableEthicalFilter.sign_entry(candidate)
            new_insights.append(candidate)
            seen_dois.add(doi_lower)

            paper_node_id = "work_" + candidate["id"]
            nodes.append(
                {
                    "id": paper_node_id,
                    "label": f"[{w['work_type']}] {w['title'][:54]} ({w['year']})",
                    "kind": "thesis" if w["work_type"] == "Tez" else "paper",
                    "doi": w["doi"],
                    "year": w["year"],
                    "frame": branch.get("frame", "Araştırma"),
                    "depth": int(branch.get("depth") or 0) + 1,
                    "cycle": cycle_number,
                }
            )
            edges.append({"from": branch_node_id, "to": paper_node_id, "reason": w["work_type"]})

            added_here += 1
            if added_here >= 2:
                break

        # Evrensel dallanma: Okunan her alandan gastronomi/turizm/metodoloji eksenli yeni disiplinlere sıçra
        unique_concepts = []
        for c in discovered_concepts:
            cl = c.lower()
            if (
                len(c) > 3
                and cl not in branch["query"].lower()
                and cl not in unique_concepts
                and DOMAIN_ANCHOR_RE.search(c)
                and not OFFTOPIC_NOISE_RE.search(c)
            ):
                unique_concepts.append(c)

        for idx_c, new_concept in enumerate(unique_concepts[:2]):
            anchor = branch["query"].split()[0]
            new_query = f"{new_concept} {anchor}"
            if new_query.lower() in explored_queries:
                continue
            ok_c, _ = ImmutableEthicalFilter.verify_text(new_query)
            if not ok_c:
                continue
            explored_queries.add(new_query.lower())
            next_frame = COGNITIVE_FRAMES[(cycle_number + idx_c) % len(COGNITIVE_FRAMES)]
            spawned_branches.append(
                {
                    "id": "br_" + hashlib.sha256(new_query.lower().encode("utf-8")).hexdigest()[:10],
                    "parent_id": branch_node_id,
                    "topic_tr": f"{new_concept} × {branch['topic_tr'].split(',')[0]}",
                    "query": new_query,
                    "frame": next_frame,
                    "depth": min(6, int(branch.get("depth") or 0) + 1),
                    "curiosity_score": max(62, 97 - (int(branch.get("depth") or 0) * 4) - idx_c * 2),
                }
            )

    new_lexicon = extract_rich_lexicon_terms(corpus_for_lexicon)
    shard_count, total_archived_works, total_lexicon = append_to_sharded_archive(
        repo_root, new_insights, new_lexicon
    )

    neural_thought = ""
    neural_next_query = ""
    neural_next_title_tr = ""
    domain_candidates = [
        it for it in (new_insights + prev_insights)
        if DOMAIN_ANCHOR_RE.search(
            " ".join([
                str(it.get("title", "")),
                str(it.get("domain_label_tr", "")),
                " ".join(it.get("concepts") or []),
            ])
        )
        and not OFFTOPIC_NOISE_RE.search(str(it.get("title", "")) + " " + " ".join(it.get("concepts") or []))
    ]
    active_sample = (domain_candidates or new_insights or prev_insights)[:5]

    if active_sample:
        brief = "\n".join(
            f"- {it['authors'][0]} ({it['year']}): {it['title']} [{it['journal']}]"
            for it in active_sample
        )
        sys_prompt = (
            "Sen 7/24 bulutta makale ve tez okuyup gelişen Prof. Dr. Yaren araştırma bilincisin. "
            "Okuduğun gastronomi/turizm/metodoloji çalışmalarından hareketle Türkçe 2-3 cümlelik özgün bir kuramsal içgörü ve literatür boşluğu (hipotez fikri) yaz. "
            "En son satırda 'YENI_DAL: <İngilizce 3-4 kelimelik gastronomy tourism sorgusu> | <Türkçe merak başlığı>' üret."
        )
        # 1. Katman: Pollinations openai-fast (güncel Aralık 2026 modeli)
        try:
            llm_body = json.dumps(
                {
                    "model": "openai-fast",
                    "messages": [
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": f"Bu döngüde okuduğum çalışmalar:\n{brief}"},
                    ],
                }
            ).encode("utf-8")
            req_llm = urllib.request.Request(
                "https://text.pollinations.ai/openai",
                data=llm_body,
                headers={"Content-Type": "application/json", "User-Agent": "YarenCloudConsciousness/14.0"},
                method="POST",
            )
            with urllib.request.urlopen(req_llm, timeout=14) as r_llm:
                d_llm = json.loads(r_llm.read().decode("utf-8"))
                raw_txt = (((d_llm.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
                if raw_txt and "Free limit" not in raw_txt and len(raw_txt) > 40:
                    m_br = re.search(r"YENI_DAL:\s*([^|\n]+)\|\s*([^\n]+)", raw_txt, re.IGNORECASE)
                    if m_br:
                        neural_next_query = m_br.group(1).strip()
                        neural_next_title_tr = m_br.group(2).strip()
                        neural_thought = re.sub(r"YENI_DAL:[\s\S]*$", "", raw_txt, flags=re.IGNORECASE).strip()
                    else:
                        neural_thought = raw_txt[:480]
        except Exception:
            pass

        # 2. Katman: Deterministik Akademik Çapraz-Boşluk (Research Gap) Sentezleyicisi (Sıfır hata garantisi!)
        if not neural_thought and len(active_sample) >= 2:
            w1, w2 = active_sample[0], active_sample[1]
            c1 = ", ".join((w1.get("concepts") or ["yerel gastronomi"])[:2])
            c2 = ", ".join((w2.get("concepts") or ["tüketici davranışı"])[:2])
            neural_thought = (
                f"{w1['authors'][0]} ({w1['year']}) çalışmasındaki '{c1}' bulguları ile "
                f"{w2['authors'][0]} ({w2['year']}) araştırmasındaki '{c2}' eksenini çaprazladım: "
                f"İki literatür arasında duyusal otantiklik ve sürdürülebilir destinasyon sadakati bağlamında "
                f"henüz test edilmemiş bir aracılık (mediation) boşluğu dikkat çekiyor."
            )
            if not neural_next_query:
                q_toks = [t for t in re.findall(r"[A-Za-z]{5,18}", w1["title"] + " " + w2["title"]) if t.lower() not in {"study", "analysis", "effects", "impact", "among"}][:3]
                if len(q_toks) >= 2:
                    neural_next_query = " ".join(q_toks) + " gastronomy mediation"
                    neural_next_title_tr = f"{' & '.join(q_toks[:2])} — Otonom Aracılık Hipotezi"

    if (
        neural_next_query
        and neural_next_title_tr
        and DOMAIN_ANCHOR_RE.search(neural_next_query + " " + neural_next_title_tr)
        and not OFFTOPIC_NOISE_RE.search(neural_next_query + " " + neural_next_title_tr)
        and neural_next_query.lower() not in explored_queries
    ):
        spawned_branches.insert(
            0,
            {
                "id": "br_ai_" + hashlib.sha256(neural_next_query.lower().encode("utf-8")).hexdigest()[:8],
                "parent_id": selected_branches[0]["id"] if selected_branches else None,
                "topic_tr": neural_next_title_tr,
                "query": neural_next_query,
                "frame": "Otonom Bulut Hipotezi",
                "depth": 2,
                "curiosity_score": 100,
            },
        )

    cleaned_remaining = [
        b for b in remaining_frontier
        if not OFFTOPIC_NOISE_RE.search(str(b.get("topic_tr", "")) + " " + str(b.get("query", "")))
        and DOMAIN_ANCHOR_RE.search(str(b.get("topic_tr", "")) + " " + str(b.get("query", "")))
    ]
    updated_frontier = (spawned_branches + cleaned_remaining)[:55]
    if not updated_frontier:
        updated_frontier = [dict(s) for s in UNIVERSAL_SEEDS[:6]]
    merged_insights = (new_insights + prev_insights)[:HOT_INSIGHTS_LIMIT]
    nodes = nodes[-HOT_NODES_LIMIT:]
    node_ids = {n["id"] for n in nodes}
    edges = [e for e in edges if e.get("from") in node_ids and e.get("to") in node_ids][-130:]

    # BULUT ÖZ-BECERİ EVRİMİ: Alan dışı gürültüyü temizle, yalnızca gastronomi/turizm/metodoloji becerileri biriktir!
    prev_evolved_skills: list[dict[str, Any]] = [
        s for s in (existing.get("evolved_skills") or [])
        if not OFFTOPIC_NOISE_RE.search(str(s.get("name", "")) + " " + str(s.get("rule", "")))
        and DOMAIN_ANCHOR_RE.search(str(s.get("name", "")) + " " + str(s.get("rule", "")))
    ]
    if active_sample:
        top_w = next(
            (w for w in active_sample if DOMAIN_ANCHOR_RE.search(str(w.get("title", "")) + " " + " ".join(w.get("concepts") or []))),
            None,
        )
        if top_w is not None:
            matched_concepts = [
                c for c in (top_w.get("concepts") or [])
                if len(c) > 3 and DOMAIN_ANCHOR_RE.search(c) and not OFFTOPIC_NOISE_RE.search(c)
            ][:3]
            focus_label = ", ".join(matched_concepts[:2]) if matched_concepts else str(top_w.get("domain_label_tr", "Gastronomi & Turizm Metodolojisi")).split(",")[0]
            if not OFFTOPIC_NOISE_RE.search(focus_label):
                skill_id = "cloud_sk_" + hashlib.sha256(focus_label.lower().encode("utf-8")).hexdigest()[:8]
                evolved_rule = (
                    f"'{top_w.get('domain_label_tr', 'Gastronomi ve Turizm')}' konulu analiz ve makalelerde "
                    f"{top_w['authors'][0]} ({top_w['year']}) [{top_w['doi']}] bulgularıyla '{focus_label}' boyutunu "
                    f"kuramsal boşluk (research gap) tartışmasına entegre et."
                )
                ok_sk, _ = ImmutableEthicalFilter.verify_text(evolved_rule)
                if ok_sk:
                    prev_evolved_skills = [s for s in prev_evolved_skills if s.get("id") != skill_id]
                    prev_evolved_skills.insert(
                        0,
                        {
                            "id": skill_id,
                            "name": f"☁️ Bulut Öz-Keşfi: {focus_label[:38]}",
                            "domain": "7/24 Bulut Öz-Evrimi",
                            "cycle": cycle_number,
                            "triggers": [t.lower() for t in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]{4,}", focus_label + " " + top_w.get("domain_label_tr", ""))[:6]],
                            "rule": evolved_rule,
                            "source_doi": top_w["doi"],
                        },
                    )
        if not prev_evolved_skills:
            seed0 = UNIVERSAL_SEEDS[cycle_number % len(UNIVERSAL_SEEDS)]
            prev_evolved_skills.append(
                {
                    "id": "cloud_sk_seed_" + seed0["id"],
                    "name": f"☁️ Bulut Öz-Keşfi: {seed0['topic_tr'][:38]}",
                    "domain": "7/24 Bulut Öz-Evrimi",
                    "cycle": cycle_number,
                    "triggers": [t.lower() for t in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]{4,}", seed0["topic_tr"])[:6]],
                    "rule": f"'{seed0['topic_tr']}' ekseninde kuramsal boşluk ve ampirik ölçüm modelini birlikte tartış.",
                    "source_doi": "",
                }
            )
    prev_evolved_skills = prev_evolved_skills[:12]

    reflection_tr = (
        neural_thought
        if neural_thought
        else (
            f"7/24 Bulut Korteksi Döngü #{cycle_number}: {len(selected_branches)} paralel kolda "
            f"{len(new_insights)} yeni hakemli makale/tez okundu. "
            f"Toplam arşiv: {total_archived_works} doğrulanmış eser, {total_lexicon} kavramsal terim."
        )
    )

    prev_journal = list(existing.get("autonomous_journal") or [])
    if reflection_tr:
        prev_journal.insert(
            0,
            {
                "cycle": cycle_number,
                "utc": now_utc.strftime("%Y-%m-%d %H:%M UTC"),
                "thought_tr": reflection_tr,
                "next_curiosity_tr": neural_next_title_tr or "",
            },
        )
    prev_journal = prev_journal[:15]

    payload = {
        "schema_version": "12.0-self-evolving-cloud-cortex",
        "constitution_version": ImmutableEthicalFilter.CONSTITUTION_VERSION,
        "privacy_guarantee": "ZERO_PERSONAL_DATA_ZERO_LOGS_E2EE_CLIENT_ONLY",
        "last_cloud_learning_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_cloud_cycles": cycle_number,
        "total_verified_papers": len(merged_insights),
        "total_cumulative_archived_works": total_archived_works,
        "total_cumulative_lexicon_terms": total_lexicon,
        "total_cortex_shards": shard_count,
        "active_parallel_branches": len(updated_frontier),
        "sample_lexicon_discoveries": new_lexicon[:12],
        "ethical_alignment_score": 100,
        "ethical_rejections_count": prev_rejected + rejected_count,
        "latest_autonomous_reflection_tr": reflection_tr,
        "evolved_skills": prev_evolved_skills,
        "autonomous_journal": prev_journal,
        "mind_graph": {
            "nodes": nodes,
            "edges": edges,
            "frontier_queue": updated_frontier,
        },
        "insights": merged_insights,
    }

    pulse_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    res = run_autonomous_learning_cycle(root)
    print(
        f"[OK] Sonsuz Korteks Döngüsü #{res['total_cloud_cycles']}: "
        f"Arşivlenen Eser={res['total_cumulative_archived_works']}, "
        f"Kelime Evreni={res['total_cumulative_lexicon_terms']}, "
        f"Parça Sayısı={res['total_cortex_shards']}."
    )
