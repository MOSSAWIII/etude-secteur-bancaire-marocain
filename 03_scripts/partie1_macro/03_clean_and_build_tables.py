"""
03_clean_and_build_tables.py
Nettoyage strict et construction reproductible des 5 tables CSV standardisées (Partie 1) :
  - 02_clean/partie1_macro/macro_annuel.csv
  - 02_clean/partie1_macro/macro_trimestriel.csv
  - 02_clean/partie1_macro/monetaire_mensuel.csv
  - 02_clean/partie1_macro/taux_marches.csv
  - 02_clean/partie1_macro/projections_officielles.csv

Règles strictes :
  - UTF-8, séparateur ',', valeurs manquantes codées 'NA'
  - Unités standardisées en MDH et % (et x pour taux de couverture adjudications)
  - Aucune interpolation temporelle ni collage de bases comptables différentes
  - Seule interpolation autorisée : interpolation linéaire le long de la courbe secondaire BDT
    à une date donnée entre maturités résiduelles encadrantes (zéro extrapolation hors bornes)
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import json
import math
import re
import warnings
from pathlib import Path

import fitz
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[2]
RAW_BAM = ROOT / "01_raw" / "partie1_macro" / "bam"
RAW_HCP = ROOT / "01_raw" / "partie1_macro" / "hcp"
RAW_MEF = ROOT / "01_raw" / "partie1_macro" / "dtfe_mef"
RAW_BF = ROOT / "01_raw" / "partie1_macro" / "backfill_intl"
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

FR_MONTHS = {
    "janv": 1, "janvier": 1, "jan": 1,
    "févr": 2, "fevr": 2, "février": 2, "fevrier": 2, "fév": 2, "fev": 2,
    "mars": 3, "mar": 3,
    "avr": 4, "avril": 4,
    "mai": 5,
    "juin": 6, "jui": 6,
    "juill": 7, "juil": 7, "juillet": 7,
    "août": 8, "aout": 8, "aoû": 8,
    "sept": 9, "septembre": 9, "sep": 9,
    "oct": 10, "octobre": 10,
    "nov": 11, "novembre": 11,
    "déc": 12, "dec": 12, "décembre": 12, "decembre": 12,
}


def to_float_fr(val) -> float:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return np.nan
    s = str(val).strip()
    if s in ("", "-", "–", "ND", "nd", "N/A", "nan", "None"):
        return np.nan
    s = s.replace("\xa0", "").replace(" ", "").replace("%", "").replace("*", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return np.nan


def read_wdi_json(path: Path) -> pd.Series:
    """Read World Bank WDI JSON v2 -> pd.Series indexed by int year."""
    obj = json.loads(path.read_text(encoding="utf-8"))
    data = {}
    if isinstance(obj, list) and len(obj) >= 2 and isinstance(obj[1], list):
        for r in obj[1]:
            if r.get("value") is not None:
                data[int(r["date"])] = float(r["value"])
    return pd.Series(data, dtype=float).sort_index()


def read_dbnomics_series(path: Path) -> pd.Series:
    """Read DBnomics v22 JSON series -> pd.Series indexed by raw period string."""
    obj = json.loads(path.read_text(encoding="utf-8"))
    d0 = obj["series"]["docs"][0]
    data = {}
    for p, v in zip(d0["period"], d0["value"]):
        if v is None or v == "NA":
            data[str(p)] = np.nan
        else:
            try:
                data[str(p)] = float(v)
            except (ValueError, TypeError):
                data[str(p)] = np.nan
    return pd.Series(data, dtype=float).sort_index()


def to_eom(d) -> str:
    ts = pd.Timestamp(d)
    last_day = calendar.monthrange(ts.year, ts.month)[1]
    return f"{ts.year:04d}-{ts.month:02d}-{last_day:02d}"


def parse_fr_month_year(text: str) -> str | None:
    s = str(text).strip().lower().replace(".", "").replace("–", "-").replace(" ", "-")
    m = re.match(r"^([a-zéûîôàè]+)-(\d{4})$", s)
    if not m:
        return None
    mon = FR_MONTHS.get(m.group(1))
    if not mon:
        return None
    yr = int(m.group(2))
    last_day = calendar.monthrange(yr, mon)[1]
    return f"{yr:04d}-{mon:02d}-{last_day:02d}"


def parse_quarter_str(q: str) -> tuple[int, int] | None:
    s = str(q).strip().upper().replace(" ", "")
    m = re.match(r"^T([1-4])-?(\d{4})$", s)
    if m:
        return int(m.group(2)), int(m.group(1))
    m2 = re.match(r"^(\d{4})T([1-4])$", s)
    if m2:
        return int(m2.group(1)), int(m2.group(2))
    m3 = re.match(r"^(\d{4})-?Q([1-4])$", s)
    if m3:
        return int(m3.group(1)), int(m3.group(2))
    return None


def q_end_date(year: int, q: int) -> str:
    month = q * 3
    last_day = calendar.monthrange(year, month)[1]
    return f"{year:04d}-{month:02d}-{last_day:02d}"


def norm_label(s: str) -> str:
    s = str(s).replace("\xa0", " ").replace("\n", " ").strip().lower()
    s = re.sub(r"\s+", " ", s)
    for a, b in [("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ô", "o"), ("î", "i"), ("ç", "c"), ("’", "'")]:
        s = s.replace(a, b)
    return s


def read_bam_wide_excel(path: Path, sheet=0) -> pd.DataFrame:
    """Read BAM horizontal Excel (rows=items, cols=monthly dates) -> index=EOM date, cols=raw row labels."""
    df = pd.read_excel(path, sheet_name=sheet, header=None)
    date_row = None
    for ri in range(min(8, len(df))):
        row_vals = [x for x in df.iloc[ri, 1:10].tolist() if pd.notna(x)]
        hits = 0
        for v in row_vals:
            if isinstance(v, (dt.datetime, dt.date, pd.Timestamp)):
                hits += 1
            elif re.search(r"20\d{2}", str(v)):
                hits += 1
        if hits >= 2:
            date_row = ri
            break
    if date_row is None:
        raise RuntimeError(f"Could not find date row in {path.name}")

    dates = []
    valid_cols = []
    prev_ym: tuple[int, int] | None = None
    max_allowed_year = dt.date.today().year
    for ci in range(1, df.shape[1]):
        v = df.iloc[date_row, ci]
        if pd.isna(v):
            continue
        try:
            ts = pd.to_datetime(v)
            if ts.year > max_allowed_year and prev_ym is not None:
                py, pm = prev_ym
                exp_y, exp_m = (py + 1, 1) if pm == 12 else (py, pm + 1)
                if ts.month == exp_m and exp_y <= max_allowed_year:
                    print(
                        f"  [FIX HEADER TYPO] {path.name} col={ci}: "
                        f"{ts.date()} -> {exp_y:04d}-{exp_m:02d} (sequential header)"
                    )
                    ts = pd.Timestamp(exp_y, exp_m, 1)
            prev_ym = (ts.year, ts.month)
            d_str = to_eom(ts)
            dates.append(d_str)
            valid_cols.append(ci)
        except Exception:
            continue

    records: dict[str, list[float]] = {}
    for ri in range(date_row + 1, len(df)):
        raw_lbl = df.iloc[ri, 0]
        if pd.isna(raw_lbl):
            continue
        lbl = f"r{ri:02d}|{str(raw_lbl).replace(chr(10), ' ').strip()}"
        records[lbl] = [to_float_fr(df.iloc[ri, ci]) for ci in valid_cols]

    out = pd.DataFrame(records, index=dates)
    out.index.name = "date"
    # If duplicate month-end dates exist, keep last non-null
    out = out.groupby(level=0).last().sort_index()
    return out


def pick_col(df: pd.DataFrame, contains: str, startswith_row: str | None = None) -> pd.Series:
    c_norm = norm_label(contains)
    for col in df.columns:
        if startswith_row and not col.startswith(startswith_row):
            continue
        if c_norm in norm_label(col):
            return df[col]
    raise KeyError(f"Column matching '{contains}' (row={startswith_row}) not found in {list(df.columns)[:8]}...")


def read_hcp_wide_xlsx(path: Path, is_quarterly: bool = False) -> pd.DataFrame:
    """Read HCP data.gov.ma wide xlsx (col0=labels, row1=years or quarters)."""
    df = pd.read_excel(path, header=None)
    hdr_vals = df.iloc[1, 1:].tolist()
    valid_cols = []
    keys = []
    for ci, v in enumerate(hdr_vals, start=1):
        if pd.isna(v):
            continue
        if is_quarterly:
            pq = parse_quarter_str(str(v))
            if pq:
                keys.append(f"{pq[0]}-Q{pq[1]}")
                valid_cols.append(ci)
        else:
            try:
                yr = int(float(str(v).strip()))
                if 1990 <= yr <= 2030:
                    keys.append(yr)
                    valid_cols.append(ci)
            except Exception:
                pass
    recs = {}
    for ri in range(2, len(df)):
        raw_lbl = df.iloc[ri, 0]
        if pd.isna(raw_lbl):
            continue
        lbl = f"r{ri:02d}|{str(raw_lbl).replace(chr(160), ' ').strip()}"
        recs[lbl] = [to_float_fr(df.iloc[ri, ci]) for ci in valid_cols]
    out = pd.DataFrame(recs, index=keys).sort_index()
    return out


def read_hcp_single_row_b2007(path: Path) -> pd.Series:
    """Special parser for hcp_i_i3161_data.xlsx where col 0 holds year 2020."""
    df = pd.read_excel(path, header=None)
    data = {}
    for ci in range(df.shape[1]):
        try:
            yr = int(float(str(df.iloc[1, ci]).strip()))
            val = to_float_fr(df.iloc[2, ci])
            data[yr] = val
        except Exception:
            continue
    return pd.Series(data).sort_index()


def parse_bam_tdb_post2018_pdfs() -> pd.DataFrame:
    """Parse all 9 BAM TDB survey PDFs (T2-2018..T3-2026), preferring newest PDF on overlaps."""
    order = [
        "bam_tdb_t4_2018.pdf",
        "bam_tdb_t4_2019.pdf",
        "bam_tdb_t4_2020.pdf",
        "bam_tdb_t4_2021.pdf",
        "bam_tdb_t4_2022.pdf",
        "bam_tdb_t4_2023.pdf",
        "bam_tdb_t3_2024.pdf",
        "bam_tdb_t4_2025.pdf",
        "bam_tdb_t3_2026.pdf",
    ]
    label_map = [
        ("taux_deb_global_m2018_pct", lambda s: s == "global"),
        ("taux_deb_tresorerie_m2018_pct", lambda s: "comptes debiteurs" in s or "tresorerie" in s),
        ("taux_deb_equipement_m2018_pct", lambda s: "equipement" in s),
        ("taux_deb_immobilier_m2018_pct", lambda s: "immobilier" in s),
        ("taux_deb_conso_m2018_pct", lambda s: "consommation" in s),
        ("taux_deb_particuliers_m2018_pct", lambda s: s.startswith("particuliers")),
        ("taux_deb_enf_m2018_pct", lambda s: s in ("entreprises non financieres", "entreprises")),
        ("taux_deb_ge_m2018_pct", lambda s: "grandes entreprises" in s or s in ("ge", "ge*")),
        ("taux_deb_tpme_m2018_pct", lambda s: "tpme" in s),
    ]

    data_by_q: dict[str, dict[str, float]] = {}

    for fn in order:
        p = RAW_BAM / fn
        if not p.exists():
            continue
        doc = fitz.open(p)
        text = doc[0].get_text("text")
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

        # Find table start line containing "Taux débiteurs"
        start_idx = None
        for i, ln in enumerate(lines):
            if "taux débiteurs" in ln.lower() and ("%" in ln or "(en" in ln.lower()):
                start_idx = i + 1
                break
        if start_idx is None:
            print(f"[WARN] TDB table header not found in {fn}")
            continue

        # Collect quarter headers before "Global"
        q_headers = []
        scan_i = start_idx
        while scan_i < len(lines) and norm_label(lines[scan_i]) != "global":
            found_qs = re.findall(r"T[1-4]-?\d{4}", lines[scan_i].upper())
            for fq in found_qs:
                pq = parse_quarter_str(fq)
                if pq:
                    qs = f"{pq[0]}-Q{pq[1]}"
                    if qs not in q_headers:
                        q_headers.append(qs)
            scan_i += 1
        n_q = len(q_headers)
        if n_q == 0:
            print(f"[WARN] No quarters found in {fn}")
            continue

        # Walk lines from "Global" onward, grouping label tokens + numeric tokens
        i = scan_i
        seen_in_pdf = set()
        # Track whether we are inside "Particuliers" block (avoid overwriting "Comptes débiteurs" if repeated under Particuliers)
        in_secteur = False
        while i < len(lines):
            ln = lines[i]
            ln_n = norm_label(ln)
            if ln_n.startswith("note") or ln_n.startswith("*") or "source" in ln_n or "pour plus" in ln_n:
                break
            if "par secteur" in ln_n:
                in_secteur = True
                i += 1
                continue
            if "par objet" in ln_n:
                in_secteur = False
                i += 1
                continue
            if re.match(r"^\d+[,.]\d+", ln):
                i += 1
                continue

            # Combine multiline label (e.g., "Comptes débiteurs et crédits de" + "trésorerie")
            lbl_parts = [ln]
            j = i + 1
            while j < len(lines) and not re.match(r"^\d+[,.]\d+\*?\s*$", lines[j]) and not re.search(r"^\d+[,.]\d+\*?\s+\d+[,.]\d+", lines[j]):
                nxt_n = norm_label(lines[j])
                if any(k in nxt_n for k in ["par secteur", "par objet", "variation", "en %"]) or nxt_n.startswith("*"):
                    break
                # Stop if next line looks like a separate label that already matched
                if len(lbl_parts) >= 2:
                    break
                lbl_parts.append(lines[j])
                j += 1
            # Test full combined label and also single line
            vals: list[float] = []
            k = j
            while k < len(lines) and len(vals) < n_q:
                nums = re.findall(r"\d+[,.]\d+", lines[k])
                if nums:
                    for nm in nums:
                        if len(vals) < n_q:
                            vals.append(to_float_fr(nm))
                    k += 1
                else:
                    break

            if len(vals) == n_q:
                combined_n = norm_label(" ".join(lbl_parts))
                for col_name, matcher in label_map:
                    if col_name in seen_in_pdf:
                        continue
                    if col_name == "taux_deb_tresorerie_m2018_pct" and in_secteur:
                        continue
                    if col_name == "taux_deb_immobilier_m2018_pct" and in_secteur:
                        continue
                    if col_name == "taux_deb_conso_m2018_pct" and in_secteur:
                        continue
                    if matcher(combined_n):
                        # Guard: avoid matching "Entreprises non financières privées" before "Entreprises non financières"
                        if col_name == "taux_deb_enf_m2018_pct" and "prive" in combined_n:
                            continue
                        for qk, v in zip(q_headers, vals):
                            data_by_q.setdefault(qk, {})[col_name] = v
                        seen_in_pdf.add(col_name)
                        break
                i = k
            else:
                i += 1

        print(f"  TDB {fn}: q={q_headers[0]}..{q_headers[-1]} ({n_q}q) matched={len(seen_in_pdf)} cols")

    out = pd.DataFrame.from_dict(data_by_q, orient="index").sort_index()
    out.index.name = "trimestre"
    return out


def parse_bam_tdb_pre2018_xlsx() -> pd.DataFrame:
    df = pd.read_excel(RAW_BAM / "bam_taux_debiteurs_pre2018.xlsx", sheet_name=0, header=None)
    # Row 8 has years (merged), Row 9 has T1..T4
    years_ff = df.iloc[8].ffill()
    q_cols = []
    q_keys = []
    for ci in range(1, df.shape[1]):
        yr_raw = years_ff.iloc[ci]
        tq_raw = df.iloc[9, ci]
        if pd.notna(yr_raw) and pd.notna(tq_raw):
            m = re.match(r"^T([1-4])$", str(tq_raw).strip().upper())
            if m:
                try:
                    yr = int(float(str(yr_raw).strip()))
                    q_cols.append(ci)
                    q_keys.append(f"{yr}-Q{m.group(1)}")
                except Exception:
                    pass
    targets = {
        "taux_deb_global_pre2018_pct": ["taux global", "global"],
        "taux_deb_tresorerie_pre2018_pct": ["tresorerie", "debiteurs"],
        "taux_deb_equipement_pre2018_pct": ["equipement"],
        "taux_deb_immobilier_pre2018_pct": ["immobilier"],
        "taux_deb_conso_pre2018_pct": ["consommation"],
    }
    recs: dict[str, list[float]] = {}
    for ri in range(10, len(df)):
        lbl_n = norm_label(df.iloc[ri, 0])
        if not lbl_n or lbl_n == "nan":
            continue
        for cname, kws in targets.items():
            if cname in recs:
                continue
            if any(k in lbl_n for k in kws):
                recs[cname] = [to_float_fr(df.iloc[ri, ci]) for ci in q_cols]
                break
    out = pd.DataFrame(recs, index=q_keys).sort_index()
    out.index.name = "trimestre"
    return out


def build_monetaire_mensuel() -> pd.DataFrame:
    print("\n=== Building monetaire_mensuel.csv ===")
    dates = [to_eom(dt.date(y, m, 1)) for y in range(2000, 2027) for m in range(1, 13)]
    base = pd.DataFrame(index=dates)
    base.index.name = "date"

    t01 = read_bam_wide_excel(RAW_BAM / "bam_t01_bilan_bam.xlsx")
    t03 = read_bam_wide_excel(RAW_BAM / "bam_t03_bilan_banques.xlsx")
    t05 = read_bam_wide_excel(RAW_BAM / "bam_t05_opcvm_monetaires.xlsx")
    t06 = read_bam_wide_excel(RAW_BAM / "bam_t06_agregats_monnaie.xlsx")
    t08 = read_bam_wide_excel(RAW_BAM / "bam_t08_contreparties_m3.xlsx")
    t10 = read_bam_wide_excel(RAW_BAM / "bam_t10_creances_nettes_ac.xlsx")
    t12 = read_bam_wide_excel(RAW_BAM / "bam_t12_credit_par_objet.xlsx", sheet="crédit bancaire")
    t13 = read_bam_wide_excel(RAW_BAM / "bam_t13_credit_par_secteur.xlsx")
    t26 = read_bam_wide_excel(RAW_BAM / "bam_t26_opcvm_obligations.xlsx")

    # Agrégats & contreparties (MDH)
    base["m3_mdh"] = pick_col(t06, "m3", "r23|")
    base["circulation_fiduciaire_mdh"] = pick_col(t06, "circulation fiduciaire", "r03|")
    base["aor_mdh"] = pick_col(t08, "avoirs officiels de reserve", "r13|")
    base["aen_mdh"] = pick_col(t08, "creances nettes des id sur les non residents", "r12|")
    base["cnac_mdh"] = pick_col(t08, "creances nettes des idsur l'ac", "r08|")
    base["creances_economie_mdh"] = pick_col(t08, "creances sur l'economie", "r04|")

    # Bilan banques & BAM (MDH)
    base["banques_total_actif_mdh"] = pick_col(t03, "actif", "r03|")
    base["banques_titres_ac_bdt_mdh"] = pick_col(t10, "banques", "r16|")
    base["banques_depots_bam_mdh"] = pick_col(t03, "depots aupres de bam", "r07|")
    base["bam_creances_banques_mdh"] = pick_col(t01, "banques", "r06|")

    # Crédit bancaire par objet économique (T12)
    base["credit_total_mdh"] = pick_col(t12, "credit bancaire", "r03|")
    base["credit_tresorerie_mdh"] = pick_col(t12, "tresorerie", "r04|")
    base["credit_equipement_mdh"] = pick_col(t12, "equipement", "r05|")
    base["credit_immobilier_mdh"] = pick_col(t12, "credits immobiliers", "r06|")
    base["credit_conso_mdh"] = pick_col(t12, "consommation", "r10|")
    base["credit_ces_mdh"] = pick_col(t12, "creances en souffrance", "r14|")
    base["taux_ces_pct"] = (base["credit_ces_mdh"] / base["credit_total_mdh"]) * 100.0

    # Crédit bancaire par secteur institutionnel (T13)
    base["credit_snf_publiques_mdh"] = pick_col(t13, "societes non financieres publiques", "r08|")
    base["credit_snf_privees_mdh"] = pick_col(t13, "societes non financieres privees", "r10|")
    # Ménages = Particuliers & MRE + Entrepreneurs individuels (hors ISBLSM)
    part_mre = pick_col(t13, "particuliers", "r12|")
    ent_ind = pick_col(t13, "entrepreneurs individuels", "r13|")
    base["credit_menages_mdh"] = part_mre + ent_ind
    base["credit_asf_mdh"] = pick_col(t13, "autres societes financieres", "r15|")

    # Dépôts bancaires (T06 / T03)
    base["depots_dav_mdh"] = pick_col(t06, "depots a vue aupres des banques", "r08|")
    base["depots_carnet_mdh"] = pick_col(t06, "comptes d'epargne aupres des banques", "r13|")
    base["depots_dat_mdh"] = pick_col(t06, "comptes a terme et bons de caisse aupres des banques", "r16|")
    dep_dev = pick_col(t06, "depots en devises", "r18|").fillna(0.0)
    # Total dépôts bancaires (DAV + carnet + DAT + devises, en gardant NA avant déc 2001)
    tot_dep = base["depots_dav_mdh"] + base["depots_carnet_mdh"] + base["depots_dat_mdh"] + dep_dev
    base["depots_bancaires_total_mdh"] = tot_dep

    # OPCVM (BAM T05 & T26 — Actif total en MDH)
    base["opcvm_monetaires_encours_mdh"] = pick_col(t05, "actif", "r04|")
    base["opcvm_obligations_encours_mdh"] = pick_col(t26, "actif", "r03|")

    # IPC Base 2017 mensuel (HCP i_i4166)
    df_ipc = pd.read_excel(RAW_HCP / "hcp_i_i4166_data.xlsx", header=None)
    ipc_hdrs = df_ipc.iloc[1].tolist()
    ens = df_ipc[
        df_ipc.iloc[:, 0].astype(str).str.contains("National", na=False)
        & df_ipc.iloc[:, 1].astype(str).str.contains("GENERAL", case=False, na=False)
    ]
    ipc_map = {}
    if len(ens) > 0:
        row_ipc = ens.iloc[0]
        for ci in range(2, df_ipc.shape[1]):
            dt_eom = parse_fr_month_year(str(ipc_hdrs[ci]))
            if dt_eom:
                ipc_map[dt_eom] = to_float_fr(row_ipc.iloc[ci])
    base["ipc_indice_b2017"] = base.index.map(ipc_map)
    base["ipc_ga_hcp_calc_pct"] = base["ipc_indice_b2017"].pct_change(12, fill_method=None) * 100.0

    # Inflation & inflation sous-jacente mensuelles (BAM Excel depuis 2018-01)
    df_inf = pd.read_excel(RAW_BAM / "bam_inflation_sous_jacente.xlsx", sheet_name=0)
    df_inf["date"] = pd.to_datetime(df_inf.iloc[:, 0], errors="coerce").dropna().apply(to_eom)
    df_inf = df_inf.dropna(subset=["date"]).set_index("date")
    base["ipc_ga_pct"] = pd.to_numeric(df_inf.iloc[:, 1], errors="coerce")
    base["inflation_sous_jacente_ga_pct"] = pd.to_numeric(df_inf.iloc[:, 2], errors="coerce")

    # Sprint 1A-bis : IPC mensuel long FMI IFS (M.MA.PCPI_IX via DBnomics, 1957-01..2025-06)
    ifs_cpi = read_dbnomics_series(RAW_BF / "imf_ifs_cpi_monthly.json")
    ifs_cpi.index = [to_eom(f"{p}-01") for p in ifs_cpi.index]
    ifs_cpi = ifs_cpi.sort_index()
    ifs_cpi_ga = ifs_cpi.pct_change(12, fill_method=None) * 100.0
    base["ipc_ga_hist_mensuel_pct"] = ifs_cpi_ga.reindex(base.index)

    out = base.round(4)
    out.to_csv(CLEAN_DIR / "monetaire_mensuel.csv", encoding="utf-8", na_rep="NA")
    print(f"  saved monetaire_mensuel.csv: shape={out.shape}")
    return out


def interpolate_bdt_curve(rows_df: pd.DataFrame) -> pd.DataFrame:
    """Linear interpolation of secondary BDT yields at exact residual tenors (days). Zero extrapolation."""
    tenors = {
        "bdt_13s_pct": 91,
        "bdt_26s_pct": 182,
        "bdt_52s_pct": 364,
        "bdt_2a_pct": 730,
        "bdt_5a_pct": 1826,
        "bdt_10a_pct": 3652,
        "bdt_15a_pct": 5479,
        "bdt_30a_pct": 10957,
    }
    records = []
    for ym, grp in rows_df.groupby("ym"):
        obs_date = str(grp["obs_date"].iloc[0])
        pts = []
        for _, r in grp.iterrows():
            ech = pd.to_datetime(r["echeance"], dayfirst=True, errors="coerce")
            val_d = pd.to_datetime(r["date_valeur"], dayfirst=True, errors="coerce")
            rate = to_float_fr(r["tmp_pct"])
            if pd.notna(ech) and pd.notna(val_d) and pd.notna(rate):
                days = (ech - val_d).days
                if days > 0:
                    pts.append((days, rate))
        if not pts:
            continue
        # Deduplicate identical residual maturities by simple average
        pt_df = pd.DataFrame(pts, columns=["days", "rate"]).groupby("days", as_index=False)["rate"].mean().sort_values("days")
        xs = pt_df["days"].to_numpy()
        ys = pt_df["rate"].to_numpy()
        y_min, y_max = xs[0], xs[-1]
        ts = pd.to_datetime(ym + "-01")
        rec = {"date": to_eom(ts), "bdt_curve_obs_date": obs_date}
        for col, target_d in tenors.items():
            if y_min <= target_d <= y_max:
                rec[col] = round(float(np.interp(target_d, xs, ys)), 4)
            else:
                rec[col] = np.nan
        records.append(rec)
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records).set_index("date").sort_index()


def build_taux_marches(mon_df: pd.DataFrame) -> pd.DataFrame:
    print("\n=== Building taux_marches.csv ===")
    dates = [to_eom(dt.date(y, m, 1)) for y in range(2000, 2027) for m in range(1, 13)]
    base = pd.DataFrame(index=dates)
    base.index.name = "date"

    # 1. Taux directeur & réserve obligatoire (BAM historique des décisions)
    dec = pd.read_csv(RAW_BAM / "bam_historique_decisions.csv", encoding="utf-8")
    dec["d"] = pd.to_datetime(dec["date"], dayfirst=True, errors="coerce")
    dec["td"] = dec["taux_directeur"].apply(to_float_fr)
    dec["ro"] = dec["ratio_reserve_obligatoire"].apply(to_float_fr)
    dec = dec.dropna(subset=["d"]).sort_values("d")
    first_dec_d = dec["d"].iloc[0]
    td_vals, ro_vals = [], []
    for ds in dates:
        dt_end = pd.Timestamp(ds)
        if dt_end < first_dec_d:
            td_vals.append(np.nan)
            ro_vals.append(np.nan)
        else:
            sub = dec[dec["d"] <= dt_end]
            td_vals.append(sub["td"].iloc[-1] if len(sub) else np.nan)
            ro_vals.append(sub["ro"].iloc[-1] if len(sub) else np.nan)
    base["taux_directeur_pct"] = td_vals
    base["reserve_obligatoire_pct"] = ro_vals

    # Sprint 1A-bis : Taux directeur long (2000-01 .. 2026-12), colonne dédiée sans modifier taux_directeur_pct
    #   - 2000-01..2000-12 : 5.00% (BAM Rapport annuel 2000, p. 79 & p. 173, taux des avances à 7 jours)
    #   - 2001-01..2006-11 : BIS WS_CBPOL D.MA (fin de mois, via DBnomics)
    #   - 2006-12..2026-12 : copie exacte de taux_directeur_pct (BAM officiel)
    bis_d = read_dbnomics_series(RAW_BF / "bis_cbpol_daily.json").dropna()
    bis_d.index = [to_eom(p) for p in bis_d.index]
    bis_eom = bis_d.groupby(level=0).last()
    td_long = []
    for ds, td_bam in zip(dates, td_vals):
        if ds <= "2000-12-31":
            td_long.append(5.00)
        elif ds < "2006-12-31":
            td_long.append(float(bis_eom.loc[ds]) if ds in bis_eom.index else np.nan)
        else:
            td_long.append(td_bam)
    base["taux_directeur_long_pct"] = td_long

    # 2. TMP interbancaire (daily -> monthly mean & eom)
    tmp_raw = pd.read_csv(RAW_BAM / "bam_tmp_interbancaire_raw.csv", sep=";", encoding="utf-8")
    tmp_raw["d"] = pd.to_datetime(tmp_raw.iloc[:, 0], dayfirst=True, errors="coerce")
    tmp_raw["tmp"] = tmp_raw.iloc[:, 1].apply(to_float_fr)
    tmp_raw = tmp_raw.dropna(subset=["d", "tmp"]).sort_values("d")
    tmp_raw["date"] = tmp_raw["d"].apply(to_eom)
    base["tmp_interbancaire_moy_pct"] = tmp_raw.groupby("date")["tmp"].mean()
    base["tmp_interbancaire_eom_pct"] = tmp_raw.groupby("date")["tmp"].last()

    # 3. MONIA (daily -> monthly mean & eom)
    mon_raw = pd.read_csv(RAW_BAM / "bam_monia_raw.csv", sep=";", encoding="utf-8")
    mon_raw["d"] = pd.to_datetime(mon_raw.iloc[:, 2], dayfirst=True, errors="coerce")
    mon_raw["monia"] = mon_raw.iloc[:, 0].apply(to_float_fr)
    mon_raw = mon_raw.dropna(subset=["d", "monia"]).sort_values("d")
    mon_raw["date"] = mon_raw["d"].apply(to_eom)
    base["monia_moy_pct"] = mon_raw.groupby("date")["monia"].mean()
    base["monia_eom_pct"] = mon_raw.groupby("date")["monia"].last()

    # 4. Interventions BAM (encours quotidiens -> moyennes mensuelles MDH)
    enc_raw = pd.read_csv(RAW_BAM / "bam_encours_interventions_raw.csv", sep=";", encoding="utf-8")
    enc_raw["d"] = pd.to_datetime(enc_raw.iloc[:, 0], dayfirst=True, errors="coerce")
    enc_cols_map = {
        "interventions_avances_7j_moy_mdh": 1,
        "interventions_reprises_7j_moy_mdh": 2,
        "interventions_avances_24h_moy_mdh": 3,
        "interventions_facilites_depots_24h_moy_mdh": 4,
        "interventions_pensions_lt_moy_mdh": 5,
        "interventions_prets_garantis_lt_moy_mdh": 6,
        "interventions_swap_change_moy_mdh": 7,
        "interventions_bam_total_moy_mdh": 8,
    }
    enc_num = pd.DataFrame({"d": enc_raw["d"]})
    for k, ci in enc_cols_map.items():
        enc_num[k] = enc_raw.iloc[:, ci].apply(to_float_fr)
    # Keep rows where at least one intervention column is numeric; '-' inside active rows = 0
    active_mask = enc_num[list(enc_cols_map.keys())].notna().any(axis=1)
    enc_active = enc_num[active_mask].copy()
    for k in enc_cols_map:
        enc_active[k] = enc_active[k].fillna(0.0)
    enc_active["date"] = enc_active["d"].apply(to_eom)
    for k in enc_cols_map:
        base[k] = enc_active.groupby("date")[k].mean()
    # Proxy bilanciel mensuel (T01 créances BAM sur banques, dès déc. 2001)
    base["bam_refinancement_bilan_eom_mdh"] = mon_df["bam_creances_banques_mdh"]

    # 5. Coût des dépôts : DAT 6M/12M & Comptes sur carnet
    dat_raw = pd.read_csv(RAW_BAM / "bam_taux_dat.csv", sep=";", encoding="utf-8")
    dat_map_6, dat_map_12 = {}, {}
    for _, r in dat_raw.iterrows():
        eom = parse_fr_month_year(str(r.iloc[0]))
        if eom:
            dat_map_6[eom] = to_float_fr(r.iloc[1])
            dat_map_12[eom] = to_float_fr(r.iloc[2])
    base["taux_dat_6m_pct"] = base.index.map(dat_map_6)
    base["taux_dat_12m_pct"] = base.index.map(dat_map_12)

    car_lines = [ln for ln in (RAW_BAM / "bam_taux_carnet.csv").read_text(encoding="utf-8", errors="replace").splitlines() if ";" in ln and re.match(r"^\d{2}/\d{2}/\d{4}", ln)]
    car_rows = []
    for ln in car_lines:
        parts = list(csv.reader([ln], delimiter=";"))[0]
        if len(parts) >= 3:
            d1 = pd.to_datetime(parts[0], dayfirst=True, errors="coerce")
            d2 = pd.to_datetime(parts[1], dayfirst=True, errors="coerce")
            rt = to_float_fr(parts[2])
            if pd.notna(d1) and pd.notna(d2) and pd.notna(rt):
                car_rows.append((d1, d2, rt))
    car_vals = []
    for ds in dates:
        dt_end = pd.Timestamp(ds)
        hit = np.nan
        for d1, d2, rt in car_rows:
            if d1 <= dt_end <= d2:
                hit = rt
                break
        car_vals.append(hit)
    base["taux_carnet_pct"] = car_vals

    # 6. Courbe secondaire BDT fin de mois (interpolée linéairement, sans extrapolation)
    bdt_path = RAW_BAM / "bam_bdt_courbe_secondaire_eom_raw.csv"
    if bdt_path.exists() and bdt_path.stat().st_size > 100:
        bdt_raw = pd.read_csv(bdt_path, sep=";", encoding="utf-8")
        bdt_interp = interpolate_bdt_curve(bdt_raw)
        for c in bdt_interp.columns:
            base[c] = bdt_interp[c]
    else:
        for c in ["bdt_curve_obs_date", "bdt_13s_pct", "bdt_26s_pct", "bdt_52s_pct", "bdt_2a_pct", "bdt_5a_pct", "bdt_10a_pct", "bdt_15a_pct", "bdt_30a_pct"]:
            base[c] = np.nan

    # 7. Adjudications BDT mensuelles (si collectées)
    adj_path = RAW_BAM / "bam_bdt_adjudications_raw.csv"
    if adj_path.exists() and adj_path.stat().st_size > 200:
        adj_raw = pd.read_csv(adj_path, sep=";", encoding="utf-8")
        if len(adj_raw) > 0:
            adj_raw["d"] = pd.to_datetime(adj_raw.iloc[:, 1], dayfirst=True, errors="coerce")
            adj_raw["propose"] = adj_raw.iloc[:, 4].apply(to_float_fr)
            adj_raw["adjuge"] = adj_raw.iloc[:, 7].apply(to_float_fr)
            adj_raw = adj_raw.dropna(subset=["d"])
            adj_raw["date"] = adj_raw["d"].apply(to_eom)
            g = adj_raw.groupby("date")[["propose", "adjuge"]].sum(min_count=1)
            base["bdt_adj_propose_mdh"] = g["propose"]
            base["bdt_adj_adjuge_mdh"] = g["adjuge"]
            base["bdt_adj_taux_couverture_x"] = np.where(
                base["bdt_adj_adjuge_mdh"] > 0,
                base["bdt_adj_propose_mdh"] / base["bdt_adj_adjuge_mdh"],
                np.nan,
            )
    else:
        base["bdt_adj_propose_mdh"] = np.nan
        base["bdt_adj_adjuge_mdh"] = np.nan
        base["bdt_adj_taux_couverture_x"] = np.nan

    num_cols = [c for c in base.columns if c != "bdt_curve_obs_date"]
    base[num_cols] = base[num_cols].round(4)
    base.to_csv(CLEAN_DIR / "taux_marches.csv", encoding="utf-8", na_rep="NA")
    print(f"  saved taux_marches.csv: shape={base.shape}")
    return base


def build_macro_trimestriel() -> pd.DataFrame:
    print("\n=== Building macro_trimestriel.csv ===")
    q_keys = [f"{y}-Q{q}" for y in range(2007, 2027) for q in range(1, 5) if not (y == 2026 and q > 3)]
    base = pd.DataFrame({"date_fin_trimestre": [q_end_date(int(qk[:4]), int(qk[-1])) for qk in q_keys]}, index=q_keys)
    base.index.name = "trimestre"

    # HCP Base 2014 trimestriel (2014-Q1 .. 2026-Q2)
    h75 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4275_data.xlsx", is_quarterly=True)
    h76 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4276_data.xlsx", is_quarterly=True)
    h77 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4277_data.xlsx", is_quarterly=True)
    h79 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4279_data.xlsx", is_quarterly=True)

    base["pib_nominal_b2014_mdh"] = pick_col(h75, "produit interieur brut", "r02|")
    base["fbcf_nominal_b2014_mdh"] = pick_col(h75, "formation brute de capital fixe", "r07|")

    base["pib_vol_chaine_cvs_b2014_mdh"] = pick_col(h76, "produit interieur brut", "r02|")
    base["pib_reel_ga_b2014_pct"] = base["pib_vol_chaine_cvs_b2014_mdh"].pct_change(4, fill_method=None) * 100.0

    di_vol = (
        pick_col(h76, "consommation finale des menages", "r04|")
        + pick_col(h76, "consommation finale des administrations", "r05|")
        + pick_col(h76, "cf isbl", "r06|")
        + pick_col(h76, "formation brute de capital", "r07|")
    )
    base["demande_interieure_vol_cvs_b2014_mdh"] = di_vol
    base["demande_interieure_ga_b2014_pct"] = base["demande_interieure_vol_cvs_b2014_mdh"].pct_change(4, fill_method=None) * 100.0

    base["fbc_vol_cvs_b2014_mdh"] = pick_col(h76, "formation brute de capital", "r07|")
    base["fbc_ga_b2014_pct"] = base["fbc_vol_cvs_b2014_mdh"].pct_change(4, fill_method=None) * 100.0

    # VA agricole & VA non agricole CVS volume chaîné (i_i4279)
    va_agri = pick_col(h79, "agriculture", "r02|")
    va_prim = pick_col(h79, "secteur primaire", "r31|")
    va_sec = pick_col(h79, "secteur secondaire", "r32|")
    va_tert = pick_col(h79, "secteur tertiaire", "r33|")
    base["va_agricole_vol_cvs_b2014_mdh"] = va_agri
    base["va_agricole_ga_b2014_pct"] = base["va_agricole_vol_cvs_b2014_mdh"].pct_change(4, fill_method=None) * 100.0
    base["va_non_agricole_vol_cvs_b2014_mdh"] = va_sec + va_tert
    base["va_non_agricole_ga_b2014_pct"] = base["va_non_agricole_vol_cvs_b2014_mdh"].pct_change(4, fill_method=None) * 100.0

    # RNBD, Epargne nationale brute, Capacité/besoin de financement (i_i4277)
    base["rnbd_b2014_mdh"] = pick_col(h77, "revenu national brut disponible", "r07|")
    base["epargne_nationale_b2014_mdh"] = pick_col(h77, "epargne nationale brute", "r02|")
    base["taux_epargne_b2014_pct"] = (base["epargne_nationale_b2014_mdh"] / base["pib_nominal_b2014_mdh"]) * 100.0
    # Capacité (+) / Besoin (-) de financement = Epargne nationale - FBC (approximé FBCF + var stocks + acquis. objets valeur)
    var_st = pick_col(h75, "variation de stocks", "r08|").fillna(0.0)
    obj_val = pick_col(h75, "acquisition objets valeur", "r09|").fillna(0.0)
    fbc_nom = base["fbcf_nominal_b2014_mdh"] + var_st + obj_val
    base["capacite_besoin_fin_b2014_pct_pib"] = ((base["epargne_nationale_b2014_mdh"] - fbc_nom) / base["pib_nominal_b2014_mdh"]) * 100.0

    # Dette du Trésor trimestrielle DTFE (2007-Q1 .. 2022-Q4)
    dd = pd.read_excel(RAW_MEF / "mef_dette-tresor-trimestriel.xls", sheet_name="ST2007-2022T4", header=None)
    q_map_tot, q_map_int, q_map_ext = {}, {}, {}
    for ci in range(1, dd.shape[1]):
        pq = parse_quarter_str(str(dd.iloc[2, ci]))
        if not pq:
            continue
        qk = f"{pq[0]}-Q{pq[1]}"
        tot = to_float_fr(dd.iloc[5, ci])
        ct_int = to_float_fr(dd.iloc[7, ci])
        mlt_int = to_float_fr(dd.iloc[10, ci])
        mlt_ext = to_float_fr(dd.iloc[11, ci])
        if pd.notna(tot):
            q_map_tot[qk] = tot
            q_map_int[qk] = (ct_int if pd.notna(ct_int) else 0.0) + (mlt_int if pd.notna(mlt_int) else 0.0)
            q_map_ext[qk] = mlt_ext if pd.notna(mlt_ext) else np.nan
    base["dette_tresor_totale_mdh"] = base.index.map(q_map_tot)
    base["dette_tresor_interieure_mdh"] = base.index.map(q_map_int)
    base["dette_tresor_exterieure_mdh"] = base.index.map(q_map_ext)

    # Taux débiteurs BAM (pré-2018 vs réforme 2018)
    tdb_pre = parse_bam_tdb_pre2018_xlsx()
    for c in tdb_pre.columns:
        base[c] = tdb_pre[c]

    tdb_m2018 = parse_bam_tdb_post2018_pdfs()
    for c in tdb_m2018.columns:
        base[c] = tdb_m2018[c]

    num_cols = [c for c in base.columns if c != "date_fin_trimestre"]
    base[num_cols] = base[num_cols].round(4)
    base.to_csv(CLEAN_DIR / "macro_trimestriel.csv", encoding="utf-8", na_rep="NA")
    print(f"  saved macro_trimestriel.csv: shape={base.shape}")
    return base


def build_macro_annuel(mon_df: pd.DataFrame, q_df: pd.DataFrame, tm_df: pd.DataFrame) -> pd.DataFrame:
    print("\n=== Building macro_annuel.csv ===")
    years = list(range(2000, 2027))
    base = pd.DataFrame({"date": [f"{y}-12-31" for y in years]}, index=years)
    base.index.name = "annee"

    # HCP Base 2014 annuel (2014-2025)
    h72 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4272_data.xlsx", is_quarterly=False)
    h71 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4271_data.xlsx", is_quarterly=False)
    h68 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4268_data.xlsx", is_quarterly=False)

    base["pib_nominal_b2014_mdh"] = pick_col(h72, "produit interieur brut", "r02|")
    pib_vol_14 = pick_col(h71, "produit interieur brut", "r02|")
    # Croissance annuelle en volume aux prix de l'année précédente chaînés : (V_t / V_{t-1} - 1)*100
    base["pib_reel_croiss_b2014_pct"] = pib_vol_14.pct_change(fill_method=None) * 100.0
    va_agri_vol_14 = pick_col(h71, "agriculture et sylviculture", "r04|")
    base["va_agricole_croiss_b2014_pct"] = va_agri_vol_14.pct_change(fill_method=None) * 100.0
    va_sec_14 = pick_col(h71, "activites secondaires", "r06|")
    va_tert_14 = pick_col(h71, "activites tertiaires", "r12|")
    base["va_non_agricole_croiss_b2014_pct"] = (va_sec_14 + va_tert_14).pct_change(fill_method=None) * 100.0

    base["fbcf_nominal_b2014_mdh"] = pick_col(h68, "total", "r02|")
    base["taux_investissement_fbcf_b2014_pct"] = (base["fbcf_nominal_b2014_mdh"] / base["pib_nominal_b2014_mdh"]) * 100.0

    # Sommes annuelles complètes (4 trimestres) depuis macro_trimestriel.csv Base 2014
    q_full = q_df.copy()
    q_full["yr"] = q_full.index.str[:4].astype(int)
    q_cnt = q_full.dropna(subset=["pib_nominal_b2014_mdh"]).groupby("yr").size()
    full_yrs = q_cnt[q_cnt == 4].index
    q_sum = q_full[q_full["yr"].isin(full_yrs)].groupby("yr").sum(numeric_only=True)
    base["epargne_nationale_b2014_mdh"] = q_sum["epargne_nationale_b2014_mdh"]
    base["taux_epargne_b2014_pct"] = (base["epargne_nationale_b2014_mdh"] / base["pib_nominal_b2014_mdh"]) * 100.0
    # Besoin/capacité de financement (somme trimestrielle pondérée / PIB annuel)
    q_h75 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i4275_data.xlsx", is_quarterly=True)
    fbc_q = (
        pick_col(q_h75, "formation brute de capital fixe", "r07|")
        + pick_col(q_h75, "variation de stocks", "r08|").fillna(0.0)
        + pick_col(q_h75, "acquisition objets valeur", "r09|").fillna(0.0)
    )
    fbc_q.index = pd.Index([int(str(x)[:4]) for x in fbc_q.index])
    fbc_ann = fbc_q.groupby(level=0).agg(["sum", "count"])
    fbc_ann_full = fbc_ann.loc[fbc_ann["count"] == 4, "sum"]
    base["taux_investissement_fbc_b2014_pct"] = (fbc_ann_full / base["pib_nominal_b2014_mdh"]) * 100.0
    base["capacite_besoin_fin_b2014_pct_pib"] = ((base["epargne_nationale_b2014_mdh"] - fbc_ann_full) / base["pib_nominal_b2014_mdh"]) * 100.0

    di_nom_q = (
        pick_col(q_h75, "consommation finale des menages", "r04|")
        + pick_col(q_h75, "consommation finale des administrations", "r05|")
        + pick_col(q_h75, "cf isbl", "r06|")
        + pick_col(q_h75, "formation brute de capital fixe", "r07|")
        + pick_col(q_h75, "variation de stocks", "r08|").fillna(0.0)
        + pick_col(q_h75, "acquisition objets valeur", "r09|").fillna(0.0)
    )
    di_nom_q.index = pd.Index([int(str(x)[:4]) for x in di_nom_q.index])
    di_nom_ann = di_nom_q.groupby(level=0).agg(["sum", "count"])
    base["demande_interieure_b2014_mdh"] = di_nom_ann.loc[di_nom_ann["count"] == 4, "sum"]

    di_vol_ann = q_full[q_full["yr"].isin(full_yrs)].groupby("yr")["demande_interieure_vol_cvs_b2014_mdh"].sum()
    base["demande_interieure_croiss_b2014_pct"] = di_vol_ann.pct_change(fill_method=None) * 100.0

    # HCP Base 2007 annuel (strictement séparé, colonnes _b2007)
    # Note critique prouvée dans les bruts HCP Base 2007 :
    #   - 2007-2013 : encours aux prix constants de 2007 -> croissance = (V_t / V_{t-1} - 1) * 100
    #   - 2014-2020 : encours aux prix de l'année précédente (non chaînés) -> croissance = (V_t / N_{t-1} - 1) * 100
    pib_nom_07 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i3211_data.xlsx", is_quarterly=False)
    pib_vol_07 = read_hcp_single_row_b2007(RAW_HCP / "hcp_i_i3161_data.xlsx")
    va_vol_07 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i3162_data.xlsx", is_quarterly=False)
    va_nom_07 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i3142_data.xlsx", is_quarterly=False)
    fbcf_nom_07 = read_hcp_wide_xlsx(RAW_HCP / "hcp_i_i1448_data.xlsx", is_quarterly=False)

    pib_nom_07_s = pick_col(pib_nom_07, "total", "r02|")
    base["pib_nominal_b2007_mdh"] = pib_nom_07_s

    def calc_b2007_growth(vol_s: pd.Series, nom_s: pd.Series) -> pd.Series:
        out_g = {}
        for yr in sorted(vol_s.index):
            if (yr - 1) not in vol_s.index or pd.isna(vol_s.get(yr)):
                continue
            if yr <= 2013:
                denom = vol_s.get(yr - 1)
            else:
                denom = nom_s.get(yr - 1)
            if pd.notna(denom) and denom > 0:
                out_g[yr] = (vol_s.loc[yr] / denom - 1.0) * 100.0
        return pd.Series(out_g)

    va_agri_v07 = pick_col(va_vol_07, "agriculture", "r03|")
    va_tot_v07 = pick_col(va_vol_07, "total", "r02|")
    va_agri_n07 = pick_col(va_nom_07, "agriculture", "r03|")
    va_tot_n07 = pick_col(va_nom_07, "total", "r02|")

    base["pib_reel_croiss_b2007_pct"] = calc_b2007_growth(pib_vol_07, pib_nom_07_s)
    base["va_agricole_croiss_b2007_pct"] = calc_b2007_growth(va_agri_v07, va_agri_n07)
    base["va_non_agricole_croiss_b2007_pct"] = calc_b2007_growth(va_tot_v07 - va_agri_v07, va_tot_n07 - va_agri_n07)
    base["fbcf_nominal_b2007_mdh"] = pick_col(fbcf_nom_07, "total", "r02|")
    base["taux_investissement_b2007_pct"] = (base["fbcf_nominal_b2007_mdh"] / base["pib_nominal_b2007_mdh"]) * 100.0

    # Inflation moyenne annuelle (uniquement années complètes de 12 mois)
    mon_y = mon_df.copy()
    mon_y["yr"] = mon_y.index.str[:4].astype(int)
    for src_col, dst_col in [
        ("ipc_ga_pct", "ipc_ga_moy_annuelle_pct"),
        ("ipc_ga_hcp_calc_pct", "ipc_ga_hcp_moy_annuelle_pct"),
        ("inflation_sous_jacente_ga_pct", "inflation_sous_jacente_moy_annuelle_pct"),
    ]:
        agg = mon_y.groupby("yr")[src_col].agg(["mean", "count"])
        base[dst_col] = agg.loc[agg["count"] == 12, "mean"]

    # Dette du Trésor (2007-2022 depuis MEF Excel T4 ; 2023-2025 depuis BAM RPM T4 2026 Tableau 4.4 source DTFE)
    q4 = q_df[q_df.index.str.endswith("-Q4")].copy()
    q4.index = q4.index.str[:4].astype(int)
    base["dette_tresor_totale_mdh"] = q4["dette_tresor_totale_mdh"]
    base["dette_tresor_interieure_mdh"] = q4["dette_tresor_interieure_mdh"]
    base["dette_tresor_exterieure_mdh"] = q4["dette_tresor_exterieure_mdh"]
    # Complément officiel 2023-2025 (BAM RPM T4 2026 p.43, Tableau 4.4 source MEF/DTFE, en MMDH -> *1000 MDH)
    rpm_t44 = {
        2023: (1016700.0, 763000.0, 253600.0),
        2024: (1081600.0, 811800.0, 269800.0),
        2025: (1145000.0, 845200.0, 299800.0),
    }
    for yr, (tot, dint, dext) in rpm_t44.items():
        if pd.isna(base.loc[yr, "dette_tresor_totale_mdh"]):
            base.loc[yr, "dette_tresor_totale_mdh"] = tot
            base.loc[yr, "dette_tresor_interieure_mdh"] = dint
            base.loc[yr, "dette_tresor_exterieure_mdh"] = dext
    base["dette_tresor_pct_pib_b2014"] = (base["dette_tresor_totale_mdh"] / base["pib_nominal_b2014_mdh"]) * 100.0

    # Solde budgétaire (MEF finances-publiques.xls 2009-2024 + 2025 depuis HCP BEE 2027 / BAM RPM T4 2026)
    fp = pd.read_excel(RAW_MEF / "mef_finances-publiques.xls", sheet_name="FP", header=None)
    solde_mdh, solde_pct = {}, {}
    for ci in range(1, fp.shape[1]):
        try:
            yr = int(float(str(fp.iloc[0, ci]).strip()))
            solde_mdh[yr] = to_float_fr(fp.iloc[25, ci])
            val_pct = to_float_fr(fp.iloc[26, ci])
            solde_pct[yr] = val_pct * 100.0 if pd.notna(val_pct) and abs(val_pct) < 1 else val_pct
        except Exception:
            continue
    base["solde_budgetaire_mdh"] = base.index.map(solde_mdh)
    base["solde_budgetaire_pct_pib"] = base.index.map(solde_pct)
    # 2025 officiel : déficit budgétaire = -3.5% du PIB (BAM RPM T4 2026 p.63 & HCP BEE 2027 p.45)
    # et -60 501 MDH (MEF REBCMT PLF 2027 p.24 Tab. 11, base SCRT DTFE)
    if pd.isna(base.loc[2025, "solde_budgetaire_mdh"]):
        base.loc[2025, "solde_budgetaire_mdh"] = -60501.0
    if pd.isna(base.loc[2025, "solde_budgetaire_pct_pib"]):
        base.loc[2025, "solde_budgetaire_pct_pib"] = -3.5

    # Sprint 1A-bis : Compléments historiques WDI (2000-2025) & FMI WEO (2000-2025, hors projections > 2025)
    base["ipc_ga_wdi_pct"] = read_wdi_json(RAW_BF / "wdi_ipc_ga.json")
    base["pib_nominal_wdi_mdh"] = read_wdi_json(RAW_BF / "wdi_pib_nominal_mad.json") / 1e6
    base["pib_reel_croiss_wdi_pct"] = read_wdi_json(RAW_BF / "wdi_pib_reel_croiss.json")
    base["va_agricole_croiss_wdi_pct"] = read_wdi_json(RAW_BF / "wdi_va_agri_croiss.json")
    base["fbcf_pct_pib_wdi"] = read_wdi_json(RAW_BF / "wdi_fbcf_pct_pib.json")
    base["epargne_pct_pib_wdi"] = read_wdi_json(RAW_BF / "wdi_epargne_pct_pib.json")

    weo_debt = read_dbnomics_series(RAW_BF / "imf_weo_debt_pct_gdp.json")
    weo_debt.index = weo_debt.index.astype(int)
    base["dette_publique_pct_pib_imf"] = weo_debt.loc[(weo_debt.index >= 2000) & (weo_debt.index <= 2025)]

    weo_bal = read_dbnomics_series(RAW_BF / "imf_weo_fiscal_bal_pct_gdp.json")
    weo_bal.index = weo_bal.index.astype(int)
    base["solde_budgetaire_pct_pib_imf"] = weo_bal.loc[(weo_bal.index >= 2000) & (weo_bal.index <= 2025)]

    # Adjudications BDT agrégées annuellement (somme(propose)/somme(adjuge))
    tm_y = tm_df.copy()
    tm_y["yr"] = tm_y.index.str[:4].astype(int)
    adj_ann = tm_y.groupby("yr")[["bdt_adj_propose_mdh", "bdt_adj_adjuge_mdh"]].sum(min_count=1)
    base["bdt_adj_propose_annuel_mdh"] = adj_ann["bdt_adj_propose_mdh"]
    base["bdt_adj_levees_brutes_annuel_mdh"] = adj_ann["bdt_adj_adjuge_mdh"]
    base["bdt_adj_taux_couverture_annuel_x"] = np.where(
        base["bdt_adj_levees_brutes_annuel_mdh"] > 0,
        base["bdt_adj_propose_annuel_mdh"] / base["bdt_adj_levees_brutes_annuel_mdh"],
        np.nan,
    )

    num_cols = [c for c in base.columns if c != "date"]
    base[num_cols] = base[num_cols].round(4)
    base.to_csv(CLEAN_DIR / "macro_annuel.csv", encoding="utf-8", na_rep="NA")
    print(f"  saved macro_annuel.csv: shape={base.shape}")
    return base


def build_projections_officielles() -> pd.DataFrame:
    """
    Table exhaustive des projections officielles 2026-2029, chaque valeur vérifiée
    directement dans les PDF officiels téléchargés dans 01_raw/partie1_macro/.
    """
    print("\n=== Building projections_officielles.csv ===")
    url_bam = "https://www.bkam.ma/content/download/855663/9217990/DEE-RPM-T4.pdf"
    url_hcp = "https://www.hcp.ma/file/248542/"
    url_mef_np = "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf"
    url_mef_reb = "https://www.finances.gov.ma/Publication/db/2025/REBCMT-PLF2027VF.pdf"

    rows = [
        # --- BAM RPM T4 2026 (Décembre 2026) ---
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "pib_reel_croiss", 4.3, "%", "p.64 Tab 7.3", "Hypothèse céréalière 90 MQx"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "pib_reel_croiss", 3.0, "%", "p.64 Tab 7.3", "Hypothèse campagne céréalière moyenne"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "pib_reel_croiss", 4.4, "%", "p.64 Tab 7.3", "Hypothèse campagne céréalière moyenne"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "va_agricole_croiss", 18.5, "%", "p.64 Tab 7.3", "Récolte céréalière 90 MQx"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "va_agricole_croiss", -9.0, "%", "p.64 Tab 7.3", "Normalisation agricole"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "va_agricole_croiss", 3.0, "%", "p.64 Tab 7.3", "Retour à moyenne"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "pib_non_agricole_croiss", 2.7, "%", "p.64 Tab 7.3", "Ralentissement extraction/manufacturier"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "pib_non_agricole_croiss", 4.4, "%", "p.64 Tab 7.3", "Effort d'investissement & PLF 2027"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "pib_non_agricole_croiss", 4.5, "%", "p.64 Tab 7.3", "Demande intérieure"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "inflation_ipc", 0.7, "%", "p.65 Tab 7.4", "Moyenne annuelle"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "inflation_ipc", 2.0, "%", "p.65 Tab 7.4", "Moyenne annuelle"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "inflation_ipc", 1.4, "%", "p.65 Tab 7.4", "Moyenne annuelle"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "inflation_sous_jacente", -0.1, "%", "p.65 Tab 7.4", "Moyenne annuelle"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "inflation_sous_jacente", 2.4, "%", "p.65 Tab 7.4", "Moyenne annuelle"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "inflation_sous_jacente", 1.8, "%", "p.65 Tab 7.4", "Moyenne annuelle"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "solde_budgetaire_pct_pib", -3.1, "% PIB", "p.63 texte", "Après -3.5% en 2025"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "solde_budgetaire_pct_pib", -3.4, "% PIB", "p.63 texte", "Base LF26/PLF27/PBT 2027-2029"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "solde_budgetaire_pct_pib", -3.4, "% PIB", "p.63 texte", "Stabilisation à moyen terme"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "credit_snf_croiss", 10.0, "%", "p.63 Tab 7.2", "Crédit bancaire au secteur non financier"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "credit_snf_croiss", 6.7, "%", "p.63 Tab 7.2", "Crédit bancaire au secteur non financier"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "credit_snf_croiss", 6.7, "%", "p.63 Tab 7.2", "Crédit bancaire au secteur non financier"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "m3_croiss", 12.0, "%", "p.63 Tab 7.2", "Agrégat M3"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "m3_croiss", 6.5, "%", "p.63 Tab 7.2", "Agrégat M3"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "m3_croiss", 6.3, "%", "p.63 Tab 7.2", "Agrégat M3"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2026, "besoin_liquidite_mmdh", np.nan, "MMDH", "p.31", "Réalisé oct-nov 2026: 136.2 MMDH; prévision fin 2026-2028 non publiée dans RPM T4 2026"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2027, "besoin_liquidite_mmdh", np.nan, "MMDH", "NA", "Non publié dans RPM T4 2026"),
        ("BAM", "RPM T4 2026", "2026-12", url_bam, 2028, "besoin_liquidite_mmdh", np.nan, "MMDH", "NA", "Non publié dans RPM T4 2026"),

        # --- HCP Budget Économique Exploratoire 2027 (Juillet 2026) ---
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "pib_reel_croiss", 4.8, "%", "p.45", "Réalisation 2025: 4.9%"),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "pib_reel_croiss", 3.0, "%", "p.45", "Campagne céréalière moyenne"),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "va_agricole_croiss", 19.1, "%", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "va_agricole_croiss", -6.8, "%", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "pib_non_agricole_croiss", 3.3, "%", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "pib_non_agricole_croiss", 4.2, "%", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "inflation_deflateur_pib", 1.9, "%", "p.45", "Indice implicite du PIB (≠ IPC)"),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "inflation_deflateur_pib", 1.5, "%", "p.45", "Indice implicite du PIB (≠ IPC)"),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "solde_budgetaire_pct_pib", -3.4, "% PIB", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "solde_budgetaire_pct_pib", -3.2, "% PIB", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "dette_tresor_pct_pib", 65.8, "% PIB", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "dette_tresor_pct_pib", 65.2, "% PIB", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "taux_investissement_pct_pib", 35.2, "% PIB", "p.45", "Investissement brut / PIB"),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "taux_investissement_pct_pib", 35.3, "% PIB", "p.45", "Investissement brut / PIB"),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2026, "epargne_nationale_pct_pib", 31.3, "% PIB", "p.45", ""),
        ("HCP", "Budget Économique Exploratoire 2027", "2026-07", url_hcp, 2027, "epargne_nationale_pct_pib", 31.6, "% PIB", "p.45", ""),

        # --- MEF PLF 2027 Note de présentation & REBCMT 2027-2029 ---
        ("MEF", "PLF 2027 - REBCMT", "2026-10", url_mef_reb, 2026, "pib_reel_croiss", 5.3, "%", "p.12 Tab 1", "Prévision actualisée au 15/07/2026 (LF26 initiale: 4.6%)"),
        ("MEF", "PLF 2027 - Note de présentation", "2026-10", url_mef_np, 2027, "pib_reel_croiss", 3.7, "%", "p.16", "Hypothèse récolte 70 MQx"),
        ("MEF", "PLF 2027 - Note de présentation", "2026-10", url_mef_np, 2027, "va_agricole_croiss", 0.5, "%", "p.16", "Hypothèse récolte 70 MQx"),
        ("MEF", "PLF 2027 - REBCMT", "2026-10", url_mef_reb, 2026, "pib_non_agricole_croiss", 4.2, "%", "p.12 Tab 1", "Prévision actualisée au 15/07/2026 (LF26 initiale: 4.3%)"),
        ("MEF", "PLF 2027 - Note de présentation", "2026-10", url_mef_np, 2027, "pib_non_agricole_croiss", 4.0, "%", "p.16", "VA non agricole"),
        ("MEF", "PLF 2027 - REBCMT", "2026-10", url_mef_reb, 2026, "inflation_cn", 1.5, "%", "p.12 Tab 1", "Prix conso ménages CN (LF26 initiale: 2.2%)"),
        ("MEF", "PLF 2027 - REBCMT", "2026-10", url_mef_reb, 2026, "taux_investissement_pct_pib", 35.3, "% PIB", "p.12 Tab 1", "Prévision actualisée (LF26 initiale: 30.5%)"),
        ("MEF", "PLF 2027 - Note de présentation", "2026-10", url_mef_np, 2027, "solde_budgetaire_pct_pib", -3.0, "% PIB", "p.16", "Cible PBT 2027-2029: -3.0% en 2027, 2028, 2029"),
        ("MEF", "PLF 2027 - REBCMT", "2026-10", url_mef_reb, 2028, "solde_budgetaire_pct_pib", -3.0, "% PIB", "p.57", "Cible PBT 2027-2029"),
        ("MEF", "PLF 2027 - Note de présentation", "2026-10", url_mef_np, 2027, "dette_tresor_pct_pib", 66.9, "% PIB", "p.16", "Objectif gestion active"),
    ]
    cols = [
        "institution",
        "document",
        "date_publication",
        "url",
        "annee_projection",
        "indicateur",
        "valeur",
        "unite",
        "page_source",
        "notes",
    ]
    df = pd.DataFrame(rows, columns=cols)
    df.to_csv(CLEAN_DIR / "projections_officielles.csv", index=False, encoding="utf-8", na_rep="NA")
    print(f"  saved projections_officielles.csv: shape={df.shape}")
    return df


def main() -> None:
    mon_df = build_monetaire_mensuel()
    tm_df = build_taux_marches(mon_df)
    q_df = build_macro_trimestriel()
    build_macro_annuel(mon_df, q_df, tm_df)
    build_projections_officielles()
    print("\nAll 5 clean CSV tables built successfully.")


if __name__ == "__main__":
    main()
