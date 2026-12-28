"""
01_collect_bam.py
Collecte automatisée et traçable des séries officielles de Bank Al-Maghrib (bkam.ma)
pour la Partie 1 (Macroéconomie, Politique Monétaire, Liquidité, Taux & BDT).
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import json
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "01_raw" / "partie1_macro" / "bam"
LOG_FILE = ROOT / "05_logs" / "collect_log_bam.json"
RAW_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
BASE = "https://www.bkam.ma"
TODAY = dt.date.today().isoformat()


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    return s


def fetch(
    url: str,
    session: requests.Session | None = None,
    timeout: int = 30,
    retries: int = 3,
) -> requests.Response:
    sess = session or make_session()
    last_err = None
    for attempt in range(retries):
        try:
            r = sess.get(url, timeout=timeout, verify=False)
            if r.status_code == 200:
                return r
            last_err = RuntimeError(f"HTTP {r.status_code}")
        except Exception as exc:
            last_err = exc
        time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Failed {url}: {last_err}")


def save_binary(
    log: list[dict],
    source_id: str,
    url: str,
    filename: str,
    notes: str = "",
) -> Path | None:
    out = RAW_DIR / filename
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
                "local_path": f"01_raw/partie1_macro/bam/{filename}",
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
                "local_path": f"01_raw/partie1_macro/bam/{filename}",
                "statut": "ERR",
                "notes": f"{notes} | {exc}".strip(" |"),
            }
        )
        print(f"[ERR] {source_id}: {filename} -> {exc}")
        return None


def parse_blockcsv_rows(text: str) -> tuple[list[str], list[list[str]]]:
    """Parse semicolon-delimited BAM blockcsv, finding header row automatically."""
    lines = [ln for ln in text.lstrip("\ufeff").splitlines() if ln.strip()]
    if len(lines) < 3:
        return [], []
    # Find the header line (usually index 2, or first line containing ';' with >=3 cols)
    header_idx = None
    for idx in range(min(6, len(lines))):
        if lines[idx].count(";") >= 1:
            # skip title lines that are just quoted single strings
            reader_test = list(csv.reader([lines[idx]], delimiter=";"))
            if reader_test and len(reader_test[0]) >= 2:
                header_idx = idx
                break
    if header_idx is None:
        return [], []
    reader = list(csv.reader(lines[header_idx:], delimiter=";"))
    if not reader:
        return [], []
    header = [c.strip() for c in reader[0]]
    rows = []
    for row in reader[1:]:
        row_clean = [c.strip() for c in row]
        if len(row_clean) >= 2 and any(x for x in row_clean):
            rows.append(row_clean)
    return header, rows


def collect_monetary_series(log: list[dict]) -> None:
    page_url = f"{BASE}/Statistiques/Statistiques-monetaires/Series-statistiques-monetaires"
    r = fetch(page_url)
    hrefs = list(dict.fromkeys(re.findall(r'href=["\']([^"\']+\.xlsx)["\']', r.text, re.I)))
    wanted_prefixes = {
        "1-": "bam_t01_bilan_bam.xlsx",
        "2-": "bam_t02_bilan_autres_id.xlsx",
        "3-": "bam_t03_bilan_banques.xlsx",
        "5-": "bam_t05_opcvm_monetaires.xlsx",
        "6-": "bam_t06_agregats_monnaie.xlsx",
        "8-": "bam_t08_contreparties_m3.xlsx",
        "9-": "bam_t09_avoirs_exterieurs_nets.xlsx",
        "10-": "bam_t10_creances_nettes_ac.xlsx",
        "12-": "bam_t12_credit_par_objet.xlsx",
        "13-": "bam_t13_credit_par_secteur.xlsx",
        "25-": "bam_t25_opcvm_autres_monetaires.xlsx",
        "26-": "bam_t26_opcvm_obligations.xlsx",
    }
    found = set()
    for href in hrefs:
        fname = urllib.parse.unquote(href.split("/")[-1]).strip()
        for pref, out_name in wanted_prefixes.items():
            if fname.startswith(pref) and pref not in found:
                full_url = BASE + urllib.parse.quote(urllib.parse.unquote(href), safe="/:%")
                save_binary(log, f"BAM_MON_{pref[:-1].zfill(2)}", full_url, out_name, f"Original: {fname}")
                found.add(pref)
    missing = set(wanted_prefixes.keys()) - found
    if missing:
        print("[WARN] Missing monetary prefixes:", sorted(missing))

    # NSDD series
    nsdd_url = (
        f"{BASE}/content/download/18564/148709/"
        "Statistiques%20Economiques%20et%20Financi%C3%A8res%20s%C3%A9ries.xlsx"
    )
    save_binary(log, "BAM_NSDD_SERIES", nsdd_url, "bam_nsdd_series.xlsx", "Statistiques Économiques et Financières NSDD")

    # Pre-2001 archive (M3 only, for documentation / audit)
    arch_url = f"{BASE}/content/download/18616/148844/AgregatsDeMonnaie.xls"
    save_binary(log, "BAM_MON_ARCH_1985_2001", arch_url, "bam_arch_agregats_1985_2001.xls", "Archive pré-déc 2001 (non mélangée avec base harmonisée)")


def collect_inflation_and_policy(log: list[dict]) -> None:
    # Inflation & inflation sous-jacente
    inf_url = f"{BASE}/content/download/771863/8644375/BKAM%20Inflation%20et%20inflation%20sous%20jacente.xlsx"
    save_binary(log, "BAM_INFLATION", inf_url, "bam_inflation_sous_jacente.xlsx", "IPC GA & Inflation sous-jacente BAM")

    # Historique des décisions (taux directeur & réserve obligatoire)
    dec_url = f"{BASE}/Politique-Monetaire/Cadre-strategique/Decision-de-la-politique-monetaire/Historique-des-decisions"
    r = fetch(dec_url)
    html_path = RAW_DIR / "bam_historique_decisions.html"
    html_path.write_text(r.text, encoding="utf-8")

    rows_html = re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S)
    parsed = []
    for row in rows_html:
        cells = [
            re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).replace("&nbsp;", "").strip()
            for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)
        ]
        if len(cells) >= 3 and re.match(r"^\d{2}/\d{2}/\d{4}$", cells[0]):
            parsed.append(cells[:4])
    csv_path = RAW_DIR / "bam_historique_decisions.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "taux_directeur", "ratio_reserve_obligatoire", "remuneration_reserve"])
        w.writerows(parsed)
    log.append(
        {
            "source_id": "BAM_TAUX_DIRECTEUR",
            "url": dec_url,
            "date_acces": TODAY,
            "status_code": r.status_code,
            "bytes": len(r.content),
            "local_path": "01_raw/partie1_macro/bam/bam_historique_decisions.csv",
            "statut": "OK",
            "notes": f"{len(parsed)} décisions extraites du HTML brut",
        }
    )
    print(f"[OK] BAM_TAUX_DIRECTEUR: {len(parsed)} décisions")

    # RPM T4 2026 & T3 2026
    save_binary(log, "BAM_RPM_T4_2026", f"{BASE}/content/download/855663/9217990/DEE-RPM-T4.pdf", "bam_rpm_t4_2026.pdf", "Rapport sur la politique monétaire T4 2026")
    save_binary(log, "BAM_RPM_T3_2026", f"{BASE}/content/download/851048/9186706/DEE_RPM_T3.pdf", "bam_rpm_t3_2026.pdf", "Rapport sur la politique monétaire T3 2026")


def collect_deposit_and_lending_rates(log: list[dict]) -> None:
    # 1. DAT 6M & 12M (try base + year=YYYY from 2000..2026)
    dat_url = f"{BASE}/export/blockcsv/643786/902f2f4548ee5ddb7717b14dbad8569e/03102740b6485a19ebc85c89f23ffc8a?block=03102740b6485a19ebc85c89f23ffc8a"
    header_dat = []
    seen_dat = set()
    rows_dat = []
    r0 = fetch(dat_url)
    h0, rs0 = parse_blockcsv_rows(r0.text)
    if h0:
        header_dat = h0
        for row in rs0:
            key = row[0]
            if key not in seen_dat:
                seen_dat.add(key)
                rows_dat.append(row)
    for yr in range(2000, 2027):
        try:
            ry = fetch(f"{dat_url}&year={yr}")
            hy, rsy = parse_blockcsv_rows(ry.text)
            for row in rsy:
                key = row[0]
                if key not in seen_dat:
                    seen_dat.add(key)
                    rows_dat.append(row)
        except Exception:
            pass
    dat_out = RAW_DIR / "bam_taux_dat.csv"
    with dat_out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(header_dat or ["mois", "dat_6m", "dat_12m"])
        w.writerows(rows_dat)
    log.append(
        {
            "source_id": "BAM_TAUX_DAT",
            "url": dat_url,
            "date_acces": TODAY,
            "status_code": 200,
            "bytes": dat_out.stat().st_size,
            "local_path": "01_raw/partie1_macro/bam/bam_taux_dat.csv",
            "statut": "OK",
            "notes": f"{len(rows_dat)} mois dédupliqués",
        }
    )
    print(f"[OK] BAM_TAUX_DAT: {len(rows_dat)} mois")

    # 2. Comptes sur carnet (1983-2026)
    carnet_url = f"{BASE}/export/blockcsv/643788/8e77b3bb422bb1fde8bad3a41a33987e/ff933bdb1ad2426a02cc8682577e808f?block=ff933bdb1ad2426a02cc8682577e808f"
    save_binary(log, "BAM_TAUX_CARNET", carnet_url, "bam_taux_carnet.csv", "Historique taux comptes sur carnet")

    # 3. Taux débiteurs pré-2018 (xlsx) + note méthodo 2018 (pdf)
    save_binary(
        log,
        "BAM_TAUX_DEB_PRE2018",
        f"{BASE}/content/download/602516/6656627/version/3/file/s%C3%A9rie+taux+d%C3%A9biteurs_fr.xlsx",
        "bam_taux_debiteurs_pre2018.xlsx",
        "Série mars 2010 - déc 2017",
    )
    save_binary(
        log,
        "BAM_TAUX_DEB_METHODO",
        f"{BASE}/content/download/19496/156658/version/2/file/methodologie-taux-debiteurs-2018+(2).pdf",
        "bam_methodologie_taux_debiteurs_2018.pdf",
        "Méthodologie réforme 2018",
    )

    # 4. Taux débiteurs post-2018: discover all blockcsv URLs from page
    td_page = f"{BASE}/Statistiques/Taux-d-interet/Taux-debiteurs"
    r_td = fetch(td_page)
    (RAW_DIR / "bam_taux_debiteurs_page.html").write_text(r_td.text, encoding="utf-8")
    # Single-block CSV links (contain ?block= and no commas)
    block_links = list(
        dict.fromkeys(
            re.findall(r'href=["\'](/export/blockcsv/[^"\',]+\?block=[^"\']+)["\']', r_td.text)
        )
    )
    print(f"Found {len(block_links)} single-block CSV links on Taux-debiteurs page")
    for idx, bl in enumerate(block_links, start=1):
        full = BASE + bl
        fname = f"bam_taux_debiteurs_m2018_b{idx}.csv"
        save_binary(log, f"BAM_TAUX_DEB_M2018_B{idx}", full, fname, "Bloc enquête trimestrielle taux débiteurs post-2018")


def collect_range_blockcsv(
    log: list[dict],
    source_id: str,
    base_url: str,
    filename: str,
    start_year: int,
    end_year: int,
    step_years: int = 2,
    notes: str = "",
) -> None:
    """Loop over [start_year, end_year] in chunks with startDate/endDate params."""
    header = []
    seen = set()
    all_rows = []
    sess = make_session()
    for y in range(start_year, end_year + 1, step_years):
        y2 = min(y + step_years - 1, end_year)
        u = f"{base_url}&startDate=01/01/{y}&endDate=31/12/{y2}"
        try:
            r = fetch(u, session=sess)
            h, rs = parse_blockcsv_rows(r.text)
            if h and not header:
                header = h
            for row in rs:
                key = tuple(row)
                if key not in seen:
                    seen.add(key)
                    all_rows.append(row)
        except Exception as exc:
            print(f"  [WARN] {source_id} {y}-{y2}: {exc}")
    out = RAW_DIR / filename
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if header:
            w.writerow(header)
        w.writerows(all_rows)
    log.append(
        {
            "source_id": source_id,
            "url": base_url,
            "date_acces": TODAY,
            "status_code": 200 if all_rows else None,
            "bytes": out.stat().st_size,
            "local_path": f"01_raw/partie1_macro/bam/{filename}",
            "statut": "OK" if all_rows else "EMPTY",
            "notes": f"{notes} | {len(all_rows)} lignes ({start_year}-{end_year})".strip(" |"),
        }
    )
    print(f"[OK] {source_id}: {len(all_rows)} lignes -> {filename}")


def _fetch_month_end_bdt(args: tuple[str, int, int]) -> tuple[str, list[str], list[list[str]], str]:
    base_url, year, month = args
    last_day = calendar.monthrange(year, month)[1]
    end_d = dt.date(year, month, last_day)
    if end_d > dt.date.today():
        end_d = dt.date.today()
    sess = make_session()
    for back in range(0, 8):
        d = end_d - dt.timedelta(days=back)
        ds = d.strftime("%d/%m/%Y")
        try:
            r = fetch(f"{base_url}&date={ds}", session=sess, timeout=20, retries=2)
            h, rs = parse_blockcsv_rows(r.text)
            data_rows = [row for row in rs if row and row[0].lower() != "total"]
            if data_rows:
                return f"{year}-{month:02d}", h, data_rows, d.isoformat()
        except Exception:
            pass
    return f"{year}-{month:02d}", [], [], ""


def _fetch_month_interventions(args: tuple[str, int, int]) -> tuple[str, list[str], list[list[str]]]:
    base_url, year, month = args
    # Use 15th of month (endpoint returns full month of daily rows)
    d = dt.date(year, month, min(15, calendar.monthrange(year, month)[1]))
    if d > dt.date.today():
        d = dt.date.today()
    ds = d.strftime("%d/%m/%Y")
    sess = make_session()
    try:
        r = fetch(f"{base_url}&date={ds}", session=sess, timeout=20, retries=2)
        h, rs = parse_blockcsv_rows(r.text)
        return f"{year}-{month:02d}", h, rs
    except Exception:
        return f"{year}-{month:02d}", [], []


def collect_money_market_and_bdt(log: list[dict]) -> None:
    # 1. TMP interbancaire (2000-2026)
    mmi_url = f"{BASE}/export/blockcsv/973/d3239ec6d067cd9381f137545720a6c9/ae14ce1a4ee29af53d5645f51bf0e97d?block=ae14ce1a4ee29af53d5645f51bf0e97d"
    collect_range_blockcsv(log, "BAM_TMP_MMI", mmi_url, "bam_tmp_interbancaire_raw.csv", 2000, 2026, step_years=1, notes="Marché monétaire interbancaire quotidien")

    # 2. MONIA (2020-2026)
    monia_url = f"{BASE}/export/blockcsv/566622/30551c1667f5f2004fb0019220d41795/4734c7b73113d8d72895a19090974066?block=4734c7b73113d8d72895a19090974066"
    collect_range_blockcsv(log, "BAM_MONIA", monia_url, "bam_monia_raw.csv", 2020, 2026, step_years=2, notes="Indice MONIA quotidien (créé en 2020)")

    # 3. Opérations principales & LT
    op_url = f"{BASE}/export/blockcsv/14735/eaca65126c0ec271f3142a04f9a692e6/93beb84adade119b669484a179643045?block=93beb84adade119b669484a179643045"
    collect_range_blockcsv(log, "BAM_OP_PRINCIPALES", op_url, "bam_operations_principales_raw.csv", 2000, 2026, step_years=2, notes="Avances à 7 jours / reprises")

    lt_url = f"{BASE}/export/blockcsv/15198/9a2c39c7d18a6c446450452d3dc89a06/ba85593d5ad3f637e1a29ad4d72cbb8f?block=ba85593d5ad3f637e1a29ad4d72cbb8f"
    collect_range_blockcsv(log, "BAM_OP_LT", lt_url, "bam_operations_lt_raw.csv", 2000, 2026, step_years=4, notes="Pensions livrées / prêts garantis / swaps LT")

    # 4. Encours des interventions BAM (daily per month) - probe first year
    enc_url = f"{BASE}/export/blockcsv/14410/7a663005f0c880f1b3532c74ae9ec6f3/9aed5623588c93380164912782f20761?block=9aed5623588c93380164912782f20761"
    first_yr_enc = None
    for y in range(2005, 2027):
        _, _, rs = _fetch_month_interventions((enc_url, y, 6))
        if rs:
            first_yr_enc = y
            break
    print(f"Encours interventions first non-empty year: {first_yr_enc}")
    if first_yr_enc:
        tasks = [
            (enc_url, y, m)
            for y in range(first_yr_enc, 2027)
            for m in range(1, 13)
            if not (y == 2026 and m > 12)
        ]
        header_enc = []
        seen_enc = set()
        rows_enc = []
        with ThreadPoolExecutor(max_workers=6) as ex:
            for ym, h, rs in ex.map(_fetch_month_interventions, tasks):
                if h and not header_enc:
                    header_enc = h
                for row in rs:
                    if row[0] not in seen_enc:
                        seen_enc.add(row[0])
                        rows_enc.append(row)
        out_enc = RAW_DIR / "bam_encours_interventions_raw.csv"
        with out_enc.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            if header_enc:
                w.writerow(header_enc)
            w.writerows(rows_enc)
        log.append(
            {
                "source_id": "BAM_ENCOURS_INTERV",
                "url": enc_url,
                "date_acces": TODAY,
                "status_code": 200,
                "bytes": out_enc.stat().st_size,
                "local_path": "01_raw/partie1_macro/bam/bam_encours_interventions_raw.csv",
                "statut": "OK",
                "notes": f"Historique quotidien depuis {first_yr_enc}, {len(rows_enc)} jours uniques",
            }
        )
        print(f"[OK] BAM_ENCOURS_INTERV: {len(rows_enc)} jours uniques (depuis {first_yr_enc})")

    # 5. FALB HTML inspection
    falb_url = f"{BASE}/Politique-Monetaire/Cadre-operationnel/Dispositif-d-intervention-sur-le-marche-monetaire/Facteurs-Autonomes-de-Liquidite-Bancaire-FALB"
    rf = fetch(falb_url)
    (RAW_DIR / "bam_falb_page.html").write_text(rf.text, encoding="utf-8")
    falb_links = re.findall(r'href=["\']([^"\']*(?:blockcsv|\.xlsx|\.xls|\.csv|\.pdf)[^"\']*)["\']', rf.text, re.I)
    falb_links = [x for x in falb_links if "apple.com" not in x and "microsoft.com" not in x]
    log.append(
        {
            "source_id": "BAM_FALB_PAGE",
            "url": falb_url,
            "date_acces": TODAY,
            "status_code": rf.status_code,
            "bytes": len(rf.content),
            "local_path": "01_raw/partie1_macro/bam/bam_falb_page.html",
            "statut": "PARTIEL" if not falb_links else "OK",
            "notes": f"Liens données détectés sur page FALB: {len(falb_links)}",
        }
    )
    print(f"[INFO] BAM_FALB_PAGE: {len(falb_links)} liens fichiers/CSV détectés")

    # 6. Courbe secondaire BDT fin de mois (probe first year 2000..2026)
    bdt_url = f"{BASE}/export/blockcsv/2340/c3367fcefc5f524397748201aee5dab8/e1d6b9bbf87f86f8ba53e8518e882982?block=e1d6b9bbf87f86f8ba53e8518e882982"
    first_yr_bdt = None
    for y in range(2000, 2027):
        _, _, rs, _ = _fetch_month_end_bdt((bdt_url, y, 6))
        if rs:
            first_yr_bdt = y
            break
    print(f"BDT secondary curve first non-empty year: {first_yr_bdt}")
    if first_yr_bdt:
        # Check earlier months of first_yr_bdt - 1 just in case
        start_y = max(2000, first_yr_bdt - 1)
        tasks = [(bdt_url, y, m) for y in range(start_y, 2027) for m in range(1, 13)]
        header_bdt = []
        rows_bdt = []
        months_ok = 0
        with ThreadPoolExecutor(max_workers=6) as ex:
            for ym, h, rs, obs_date in ex.map(_fetch_month_end_bdt, tasks):
                if h and not header_bdt:
                    header_bdt = h
                if rs:
                    months_ok += 1
                    for row in rs:
                        rows_bdt.append([ym, obs_date] + row)
        out_bdt = RAW_DIR / "bam_bdt_courbe_secondaire_eom_raw.csv"
        with out_bdt.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["ym", "obs_date"] + (header_bdt or ["echeance", "transaction", "tmp", "date_valeur"]))
            w.writerows(rows_bdt)
        log.append(
            {
                "source_id": "BAM_BDT_SECONDAIRE",
                "url": bdt_url,
                "date_acces": TODAY,
                "status_code": 200,
                "bytes": out_bdt.stat().st_size,
                "local_path": "01_raw/partie1_macro/bam/bam_bdt_courbe_secondaire_eom_raw.csv",
                "statut": "OK",
                "notes": f"Fin de mois: {months_ok} mois collectés ({len(rows_bdt)} points), 1ère année non vide ~{first_yr_bdt}",
            }
        )
        print(f"[OK] BAM_BDT_SECONDAIRE: {months_ok} mois, {len(rows_bdt)} points")

    # 7. Adjudications BDT (inspect page & check params)
    adj_page = f"{BASE}/Marches/Principaux-indicateurs/Marche-obligataire/Marche-des-bons-de-tresor/Marche-des-adjudications-des-bons-du-tresor/Resultats-des-emissions-de-bons-du-tresor"
    ra = fetch(adj_page)
    (RAW_DIR / "bam_adjudications_page.html").write_text(ra.text, encoding="utf-8")
    adj_inputs = list(dict.fromkeys(re.findall(r'<input[^>]*name=["\']([^"\']+)["\'][^>]*>', ra.text)))
    print(f"Adjudications inputs: {adj_inputs}")
    adj_url = f"{BASE}/export/blockcsv/1776/c84c024076969f9a943da18ad33b34d5/f8d362b3c0ed59471cdd44431682a04a?block=f8d362b3c0ed59471cdd44431682a04a"
    collect_range_blockcsv(log, "BAM_BDT_ADJUDICATIONS", adj_url, "bam_bdt_adjudications_raw.csv", 2000, 2026, step_years=2, notes=f"inputs={adj_inputs}")


def main() -> None:
    log: list[dict] = []
    print("=== [1/4] BAM Séries monétaires ===")
    collect_monetary_series(log)
    print("\n=== [2/4] BAM Inflation, Politique Monétaire & RPM ===")
    collect_inflation_and_policy(log)
    print("\n=== [3/4] BAM Taux dépôts & débiteurs ===")
    collect_deposit_and_lending_rates(log)
    print("\n=== [4/4] BAM Marché monétaire, liquidité & BDT ===")
    collect_money_market_and_bdt(log)

    LOG_FILE.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDone. Log saved to {LOG_FILE} ({len(log)} entries)")


if __name__ == "__main__":
    main()
