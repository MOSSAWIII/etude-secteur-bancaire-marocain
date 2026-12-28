"""
02b_collect_hcp_pdfs.py
Collecte ciblée des PDF officiels HCP identifiés depuis hcp.ma/Economie_r327.html :
- Budget économique exploratoire 2027 / prévisionnel 2026
- Note de conjoncture N°49 (Octobre 2026)
- Note d'information Comptes nationaux des secteurs institutionnels 2025 (Base 2014)
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROOT = Path(__file__).resolve().parents[2]
RAW_HCP = ROOT / "01_raw" / "partie1_macro" / "hcp"
LOG_FILE = ROOT / "05_logs" / "collect_log_hcp_pdfs.json"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
TODAY = dt.date.today().isoformat()


def get(url: str, timeout: int = 20) -> requests.Response:
    return requests.get(url, headers=HEADERS, timeout=timeout, verify=False)


def main() -> None:
    log: list[dict] = []

    # 1. Scrape Conjoncture et prévision économique section for Budget économique 2027 / 2026 article links
    r_sec = get("https://www.hcp.ma/Conjoncture-et-prevision-economique_r328.html")
    all_links = list(dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', r_sec.text)))
    be_links = [
        l if l.startswith("http") else f"https://www.hcp.ma{l}"
        for l in all_links
        if any(k in l.lower() for k in ["budget-economique", "conjoncture-n-49", "previsionnel-2026", "exploratoire-2027", "exploratoire-2026"])
    ]
    print("Discovered HCP conjecture/budget links:")
    for bl in be_links[:12]:
        print(" ", bl)

    pages_to_fetch = [
        ("HCP_NOTE_CONJ_49", "https://www.hcp.ma/Note-de-conjoncture-N-49-Octobre-2026_a4354.html", "hcp_note_conjoncture_49_oct2026"),
        ("HCP_CN_SI_2025", "https://www.hcp.ma/Note-d-information-relative-aux-comptes-nationaux-des-secteurs-institutionnels-de-l-annee-2025_a4377.html", "hcp_note_comptes_si_2025"),
    ]
    for bl in be_links:
        low = bl.lower()
        if "exploratoire-2027" in low:
            pages_to_fetch.append(("HCP_BEE_2027", bl, "hcp_budget_economique_exploratoire_2027"))
        elif "previsionnel-2026" in low:
            pages_to_fetch.append(("HCP_BEP_2026", bl, "hcp_budget_economique_previsionnel_2026"))

    # Deduplicate by source_id
    seen = set()
    for sid, page_url, prefix in pages_to_fetch:
        if sid in seen:
            continue
        seen.add(sid)
        try:
            r = get(page_url)
            (RAW_HCP / f"{prefix}.html").write_text(r.text, encoding="utf-8")
            file_links = list(dict.fromkeys(re.findall(r'href=["\']((?:https://www\.hcp\.ma)?/file/\d+/)["\']', r.text, re.I)))
            print(f"[{r.status_code}] {sid}: {len(file_links)} /file/ links -> {file_links[:4]}")
            saved_pdf = False
            for idx, fl in enumerate(file_links[:4], start=1):
                fu = fl if fl.startswith("http") else f"https://www.hcp.ma{fl}"
                rf = get(fu, timeout=30)
                ctype = rf.headers.get("Content-Type", "")
                if "pdf" in ctype.lower() or rf.content[:4] == b"%PDF":
                    out = RAW_HCP / f"{prefix}_{idx}.pdf"
                    out.write_bytes(rf.content)
                    log.append(
                        {
                            "source_id": f"{sid}_{idx}",
                            "url": fu,
                            "page_url": page_url,
                            "date_acces": TODAY,
                            "status_code": rf.status_code,
                            "bytes": len(rf.content),
                            "local_path": f"01_raw/partie1_macro/hcp/{out.name}",
                            "statut": "OK",
                            "notes": f"Content-Type={ctype}",
                        }
                    )
                    print(f"  [OK PDF] {out.name} ({len(rf.content):,} B)")
                    saved_pdf = True
            if not saved_pdf:
                log.append(
                    {
                        "source_id": sid,
                        "url": page_url,
                        "date_acces": TODAY,
                        "status_code": r.status_code,
                        "bytes": len(r.content),
                        "local_path": f"01_raw/partie1_macro/hcp/{prefix}.html",
                        "statut": "HTML_ONLY",
                        "notes": f"Aucun lien PDF direct trouvé ({len(file_links)} /file/ inspectés)",
                    }
                )
        except Exception as exc:
            log.append(
                {
                    "source_id": sid,
                    "url": page_url,
                    "date_acces": TODAY,
                    "status_code": None,
                    "bytes": 0,
                    "local_path": "",
                    "statut": "ERR",
                    "notes": str(exc),
                }
            )
            print(f"[ERR] {sid}: {exc}")

    LOG_FILE.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done. Log -> {LOG_FILE}")


if __name__ == "__main__":
    main()
