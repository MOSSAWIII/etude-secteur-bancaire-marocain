"""
02_collect_hcp_mef_ammc.py
Collecte automatisée et traçable des séries officielles :
- HCP via data.gov.ma (CKAN API) & hcp.ma (publications conjoncture/budget économique)
- MEF / DTFE (finances.gov.ma : fichiers Excel stats, SCRT, PLF 2026 & PLF 2027)
- AMMC (ammc.ma : dernier fichier hebdomadaire OPCVM & indicateurs mensuels)
"""
from __future__ import annotations

import datetime as dt
import json
import re
import time
import urllib.parse
from pathlib import Path

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROOT = Path(__file__).resolve().parents[2]
RAW_HCP = ROOT / "01_raw" / "partie1_macro" / "hcp"
RAW_MEF = ROOT / "01_raw" / "partie1_macro" / "dtfe_mef"
RAW_AMMC = ROOT / "01_raw" / "partie1_macro" / "ammc"
LOG_FILE = ROOT / "05_logs" / "collect_log_other.json"

for d in (RAW_HCP, RAW_MEF, RAW_AMMC, LOG_FILE.parent):
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
TODAY = dt.date.today().isoformat()


def fetch(url: str, timeout: int = 30, retries: int = 3) -> requests.Response:
    last_err = None
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout, verify=False)
            if r.status_code == 200:
                return r
            last_err = RuntimeError(f"HTTP {r.status_code}")
        except Exception as exc:
            last_err = exc
        time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Failed {url}: {last_err}")


def save_file(
    log: list[dict],
    source_id: str,
    url: str,
    dest_dir: Path,
    filename: str,
    notes: str = "",
) -> Path | None:
    out = dest_dir / filename
    rel = out.relative_to(ROOT).as_posix()
    try:
        r = fetch(url)
        out.write_bytes(r.content)
        log.append(
            {
                "source_id": source_id,
                "url": url,
                "date_acces": TODAY,
                "status_code": r.status_code,
                "bytes": len(r.content),
                "local_path": rel,
                "statut": "OK",
                "notes": notes,
            }
        )
        print(f"[OK] {source_id}: {filename} ({len(r.content):,} B)")
        return out
    except Exception as exc:
        log.append(
            {
                "source_id": source_id,
                "url": url,
                "date_acces": TODAY,
                "status_code": None,
                "bytes": 0,
                "local_path": rel,
                "statut": "ERR",
                "notes": f"{notes} | {exc}".strip(" |"),
            }
        )
        print(f"[ERR] {source_id}: {filename} -> {exc}")
        return None


def collect_hcp(log: list[dict]) -> None:
    print("=== [1/3] HCP (data.gov.ma CKAN API) ===")
    ckan_base = "https://data.gov.ma/data/api/3/action/package_search"
    queries = [
        "Base 2014",
        "Trimestrielle Base 2014",
        "Annuelle Base 2007",
        "IPC",
        "Base 100 2006",
        "épargne nationale",
        "capacité de financement",
        "PIB en volume",
        "demande intérieure",
    ]
    seen_pkgs = {}
    for q in queries:
        try:
            r = fetch(f"{ckan_base}?q={urllib.parse.quote(q)}&rows=50")
            results = r.json().get("result", {}).get("results", [])
            for p in results:
                seen_pkgs[p["id"]] = p
        except Exception as exc:
            print(f"[WARN] CKAN query '{q}': {exc}")

    print(f"Total unique CKAN packages discovered: {len(seen_pkgs)}")
    # Save catalog JSON for auditability
    catalog_summary = []
    downloaded_codes = set()
    wanted_keywords = [
        "base 2014",
        "base 2007",
        "indice des prix à la consommation",
        "épargne",
        "epargne",
        "fbcf",
        "formation brute",
        "produit intérieur brut",
        "produit interieur brut",
        "valeurs ajoutées",
        "valeur ajoutée",
        "demande intérieure",
        "indicateurs macro",
    ]
    for pid, p in seen_pkgs.items():
        title = p.get("title", "")
        t_low = title.lower()
        res_list = [
            {"name": res.get("name"), "format": res.get("format"), "url": res.get("url")}
            for res in p.get("resources", [])
        ]
        catalog_summary.append({"id": pid, "title": title, "resources": res_list})

        if "corruption" in t_low:
            continue
        if not any(kw in t_low for kw in wanted_keywords):
            continue
        for res in p.get("resources", []):
            rname = (res.get("name") or "").lower()
            rurl = res.get("url") or ""
            rfmt = (res.get("format") or "").lower()
            if rfmt not in ("xlsx", "xls", "csv"):
                continue
            if "metadata" in rname:
                continue
            # Clean filename
            raw_fname = urllib.parse.unquote(rurl.split("/")[-1]).lower()
            if raw_fname in downloaded_codes:
                continue
            # Keep only HCP i_iXXXX files and key macro xlsx files
            if raw_fname.startswith("i_i") or "indicateurs-macro" in raw_fname:
                code = raw_fname.split(".")[0]
                out_name = f"hcp_{raw_fname}"
                save_file(log, f"HCP_{code.upper()}", rurl, RAW_HCP, out_name, f"CKAN: {title}")
                downloaded_codes.add(raw_fname)

    (RAW_HCP / "hcp_ckan_catalog.json").write_text(
        json.dumps(catalog_summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Probe HCP.ma homepage/rss/articles for direct PDF links (Budget économique 2027, Note conjoncture 49)
    try:
        rh = fetch("https://www.hcp.ma/")
        (RAW_HCP / "hcp_home.html").write_text(rh.text, encoding="utf-8")
        pdfs = list(dict.fromkeys(re.findall(r'href=["\']([^"\']*(?:/file/\d+/|\.pdf)[^"\']*)["\']', rh.text, re.I)))
        print(f"HCP home PDF/file links: {len(pdfs)}")
    except Exception as exc:
        print(f"[WARN] hcp.ma home: {exc}")


def collect_mef_dtfe(log: list[dict]) -> None:
    print("\n=== [2/3] MEF / DTFE (finances.gov.ma) ===")
    base_xls = "https://www.finances.gov.ma/Chiffres_stats/FR"
    for fn in [
        "comptes-nationaux.xls",
        "finances-publiques.xls",
        "dette-tresor-trimestriel.xls",
        "dette-brute-trimestriel.xls",
        "dette-exterieure-publique-annuel.xls",
        "monnaie-credit.xls",
        "marche_monetaire-boursier.xls",
    ]:
        sid = "MEF_" + fn.split(".")[0].replace("-", "_").upper()
        save_file(log, sid, f"{base_xls}/{fn}", RAW_MEF, f"mef_{fn}", "Portail statistiques économiques et financières MEF")

    # SCRT PDFs (try Nov 2026 + Dec 2025/2024/2023)
    scrt_candidates = [
        ("MEF_SCRT_NOV_2026", "https://www.finances.gov.ma/Publication/dtfe/2026/SCRT_Novembre-2026.pdf", "mef_scrt_novembre_2026.pdf"),
        ("MEF_SCRT_DEC_2025", "https://www.finances.gov.ma/Publication/dtfe/2025/SCRT_Decembre-2025.pdf", "mef_scrt_decembre_2025.pdf"),
        ("MEF_SCRT_DEC_2025_V2", "https://www.finances.gov.ma/Publication/dtfe/2026/SCRT_Decembre-2025.pdf", "mef_scrt_decembre_2025_v2.pdf"),
        ("MEF_SCRT_DEC_2024", "https://www.finances.gov.ma/Publication/dtfe/2025/SCRT_Decembre-2024.pdf", "mef_scrt_decembre_2024.pdf"),
        ("MEF_SCRT_DEC_2024_V2", "https://www.finances.gov.ma/Publication/dtfe/2024/SCRT_Decembre-2024.pdf", "mef_scrt_decembre_2024_v2.pdf"),
    ]
    for sid, u, fn in scrt_candidates:
        save_file(log, sid, u, RAW_MEF, fn, "Situation des Charges et Ressources du Trésor (DTFE)")

    # PLF 2027 & PLF 2026 key PDFs
    plf_docs = [
        ("MEF_PLF2027_NP", "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf", "mef_plf2027_note_presentation.pdf", "PLF 2027 Note de présentation"),
        ("MEF_PLF2027_REF", "https://www.finances.gov.ma/Publication/db/2027/Rapport-economique-financier_Fr.pdf", "mef_plf2027_ref.pdf", "PLF 2027 Rapport économique et financier"),
        ("MEF_PLF2027_REBCMT", "https://www.finances.gov.ma/Publication/db/2025/REBCMT-PLF2027VF.pdf", "mef_plf2027_rebcmt.pdf", "PLF 2027 Rapport exécution budgétaire & cadrage MT"),
        ("MEF_PLF2026_NP", "https://www.finances.gov.ma/Publication/db/2026/note-presentation_Fr.pdf", "mef_plf2026_note_presentation.pdf", "PLF 2026 Note de présentation"),
        ("MEF_PLF2026_REF", "https://www.finances.gov.ma/Publication/db/2026/Rapport-economique-financier_Fr.pdf", "mef_plf2026_ref.pdf", "PLF 2026 Rapport économique et financier"),
    ]
    for sid, u, fn, note in plf_docs:
        save_file(log, sid, u, RAW_MEF, fn, note)


def collect_ammc(log: list[dict]) -> None:
    print("\n=== [3/3] AMMC (ammc.ma) ===")
    page_url = "https://www.ammc.ma/fr/donnees-statistiques"
    try:
        r = fetch(page_url)
        (RAW_AMMC / "ammc_donnees_statistiques.html").write_text(r.text, encoding="utf-8")
        # Latest French weekly OPCVM xlsx (exclude _AR if FR exists)
        xlsx_links = list(dict.fromkeys(re.findall(r'href=["\'](/sites/default/files/[^"\']*OPCVM[^"\']*\.(?:xlsx|xls))["\']', r.text, re.I)))
        fr_xlsx = [u for u in xlsx_links if "_AR" not in u.upper()]
        if fr_xlsx:
            u = "https://www.ammc.ma" + urllib.parse.quote(urllib.parse.unquote(fr_xlsx[0]), safe="/:%")
            fn = urllib.parse.unquote(fr_xlsx[0].split("/")[-1]).replace(" ", "_")
            save_file(log, "AMMC_OPCVM_HEBDO", u, RAW_AMMC, f"ammc_{fn}", "Dernier état hebdomadaire OPCVM (contrôle croisé BAM)")
        pdf_links = list(dict.fromkeys(re.findall(r'href=["\'](/sites/default/files/Indicateurs_mensuels[^"\']*\.pdf)["\']', r.text, re.I)))
        if pdf_links:
            u = "https://www.ammc.ma" + urllib.parse.quote(urllib.parse.unquote(pdf_links[0]), safe="/:%")
            fn = urllib.parse.unquote(pdf_links[0].split("/")[-1]).replace(" ", "_")
            save_file(log, "AMMC_IND_MENSUEL", u, RAW_AMMC, f"ammc_{fn}", "Derniers indicateurs mensuels marché des capitaux")
    except Exception as exc:
        print(f"[ERR] AMMC page: {exc}")


def main() -> None:
    log: list[dict] = []
    collect_hcp(log)
    collect_mef_dtfe(log)
    collect_ammc(log)
    LOG_FILE.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDone. Log saved to {LOG_FILE} ({len(log)} entries)")


if __name__ == "__main__":
    main()
