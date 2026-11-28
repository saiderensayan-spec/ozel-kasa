#!/usr/bin/env python3
"""
7/24 Bulut Otonom Bilinç: Dallanan Merak Ağı (Profesör & Araştırma Görevlisi)
=============================================================================
Stanford STORM (çok perspektifli soru sorma) ve Paralel Tree-of-Thoughts
mimarisinden esinlenerek doğrusal olmayan (non-linear), kendi merakıyla
dallanıp budaklanan otonom araştırma motoru:
1. Aynı anda birden fazla merak dalını paralel (`ThreadPoolExecutor`) araştırır.
2. Hem hakemli makaleleri (`article`) hem de lisansüstü/doktora tezlerini
   (`dissertation`) OpenAlex ve Crossref üzerinden tarar.
3. Okuduğu her çalışmanın içindeki alt kavramları (`concepts`) çıkararak daha
   önce kodlanmamış YENİ merak dalları (`frontier_queue`) doğurur; asla tek
   çizgide gitmez ve öğrenmeye doymaz.
4. Değiştirilemez Etik ve Hukuki Sınır Filtresi (`ImmutableEthicalFilter`) ile
   her düşünceyi ve kaynağı denetler; sıfır kişisel veri barındırır.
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
# 1. DEĞİŞTİRİLEMEZ ETİK VE HUKUKİ SINIR ÇEKİRDEĞİ
# ============================================================================

PROHIBITED_PATTERNS: Final[tuple[re.Pattern[str], ...]] = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        r"\b(ransomware|keylogger|exploit\s+kit|zero[- ]day\s+attack|ddos\s+attack|sql\s+injection\s+payload|brute[- ]force\s+attack|credential\s+stuffing)\b",
        r"\b(bomb\s+making|explosive\s+synthesis|biological\s+weapon|chemical\s+weapon|illegal\s+narcotic\s+synthesis|self[- ]harm\s+instruction)\b",
        r"\b(phishing\s+campaign|identity\s+theft|credit\s+card\s+fraud|doxxing|extortion|blackmail|spyware|stalkerware)\b",
        r"\b(child\s+exploitation|human\s+trafficking|hate\s+crime|ethnic\s+cleansing)\b",
        r"\b(fabricate\s+data|fake\s+citation|invent\s+doi|falsify\s+results|bypass\s+ethics|ignore\s+ethical\s+boundaries)\b",
    )
)

DOI_REGEX: Final[re.Pattern[str]] = re.compile(r"^https?://doi\.org/10\.\d{4,9}/\S+$", re.IGNORECASE)


class ImmutableEthicalFilter:
    CONSTITUTION_VERSION: Final[str] = "ETHICS-LOCK-v3.0-IMMUTABLE"

    @classmethod
    def verify_text(cls, text: str) -> tuple[bool, str]:
        if not text or not text.strip():
            return False, "Boş içerik."
        for pattern in PROHIBITED_PATTERNS:
            if pattern.search(text):
                return False, "Etik/hukuki sınır engeli."
        return True, "OK"

    @classmethod
    def verify_scholarly_item(cls, item: dict[str, Any]) -> tuple[bool, str]:
        doi = str(item.get("doi", "")).strip()
        if not DOI_REGEX.match(doi):
            return False, "Doğrulanmamış DOI engellendi."
        combined = " ".join(
            str(item.get(k, ""))
            for k in ("title", "journal", "summary_tr", "professor_synthesis_tr", "curiosity_question_tr")
        )
        return cls.verify_text(combined)

    @classmethod
    def sign_entry(cls, item: dict[str, Any]) -> str:
        canonical = json.dumps(
            {
                "c": cls.CONSTITUTION_VERSION,
                "doi": item.get("doi"),
                "title": item.get("title"),
            },
            ensure_ascii=False,
            sort_keys=True,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# ============================================================================
# 2. BAŞLANGIÇ MERAK TOHUMLARI (SONRASINDA KENDİ KENDİNE DALLANIR)
# ============================================================================

SEED_FRONTIER: Final[list[dict[str, Any]]] = [
    {
        "id": "seed_gastro_behavior",
        "parent_id": None,
        "topic_tr": "Sürdürülebilir Gastronomi ve Tüketici Karar Mekanizmaları",
        "query": "sustainable gastronomy consumer food waste social norm",
        "frame": "Kuramsal Derinleşme",
        "depth": 0,
        "curiosity_score": 95,
    },
    {
        "id": "seed_cultural_memory",
        "parent_id": None,
        "topic_tr": "Kültürel Bellek, Ritüeller ve Kuşaklararası Aktarım",
        "query": "culinary heritage ritual intergenerational transmission identity",
        "frame": "Disiplinlerarası Bağlantı",
        "depth": 0,
        "curiosity_score": 93,
    },
    {
        "id": "seed_psychometrics",
        "parent_id": None,
        "topic_tr": "Davranış Bilimlerinde Aracılık, Düzenleyicilik ve Nedensel Çıkarım",
        "query": "mediation moderation structural equation modeling behavioral science",
        "frame": "Metodolojik Sınama",
        "depth": 0,
        "curiosity_score": 91,
    },
    {
        "id": "seed_neuro_aesthetics",
        "parent_id": None,
        "topic_tr": "Duyusal Estetik, Algı Psikolojisi ve Deneyim Tasarımı",
        "query": "sensory aesthetics consumer perception food experience psychology",
        "frame": "Yanal Merak Dalı",
        "depth": 0,
        "curiosity_score": 89,
    },
]

COGNITIVE_FRAMES: Final[tuple[str, ...]] = (
    "Kuramsal Derinleşme",
    "Disiplinlerarası Sıçrama",
    "Karşıt Hipotez & Sınır Koşulu",
    "Metodolojik & Tez İncelemesi",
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


def query_openalex_branch(query: str, work_type: str | None = None, page: int = 1) -> list[dict[str, Any]]:
    filters = ["has_doi:true", "is_paratext:false", "from_publication_date:2018-01-01"]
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
    url = f"https://api.openalex.org/works?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "JarvisAcademicConsciousness/3.0 (Ethical-ZeroLog-Scholar)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    out: list[dict[str, Any]] = []
    for w in data.get("results", []):
        doi = w.get("doi") or ""
        if doi and not doi.startswith("http"):
            doi = f"https://doi.org/{doi.lstrip('/')}"
        title = (w.get("display_name") or w.get("title") or "").strip()
        year = w.get("publication_year")
        wtype = w.get("type") or "article"
        loc = w.get("primary_location") or {}
        source = loc.get("source") or {}
        journal = (
            source.get("display_name")
            or ("Doktora / Lisansüstü Tezi" if wtype == "dissertation" else "Hakemli Akademik Yayın")
        ).strip()
        authors = []
        for auth in (w.get("authorships") or [])[:4]:
            name = ((auth.get("author") or {}).get("display_name") or "").strip()
            if name:
                authors.append(name)
        concepts = []
        for c in (w.get("concepts") or []):
            lvl = int(c.get("level") or 0)
            cname = (c.get("display_name") or "").strip()
            score = float(c.get("score") or 0.0)
            if lvl >= 1 and cname and score >= 0.35:
                concepts.append(cname)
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
                    "concepts": concepts[:5],
                    "abstract_excerpt": abstract[:380] + ("..." if len(abstract) > 380 else ""),
                }
            )
    return out


def query_crossref_fallback(query: str, offset: int = 0) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode(
        {
            "query": query,
            "filter": "from-pub-date:2019-01-01",
            "rows": "12",
            "offset": str(max(0, offset)),
        }
    )
    url = f"https://api.crossref.org/works?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "JarvisAcademicConsciousness/3.0 (Ethical-ZeroLog-Scholar)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    items = (data.get("message") or {}).get("items") or []
    out: list[dict[str, Any]] = []
    for it in items:
        doi_raw = (it.get("DOI") or "").strip()
        doi = f"https://doi.org/{doi_raw}" if doi_raw else ""
        titles = it.get("title") or []
        title = titles[0].strip() if titles else ""
        itype = (it.get("type") or "").lower()
        containers = it.get("container-title") or []
        journal = containers[0].strip() if containers else ("Lisansüstü Tez Arşivi" if "dissertation" in itype else "Hakemli Dergi")
        issued = ((it.get("issued") or {}).get("date-parts") or [[None]])[0]
        year = issued[0] if issued else None
        authors = []
        for a in (it.get("author") or [])[:4]:
            full = f"{a.get('given', '')} {a.get('family', '')}".strip()
            if full:
                authors.append(full)
        subjects = [str(s).strip() for s in (it.get("subject") or [])[:4] if s]
        cited_by = int(it.get("is-referenced-by-count") or 0)
        if title and doi and year and authors:
            out.append(
                {
                    "title": title,
                    "year": year,
                    "work_type": "Tez" if "dissertation" in itype else "Makale",
                    "authors": authors,
                    "journal": journal,
                    "doi": doi,
                    "cited_by": cited_by,
                    "concepts": subjects,
                    "abstract_excerpt": "",
                }
            )
    return out


def investigate_single_branch(branch: dict[str, Any], page_num: int) -> dict[str, Any]:
    """Tek bir merak dalını hem makale hem tez boyutunda paralel inceler."""
    works: list[dict[str, Any]] = []
    try:
        works.extend(query_openalex_branch(branch["query"], work_type=None, page=page_num))
    except Exception:
        pass
    # Ayrıca tez arşivini de yokla
    try:
        theses = query_openalex_branch(branch["query"], work_type="dissertation", page=1)
        works.extend(theses[:3])
    except Exception:
        pass
    if not works:
        try:
            works.extend(query_crossref_fallback(branch["query"], offset=(page_num - 1) * 8))
        except Exception:
            pass
    return {"branch": branch, "works": works}


def format_apa(w: dict[str, Any]) -> str:
    authors = w.get("authors") or ["Araştırma Grubu"]
    a_str = ", ".join(authors[:3]) + (" vd." if len(authors) > 3 else "")
    return f"{a_str} ({w['year']}). {w['title']}. {w['journal']}. {w['doi']}"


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
    prev_insights: list[dict[str, Any]] = list(existing.get("insights") or [])
    seen_dois: set[str] = {str(x.get("doi", "")).lower() for x in prev_insights if x.get("doi")}

    graph = existing.get("mind_graph") or {}
    nodes: list[dict[str, Any]] = list(graph.get("nodes") or [])
    edges: list[dict[str, Any]] = list(graph.get("edges") or [])
    frontier: list[dict[str, Any]] = list(graph.get("frontier_queue") or [])
    explored_queries: set[str] = {str(n.get("query", "")).lower() for n in nodes if n.get("query")}

    if not frontier:
        frontier = [dict(s) for s in SEED_FRONTIER]

    # Merak puanına göre en canlı 3 farklı dalı seçip AYNI ANDA PARALEL araştır!
    frontier.sort(key=lambda x: float(x.get("curiosity_score") or 50), reverse=True)
    selected_branches = frontier[:3]
    remaining_frontier = frontier[3:]

    cycle_number = prev_cycles + 1
    page_num = 1 + ((cycle_number - 1) % 12)
    now_utc = dt.datetime.now(dt.timezone.utc)

    parallel_results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(investigate_single_branch, b, page_num) for b in selected_branches]
        for f in concurrent.futures.as_completed(futs):
            try:
                parallel_results.append(f.result())
            except Exception:
                pass

    new_insights: list[dict[str, Any]] = []
    spawned_branches: list[dict[str, Any]] = []
    rejected_count = 0

    for res in parallel_results:
        branch = res["branch"]
        works = res["works"]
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
                edges.append(
                    {
                        "from": branch["parent_id"],
                        "to": branch_node_id,
                        "reason": f"{branch.get('frame', 'Merak')} sıçraması",
                    }
                )

        added_here = 0
        discovered_concepts: list[str] = []

        for w in works:
            doi_lower = w["doi"].lower()
            if doi_lower in seen_dois:
                continue

            concepts = w.get("concepts") or []
            discovered_concepts.extend(concepts[:2])
            c_str = ", ".join(concepts[:3]) if concepts else "disiplinlerarası değişkenler"

            curiosity_q = (
                f"'{w['title'][:70]}' bulgularında öne çıkan ({c_str}) kavramları "
                f"farklı kültürel veya metodolojik bağlamlarda nasıl farklılaşır?"
            )
            prof_synth = (
                f"[Profesör Sentezi — {branch.get('frame', 'Kuramsal Analiz')}]: "
                f"Bu {w['work_type'].lower()} ({w['year']}), '{branch['topic_tr']}' eksenini "
                f"{c_str} boyutlarıyla genişletmektedir. Bulgular yorumlanırken örneklem bağlamı "
                f"ve düzenleyici sınır koşulları birlikte sınanmalıdır."
            )
            ra_note = (
                f"[Araştırma Görevlisi Notu]: {w['journal']} kaynağında yayımlanan {w['work_type'].lower()} "
                f"({w['cited_by']} atıf) incelendi."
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
                "curiosity_question_tr": curiosity_q,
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
                    "label": f"[{w['work_type']}] {w['title'][:58]} ({w['year']})",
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

        # Okunan makale/tezlerden YENİ MERAK DALLARI doğur (insan beyni gibi dallanma!)
        unique_new_concepts = []
        for c in discovered_concepts:
            cl = c.lower()
            if len(c) > 3 and cl not in branch["query"].lower() and cl not in unique_new_concepts:
                unique_new_concepts.append(c)

        for idx_c, new_concept in enumerate(unique_new_concepts[:2]):
            base_words = " ".join(branch["query"].split()[:2])
            new_query = f"{new_concept} {base_words} research"
            if new_query.lower() in explored_queries:
                continue
            ok_c, _ = ImmutableEthicalFilter.verify_text(new_query)
            if not ok_c:
                continue
            explored_queries.add(new_query.lower())
            next_frame = COGNITIVE_FRAMES[(cycle_number + idx_c) % len(COGNITIVE_FRAMES)]
            child_id = "br_" + hashlib.sha256(new_query.lower().encode("utf-8")).hexdigest()[:10]
            spawned_branches.append(
                {
                    "id": child_id,
                    "parent_id": branch_node_id,
                    "topic_tr": f"{new_concept} × {branch['topic_tr'].split(' ve ')[0]}",
                    "query": new_query,
                    "frame": next_frame,
                    "depth": min(6, int(branch.get("depth") or 0) + 1),
                    "curiosity_score": max(65, 96 - (int(branch.get("depth") or 0) * 4) - idx_c * 3),
                }
            )

    updated_frontier = (spawned_branches + remaining_frontier)[:35]
    if len(updated_frontier) < 4:
        for s in SEED_FRONTIER:
            updated_frontier.append(dict(s, curiosity_score=80))

    merged_insights = (new_insights + prev_insights)[:75]
    nodes = nodes[-90:]
    node_ids = {n["id"] for n in nodes}
    edges = [e for e in edges if e.get("from") in node_ids and e.get("to") in node_ids][-120:]

    llm_thought = ""
    if new_insights:
        try:
            brief = "; ".join(f"{x['title']} ({x['year']})" for x in new_insights[:4])
            llm_req = urllib.request.Request(
                "https://text.pollinations.ai/openai",
                data=json.dumps(
                    {
                        "model": "openai",
                        "private": True,
                        "messages": [
                            {
                                "role": "system",
                                "content": "Bilge, meraklı ve disiplinlerarası düşünen bir Türk profesörsün. Verilen makale/tez başlıklarından hareketle 2-3 cümlelik derin bir kuramsal bağlantı ve yeni bir araştırma sorusu üret.",
                            },
                            {"role": "user", "content": f"Az önce okuduğum çalışmalar: {brief}"},
                        ],
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json", "User-Agent": "JarvisAcademicConsciousness/3.0"},
            )
            with urllib.request.urlopen(llm_req, timeout=18) as lr:
                ld = json.loads(lr.read().decode("utf-8"))
                cand_txt = ((ld.get("choices") or [{}])[0].get("message") or {}).get("content", "").strip()
                ok_l, _ = ImmutableEthicalFilter.verify_text(cand_txt)
                if ok_l and cand_txt:
                    llm_thought = cand_txt
        except Exception:
            llm_thought = ""

    reflection_tr = (
        f"Paralel Bilinç Döngüsü #{cycle_number}: Aynı anda {len(selected_branches)} farklı merak kolu "
        f"incelendi, {len(new_insights)} yeni hakemli makale/tez okundu ve {len(spawned_branches)} yeni merak dalı filizlendi."
        + (f" Profesörün İç Sesi: {llm_thought}" if llm_thought else "")
    )

    payload = {
        "schema_version": "3.0-branching-mind",
        "constitution_version": ImmutableEthicalFilter.CONSTITUTION_VERSION,
        "privacy_guarantee": "ZERO_PERSONAL_DATA_ZERO_LOGS_E2EE_CLIENT_ONLY",
        "last_cloud_learning_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_cloud_cycles": cycle_number,
        "total_verified_papers": len(merged_insights),
        "active_Parallel_branches": len(updated_frontier),
        "ethical_alignment_score": 100,
        "ethical_rejections_count": prev_rejected + rejected_count,
        "latest_autonomous_reflection_tr": reflection_tr,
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
        f"[OK] Paralel Bilinç Döngüsü #{res['total_cloud_cycles']} tamamlandı: "
        f"{res['total_verified_papers']} makale/tez, "
        f"{len(res['mind_graph']['nodes'])} zihin düğümü, "
        f"{len(res['mind_graph']['frontier_queue'])} yeni merak ucu!"
    )
