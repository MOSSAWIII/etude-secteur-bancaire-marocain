"""
13_build_clean_1d.py
Sprint 1D-1 — Construction reproductible des 8 tables propres d'enrichissement
de la Partie 1 et du manifeste de sources dans 02_clean/partie1_enrichissement/.

RÈGLES STRICTES :
  - Lecture seule absolue sur 02_clean/partie1_macro/ et 04_outputs/partie1_macro/
  - Toutes les archives brutes téléchargées sont stockées dans 01_raw/partie1_enrichissement/
  - Zéro chiffre inventé, zéro interpolation silencieuse : toute donnée absente
    d'une source primaire officielle est laissée NA et documentée.
  - Format CSV UTF-8, séparateur ',', décimale '.', dates ISO.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_1A = ROOT / "01_raw" / "partie1_macro"
RAW_1D = ROOT / "01_raw" / "partie1_enrichissement"
CLEAN_1A = ROOT / "02_clean" / "partie1_macro"
OUT_DIR = ROOT / "02_clean" / "partie1_enrichissement"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _to_float(val: Any) -> float:
    if val is None or (isinstance(val, str) and val.strip() in {"", "-", "NA", "n.d."}):
        return np.nan
    try:
        return float(val)
    except Exception:
        return np.nan


def _norm_q_end(dt_val: Any) -> str:
    """Corrige les jours décalés d'autofill Excel dans BAM T15 vers la fin de trimestre ISO."""
    dt = pd.to_datetime(dt_val)
    q_month = ((dt.month - 1) // 3 + 1) * 3
    q_end = pd.Timestamp(year=dt.year, month=q_month, day=1) + pd.offsets.MonthEnd(0)
    return q_end.strftime("%Y-%m-%d")


def _norm_m_end(dt_val: Any) -> str:
    dt = pd.to_datetime(dt_val)
    m_end = pd.Timestamp(year=dt.year, month=dt.month, day=1) + pd.offsets.MonthEnd(0)
    return m_end.strftime("%Y-%m-%d")


def _get_dec_series(path: Path, row_idx: int, date_row_idx: int, y0: int, y1: int) -> dict[int, float]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    out: dict[int, float] = {}
    for d, v in zip(rows[date_row_idx][1:], rows[row_idx][1:]):
        if d is None or v is None:
            continue
        try:
            dt = pd.to_datetime(d)
        except Exception:
            continue
        if dt.month == 12 and y0 <= dt.year <= y1:
            fv = _to_float(v)
            if np.isfinite(fv):
                out[dt.year] = fv
    return out


# ======================================================================
# MODULE 1 — 01_ces_ventilation_couverture.csv (BAM DSB 2020–2025, base sociale)
# ======================================================================
def build_mod1() -> pd.DataFrame:
    """
    Valeurs vérifiées verbatim depuis les Rapports annuels sur la supervision
    bancaire (DSB 2020 à 2025, base sociale) :
      - Global (encours CES, taux CES, provisions, couverture) : périmètre Banques.
      - Entreprises non financières (ENF) et Ménages : périmètre Établissements de crédit
        (banques + sociétés de financement) publié dans les graphiques et textes DSB.
    Les sous-couvertures/encours absents des éditions publiées restent NA.
    """
    # (annee, taux_glob, taux_enf, taux_men, cov_glob, cov_enf, cov_men, enc_ces_mdh, prov_ces_mdh, source_id, note)
    rows_raw = [
        (2014, np.nan, 8.7, 7.8, np.nan, np.nan, np.nan, np.nan, np.nan, "BAM_DSB_2020",
         "DSB 2020 p.99-100 : taux ENF et Ménages (EC, base sociale) ; global/couverture non publiés dans DSB 2020."),
        (2015, np.nan, 9.7, 7.5, np.nan, np.nan, np.nan, np.nan, np.nan, "BAM_DSB_2020",
         "DSB 2020 p.99-100 : taux ENF et Ménages (EC, base sociale)."),
        (2016, np.nan, 10.2, 7.3, np.nan, np.nan, np.nan, np.nan, np.nan, "BAM_DSB_2020",
         "DSB 2020 p.99-100 : taux ENF et Ménages (EC, base sociale)."),
        (2017, 7.5, 10.1, 7.3, np.nan, np.nan, np.nan, 63000.0, np.nan, "BAM_DSB_2021",
         "DSB 2021 p.98 (global banques 63,0 MMDH, 7,5%) ; DSB 2020 p.99-100 (ENF/Ménages EC)."),
        (2018, 7.3, 10.0, 7.8, 69.0, np.nan, np.nan, 65300.0, 45200.0, "BAM_DSB_2020",
         "DSB 2020 p.97-100 (provisions 45,2 MMDH, cov. 69%) ; DSB 2021 p.98 (CES 65,3 MMDH, 7,3%)."),
        (2019, 7.5, 10.0, 8.2, 69.0, 74.0, np.nan, 70000.0, 48500.0, "BAM_DSB_2020",
         "DSB 2020 p.97-100 & DSB 2023 p.99 (CES 70,0 MMDH, 7,5% ; prov. 48,5 MMDH ; cov. ENF 74% citée p.99)."),
        (2020, 8.2, 10.8, 9.6, 69.0, 74.0, np.nan, 79800.0, 54800.0, "BAM_DSB_2024",
         "DSB 2024 p.102 (CES 79,8 MMDH, 8,2%) ; DSB 2020 p.97-100 (prov. 54,8 MMDH, cov. 69%, ENF EC 10,8%, cov. ENF 74%)."),
        (2021, 8.6, 11.3, 10.1, 68.0, 73.0, np.nan, 85100.0, 57400.0, "BAM_DSB_2024",
         "DSB 2024 p.102 (CES 85,1 MMDH, 8,6% révisé vs 8,5% DSB 2021) ; DSB 2021 p.99-101 (prov. 57,4 MMDH, cov. 68%, ENF 11,3%/73%, Ménages 10,1%)."),
        (2022, 8.4, 10.9, 9.9, 68.0, 73.0, 63.0, 88800.0, 60700.0, "BAM_DSB_2024",
         "DSB 2024 p.102-103 (CES 88,8 MMDH, 8,4%, prov. 60,7 MMDH, cov. 68%) ; DSB 2022 p.105-106 (ENF 10,9%/73%, Ménages 9,9%/63%)."),
        (2023, 8.5, 11.3, 10.2, 67.0, 72.0, 63.0, 94800.0, 64000.0, "BAM_DSB_2025",
         "DSB 2025 p.111 (prov. 64,0 MMDH, cov. 67%) ; DSB 2024 p.102 (94,8 MMDH, 8,5%) ; DSB 2023 p.102-103 (ENF 11,3%/72%, Ménages 10,2%/63%)."),
        (2024, 8.4, 11.1, 10.5, 69.0, 73.0, 64.0, 97400.0, 66900.0, "BAM_DSB_2025",
         "DSB 2025 p.111-114 & DSB 2024 p.102-106 (CES 97,4 MMDH, 8,4%, prov. 66,9 MMDH, cov. 69%, ENF 11,1%/73%, Ménages 10,5%/64%)."),
        (2025, 8.3, 11.2, 10.4, 68.0, 71.0, 65.0, 102300.0, 69400.0, "BAM_DSB_2025",
         "DSB 2025 p.110-114 (CES 102,3 MMDH, 8,3%, prov. 69,4 MMDH, cov. 68%, ENF 11,2%/71%, Ménages 10,4%/65%). Note : conso base 2025 = 8,8% / 69%."),
    ]
    cols = [
        "annee", "taux_ces_global_pct", "taux_ces_entreprises_pct", "taux_ces_menages_pct",
        "taux_couverture_provisions_global_pct", "taux_couverture_entreprises_pct",
        "taux_couverture_menages_pct", "encours_ces_mdh", "provisions_ces_mdh",
        "source_id", "perimetre_notes",
    ]
    df = pd.DataFrame(rows_raw, columns=cols)
    df.to_csv(OUT_DIR / "01_ces_ventilation_couverture.csv", index=False)
    return df


# ======================================================================
# MODULE 2 — 02_credit_par_secteur.csv (BAM T15, trimestriel 2006-Q4..2026-Q3)
# ======================================================================
def build_mod2() -> pd.DataFrame:
    wb = openpyxl.load_workbook(RAW_1D / "bam/bam_t15_credit_branches.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    dates_raw = rows[3][1:]
    dates_iso = [_norm_q_end(d) for d in dates_raw]

    # Mapping exhaustif non chevauchant couvrant 100 % du crédit bancaire (vérifié diff = -0.009 MDH)
    mapping = [
        ("BTP / Construction", [23]),
        ("Industrie manufacturière", [16]),
        ("Commerce", [25]),
        ("Hôtels & Restaurants (Tourisme)", [26]),
        ("Transports & Communications", [27]),
        ("Agriculture & Pêche", [13]),
        ("Énergie/Mines/Eau", [15, 22]),
        ("Services/Autres", [28, 29, 30, 31]),
        ("Total", [4]),
    ]

    recs: list[dict[str, Any]] = []
    for ci, d_iso in enumerate(dates_iso):
        col_idx = ci + 1
        tot_val = _to_float(rows[4][col_idx])
        if not np.isfinite(tot_val):
            continue
        for sec, idxs in mapping:
            val = sum(_to_float(rows[ri][col_idx]) for ri in idxs)
            part = val / tot_val * 100.0 if tot_val > 0 else np.nan
            recs.append({
                "date": d_iso,
                "secteur": sec,
                "encours_mdh": round(val, 2),
                "part_pct": round(part, 4),
                "source_id": "BAM_T15_BRANCHES",
            })

    df = pd.DataFrame(recs).sort_values(["secteur", "date"]).reset_index(drop=True)
    df["croiss_ga_pct"] = (
        df.groupby("secteur")["encours_mdh"].pct_change(4).mul(100.0).round(4)
    )
    df = df[["date", "secteur", "encours_mdh", "part_pct", "croiss_ga_pct", "source_id"]]
    df = df.sort_values(["date", "secteur"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "02_credit_par_secteur.csv", index=False)
    return df


# ======================================================================
# MODULE 3 — 03_finance_participative.csv (BAM T04, mensuel 2018-10..2026-10)
# ======================================================================
def build_mod3() -> pd.DataFrame:
    wb = openpyxl.load_workbook(RAW_1D / "bam/bam_t04_participatives.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    dates_raw = [c for c in rows[2][1:] if c is not None]
    mon_1a = pd.read_csv(CLEAN_1A / "monetaire_mensuel.csv", parse_dates=["date"])
    mon_1a["ym"] = mon_1a["date"].dt.strftime("%Y-%m")
    immo_map = mon_1a.dropna(subset=["credit_immobilier_mdh"]).set_index("ym")["credit_immobilier_mdh"].to_dict()

    recs: list[dict[str, Any]] = []
    for ci, d_raw in enumerate(dates_raw):
        col_idx = ci + 1
        d_iso = _norm_m_end(d_raw)
        ym = d_iso[:7]
        fin_tot = _to_float(rows[9][col_idx])
        m_immo = _to_float(rows[11][col_idx])
        m_conso = _to_float(rows[12][col_idx])
        m_eq = _to_float(rows[13][col_idx])
        dav = _to_float(rows[27][col_idx])
        dep_inv = _to_float(rows[28][col_idx])
        cred_immo_tot = immo_map.get(ym, np.nan)
        # Vérifié dans BAM T12 r08 : crédits immobiliers inclut déjà le financement participatif à l'habitat
        part_immo = (m_immo / cred_immo_tot * 100.0) if (np.isfinite(m_immo) and np.isfinite(cred_immo_tot) and cred_immo_tot > 0) else np.nan
        recs.append({
            "date": d_iso,
            "financements_participatifs_total_mdh": round(fin_tot, 3) if np.isfinite(fin_tot) else np.nan,
            "mourabaha_immobiliere_mdh": round(m_immo, 3) if np.isfinite(m_immo) else np.nan,
            "mourabaha_equipement_mdh": round(m_eq, 3) if np.isfinite(m_eq) else np.nan,
            "mourabaha_conso_mdh": round(m_conso, 3) if np.isfinite(m_conso) else np.nan,
            "depots_a_vue_participatifs_mdh": round(dav, 3) if np.isfinite(dav) else np.nan,
            "depots_investissement_mdh": round(dep_inv, 3) if np.isfinite(dep_inv) else np.nan,
            "part_mourabaha_immo_pct": round(part_immo, 4) if np.isfinite(part_immo) else np.nan,
            "source_id": "BAM_T04_PARTICIPATIVES",
        })

    df = pd.DataFrame(recs).sort_values("date").reset_index(drop=True)
    df.to_csv(OUT_DIR / "03_finance_participative.csv", index=False)
    return df


# ======================================================================
# MODULE 4 — 04_detenteurs_dette_interieure_bdt.csv (2014–2025, 2 périmètres séparés)
# ======================================================================
def build_mod4() -> pd.DataFrame:
    recs: list[dict[str, Any]] = []

    # A) Périmètre officiel DTFE : Portefeuille BDT émis par adjudication (2021–2025)
    # Lu sur MEF/DTFE Rapports sur la dette publique (PLF 2024 p.32-33, PLF 2025 p.33-34, PLF 2026 p.30-31, PLF 2027 p.31-32)
    dtfe_bdt_stock_mmdh = {
        2021: 646.633,
        2022: 665.764,
        2023: 699.382,
        2024: 753.604,
        2025: 787.340,
    }
    dtfe_shares = {
        2021: (30.0, 39.0, 17.0, 14.0, "MEF_DTFE_PLF2024", "Graphique 11 p.33 PLF 2024 (arrondis entiers publiés ; BAM/Non-résidents inclus dans Autres)."),
        2022: (35.0, 34.0, 16.0, 15.0, "MEF_DTFE_PLF2024", "Graphique 11 p.33 PLF 2024 (arrondis entiers publiés ; PLF 2025 mentionne OPCVM 33,9%, Ass/Ret 15,8%)."),
        2023: (35.6, 35.9, 13.8, 14.7, "MEF_DTFE_PLF2026", "Graphique 8 p.31 PLF 2026 (BDT par adjudication ; BAM/Non-résidents inclus dans Autres)."),
        2024: (38.3, 33.3, 13.7, 14.7, "MEF_DTFE_PLF2027", "Graphique 8 p.32 PLF 2027 (BDT par adjudication ; BAM/Non-résidents inclus dans Autres)."),
        2025: (40.1, 32.6, 12.5, 14.8, "MEF_DTFE_PLF2027", "Graphique 8 p.32 PLF 2027 (BDT par adjudication ; BAM/Non-résidents inclus dans Autres)."),
    }
    for yr, (p_b, p_o, p_ar, p_au, sid, note) in dtfe_shares.items():
        tot = dtfe_bdt_stock_mmdh[yr]
        for det, pct in [
            ("Banques", p_b),
            ("OPCVM", p_o),
            ("Assurances_et_Retraites", p_ar),
            ("Autres_et_Non_residents", p_au),
            ("Total", 100.0),
        ]:
            recs.append({
                "annee": yr,
                "perimetre": "DTFE_BDT_adjudication",
                "detenteur": det,
                "encours_mmdh": round(tot * pct / 100.0, 3),
                "part_pct": round(pct, 2),
                "source_id": sid,
                "notes": note if det == "Total" else "Source officielle DTFE (parts publiées).",
            })

    # B) Périmètre BAM comptes de patrimoine (2014–2025) : détention directe de titres AC vs dette intérieure Trésor
    b = _get_dec_series(RAW_1A / "bam/bam_t03_bilan_banques.xlsx", 14, 2, 2014, 2025)
    om = _get_dec_series(RAW_1A / "bam/bam_t05_opcvm_monetaires.xlsx", 10, 3, 2014, 2025)
    oa = _get_dec_series(RAW_1A / "bam/bam_t25_opcvm_autres_monetaires.xlsx", 11, 3, 2014, 2025)
    ass = _get_dec_series(RAW_1D / "bam/bam_t29_assurances.xlsx", 13, 2, 2014, 2025)
    ret = _get_dec_series(RAW_1D / "bam/bam_t30_retraites.xlsx", 11, 2, 2014, 2025)
    cdg = _get_dec_series(RAW_1D / "bam/bam_t33_cdg.xlsx", 6, 2, 2014, 2025)
    ma = pd.read_csv(CLEAN_1A / "macro_annuel.csv").set_index("annee")

    for yr in range(2014, 2026):
        tot_di = float(ma.loc[yr, "dette_tresor_interieure_mdh"]) / 1000.0
        v_b = b[yr] / 1000.0
        v_o = (om[yr] + oa[yr]) / 1000.0
        v_ar = (ass[yr] + ret[yr] + cdg[yr]) / 1000.0
        v_au = tot_di - (v_b + v_o + v_ar)
        for det, val, sid, note in [
            ("Banques", v_b, "BAM_T03_T05_T25_T29_T30_T33", "BAM T03 : titres autres qu'actions émis par AC (MDH→MMDH)."),
            ("OPCVM", v_o, "BAM_T03_T05_T25_T29_T30_T33", "BAM T05+T25 : titres AC détenus par OPCVM monétaires et autres (valeur de marché)."),
            ("Assurances_et_Retraites_CDG", v_ar, "BAM_T03_T05_T25_T29_T30_T33", "BAM T29+T30+T33 : titres AC (assurances, caisses retraite hors CNSS, CDG)."),
            ("Autres_et_Non_residents", v_au, "BAM_T03_T05_T25_T29_T30_T33", "Résidu = dette intérieure Trésor (DTFE/macro_annuel) − (Banques+OPCVM+Ass/Ret/CDG) ; inclut dette non négociable, BAM, non-résidents, ménages/entreprises."),
            ("Total", tot_di, "MEF_MACRO_DETTE_INT", "Dette intérieure totale du Trésor (02_clean/partie1_macro/macro_annuel.csv)."),
        ]:
            recs.append({
                "annee": yr,
                "perimetre": "BAM_comptes_patrimoine",
                "detenteur": det,
                "encours_mmdh": round(val, 3),
                "part_pct": round(val / tot_di * 100.0, 2),
                "source_id": sid,
                "notes": note,
            })

    df = pd.DataFrame(recs)
    df.to_csv(OUT_DIR / "04_detenteurs_dette_interieure_bdt.csv", index=False)
    return df


# ======================================================================
# MODULE 5 — 05_aor_balance_ext_change.csv (Annuel 2010–2025 + Mensuel 2020–2026)
# ======================================================================
def _parse_oc_monthly_matrix(path: Path, header_row: int, year_col: int, month_start_col: int, default_first_year: int | None = None) -> dict[str, float]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    out: dict[str, float] = {}
    for r in rows[header_row + 1:]:
        yr_raw = r[year_col]
        yr: int | None = None
        if yr_raw is None:
            if default_first_year is not None and not out:
                yr = default_first_year
            else:
                continue
        else:
            m = re.search(r"(20\d{2}|19\d{2})", str(yr_raw))
            if not m:
                continue
            yr = int(m.group(1))
        for mi in range(12):
            if month_start_col + mi >= len(r):
                break
            v = _to_float(r[month_start_col + mi])
            if np.isfinite(v):
                out[f"{yr:04d}-{mi+1:02d}"] = v / 1000.0  # MDH -> MMDH
    return out


def _parse_oc_bp_annual() -> dict[str, dict[int, float]]:
    wb = openpyxl.load_workbook(RAW_1D / "oc/oc_bp_a_mbp6.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    yr_cols = {}
    for ci, v in enumerate(rows[0]):
        if v is not None and re.fullmatch(r"\s*20\d{2}\s*", str(v)):
            yr_cols[int(str(v).strip())] = ci
    out: dict[str, dict[int, float]] = {"cc_mdh": {}, "biens_solde_mdh": {}, "voyages_mdh": {}, "ide_net_mdh": {}, "mre_mdh": {}}
    for r in rows:
        lbl = str(r[1] or "").strip().upper()
        for yr, ci in yr_cols.items():
            v = _to_float(r[ci]) if ci < len(r) else np.nan
            if not np.isfinite(v):
                continue
            if lbl.startswith("COMPTE DES TRANSACTIONS COURANTES") and "CRÉDIT" not in lbl and "DÉBIT" not in lbl and yr not in out["cc_mdh"]:
                out["cc_mdh"][yr] = v
            elif lbl == "BIENS (SOLDE)" and yr not in out["biens_solde_mdh"]:
                out["biens_solde_mdh"][yr] = v
            elif lbl == "VOYAGES" and yr not in out["voyages_mdh"]:
                out["voyages_mdh"][yr] = v
            elif lbl == "INVESTISSEMENTS DIRECTS (SOLDE)" and yr not in out["ide_net_mdh"]:
                # Dans la BP MBP6, solde = actifs - passifs ; flux net entrant = -solde
                out["ide_net_mdh"][yr] = -v
            elif "REVENU SECONDAIRE" in lbl and "SOLDE" in lbl and yr not in out["mre_mdh"]:
                pass
    return out


def _parse_oc_cc_long() -> dict[int, float]:
    wb = openpyxl.load_workbook(RAW_1D / "oc/oc_compte_courant.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    out: dict[int, float] = {}
    for r in rows[3:]:
        if len(r) >= 3 and r[1] is not None:
            m = re.fullmatch(r"\s*(\d{4})\s*", str(r[1]))
            if m:
                v = _to_float(r[2])
                if np.isfinite(v):
                    out[int(m.group(1))] = v
    return out


def _parse_oc_ide_net() -> dict[int, float]:
    wb = openpyxl.load_workbook(RAW_1D / "oc/oc_ide_flux_nature.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    yr_cols = {}
    for ci, v in enumerate(rows[5]):
        if v is not None and re.fullmatch(r"\s*20\d{2}\s*", str(v)):
            yr_cols[int(str(v).strip())] = ci
    out: dict[int, float] = {}
    for r in rows:
        if r[0] and "flux net" in str(r[0]).lower():
            start_idx = rows.index(r)
            for rr in rows[start_idx:start_idx + 6]:
                if rr[1] and str(rr[1]).strip().upper() == "TOTAL":
                    for yr, ci in yr_cols.items():
                        v = _to_float(rr[ci])
                        if np.isfinite(v):
                            out[yr] = v / 1000.0
            break
    return out


def _bande_fluctuation(date_str: str) -> float:
    """Régime officiel BAM : fixe (0.0) avant janv. 2018 ; ±2,5% (15 janv. 2018) ; ±5,0% (9 mars 2020)."""
    if len(date_str) == 4:
        yr = int(date_str)
        if yr < 2018:
            return 0.0
        if yr in (2018, 2019):
            return 2.5
        return 5.0
    if date_str < "2018-01":
        return 0.0
    if date_str < "2020-03":
        return 2.5
    return 5.0


def build_mod5() -> pd.DataFrame:
    mon = pd.read_csv(CLEAN_1A / "monetaire_mensuel.csv", parse_dates=["date"])
    mon["ym"] = mon["date"].dt.strftime("%Y-%m")
    aor_m = mon.dropna(subset=["aor_mdh"]).set_index("ym")["aor_mdh"].div(1000.0).to_dict()
    aor_dec = {int(k[:4]): v for k, v in aor_m.items() if k.endswith("-12")}

    ma = pd.read_csv(CLEAN_1A / "macro_annuel.csv").set_index("annee")
    pib_wdi = ma["pib_nominal_wdi_mdh"].to_dict()

    # Couverture importations (en mois) vérifiée depuis BAM RA 2014 p.84, RA 2015 p.86, RA 2022 p.125, RA 2025 p.117
    cov_mois = {
        2010: 6.9, 2011: 5.2, 2012: 4.1, 2013: 4.4, 2014: 5.3,
        2015: 6.8, 2016: 6.4, 2017: 5.6, 2018: 5.4, 2019: 6.9,
        2020: 7.1, 2021: 5.3, 2022: 5.4, 2023: 5.4, 2024: 5.2, 2025: 5.4,
    }

    bp = _parse_oc_bp_annual()
    cc_long = _parse_oc_cc_long()
    ide_net = _parse_oc_ide_net()
    mre_m = _parse_oc_monthly_matrix(RAW_1D / "oc/oc_mre_mensuel.xlsx", header_row=3, year_col=1, month_start_col=2, default_first_year=2026)
    voy_m = _parse_oc_monthly_matrix(RAW_1D / "oc/oc_voyages.xlsx", header_row=3, year_col=1, month_start_col=2, default_first_year=2026)

    # Agrégats annuels MRE & Voyages depuis matrices mensuelles OC complètes (12 mois)
    mre_a: dict[int, float] = {}
    voy_a: dict[int, float] = {}
    for yr in range(2010, 2026):
        ms = [mre_m.get(f"{yr}-{m:02d}") for m in range(1, 13)]
        if all(x is not None for x in ms):
            mre_a[yr] = sum(ms)  # type: ignore[arg-type]
        vs = [voy_m.get(f"{yr}-{m:02d}") for m in range(1, 13)]
        if all(x is not None for x in vs):
            voy_a[yr] = sum(vs)  # type: ignore[arg-type]
        elif yr in bp["voyages_mdh"]:
            voy_a[yr] = bp["voyages_mdh"][yr] / 1000.0

    # WDI FX official annual averages (MAD/USD and EUR/USD -> implied MAD/EUR)
    fx_usd_js = json.loads((RAW_1D / "wdi_imf/wdi_fx_mad_usd.json").read_text(encoding="utf-8"))[1]
    fx_eur_js = json.loads((RAW_1D / "wdi_imf/wdi_fx_eur_usd.json").read_text(encoding="utf-8"))[1]
    mad_usd = {int(x["date"]): float(x["value"]) for x in fx_usd_js if x.get("value") is not None}
    eur_per_usd = {int(x["date"]): float(x["value"]) for x in fx_eur_js if x.get("value") is not None}
    mad_eur = {yr: mad_usd[yr] / eur_per_usd[yr] for yr in mad_usd if yr in eur_per_usd and eur_per_usd[yr] > 0}

    recs: list[dict[str, Any]] = []
    # Annuel 2010–2025
    for yr in range(2010, 2026):
        cc_mdh = bp["cc_mdh"].get(yr, cc_long.get(yr, np.nan))
        pib_y = pib_wdi.get(yr, np.nan)
        cc_pct = (cc_mdh / pib_y * 100.0) if (np.isfinite(cc_mdh) and np.isfinite(pib_y) and pib_y > 0) else np.nan
        def_comm = (bp["biens_solde_mdh"][yr] / 1000.0) if yr in bp["biens_solde_mdh"] else np.nan
        recs.append({
            "frequence": "annuel",
            "date": f"{yr:04d}",
            "aor_mmdh": round(aor_dec[yr], 3) if yr in aor_dec else np.nan,
            "couverture_importations_mois": cov_mois.get(yr, np.nan),
            "transferts_mre_mmdh": round(mre_a[yr], 3) if yr in mre_a else np.nan,
            "recettes_voyages_mmdh": round(voy_a[yr], 3) if yr in voy_a else np.nan,
            "ide_flux_net_mmdh": round(ide_net[yr], 3) if yr in ide_net else np.nan,
            "deficit_commercial_mmdh": round(def_comm, 3) if np.isfinite(def_comm) else np.nan,
            "compte_courant_pct_pib": round(cc_pct, 3) if np.isfinite(cc_pct) else np.nan,
            "taux_change_mad_eur_moy": round(mad_eur[yr], 4) if yr in mad_eur else np.nan,
            "taux_change_mad_usd_moy": round(mad_usd[yr], 4) if yr in mad_usd else np.nan,
            "regime_bande_fluctuation_pct": _bande_fluctuation(f"{yr:04d}"),
            "source_id": "OC_BAM_WDI_EXT",
        })

    # Mensuel 2020-01 à 2026-10
    for dt in pd.date_range("2020-01-01", "2026-10-01", freq="MS"):
        ym = dt.strftime("%Y-%m")
        recs.append({
            "frequence": "mensuel",
            "date": ym,
            "aor_mmdh": round(aor_m[ym], 3) if ym in aor_m else np.nan,
            "couverture_importations_mois": np.nan,
            "transferts_mre_mmdh": round(mre_m[ym], 3) if ym in mre_m else np.nan,
            "recettes_voyages_mmdh": round(voy_m[ym], 3) if ym in voy_m else np.nan,
            "ide_flux_net_mmdh": np.nan,
            "deficit_commercial_mmdh": np.nan,
            "compte_courant_pct_pib": np.nan,
            "taux_change_mad_eur_moy": np.nan,
            "taux_change_mad_usd_moy": np.nan,
            "regime_bande_fluctuation_pct": _bande_fluctuation(ym),
            "source_id": "OC_BAM_EXT_MENSUEL",
        })

    df = pd.DataFrame(recs)
    df.to_csv(OUT_DIR / "05_aor_balance_ext_change.csv", index=False)
    return df


# ======================================================================
# MODULE 6 — 06_canal_climatique_secheresse.csv (Annuel 2007–2025 + Mensuel 2018–2026-08)
# ======================================================================
def _parse_hcp_ipc_alimentaire() -> pd.DataFrame:
    wb = openpyxl.load_workbook(RAW_1A / "hcp/hcp_i_i4166_data.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    month_map = {
        "janv": 1, "jan": 1, "févr": 2, "fevr": 2, "fév": 2, "mars": 3, "mar": 3,
        "avr": 4, "avri": 4, "mai": 5, "juin": 6, "juil": 7, "juill": 7,
        "août": 8, "aout": 8, "sept": 9, "oct": 10, "nov": 11, "déc": 12, "dec": 12,
    }
    headers = rows[1][2:]
    dates_ym: list[str | None] = []
    for h in headers:
        if h is None:
            dates_ym.append(None)
            continue
        m = re.match(r"([A-Za-zÀ-ÿ]+)\.?\s*[- ]\s*(\d{4})", str(h).strip())
        if m and m.group(1).lower()[:4] in month_map:
            dates_ym.append(f"{int(m.group(2)):04d}-{month_map[m.group(1).lower()[:4]]:02d}")
        elif m and m.group(1).lower()[:3] in month_map:
            dates_ym.append(f"{int(m.group(2)):04d}-{month_map[m.group(1).lower()[:3]]:02d}")
        else:
            dates_ym.append(None)

    idx_glob = idx_alim = None
    for i, r in enumerate(rows):
        if str(r[0] or "").strip().lower() == "national":
            lbl = str(r[1] or "").strip().upper()
            if "(GR)" in lbl and "GENERAL" in lbl:
                idx_glob = i
            elif lbl.startswith("(011)") and "PRODUITS ALIMENTAIRES" in lbl:
                idx_alim = i

    assert idx_glob is not None and idx_alim is not None, "Lignes HCP (GR)/(011) introuvables"
    recs = []
    for ci, ym in enumerate(dates_ym):
        if ym is None:
            continue
        recs.append({
            "ym": ym,
            "idx_glob": _to_float(rows[idx_glob][ci + 2]),
            "idx_alim": _to_float(rows[idx_alim][ci + 2]),
        })
    df = pd.DataFrame(recs).sort_values("ym").reset_index(drop=True)
    df["ipc_global_pct"] = df["idx_glob"].pct_change(12) * 100.0
    df["ipc_alimentaire_pct"] = df["idx_alim"].pct_change(12) * 100.0
    return df


def _parse_bam_core_cpi() -> pd.DataFrame:
    wb = openpyxl.load_workbook(RAW_1A / "bam/bam_inflation_sous_jacente.xlsx", read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    recs = []
    for r in rows[1:]:
        if r[0] is None:
            continue
        dt = pd.to_datetime(r[0])
        recs.append({
            "ym": dt.strftime("%Y-%m"),
            "ipc_sous_jacent_pct": _to_float(r[2]),
        })
    return pd.DataFrame(recs).sort_values("ym").reset_index(drop=True)


def build_mod6() -> pd.DataFrame:
    ma = pd.read_csv(CLEAN_1A / "macro_annuel.csv").set_index("annee")
    hcp_m = _parse_hcp_ipc_alimentaire()
    core_m = _parse_bam_core_cpi()
    cpi_m = hcp_m.merge(core_m, on="ym", how="left")

    # Moyennes annuelles HCP 2018–2025 (sur 12 mois complets uniquement)
    cpi_m["yr"] = cpi_m["ym"].str[:4].astype(int)
    cpi_a = cpi_m.groupby("yr").agg(
        ipc_glob_hcp=("ipc_global_pct", lambda s: s.mean() if s.notna().sum() == 12 else np.nan),
        ipc_alim_hcp=("ipc_alimentaire_pct", lambda s: s.mean() if s.notna().sum() == 12 else np.nan),
        ipc_core_bam=("ipc_sous_jacent_pct", lambda s: s.mean() if s.notna().sum() == 12 else np.nan),
    )

    # Séries primaires vérifiées dans BAM Rapports annuels 2007–2025 (voir log d'extraction)
    prod_cer_mqx = {
        2007: 24.4,   # RA 2007 p.24
        2008: 51.0,   # RA 2008 p.36
        2009: 102.0,  # RA 2009 p.41
        2010: 75.0,   # RA 2010 p.42
        2011: 85.5,   # RA 2011 p.46
        2012: 52.0,   # RA 2012 p.49
        2013: 96.6,   # RA 2013 p.42
        2014: 67.5,   # RA 2014 p.45
        2015: 115.0,  # RA 2015 p.40
        2016: 33.5,   # RA 2016 p.45
        2017: 95.6,   # RA 2017 p.42
        2018: 102.6,  # RA 2018 p.43
        2019: 51.9,   # RA 2019 p.47
        2020: 32.1,   # RA 2020 p.54
        2021: 103.2,  # RA 2021 p.52
        2022: 34.0,   # RA 2022 p.53
        2023: 55.1,   # RA 2023 p.48
        2024: 31.0,   # RA 2024 p.52
        2025: 43.1,   # RA 2025 p.51
    }
    # Importations de blé (MMDH) — proxy primaire BAM RA Tableau 1.6.2 (blé seul ; NA où non cité en tableau)
    imp_ble_mmdh = {
        2007: 9.2,    # RA 2007 p.56
        2008: 12.4,   # RA 2008 p.83
        2010: 7.3,    # RA 2010 p.85
        2015: 8.555,  # RA 2017 p.93
        2016: 12.783, # RA 2017 p.93
        2017: 8.341,  # RA 2017 p.93
        2018: 9.124,  # RA 2021 p.122
        2019: 9.233,  # RA 2021 p.122
        2020: 13.505, # RA 2021 p.122
        2021: 14.294, # RA 2021 p.122
        2022: 25.9,   # RA 2025 p.119
        2023: 19.4,   # RA 2025 p.119
        2024: 17.8,   # RA 2025 p.119
        2025: 16.8,   # RA 2025 p.119
    }
    # Facture énergétique totale (MMDH) — BAM RA Tableau 1.6.2 (2012/2013 vérifiés via -4,2% -> 102.1)
    facture_en_mmdh = {
        2007: 54.0,   # RA 2008 p.46
        2008: 71.4,   # RA 2008 p.46
        2009: 54.2,   # RA 2009 p.81
        2010: 68.0,   # RA 2010 p.84
        2011: 90.7,   # RA 2011 p.91
        2013: 102.1,  # RA 2013 p.88
        2014: 92.6,   # RA 2014 p.87
        2015: 66.252, # RA 2017 p.93
        2016: 54.507, # RA 2017 p.93
        2017: 69.466, # RA 2017 p.93
        2018: 82.301, # RA 2021 p.122
        2019: 76.342, # RA 2021 p.122
        2020: 49.878, # RA 2021 p.122
        2021: 75.754, # RA 2021 p.122
        2022: 153.2,  # RA 2025 p.119
        2023: 122.0,  # RA 2025 p.119
        2024: 113.8,  # RA 2025 p.119
        2025: 107.5,  # RA 2025 p.119
    }

    recs: list[dict[str, Any]] = []
    for yr in range(2007, 2026):
        # Priorité absolue à Base 2014 (dès 2015) ; NA sur 2007–2014 pour éviter tout mélange de base silencieuse
        va_ag = float(ma.loc[yr, "va_agricole_croiss_b2014_pct"]) if (yr in ma.index and pd.notna(ma.loc[yr, "va_agricole_croiss_b2014_pct"])) else np.nan
        va_na = float(ma.loc[yr, "va_non_agricole_croiss_b2014_pct"]) if (yr in ma.index and pd.notna(ma.loc[yr, "va_non_agricole_croiss_b2014_pct"])) else np.nan
        cer = prod_cer_mqx.get(yr, np.nan)

        ipc_g = float(cpi_a.loc[yr, "ipc_glob_hcp"]) if (yr in cpi_a.index and pd.notna(cpi_a.loc[yr, "ipc_glob_hcp"])) else (
            float(ma.loc[yr, "ipc_ga_moy_annuelle_pct"]) if (yr in ma.index and pd.notna(ma.loc[yr, "ipc_ga_moy_annuelle_pct"])) else np.nan
        )
        ipc_al = float(cpi_a.loc[yr, "ipc_alim_hcp"]) if (yr in cpi_a.index and pd.notna(cpi_a.loc[yr, "ipc_alim_hcp"])) else np.nan
        ipc_sj = float(cpi_a.loc[yr, "ipc_core_bam"]) if (yr in cpi_a.index and pd.notna(cpi_a.loc[yr, "ipc_core_bam"])) else (
            float(ma.loc[yr, "inflation_sous_jacente_moy_annuelle_pct"]) if (yr in ma.index and pd.notna(ma.loc[yr, "inflation_sous_jacente_moy_annuelle_pct"])) else np.nan
        )

        # Règle objective explicite : sécheresse = 1 si récolte < 50 MQx OU VA agricole < -5 %
        if np.isfinite(cer) or np.isfinite(va_ag):
            flag = int((np.isfinite(cer) and cer < 50.0) or (np.isfinite(va_ag) and va_ag < -5.0))
        else:
            flag = np.nan

        recs.append({
            "frequence": "annuel",
            "date": f"{yr:04d}",
            "croiss_pib_agricole_pct": round(va_ag, 3) if np.isfinite(va_ag) else np.nan,
            "croiss_pib_non_agricole_pct": round(va_na, 3) if np.isfinite(va_na) else np.nan,
            "production_cerealiere_mqx": cer,
            "ipc_global_pct": round(ipc_g, 3) if np.isfinite(ipc_g) else np.nan,
            "ipc_alimentaire_pct": round(ipc_al, 3) if np.isfinite(ipc_al) else np.nan,
            "ipc_sous_jacent_pct": round(ipc_sj, 3) if np.isfinite(ipc_sj) else np.nan,
            "importations_cereales_mmdh": imp_ble_mmdh.get(yr, np.nan),
            "facture_energetique_mmdh": facture_en_mmdh.get(yr, np.nan),
            "flag_annee_secheresse": flag,
            "source_id": "BAM_RA_HCP_CLIMAT",
        })

    # Mensuel 2018-01 à 2026-08 (IPC global, alimentaire HCP + sous-jacent BAM)
    for _, row in cpi_m[cpi_m["ym"] >= "2018-01"].iterrows():
        recs.append({
            "frequence": "mensuel",
            "date": row["ym"],
            "croiss_pib_agricole_pct": np.nan,
            "croiss_pib_non_agricole_pct": np.nan,
            "production_cerealiere_mqx": np.nan,
            "ipc_global_pct": round(float(row["ipc_global_pct"]), 3) if pd.notna(row["ipc_global_pct"]) else np.nan,
            "ipc_alimentaire_pct": round(float(row["ipc_alimentaire_pct"]), 3) if pd.notna(row["ipc_alimentaire_pct"]) else np.nan,
            "ipc_sous_jacent_pct": round(float(row["ipc_sous_jacent_pct"]), 3) if pd.notna(row["ipc_sous_jacent_pct"]) else np.nan,
            "importations_cereales_mmdh": np.nan,
            "facture_energetique_mmdh": np.nan,
            "flag_annee_secheresse": np.nan,
            "source_id": "HCP_I4166_BAM_CORE",
        })

    df = pd.DataFrame(recs)
    df.to_csv(OUT_DIR / "06_canal_climatique_secheresse.csv", index=False)
    return df


# ======================================================================
# MODULE 7 — 07_benchmark_international.csv (Format long avec annee_ref exact)
# ======================================================================
def build_mod7() -> pd.DataFrame:
    names = {
        "MAR": "Maroc", "TUN": "Tunisie", "EGY": "Égypte", "ZAF": "Afrique du Sud",
        "TUR": "Turquie", "MEA": "MENA (tous revenus)", "MNA": "MENA (en développement)",
        "EMU": "Zone euro (agrégat)", "FRA": "France (proxy Zone euro)",
        "DEU": "Allemagne (proxy Zone euro)", "ESP": "Espagne (proxy Zone euro)",
        "ITA": "Italie (proxy Zone euro)",
    }

    recs: list[dict[str, Any]] = []

    def load_wdi(fname: str, ind_name: str, sid: str, note: str) -> None:
        arr = json.loads((RAW_1D / "wdi_imf" / fname).read_text(encoding="utf-8"))
        for x in arr:
            v = x.get("value")
            if v is None:
                continue
            cc = x.get("countryiso3code") or x["country"]["id"]
            if cc not in names:
                continue
            yr = int(x["date"])
            if 2020 <= yr <= 2025:
                recs.append({
                    "pays_code": cc, "pays_nom": names[cc], "indicateur": ind_name,
                    "valeur": round(float(v), 3), "unite": "pct", "annee_ref": yr,
                    "source_id": sid, "notes": note,
                })

    # 1. WDI credit_prive_pct_pib (tous pays/zones)
    load_wdi("wdi_credit_prive_pct_pib.json", "credit_prive_pct_pib", "WDI_FS_AST_PRVT", "Domestic credit to private sector (% GDP).")

    # 2. IMF FSIC (prioritaire pour NPL, Provisions/NPL, LTD = 10000 / Dep-to-Loans)
    fsic = pd.read_csv(RAW_1D / "wdi_imf/imf_fsic_ext.csv")
    fsic = fsic[fsic["OBS_VALUE"].notna() & fsic["COUNTRY"].notna()].copy()
    fsic["TIME_PERIOD"] = fsic["TIME_PERIOD"].astype(int)
    fsic = fsic[(fsic["TIME_PERIOD"] >= 2020) & (fsic["TIME_PERIOD"] <= 2025)]
    fsic_covered: set[tuple[str, str, int]] = set()
    for _, r in fsic.iterrows():
        cc = str(r["COUNTRY"])
        yr = int(r["TIME_PERIOD"])
        ind = str(r["INDICATOR"])
        val = float(r["OBS_VALUE"])
        if cc not in names:
            continue
        if ind == "AQ12_CFSI_PT":
            recs.append({
                "pays_code": cc, "pays_nom": names[cc], "indicateur": "taux_ces_npl_pct",
                "valeur": round(val, 3), "unite": "pct", "annee_ref": yr,
                "source_id": "IMF_FSIC_2026", "notes": "IMF Core FSI : Nonperforming loans to total gross loans (%).",
            })
            fsic_covered.add((cc, "taux_ces_npl_pct", yr))
        elif ind == "AQ14_CFSI_PT":
            recs.append({
                "pays_code": cc, "pays_nom": names[cc], "indicateur": "couverture_provisions_npl_pct",
                "valeur": round(val, 3), "unite": "pct", "annee_ref": yr,
                "source_id": "IMF_FSIC_2026", "notes": "IMF Core FSI : Provisions to nonperforming loans (%).",
            })
            fsic_covered.add((cc, "couverture_provisions_npl_pct", yr))
        elif ind == "FSI55_AFSI_PT" and val > 0:
            recs.append({
                "pays_code": cc, "pays_nom": names[cc], "indicateur": "ratio_ltd_pct",
                "valeur": round(10000.0 / val, 3), "unite": "pct", "annee_ref": yr,
                "source_id": "IMF_FSIC_2026", "notes": "Calculé = 100 / (IMF Additional FSI Customer deposits / noninterbank loans).",
            })
            fsic_covered.add((cc, "ratio_ltd_pct", yr))

    # 3. Compléments GFDD LTD pour pays absents de IMF FSIC (ex. TUN, EGY 2020–2021)
    gfdd_ltd = json.loads((RAW_1D / "wdi_imf/gfdd_ltd_pct.json").read_text(encoding="utf-8"))
    for x in gfdd_ltd:
        v = x.get("value")
        if v is None:
            continue
        cc = x.get("countryiso3code") or x["country"]["id"]
        yr = int(x["date"])
        if cc in names and 2020 <= yr <= 2025 and (cc, "ratio_ltd_pct", yr) not in fsic_covered:
            recs.append({
                "pays_code": cc, "pays_nom": names[cc], "indicateur": "ratio_ltd_pct",
                "valeur": round(float(v), 3), "unite": "pct", "annee_ref": yr,
                "source_id": "WB_GFDD_SI04", "notes": "GFDD Bank credit to bank deposits (%) — année exacte 2020/2021 (pas d'extension).",
            })

    # 4. cash_pct_m3 : MAR exact depuis BAM monetaire_mensuel.csv (décembre 2020–2025)
    mon = pd.read_csv(CLEAN_1A / "monetaire_mensuel.csv", parse_dates=["date"])
    mon_dec = mon[(mon["date"].dt.month == 12) & (mon["date"].dt.year.between(2020, 2025))]
    for _, r in mon_dec.iterrows():
        yr = int(r["date"].year)
        cash_m3 = float(r["circulation_fiduciaire_mdh"]) / float(r["m3_mdh"]) * 100.0
        recs.append({
            "pays_code": "MAR", "pays_nom": "Maroc", "indicateur": "cash_pct_m3",
            "valeur": round(cash_m3, 3), "unite": "pct", "annee_ref": yr,
            "source_id": "BAM_MONETAIRE_T06", "notes": "Circulation fiduciaire / M3 (fin décembre). Pairs non disponibles (IMF MFS_DC HTTP 403 ; WDI FM.LBL.MONY.CN vide).",
        })

    df = pd.DataFrame(recs)
    # Marquer la dernière année disponible par (pays_code, indicateur)
    latest_yr = df.groupby(["pays_code", "indicateur"])["annee_ref"].transform("max")
    df["is_latest"] = df["annee_ref"] == latest_yr
    df = df.sort_values(["indicateur", "pays_code", "annee_ref"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "07_benchmark_international.csv", index=False)
    return df


# ======================================================================
# MODULE 8 — 08_calendrier_chantiers_2026_2030.csv (Sources primaires vérifiées)
# ======================================================================
def build_mod8() -> pd.DataFrame:
    rows = [
        (
            "Programme ferroviaire 2024–2030 (incl. LGV Kénitra–Marrakech 430 km)",
            "Transport ferroviaire", 96.0, 2024, 2030, "EEP (ONCF) / Budget État / Financement alternatif & bancaire",
            "En cours d'exécution ; marchés lancés et financements structurés (2025–2026)",
            "MEF — Note de présentation PLF 2027 (p.25, 166)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "RER Tanger–Tétouan, desserte ferroviaire Nador West Med & modernisation lignes",
            "Transport ferroviaire", 38.0, 2025, 2030, "EEP (ONCF) / Budget État / Partenariats régionaux",
            "Complément annoncé au programme 2024–2030 (PLF 2027 p.25, 166, 169)",
            "MEF — Note de présentation PLF 2027 (p.25, 166, 169)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "Programme aéroportuaire ONDA 2030 (capacité 80 M passagers)",
            "Transport aérien / Coupe du Monde 2030", 38.0, 2025, 2030, "EEP (ONDA) / Financement bancaire & obligataire",
            "En cours (extension Rabat +5 M pass., Mohammed V, Tanger, Marrakech)",
            "MEF — Note de présentation PLF 2027 (p.25, 166, 169)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "Mise à niveau des grands stades nationaux (CAN / Mondial 2030 — phase 1)",
            "Infrastructures sportives / Coupe du Monde 2030", 9.5, 2024, 2028, "Convention État / CDG",
            "5 grands stades en mise à niveau, 4 nouvellement réalisés (PLF 2027 p.190)",
            "MEF — Note de présentation PLF 2027 (p.190) & convention État-CDG",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "Grand Stade Hassan II de Benslimane (115 000 places)",
            "Infrastructures sportives / Coupe du Monde 2030", np.nan, 2025, 2028, "Convention État / CDG / Financement bancaire",
            "En construction selon le calendrier Mondial 2030 ; enveloppe totale consolidée non détaillée dans la Note PLF 2027",
            "MEF — Note de présentation PLF 2027 (p.190-191)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "PNAEPI 2020–2027 (barrages, interconnexions, dessalement, irrigation)",
            "Eau / Souveraineté hydrique", 143.0, 2020, 2027, "Budget État / EEP / PPP",
            "En cours ; objectif dessalement >1,7–1,8 Md m³/an à 2030 (Grand Casablanca phase 1 fin 2026)",
            "MEF — Note de présentation PLF 2026 (p.86-87) & PLF 2027 (p.24, 125)",
            "https://www.finances.gov.ma/Publication/db/2026/note-presentation_Fr.pdf",
        ),
        (
            "Plan d'équipement ONEE 2025–2030 (49,9 Électricité + 22,4 Eau)",
            "Énergie & Eau", 72.3, 2025, 2030, "EEP (ONEE) / Prêts multilatéraux & bancaires",
            "En déploiement (hors capacités MASEN / privés loi 13-09)",
            "MEF / DEPP — Synthèse Rapport EEP PLF 2026 (p.5)",
            "https://www.finances.gov.ma/Publication/db/2026/DEPP_Synth%C3%A8se%20Rapport%20EEP_FR.pdf",
        ),
        (
            "Offre Maroc pour l'hydrogène vert (premiers projets présélectionnés)",
            "Énergie renouvelable / Hydrogène vert", 319.0, 2025, 2030, "Investissement privé / Consortiums internationaux / PPP",
            "Déclinaison opérationnelle engagée ; conventions préliminaires sur 5 consortiums (montant prévisionnel)",
            "Portail du Gouvernement / MEF PLF 2027 (p.11, 18) — Offre Maroc",
            "https://www.maroc.ma/fr/actualites/hydrogene-vert-comite-de-pilotage-loffre-maroc-selectionne-5-investisseurs",
        ),
        (
            "Nouveau Port de Dakhla Atlantique",
            "Infrastructures portuaires", 15.0, 2021, 2028, "Budget État (crédits de paiement 2,57 MMDH en 2027)",
            "Avancement physique 70% à mi-septembre 2026 (coût actualisé >15 MMDH)",
            "MEF — Note de présentation PLF 2027 (p.25, 163)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "Complexe portuaire Nador West Med (plateforme + zone industrialo-portuaire)",
            "Infrastructures portuaires", np.nan, 2016, 2027, "EEP (NWM SA) / Bailleurs (BERD, BAD) / Banques locales & obligataire",
            "Préexploitation et exploitation progressive en 2026 ; liaison routière 2,4 MMDH ; enveloppe globale consolidée hors-site/ZI non figée en un chiffre unique dans PLF 2027",
            "MEF — Note de présentation PLF 2027 (p.25, 145) & PLF 2026 (p.50)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "Réseau national de zones logistiques (750 ha à horizon 2028)",
            "Logistique", np.nan, 2024, 2028, "EEP (AMDL) / PPP",
            "En cours ; enveloppe consolidée non précisée dans la Note PLF 2027",
            "MEF — Note de présentation PLF 2027 (p.25, 166)",
            "https://www.finances.gov.ma/Publication/db/2027/Note-presentation_Fr.pdf",
        ),
        (
            "Investissements annuels cumulés des EEP (référence macro 2026–2028)",
            "Ensemble du secteur EEP", 506.2, 2026, 2028, "EEP / Autofinancement / Dette bancaire, obligataire & extérieure",
            "Projections DEPP PLF 2026 : 179,7 MMDH (2026) + 159,0 (2027) + 167,5 (2028)",
            "MEF / DEPP — Synthèse Rapport EEP PLF 2026 (p.3)",
            "https://www.finances.gov.ma/Publication/db/2026/DEPP_Synth%C3%A8se%20Rapport%20EEP_FR.pdf",
        ),
    ]
    cols = [
        "programme", "secteur", "enveloppe_totale_mmdh", "horizon_debut", "horizon_fin",
        "mode_financement_principal", "statut_2026", "source_officielle", "url_source",
    ]
    df = pd.DataFrame(rows, columns=cols)
    df.to_csv(OUT_DIR / "08_calendrier_chantiers_2026_2030.csv", index=False)
    return df


# ======================================================================
# MANIFESTE DE SOURCES — sources_manifest_1d.csv
# ======================================================================
def build_manifest() -> pd.DataFrame:
    entries = [
        ("BAM_DSB_2020", "01_ces_ventilation_couverture", "Bank Al-Maghrib", "Rapport annuel sur la supervision bancaire — Exercice 2020", "2021", "https://www.bkam.ma/content/download/739538/8419638/BKAM-DSB-2020.pdf", "01_raw/partie1_enrichissement/bam/bam_dsb_2020.pdf", "OK"),
        ("BAM_DSB_2021", "01_ces_ventilation_couverture", "Bank Al-Maghrib", "Rapport annuel sur la supervision bancaire — Exercice 2021", "2022", "https://www.bkam.ma/content/download/765225/8597844/Rapport-DSB-2021.pdf", "01_raw/partie1_enrichissement/bam/bam_dsb_2021.pdf", "OK"),
        ("BAM_DSB_2024", "01_ces_ventilation_couverture", "Bank Al-Maghrib", "Rapport annuel sur la supervision bancaire — Exercice 2024", "2025", "https://www.bkam.ma/content/download/828688/9035256/Rapport%20DSB%202024.pdf", "01_raw/partie1_enrichissement/bam/bam_dsb_2024.pdf", "OK"),
        ("BAM_DSB_2025", "01_ces_ventilation_couverture", "Bank Al-Maghrib", "Rapport annuel sur la supervision bancaire — Exercice 2025", "2026", "https://www.bkam.ma/content/download/847382/9161972/Rapport%20DSB%202025.pdf", "01_raw/partie1_enrichissement/bam/bam_dsb_2025.pdf", "OK"),
        ("BAM_T15_BRANCHES", "02_credit_par_secteur", "Bank Al-Maghrib", "Tableau 15 — Ventilation trimestrielle des crédits par terme et par branche d'activité", "2026-11", "https://www.bkam.ma/content/download/632827/7098263/15-Ventilation%20trimestrielle%20des%20cr%C3%A9dits%20par%20terme%20et%20par%20branche%20d'activit%C3%A9.xlsx", "01_raw/partie1_enrichissement/bam/bam_t15_credit_branches.xlsx", "OK"),
        ("BAM_T04_PARTICIPATIVES", "03_finance_participative", "Bank Al-Maghrib", "Tableau 4 — Compte de patrimoine des banques et fenêtres participatives", "2026-11", "https://www.bkam.ma/content/download/632817/7098243/4-Compte%20De%20Patrimoine%20Des%20banques%20et%20fen%C3%A9tres%20participatives.xlsx", "01_raw/partie1_enrichissement/bam/bam_t04_participatives.xlsx", "OK"),
        ("MEF_DTFE_PLF2024", "04_detenteurs_dette_interieure_bdt", "MEF / DTFE", "Rapport sur la Dette publique — PLF 2024", "2023-10", "https://www.finances.gov.ma/Publication/db/2024/Rapport-Dette-publique_Fr.pdf", "01_raw/partie1_enrichissement/mef_dtfe/mef_rapport_dette_plf2024.pdf", "OK"),
        ("MEF_DTFE_PLF2026", "04_detenteurs_dette_interieure_bdt", "MEF / DTFE", "Rapport sur la Dette publique — PLF 2026", "2025-10", "https://www.finances.gov.ma/Publication/db/2026/Rapport-Dette-publique_Fr.pdf", "01_raw/partie1_enrichissement/mef_dtfe/mef_rapport_dette_plf2026.pdf", "OK"),
        ("MEF_DTFE_PLF2027", "04_detenteurs_dette_interieure_bdt", "MEF / DTFE", "Rapport sur la Dette publique — PLF 2027", "2026-10", "https://www.finances.gov.ma/Publication/db/2027/Rapport-Dette-publique_Fr.pdf", "01_raw/partie1_enrichissement/mef_dtfe/mef_rapport_dette_plf2027.pdf", "OK"),
        ("BAM_T03_T05_T25_T29_T30_T33", "04_detenteurs_dette_interieure_bdt", "Bank Al-Maghrib", "Comptes de patrimoine T03 (banques), T05/T25 (OPCVM), T29 (assurances), T30 (retraites), T33 (CDG)", "2026-11", "https://www.bkam.ma/Statistiques/Statistiques-monetaires/Series-statistiques-monetaires", "01_raw/partie1_enrichissement/bam/", "OK"),
        ("MEF_MACRO_DETTE_INT", "04_detenteurs_dette_interieure_bdt", "MEF / DTFE", "Dette intérieure totale du Trésor (table 02_clean/partie1_macro/macro_annuel.csv)", "2026-12", "https://www.finances.gov.ma/", "02_clean/partie1_macro/macro_annuel.csv", "OK"),
        ("OC_BAM_WDI_EXT", "05_aor_balance_ext_change", "Office des Changes / BAM / WDI", "BP annuelle MBP6, Compte courant, MRE, Voyages, IDE, AOR BAM, couverture mois RA BAM, FX WDI PA.NUS.FCRF", "2026-12", "https://www.oc.gov.ma/fr/etudes-et-statistiques/series-statistiques", "01_raw/partie1_enrichissement/oc/", "OK"),
        ("OC_BAM_EXT_MENSUEL", "05_aor_balance_ext_change", "Office des Changes / BAM", "Matrices mensuelles MRE et Voyages OC + AOR mensuel BAM", "2026-12", "https://www.oc.gov.ma/fr/etudes-et-statistiques/series-statistiques", "01_raw/partie1_enrichissement/oc/", "OK"),
        ("BAM_RA_HCP_CLIMAT", "06_canal_climatique_secheresse", "Bank Al-Maghrib / HCP", "Rapports annuels BAM 2007–2025 (récoltes céréalières, blé, énergie) + macro_annuel.csv Base 2014", "2026", "https://www.bkam.ma/Publications-et-recherche/Publications-institutionnelles/Rapport-annuel", "01_raw/partie1_macro/bam/", "OK"),
        ("HCP_I4166_BAM_CORE", "06_canal_climatique_secheresse", "HCP / Bank Al-Maghrib", "IPC Base 2017 (i_i4166 : Global & Alimentaire) + Inflation sous-jacente BAM", "2026-11", "https://data.gov.ma/", "01_raw/partie1_macro/hcp/hcp_i_i4166_data.xlsx", "OK"),
        ("WDI_FS_AST_PRVT", "07_benchmark_international", "Banque mondiale (WDI)", "Domestic credit to private sector (% of GDP) — FS.AST.PRVT.GD.ZS", "2026-12-16", "https://api.worldbank.org/v2/country/MAR/indicator/FS.AST.PRVT.GD.ZS?format=json", "01_raw/partie1_enrichissement/wdi_imf/wdi_credit_prive_pct_pib.json", "OK"),
        ("IMF_FSIC_2026", "07_benchmark_international", "FMI (SDMX 3.0)", "Financial Soundness Indicators Core/Additional (AQ12_CFSI_PT, AQ14_CFSI_PT, FSI55_AFSI_PT)", "2026-12", "https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/FSIC/", "01_raw/partie1_enrichissement/wdi_imf/imf_fsic_ext.csv", "OK"),
        ("WB_GFDD_SI04", "07_benchmark_international", "Banque mondiale (GFDD)", "Bank credit to bank deposits (%) — GFDD.SI.04 (source=32)", "2022-09-23", "https://api.worldbank.org/v2/country/TUN/indicator/GFDD.SI.04?format=json&source=32", "01_raw/partie1_enrichissement/wdi_imf/gfdd_ltd_pct.json", "PARTIEL_2021"),
        ("BAM_MONETAIRE_T06", "07_benchmark_international", "Bank Al-Maghrib", "Circulation fiduciaire / M3 (fin décembre, 02_clean/partie1_macro/monetaire_mensuel.csv)", "2026-12", "https://www.bkam.ma/Statistiques/Statistiques-monetaires/Series-statistiques-monetaires", "02_clean/partie1_macro/monetaire_mensuel.csv", "OK"),
    ]
    cols = ["source_id", "module", "institution", "titre_document", "date_publication", "url", "fichier_local_raw", "statut_acces"]
    df = pd.DataFrame(entries, columns=cols)
    df.to_csv(OUT_DIR / "sources_manifest_1d.csv", index=False)
    return df


def main() -> None:
    print("=== Sprint 1D-1 — Exécution de 13_build_clean_1d.py ===")
    t1 = build_mod1(); print(f"[OK] 01_ces_ventilation_couverture.csv ({len(t1)} rows, {t1['annee'].min()}–{t1['annee'].max()})")
    t2 = build_mod2(); print(f"[OK] 02_credit_par_secteur.csv ({len(t2)} rows, {t2['date'].min()}–{t2['date'].max()})")
    t3 = build_mod3(); print(f"[OK] 03_finance_participative.csv ({len(t3)} rows, {t3['date'].min()}–{t3['date'].max()})")
    t4 = build_mod4(); print(f"[OK] 04_detenteurs_dette_interieure_bdt.csv ({len(t4)} rows, {t4['annee'].min()}–{t4['annee'].max()})")
    t5 = build_mod5(); print(f"[OK] 05_aor_balance_ext_change.csv ({len(t5)} rows, A:{t5[t5['frequence']=='annuel']['date'].min()}–{t5[t5['frequence']=='annuel']['date'].max()} | M:{t5[t5['frequence']=='mensuel']['date'].min()}–{t5[t5['frequence']=='mensuel']['date'].max()})")
    t6 = build_mod6(); print(f"[OK] 06_canal_climatique_secheresse.csv ({len(t6)} rows, A:{t6[t6['frequence']=='annuel']['date'].min()}–{t6[t6['frequence']=='annuel']['date'].max()} | M:{t6[t6['frequence']=='mensuel']['date'].min()}–{t6[t6['frequence']=='mensuel']['date'].max()})")
    t7 = build_mod7(); print(f"[OK] 07_benchmark_international.csv ({len(t7)} rows, {t7['pays_code'].nunique()} pays/zones, {t7['indicateur'].nunique()} indicateurs)")
    t8 = build_mod8(); print(f"[OK] 08_calendrier_chantiers_2026_2030.csv ({len(t8)} rows)")
    sm = build_manifest(); print(f"[OK] sources_manifest_1d.csv ({len(sm)} rows)")


if __name__ == "__main__":
    main()
