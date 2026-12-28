"""
02c_collect_backfill_2000_2006.py
Collecte ciblée et traçable pour le Sprint 1A-bis :
  1. Banque Mondiale WDI (MAR, 2000–2026) : IPC, PIB nominal/réel, VA agricole, FBCF, épargne
  2. DBnomics : FMI IFS IPC mensuel (1957–2025-06), FMI WEO dette & solde (1990–2030), BRI CBPOL (2001–2025)
  3. Rapports annuels BAM (2000 + 2014–2025 + 2012/2010/2008) pour taux directeur 2000 et FALB annuels
"""
from __future__ import annotations

import datetime as dt
import json
import time
from pathlib import Path

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROOT = Path(__file__).resolve().parents[2]
RAW_INTL = ROOT / "01_raw" / "partie1_macro" / "backfill_intl"
RAW_BAM = ROOT / "01_raw" / "partie1_macro" / "bam"
LOG_FILE = ROOT / "05_logs" / "collect_log_backfill.json"

for d in (RAW_INTL, RAW_BAM, LOG_FILE.parent):
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
TODAY = dt.date.today().isoformat()


def fetch(url: str, timeout: int = 35, retries: int = 3, verify: bool = True) -> requests.Response:
    last_err = None
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout, verify=verify)
            if r.status_code == 200:
                return r
            last_err = RuntimeError(f"HTTP {r.status_code}")
        except Exception as exc:
            last_err = exc
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed {url}: {last_err}")


def save(log: list[dict], source_id: str, url: str, dest: Path, verify: bool = True, notes: str = "") -> None:
    rel = dest.relative_to(ROOT).as_posix()
    if dest.exists() and dest.stat().st_size > 1000:
        sz = dest.stat().st_size
        log.append(
            {
                "source_id": source_id,
                "url": url,
                "date_acces": TODAY,
                "status_code": 200,
                "bytes": sz,
                "local_path": rel,
                "statut": "OK",
                "notes": f"{notes} (cache local existant)".strip(),
            }
        )
        print(f"[SKIP] {source_id}: {dest.name} ({sz:,} B)", flush=True)
        return
    try:
        r = fetch(url, verify=verify)
        dest.write_bytes(r.content)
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
        print(f"[OK] {source_id}: {dest.name} ({len(r.content):,} B)", flush=True)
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
        print(f"[ERR] {source_id}: {exc}", flush=True)


def main() -> None:
    log: list[dict] = []

    print("=== [1/3] World Bank WDI API (MAR 2000-2026) ===", flush=True)
    wdi_items = [
        ("WDI_IPC_GA", "FP.CPI.TOTL.ZG", "wdi_ipc_ga.json", "Inflation consumer prices annual %"),
        ("WDI_PIB_NOMINAL", "NY.GDP.MKTP.CN", "wdi_pib_nominal_mad.json", "GDP current LCU (MAD)"),
        ("WDI_PIB_REEL", "NY.GDP.MKTP.KD.ZG", "wdi_pib_reel_croiss.json", "GDP growth annual %"),
        ("WDI_VA_AGRI", "NV.AGR.TOTL.KD.ZG", "wdi_va_agri_croiss.json", "Agriculture VA growth annual %"),
        ("WDI_FBCF_PCT", "NE.GDI.FTOT.ZS", "wdi_fbcf_pct_pib.json", "Gross fixed capital formation % GDP"),
        ("WDI_EPARGNE_PCT", "NY.GNS.ICTR.ZS", "wdi_epargne_pct_pib.json", "Gross savings % GDP"),
    ]
    for sid, code, fn, note in wdi_items:
        u = f"https://api.worldbank.org/v2/country/MAR/indicator/{code}?format=json&date=2000:2026&per_page=100"
        save(log, sid, u, RAW_INTL / fn, verify=True, notes=note)

    print("\n=== [2/3] DBnomics (IMF IFS, IMF WEO, BIS CBPOL) ===", flush=True)
    dbn_items = [
        ("IMF_IFS_CPI_M", "https://api.db.nomics.world/v22/series/IMF/IFS/M.MA.PCPI_IX?observations=1", "imf_ifs_cpi_monthly.json", "IMF IFS monthly CPI index MAR"),
        ("IMF_WEO_DEBT", "https://api.db.nomics.world/v22/series/IMF/WEO:latest/MAR.GGXWDG_NGDP.pcent_gdp?observations=1", "imf_weo_debt_pct_gdp.json", "IMF WEO GG gross debt % GDP"),
        ("IMF_WEO_BAL", "https://api.db.nomics.world/v22/series/IMF/WEO:latest/MAR.GGXCNL_NGDP.pcent_gdp?observations=1", "imf_weo_fiscal_bal_pct_gdp.json", "IMF WEO GG net lending/borrowing % GDP"),
        ("BIS_CBPOL_D", "https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/D.MA?observations=1", "bis_cbpol_daily.json", "BIS Central Bank Policy Rate daily MAR"),
        ("BIS_CBPOL_M", "https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/M.MA?observations=1", "bis_cbpol_monthly.json", "BIS Central Bank Policy Rate monthly MAR"),
    ]
    for sid, u, fn, note in dbn_items:
        save(log, sid, u, RAW_INTL / fn, verify=True, notes=note)

    print("\n=== [3/3] BAM Annual Reports (2000 + 2014-2025 + 2012/2010/2008) ===", flush=True)
    bam_ras = [
        ("BAM_RA_2000", "https://www.bkam.ma/content/download/17854/145723/rp2000.pdf", "bam_ra_2000.pdf", "Taux directeur 2000"),
        ("BAM_RA_2008", "https://www.bkam.ma/content/download/17898/145919/rp2008.pdf", "bam_ra_2008.pdf", "FALB 2007-2008"),
        ("BAM_RA_2010", "https://www.bkam.ma/content/download/14798/123793/DERI-RAPPORT%20ANNUEL%202010_fr.pdf", "bam_ra_2010.pdf", "FALB 2009-2010"),
        ("BAM_RA_2012", "https://www.bkam.ma/content/download/17893/145905/rp2012.pdf", "bam_ra_2012.pdf", "FALB 2011-2012"),
        ("BAM_RA_2014", "https://www.bkam.ma/content/download/17890/145887/rp2014.pdf", "bam_ra_2014.pdf", "FALB 2013-2014"),
        ("BAM_RA_2015", "https://www.bkam.ma/content/download/361124/3036813/Rapport+annuel-2015_fr.pdf", "bam_ra_2015.pdf", "FALB 2014-2015"),
        ("BAM_RA_2016", "https://www.bkam.ma/content/download/531155/5554860/rapport_annuel_2016_fr.pdf", "bam_ra_2016.pdf", "FALB 2015-2016"),
        ("BAM_RA_2017", "https://www.bkam.ma/content/download/593593/6504644/RA%202017-fr.pdf", "bam_ra_2017.pdf", "FALB 2016-2017"),
        ("BAM_RA_2018", "https://www.bkam.ma/content/download/667171/7639430/RA_2018_FR.pdf", "bam_ra_2018.pdf", "FALB 2017-2018"),
        ("BAM_RA_2019", "https://www.bkam.ma/content/download/711070/8207241/BAM-RA19-Fr.pdf", "bam_ra_2019.pdf", "FALB 2018-2019"),
        ("BAM_RA_2020", "https://www.bkam.ma/content/download/739779/8421328/BAM-RA20-Fr.pdf", "bam_ra_2020.pdf", "FALB 2019-2020"),
        ("BAM_RA_2021", "https://www.bkam.ma/content/download/765668/8601021/RA-2021-FR.pdf", "bam_ra_2021.pdf", "FALB 2020-2021"),
        ("BAM_RA_2022", "https://www.bkam.ma/content/download/788536/8758333/RA-2022-FR.pdf", "bam_ra_2022.pdf", "FALB 2021-2022"),
        ("BAM_RA_2023", "https://www.bkam.ma/content/download/809663/8903269/RAPPORT%20FR%20_23.pdf", "bam_ra_2023.pdf", "FALB 2022-2023"),
        ("BAM_RA_2024", "https://www.bkam.ma/content/download/829011/9037410/Rapport%2024%20FR.pdf", "bam_ra_2024.pdf", "FALB 2023-2024"),
        ("BAM_RA_2025", "https://www.bkam.ma/content/download/847720/9164323/RAPPORT%20FR%2025.pdf", "bam_ra_2025.pdf", "FALB 2024-2025"),
    ]
    for sid, u, fn, note in bam_ras:
        save(log, sid, u, RAW_BAM / fn, verify=False, notes=note)

    print("\n=== [4/4] Sprint 1A-FINAL : BAM Annual Reports 2007, 2009, 2011, 2013 ===", flush=True)
    bam_final_ras = [
        ("BAM_RA_2007", "https://www.bkam.ma/content/download/17899/145922/rp2007.pdf", "bam_ra_2007.pdf", "FALB 2007 (vérification annexe)"),
        ("BAM_RA_2009", "https://www.bkam.ma/content/download/17897/145916/rp2009.pdf", "bam_ra_2009.pdf", "FALB 2009"),
        ("BAM_RA_2011", "https://www.bkam.ma/content/download/17894/145908/rp2011.pdf", "bam_ra_2011.pdf", "FALB 2011"),
        ("BAM_RA_2013", "https://www.bkam.ma/content/download/14716/123206/DERI-RAPPORT+ANNUEL+40131aot_EXE.pdf", "bam_ra_2013.pdf", "FALB 2013"),
    ]
    for sid, u, fn, note in bam_final_ras:
        save(log, sid, u, RAW_INTL / fn, verify=False, notes=note)

    LOG_FILE.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDone. Log -> {LOG_FILE} ({len(log)} entries)", flush=True)


if __name__ == "__main__":
    main()
