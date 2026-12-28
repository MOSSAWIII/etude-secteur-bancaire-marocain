"""
01b_collect_bam_bdt.py
Collecte ciblée et résiliente (avec sauvegarde incrémentale) :
- Courbe secondaire BDT BAM (fin de mois, 2000-2026) -> 1 requête par dernier jour ouvré
- Référence pour la révision des taux variables BDT (contrôle officiel)
- Adjudications BDT récentes (dates de règlement hebdomadaires du lundi, 2024-2026)
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "01_raw" / "partie1_macro" / "bam"
LOG_FILE = ROOT / "05_logs" / "collect_log_bam_bdt.json"
OUT_BDT = RAW_DIR / "bam_bdt_courbe_secondaire_eom_raw.csv"
OUT_ADJ = RAW_DIR / "bam_bdt_adjudications_raw.csv"
OUT_VAR = RAW_DIR / "bam_bdt_ref_taux_variables.csv"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
BASE = "https://www.bkam.ma"
TODAY = dt.date.today()

BDT_URL = (
    f"{BASE}/export/blockcsv/2340/c3367fcefc5f524397748201aee5dab8/"
    "e1d6b9bbf87f86f8ba53e8518e882982?block=e1d6b9bbf87f86f8ba53e8518e882982"
)
ADJ_URL = (
    f"{BASE}/export/blockcsv/1776/c84c024076969f9a943da18ad33b34d5/"
    "f8d362b3c0ed59471cdd44431682a04a?block=f8d362b3c0ed59471cdd44431682a04a"
)


def parse_rows(text: str) -> tuple[list[str], list[list[str]]]:
    lines = [ln for ln in text.lstrip("\ufeff").splitlines() if ln.strip()]
    if len(lines) < 3:
        return [], []
    header_idx = None
    for idx in range(min(6, len(lines))):
        if lines[idx].count(";") >= 1:
            t = list(csv.reader([lines[idx]], delimiter=";"))
            if t and len(t[0]) >= 2:
                header_idx = idx
                break
    if header_idx is None:
        return [], []
    reader = list(csv.reader(lines[header_idx:], delimiter=";"))
    if not reader:
        return [], []
    header = [c.strip() for c in reader[0]]
    rows = [[c.strip() for c in r] for r in reader[1:] if len(r) >= 2 and any(x.strip() for x in r)]
    return header, rows


def last_weekdays(year: int, month: int, count: int = 5) -> list[dt.date]:
    last_day = calendar.monthrange(year, month)[1]
    d = min(dt.date(year, month, last_day), TODAY)
    out = []
    while len(out) < count and d.month == month:
        if d.weekday() < 5:  # Mon..Fri
            out.append(d)
        d -= dt.timedelta(days=1)
    return out


def fetch_bdt_month(ym_tuple: tuple[int, int]) -> tuple[str, str, list[str], list[list[str]]]:
    y, m = ym_tuple
    ym = f"{y}-{m:02d}"
    s = requests.Session()
    s.headers.update(HEADERS)
    for d in last_weekdays(y, m, count=4):
        ds = d.strftime("%d/%m/%Y")
        try:
            r = s.get(f"{BDT_URL}&date={ds}", timeout=25, verify=False)
            if r.status_code == 200:
                h, rs = parse_rows(r.text)
                data_rows = [row for row in rs if row and row[0].lower() != "total"]
                if data_rows:
                    return ym, d.isoformat(), h, data_rows
        except Exception:
            time.sleep(0.5)
    return ym, "", [], []


def collect_bdt_curve(log: list[dict]) -> None:
    # Resume if file already has months
    done_months: set[str] = set()
    if OUT_BDT.exists():
        with OUT_BDT.open("r", encoding="utf-8", newline="") as f:
            rd = csv.reader(f, delimiter=";")
            hdr = next(rd, None)
            for row in rd:
                if row:
                    done_months.add(row[0])

    # Quick probe of 2000-2005 mid-month weekday (Wed)
    start_year = 2005
    for y in (2000, 2001, 2002, 2003, 2004):
        ds = f"15/06/{y}"
        if dt.date(y, 6, 15).weekday() >= 5:
            ds = f"14/06/{y}" if dt.date(y, 6, 14).weekday() < 5 else f"13/06/{y}"
        try:
            r = requests.get(f"{BDT_URL}&date={ds}", headers=HEADERS, timeout=20, verify=False)
            _, rs = parse_rows(r.text)
            if rs:
                start_year = y
                break
        except Exception:
            pass
    print(f"BDT curve start_year detected: {start_year}", flush=True)

    tasks = [(y, m) for y in range(start_year, 2027) for m in range(1, 13) if f"{y}-{m:02d}" not in done_months]
    print(f"Fetching {len(tasks)} remaining months (already done: {len(done_months)})...", flush=True)

    write_header = not OUT_BDT.exists() or OUT_BDT.stat().st_size == 0
    months_ok = len(done_months)
    total_rows = 0

    with OUT_BDT.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        if write_header:
            w.writerow(["ym", "obs_date", "echeance", "transaction_mdh", "tmp_pct", "date_valeur"])
            f.flush()
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(fetch_bdt_month, t) for t in tasks]
            for i, fut in enumerate(as_completed(futs), start=1):
                ym, obs_date, h, rs = fut.result()
                if rs:
                    months_ok += 1
                    for row in rs:
                        w.writerow([ym, obs_date] + row[:4])
                        total_rows += 1
                    f.flush()
                if i % 20 == 0 or i == len(tasks):
                    print(f"  progress {i}/{len(tasks)} | months_ok={months_ok} | new_rows={total_rows}", flush=True)

    log.append(
        {
            "source_id": "BAM_BDT_SECONDAIRE",
            "url": BDT_URL,
            "date_acces": TODAY.isoformat(),
            "status_code": 200,
            "bytes": OUT_BDT.stat().st_size if OUT_BDT.exists() else 0,
            "local_path": "01_raw/partie1_macro/bam/bam_bdt_courbe_secondaire_eom_raw.csv",
            "statut": "OK" if months_ok > 0 else "EMPTY",
            "notes": f"start_year={start_year}, months_ok={months_ok}, new_rows={total_rows}",
        }
    )


def collect_var_ref(log: list[dict]) -> None:
    u_page = f"{BASE}/Statistiques/Taux-d-interet/Reference-pour-la-revision-des-taux-variables"
    try:
        r = requests.get(u_page, headers=HEADERS, timeout=20, verify=False)
        links = list(dict.fromkeys(re.findall(r'href=["\'](/export/blockcsv/[^"\',]+\?block=[^"\']+)["\']', r.text)))
        if links:
            csv_u = BASE + links[0]
            rc = requests.get(csv_u, headers=HEADERS, timeout=20, verify=False)
            OUT_VAR.write_bytes(rc.content)
            log.append(
                {
                    "source_id": "BAM_BDT_REF_TV",
                    "url": csv_u,
                    "date_acces": TODAY.isoformat(),
                    "status_code": rc.status_code,
                    "bytes": len(rc.content),
                    "local_path": "01_raw/partie1_macro/bam/bam_bdt_ref_taux_variables.csv",
                    "statut": "OK",
                    "notes": f"{len(links)} blocs trouvés",
                }
            )
            print(f"[OK] BAM_BDT_REF_TV: {len(rc.content):,} B", flush=True)
    except Exception as exc:
        print(f"[WARN] BAM_BDT_REF_TV: {exc}", flush=True)


def collect_adjudications_mondays(log: list[dict]) -> None:
    # Weekly treasury auction settlement dates are typically Mondays (collect 2024-2026)
    mondays = []
    d = dt.date(2024, 1, 1)
    while d <= TODAY + dt.timedelta(days=7):
        if d.weekday() == 0:
            mondays.append(d)
        d += dt.timedelta(days=1)

    def fetch_one(day: dt.date) -> tuple[str, list[str], list[list[str]]]:
        ds = day.strftime("%d/%m/%Y")
        try:
            r = requests.get(f"{ADJ_URL}&date={ds}", headers=HEADERS, timeout=20, verify=False)
            if r.status_code == 200:
                h, rs = parse_rows(r.text)
                return day.isoformat(), h, rs
        except Exception:
            pass
        return day.isoformat(), [], []

    header = []
    all_rows = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for iso, h, rs in ex.map(fetch_one, mondays):
            if h and not header:
                header = h
            for row in rs:
                all_rows.append([iso] + row)
    with OUT_ADJ.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["query_date"] + (header or ["date_reglement", "maturites", "caracteristiques", "montant_propose", "min", "max", "montant_adjuge", "limite", "tmp"]))
        w.writerows(all_rows)
    log.append(
        {
            "source_id": "BAM_BDT_ADJUDICATIONS",
            "url": ADJ_URL,
            "date_acces": TODAY.isoformat(),
            "status_code": 200 if all_rows else None,
            "bytes": OUT_ADJ.stat().st_size,
            "local_path": "01_raw/partie1_macro/bam/bam_bdt_adjudications_raw.csv",
            "statut": "OK" if all_rows else "PARTIEL",
            "notes": f"Lignes collectées sur lundis 2024-2026: {len(all_rows)}",
        }
    )
    print(f"[OK] BAM_BDT_ADJUDICATIONS: {len(all_rows)} lignes", flush=True)


def main() -> None:
    log: list[dict] = []
    collect_var_ref(log)
    collect_bdt_curve(log)
    collect_adjudications_mondays(log)
    LOG_FILE.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Done BDT collection.", flush=True)


if __name__ == "__main__":
    main()
