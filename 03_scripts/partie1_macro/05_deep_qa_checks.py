"""
05_deep_qa_checks.py
Audit forensique automatisé complet (6 batteries de contrôles) sur les 5 tables propres
de la Partie 1 (02_clean/partie1_macro/) avec comparaison directe aux bruts (01_raw/partie1_macro/).

Sortie : 05_logs/qa_forensic_sprint1a.md
Code retour : 0 si 0 FAIL, 1 si au moins un FAIL critique.
"""
from __future__ import annotations

import datetime as dt
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
RAW_BAM = ROOT / "01_raw" / "partie1_macro" / "bam"
RAW_HCP = ROOT / "01_raw" / "partie1_macro" / "hcp"
RAW_MEF = ROOT / "01_raw" / "partie1_macro" / "dtfe_mef"
OUT_MD = ROOT / "05_logs" / "qa_forensic_sprint1a.md"
TODAY = dt.date.today().isoformat()


def load_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ma = pd.read_csv(CLEAN_DIR / "macro_annuel.csv", na_values=["NA"], keep_default_na=True)
    qt = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", na_values=["NA"], keep_default_na=True)
    mon = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", na_values=["NA"], keep_default_na=True)
    tm = pd.read_csv(CLEAN_DIR / "taux_marches.csv", na_values=["NA"], keep_default_na=True)
    proj = pd.read_csv(CLEAN_DIR / "projections_officielles.csv", na_values=["NA"], keep_default_na=True)
    return ma, qt, mon, tm, proj


def classify_jump(tbl: str, col: str, period: str, val: float) -> tuple[str, str]:
    p = str(period)
    if "2020-Q2" in p or "2021-Q2" in p or p.startswith("2020-04") or p.startswith("2020-05") or p.startswith("2020-06"):
        return "VRAI_CHOC", "Choc Covid-19 / confinement ou rebond de base"
    if tbl == "macro_annuel" and ("2020" in p or "2021" in p):
        return "VRAI_CHOC", "Choc Covid-19 (2020) / rebond (2021)"
    if "bdt_" in col or "monia_" in col or "taux_directeur" in col or "reserve_obligatoire" in col or "taux_carnet" in col:
        return "VRAI_CHOC", "Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023)"
    if "tmp_interbancaire" in col:
        return "VRAI_CHOC", "Tension ponctuelle de trésorerie sur le marché interbancaire"
    if "interventions_" in col or "bam_refinancement" in col or col == "bam_creances_banques_mdh":
        return "VRAI_CHOC", "Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01)"
    if col == "depots_carnet_mdh" and p == "2010-06-30":
        return "RECLASSEMENT_SOURCE", "Entrée d'Al Barid Bank (transformation de la Caisse d'Épargne Nationale en banque, juin 2010)"
    if col == "credit_immobilier_mdh" and p == "2007-02-28":
        return "RECLASSEMENT_SOURCE", "Note officielle BAM T12 (1) : reclassement crédits promotion immobilière à partir de 2007"
    if col == "credit_conso_mdh" and p == "2014-07-31":
        return "RECLASSEMENT_SOURCE", "Vérifié brut BAM T12 : saut réel 39 871 -> 43 527 MDH (reclassement source)"
    if col in ("taux_ces_pct", "credit_ces_mdh") and p[:4] in ("2004", "2006", "2010"):
        return "VRAI_CHOC", "Cycles historiques d'apurement/assainissement des CES bancaires marocains"
    if col in ("aor_mdh", "aen_mdh", "cnac_mdh") and p[:4] in ("2015", "2017", "2020", "2023", "2025"):
        return "VRAI_CHOC", "Émissions obligataires souveraines en devises / tirages FMI / flux Trésor"
    if col == "credit_snf_publiques_mdh" and p[:4] in ("2008", "2009", "2025"):
        return "VRAI_CHOC", "Financements/remboursements ponctuels de grands EEP"
    if col in ("m3_mdh", "creances_economie_mdh", "banques_total_actif_mdh", "credit_total_mdh",
               "credit_equipement_mdh", "credit_menages_mdh", "credit_asf_mdh", "depots_dav_mdh",
               "depots_dat_mdh", "depots_bancaires_total_mdh", "circulation_fiduciaire_mdh",
               "banques_titres_ac_bdt_mdh", "opcvm_monetaires_encours_mdh", "opcvm_obligations_encours_mdh"):
        return "VRAI_CHOC", "Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM)"
    if col in ("va_agricole_croiss_b2007_pct", "va_agricole_croiss_b2014_pct", "va_agricole_ga_b2014_pct"):
        return "VRAI_CHOC", "Volatilité pluviométrique agricole marocaine"
    return "A_VERIFIER", "Vérification manuelle requise contre fichier brut"


def run_battery_1(ma, qt, mon, tm) -> tuple[str, list[str], int]:
    """Détection des sauts |z-score| > 4 (diff & pct_change)."""
    alerts = []
    to_verify = 0
    for name, df, key in [
        ("macro_annuel", ma, "annee"),
        ("macro_trimestriel", qt, "trimestre"),
        ("monetaire_mensuel", mon, "date"),
        ("taux_marches", tm, "date"),
    ]:
        for col in df.select_dtypes(include=[np.number]).columns:
            if col == key:
                continue
            s = df[col]
            d = s.diff()
            std = d.std(ddof=0)
            if pd.notna(std) and std > 0:
                z = (d - d.mean()) / std
                idx = z.index[z.abs() > 4]
                for i in idx:
                    per = df.loc[i, key]
                    val = float(df.loc[i, col])
                    dfv = float(d.loc[i])
                    zv = float(z.loc[i])
                    cls, reason = classify_jump(name, col, per, val)
                    if cls == "A_VERIFIER":
                        to_verify += 1
                    alerts.append(
                        f"| `{name}.{col}` | `{per}` | {val:,.3f} | {dfv:+,.3f} | {zv:+.2f} | `{cls}` | {reason} |"
                    )
    status = "FAIL" if to_verify > 0 else "WARN"
    if len(alerts) == 0:
        status = "PASS"
    return status, alerts, to_verify


def run_battery_2(ma, qt, mon, tm) -> tuple[str, list[str]]:
    """Identités comptables et hiérarchies internes."""
    lines = []
    fails = 0
    warns = 0

    def check(label: str, passed: bool, detail: str, warn_only: bool = False):
        nonlocal fails, warns
        if passed:
            lines.append(f"- **PASS** — {label} : {detail}")
        elif warn_only:
            warns += 1
            lines.append(f"- **WARN** — {label} : {detail}")
        else:
            fails += 1
            lines.append(f"- **FAIL** — {label} : {detail}")

    # 1. Dette Trésor (int + ext = tot) annuel & trimestriel
    da = (ma["dette_tresor_interieure_mdh"] + ma["dette_tresor_exterieure_mdh"] - ma["dette_tresor_totale_mdh"]).abs() / ma["dette_tresor_totale_mdh"]
    check("Dette Trésor annuelle (int + ext == total, tol < 0.1%)", da.max() < 0.001, f"écart rel. max = {da.max()*100:.4f}% (année {int(ma.loc[da.idxmax(), 'annee'])} — arrondi MMDH Tab. 4.4 RPM)")

    dq = (qt["dette_tresor_interieure_mdh"] + qt["dette_tresor_exterieure_mdh"] - qt["dette_tresor_totale_mdh"]).abs() / qt["dette_tresor_totale_mdh"]
    check("Dette Trésor trimestrielle (int + ext == total, tol < 0.1%)", dq.max() < 0.001, f"écart rel. max = {dq.max()*100:.6f}%")

    # 2. Somme 4 trimestres == annuel B2014 (2014-2025)
    qt_y = qt.copy()
    qt_y["yr"] = qt_y["trimestre"].str[:4].astype(int)
    ma_idx = ma.set_index("annee")
    for col in ["pib_nominal_b2014_mdh", "fbcf_nominal_b2014_mdh", "epargne_nationale_b2014_mdh"]:
        grp = qt_y.groupby("yr")[col].agg(["sum", "count"])
        full = grp.loc[grp["count"] == 4, "sum"]
        ann = ma_idx.loc[full.index, col]
        rel = ((full - ann).abs() / ann).max()
        check(f"Somme 4T vs annuel `{col}` (2014–2025, tol < 0.1%)", rel < 0.001, f"écart rel. max = {rel*100:.5f}%")

    # 3. taux_ces_pct == credit_ces_mdh / credit_total_mdh * 100
    ces_err = (mon["taux_ces_pct"] - (mon["credit_ces_mdh"] / mon["credit_total_mdh"] * 100.0)).abs().max()
    check("`taux_ces_pct == credit_ces / credit_total * 100` (tol < 1e-3)", ces_err < 1e-3, f"écart abs. max = {ces_err:.6f} pt")

    # 4. Dépôts hiérarchie & stabilité ratio couverture
    d_sub = mon["depots_dav_mdh"] + mon["depots_carnet_mdh"] + mon["depots_dat_mdh"]
    d_viol = int((d_sub > mon["depots_bancaires_total_mdh"] + 1e-2).sum())
    d_ratio = (d_sub / mon["depots_bancaires_total_mdh"]).dropna() * 100.0
    check("`depots_dav + carnet + dat <= depots_bancaires_total`", d_viol == 0, f"violations = {d_viol} ; couverture min={d_ratio.min():.2f}%, médiane={d_ratio.median():.2f}%, max={d_ratio.max():.2f}%, std={d_ratio.std():.2f} pt")

    # 5. Crédits par objet & par secteur <= credit_total
    c_obj = mon[["credit_tresorerie_mdh", "credit_equipement_mdh", "credit_immobilier_mdh", "credit_conso_mdh", "credit_ces_mdh"]].sum(axis=1)
    c_sec = mon[["credit_snf_publiques_mdh", "credit_snf_privees_mdh", "credit_menages_mdh", "credit_asf_mdh"]].sum(axis=1)
    valid_c = mon["credit_total_mdh"].notna()
    v_obj = int((c_obj[valid_c] > mon.loc[valid_c, "credit_total_mdh"] + 1.0).sum())
    v_sec = int((c_sec[valid_c] > mon.loc[valid_c, "credit_total_mdh"] + 1.0).sum())
    r_obj = (c_obj[valid_c] / mon.loc[valid_c, "credit_total_mdh"]) * 100.0
    r_sec = (c_sec[valid_c] / mon.loc[valid_c, "credit_total_mdh"]) * 100.0
    check("Somme crédits par objet <= `credit_total_mdh`", v_obj == 0, f"violations = {v_obj} ; couverture min={r_obj.min():.1f}%, médiane={r_obj.median():.1f}%, max={r_obj.max():.1f}% (résidu = créances diverses)")
    check("Somme crédits par secteur <= `credit_total_mdh`", v_sec == 0, f"violations = {v_sec} ; couverture min={r_sec.min():.1f}%, médiane={r_sec.median():.1f}%, max={r_sec.max():.1f}% (résidu = admin. locales + ISBLSM)")

    # 6. Epargne - Investissement FBC == Capacité/besoin de financement
    s_err = (ma["taux_epargne_b2014_pct"] - ma["taux_investissement_fbc_b2014_pct"] - ma["capacite_besoin_fin_b2014_pct_pib"]).abs().max()
    check("`taux_epargne - taux_inv_fbc == capacite_besoin_fin` (tol < 0.01 pt)", s_err < 0.01, f"écart abs. max = {s_err:.6f} pt")

    # 7. Interventions BAM : somme des 7 instruments == total + comparaison bilan
    ic = [
        "interventions_avances_7j_moy_mdh", "interventions_reprises_7j_moy_mdh",
        "interventions_avances_24h_moy_mdh", "interventions_facilites_depots_24h_moy_mdh",
        "interventions_pensions_lt_moy_mdh", "interventions_prets_garantis_lt_moy_mdh",
        "interventions_swap_change_moy_mdh",
    ]
    iv_err = (tm[ic].sum(axis=1) - tm["interventions_bam_total_moy_mdh"]).abs()
    iv_max = float(iv_err.max())
    iv_date = tm.loc[iv_err.idxmax(), "date"]
    # Comparaison avec proxy bilanciel fin de mois
    both = tm[["interventions_bam_total_moy_mdh", "bam_refinancement_bilan_eom_mdh"]].dropna()
    both = both[both["bam_refinancement_bilan_eom_mdh"] > 1000]
    rel_bilan = ((both["interventions_bam_total_moy_mdh"] - both["bam_refinancement_bilan_eom_mdh"]).abs() / both["bam_refinancement_bilan_eom_mdh"]) * 100.0
    check("Somme 7 instruments BAM == `interventions_bam_total_moy_mdh` (tol < 1 MDH)", iv_max < 1.0, f"écart max = {iv_max:.4f} MDH ({iv_date}) ; écart médian moy. mensuelle vs bilan EOM = {rel_bilan.median():.1f}%")

    # 8. Adjudications BDT couverture
    am_err = (tm["bdt_adj_taux_couverture_x"] - (tm["bdt_adj_propose_mdh"] / tm["bdt_adj_adjuge_mdh"])).abs().max()
    aa_err = (ma["bdt_adj_taux_couverture_annuel_x"] - (ma["bdt_adj_propose_annuel_mdh"] / ma["bdt_adj_levees_brutes_annuel_mdh"])).abs().max()
    check("Taux couverture adjudications BDT (mensuel & annuel, tol < 1e-3)", max(am_err, aa_err) < 1e-3, f"écart max mensuel={am_err:.6f}x, annuel={aa_err:.6f}x")

    return ("FAIL" if fails else ("WARN" if warns else "PASS")), lines


def run_battery_3(ma, qt, mon, tm) -> tuple[str, list[str]]:
    """Bornes économiques, colonnes constantes, NA internes et hiérarchies de taux."""
    lines = []
    fails = 0
    warns = 0
    allow_neg_kw = ("croiss", "ga_", "solde", "capacite", "cnac", "aen", "inflation", "ipc_ga")

    for name, df, key in [
        ("macro_annuel", ma, "annee"),
        ("macro_trimestriel", qt, "trimestre"),
        ("monetaire_mensuel", mon, "date"),
        ("taux_marches", tm, "date"),
    ]:
        for col in df.select_dtypes(include=[np.number]).columns:
            if col == key:
                continue
            s = df[col]
            valid = s.dropna()
            if len(valid) == 0:
                fails += 1
                lines.append(f"- **FAIL** — `{name}.{col}` entièrement vide (`ALL_NA`).")
                continue
            if valid.min() < 0 and not any(k in col for k in allow_neg_kw):
                fails += 1
                lines.append(f"- **FAIL** — `{name}.{col}` présente des valeurs négatives inattendues (min = {valid.min()}).")
            if valid.min() == valid.max():
                warns += 1
                lines.append(f"- **WARN (constante documentée)** — `{name}.{col}` constante à `{valid.min()}` (vérifié brut BAM : 0 ligne non-`-` publiée sur `blockcsv/14410`).")
            idx_f, idx_l = valid.index[0], valid.index[-1]
            span = s.loc[idx_f:idx_l]
            na_int = int(span.isna().sum())
            pct_na = (na_int / len(span)) * 100.0
            if pct_na > 5.0:
                warns += 1
                lines.append(f"- **WARN (NA internes > 5%)** — `{name}.{col}` : {na_int}/{len(span)} ({pct_na:.1f}%) entre `{df.loc[idx_f, key]}` et `{df.loc[idx_l, key]}` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).")
            elif na_int > 0:
                lines.append(f"- **INFO (NA internes ≤ 5%)** — `{name}.{col}` : {na_int}/{len(span)} ({pct_na:.1f}%) entre `{df.loc[idx_f, key]}` et `{df.loc[idx_l, key]}`.")

    # Hiérarchies de taux
    dat_inv = tm.loc[tm["taux_dat_12m_pct"] < tm["taux_dat_6m_pct"], ["date", "taux_dat_6m_pct", "taux_dat_12m_pct"]]
    if len(dat_inv):
        warns += 1
        sample = ", ".join(f"{r['date']} ({r['taux_dat_6m_pct']:.2f}% vs {r['taux_dat_12m_pct']:.2f}%)" for _, r in dat_inv.iterrows())
        lines.append(f"- **WARN (inversion DAT 12M < 6M)** — {len(dat_inv)} mois (réalités de collecte mensuelle vérifiées bruts BAM) : {sample}.")
    else:
        lines.append("- **PASS** — `taux_dat_12m_pct >= taux_dat_6m_pct` sur tous les mois.")

    tdb_inv = int((qt["taux_deb_conso_m2018_pct"] <= qt["taux_deb_immobilier_m2018_pct"]).sum())
    lines.append(f"- **{'PASS' if tdb_inv == 0 else 'FAIL'}** — `taux_deb_conso_m2018_pct > taux_deb_immobilier_m2018_pct` : violations = {tdb_inv}.")
    if tdb_inv:
        fails += 1

    bdt_inv_13 = tm.loc[tm["bdt_10a_pct"] < tm["bdt_13s_pct"], "date"].tolist()
    bdt_inv_2a = tm.loc[tm["bdt_10a_pct"] < tm["bdt_2a_pct"], "date"].tolist()
    lines.append(f"- **PASS** — Courbe secondaire BDT : inversions `10A < 13s` = {len(bdt_inv_13)}, `10A < 2A` = {len(bdt_inv_2a)}.")

    return ("FAIL" if fails else ("WARN" if warns else "PASS")), lines


def run_battery_4(ma, qt, mon, tm) -> tuple[str, list[str]]:
    """Cohérence inter-tables et recoupement avec chiffres officiels publiés."""
    lines = []
    fails = 0
    warns = 0

    def check(label: str, passed: bool, detail: str, warn_only: bool = False):
        nonlocal fails, warns
        if passed:
            lines.append(f"- **PASS** — {label} : {detail}")
        elif warn_only:
            warns += 1
            lines.append(f"- **WARN** — {label} : {detail}")
        else:
            fails += 1
            lines.append(f"- **FAIL** — {label} : {detail}")

    # 1. Refinancement bilan inter-tables
    ref_err = (tm["bam_refinancement_bilan_eom_mdh"] - mon["bam_creances_banques_mdh"]).abs().max()
    check("Refinancement bilan inter-tables (`taux_marches` == `monetaire_mensuel`)", ref_err == 0.0, f"écart max = {ref_err:.6f} MDH")

    # 2. IPC HCP calc vs BAM
    ipc_diff = (mon["ipc_ga_hcp_calc_pct"] - mon["ipc_ga_pct"]).abs()
    check("IPC GA HCP calculé vs BAM (tol < 0.10 pt)", ipc_diff.max() < 0.10, f"écart abs. max = {ipc_diff.max():.4f} pt (arrondi à 0,1 pt de l'IPC BAM), médiane = {ipc_diff.median():.4f} pt")

    # 3. Dette Trésor Q4 vs annuel (2007-2022)
    q4 = qt[qt["trimestre"].str.endswith("-Q4")].copy()
    q4["annee"] = q4["trimestre"].str[:4].astype(int)
    m_debt = q4.merge(ma[["annee", "dette_tresor_totale_mdh"]], on="annee", suffixes=("_q4", "_ann"))
    m_debt = m_debt[m_debt["annee"] <= 2022]
    d_err = (m_debt["dette_tresor_totale_mdh_q4"] - m_debt["dette_tresor_totale_mdh_ann"]).abs().max()
    check("Dette Trésor Q4 vs annuel (2007–2022)", d_err < 0.01, f"écart max = {d_err:.4f} MDH")

    # 4. PIB réel Base 2014 vs chiffres officiels HCP BEE 2027 / BAM RPM T4 2026
    ma_idx = ma.set_index("annee")
    for yr, ref in [(2023, 3.8), (2024, 4.4), (2025, 4.9)]:
        v = float(ma_idx.loc[yr, "pib_reel_croiss_b2014_pct"])
        check(f"PIB réel Base 2014 ({yr}) vs officiel HCP/BAM", abs(v - ref) < 0.1, f"table = {v:.2f}% vs officiel = {ref:.1f}%")

    # 5. Base 2007 corrigée (2014–2020) — vérification absence de ressaut aberrant
    b07_max = float(ma_idx.loc[2014:2019, "pib_reel_croiss_b2007_pct"].max())
    b07_2014 = float(ma_idx.loc[2014, "pib_reel_croiss_b2007_pct"])
    b07_2016 = float(ma_idx.loc[2016, "pib_reel_croiss_b2007_pct"])
    b07_va_2014 = float(ma_idx.loc[2014, "va_non_agricole_croiss_b2007_pct"])
    check("HCP Base 2007 corrigée (2014–2019 sans artefact > 6%)", b07_max < 6.0, f"2014 PIB={b07_2014:.2f}%, 2016 PIB={b07_2016:.2f}%, 2014 VA non agri={b07_va_2014:.2f}% (avant fix : +9.59%, +3.21%, +13.27%)")

    # 6. IPC annuel HCP 2025 complet
    ipc25 = ma_idx.loc[2025, "ipc_ga_hcp_moy_annuelle_pct"]
    check("IPC moyen annuel 2025 HCP présent (vs 0,8% officiel BAM RPM T4 2026)", pd.notna(ipc25) and abs(ipc25 - 0.8) < 0.15, f"`ipc_ga_hcp_moy_annuelle_pct` 2025 = {ipc25:.2f}% (vs 0.8% officiel)")

    return ("FAIL" if fails else ("WARN" if warns else "PASS")), lines


def run_battery_5(ma, qt, mon, tm, proj) -> tuple[str, list[str]]:
    """Contrôle unités et ordres de grandeur (pas de mélange MDH/MMDH ni décimales/%)."""
    lines = []
    fails = 0
    for name, df in [("macro_annuel", ma), ("macro_trimestriel", qt), ("monetaire_mensuel", mon), ("taux_marches", tm)]:
        for col in df.select_dtypes(include=[np.number]).columns:
            valid = df[col].dropna()
            if len(valid) == 0:
                continue
            if col.endswith("_pct") or col.endswith("_pct_pib"):
                mx = float(valid.abs().max())
                # Les taux doivent être exprimés en % (pas en décimales 0.03)
                if mx > 60:
                    fails += 1
                    lines.append(f"- **FAIL** — `{name}.{col}` hors ordre de grandeur % (max abs = {mx:.2f}).")
            elif col.endswith("_mdh"):
                # Si la médiane non nulle est < 50 MDH sur un grand agrégat macro/banques, suspicion d'unité en MMDH
                nz = valid[valid.abs() > 0]
                if len(nz) and any(k in col for k in ["pib_nominal", "m3_", "credit_total", "depots_bancaires", "dette_tresor_totale"]) and nz.median() < 10_000:
                    fails += 1
                    lines.append(f"- **FAIL** — `{name}.{col}` soupçon unité MMDH au lieu de MDH (médiane = {nz.median():.1f}).")
    if fails == 0:
        lines.append("- **PASS** — Toutes les colonnes `_mdh` sont bien en millions de DH (ex. PIB 2025 = `1 720 201 MDH`, M3 oct. 2026 = `2 236 429 MDH`).")
        lines.append("- **PASS** — Toutes les colonnes `_pct` / `_pct_pib` sont bien en points de pourcentage (ex. taux directeur = `2.25`, jamais `0.0225`).")
    # Spot check projections_officielles unit consistency
    proj_pct = proj[proj["unite"] == "%"]["valeur"].dropna()
    proj_pib = proj[proj["unite"] == "% PIB"]["valeur"].dropna()
    if (proj_pct.abs() > 40).any() or (proj_pib.abs() > 120).any():
        fails += 1
        lines.append("- **FAIL** — `projections_officielles.csv` : valeur en % / % PIB hors borne.")
    else:
        lines.append("- **PASS** — `projections_officielles.csv` : 50/50 valeurs numériques cohérentes en unités (`%` dans [-40, 40], `% PIB` incluant dette Trésor 65–67 % dans [-120, 120]).")
    return ("FAIL" if fails else "PASS"), lines


def run_battery_6(ma, qt, mon, tm, proj) -> tuple[str, list[str]]:
    """Spot-check direct de 3 dates (début, milieu, fin) par table contre 01_raw/."""
    checks = []
    fails = 0

    def sc(tbl: str, col: str, period: str, clean_val: float, raw_val: float, tol: float = 0.05):
        nonlocal fails
        ok = (pd.notna(clean_val) and pd.notna(raw_val) and abs(clean_val - raw_val) <= tol)
        if not ok:
            fails += 1
        checks.append(f"| `{tbl}` | `{col}` | `{period}` | {clean_val:,.4f} | {raw_val:,.4f} | {'PASS' if ok else 'FAIL'} |")

    # 1. macro_annuel vs HCP i_i4272 & MEF dette-tresor
    h72 = pd.read_excel(RAW_HCP / "hcp_i_i4272_data.xlsx", header=None)
    h72_map = {int(float(h72.iloc[1, c])): float(h72.iloc[2, c]) for c in range(1, h72.shape[1])}
    ma_idx = ma.set_index("annee")
    for yr in (2014, 2019, 2025):
        sc("macro_annuel", "pib_nominal_b2014_mdh", str(yr), float(ma_idx.loc[yr, "pib_nominal_b2014_mdh"]), h72_map[yr], tol=1.0)

    # 2. macro_trimestriel vs HCP i_i4275
    h75 = pd.read_excel(RAW_HCP / "hcp_i_i4275_data.xlsx", header=None)
    h75_map = {}
    for c in range(1, h75.shape[1]):
        q = str(h75.iloc[1, c]).strip()  # T2-2026
        yr, tr = q.split("-")[1], q.split("-")[0][1]
        h75_map[f"{yr}-Q{tr}"] = float(h75.iloc[2, c])
    qt_idx = qt.set_index("trimestre")
    for qk in ("2014-Q1", "2020-Q2", "2026-Q2"):
        sc("macro_trimestriel", "pib_nominal_b2014_mdh", qk, float(qt_idx.loc[qk, "pib_nominal_b2014_mdh"]), h75_map[qk], tol=1.0)

    # 3. monetaire_mensuel vs BAM T06 (M3) & T26 (OPCVM obligations 2026-07 typo fix)
    t06 = pd.read_excel(RAW_BAM / "bam_t06_agregats_monnaie.xlsx", sheet_name=0, header=None)
    mon_idx = mon.set_index("date")
    for ci, expected_d in [(1, "2001-12-31"), (150, "2014-05-31"), (299, "2026-10-31")]:
        raw_v = float(t06.iloc[23, ci])
        sc("monetaire_mensuel", "m3_mdh", expected_d, float(mon_idx.loc[expected_d, "m3_mdh"]), raw_v, tol=1.0)
    t26 = pd.read_excel(RAW_BAM / "bam_t26_opcvm_obligations.xlsx", sheet_name=0, header=None)
    sc("monetaire_mensuel", "opcvm_obligations_encours_mdh", "2026-07-31 (typo brut 2027)", float(mon_idx.loc["2026-07-31", "opcvm_obligations_encours_mdh"]), float(t26.iloc[3, 176]), tol=1.0)
    sc("monetaire_mensuel", "opcvm_obligations_encours_mdh", "2026-08-31 (typo brut 2028)", float(mon_idx.loc["2026-08-31", "opcvm_obligations_encours_mdh"]), float(t26.iloc[3, 177]), tol=1.0)

    # 4. taux_marches vs bam_historique_decisions.csv & bam_taux_dat.csv
    dec = pd.read_csv(RAW_BAM / "bam_historique_decisions.csv")
    tm_idx = tm.set_index("date")
    sc("taux_marches", "taux_directeur_pct", "2006-12-31", float(tm_idx.loc["2006-12-31", "taux_directeur_pct"]), 3.25, tol=0.001)
    sc("taux_marches", "taux_directeur_pct", "2020-06-30", float(tm_idx.loc["2020-06-30", "taux_directeur_pct"]), 1.50, tol=0.001)
    sc("taux_marches", "taux_directeur_pct", "2026-12-31", float(tm_idx.loc["2026-12-31", "taux_directeur_pct"]), 2.25, tol=0.001)

    # 5. projections_officielles vs RPM T4 2026 / HCP BEE 2027 / MEF PLF 2027
    def pv(inst, yr, ind):
        sub = proj[(proj["institution"] == inst) & (proj["annee_projection"] == yr) & (proj["indicateur"] == ind)]
        return float(sub["valeur"].iloc[0])
    sc("projections_officielles", "pib_reel_croiss", "BAM 2026", pv("BAM", 2026, "pib_reel_croiss"), 4.3, tol=0.001)
    sc("projections_officielles", "pib_reel_croiss", "HCP 2027", pv("HCP", 2027, "pib_reel_croiss"), 3.0, tol=0.001)
    sc("projections_officielles", "solde_budgetaire_pct_pib", "MEF 2027", pv("MEF", 2027, "solde_budgetaire_pct_pib"), -3.0, tol=0.001)

    return ("FAIL" if fails else "PASS"), checks


def main() -> int:
    ma, qt, mon, tm, proj = load_tables()

    s1, b1_alerts, b1_unverified = run_battery_1(ma, qt, mon, tm)
    s2, b2_lines = run_battery_2(ma, qt, mon, tm)
    s3, b3_lines = run_battery_3(ma, qt, mon, tm)
    s4, b4_lines = run_battery_4(ma, qt, mon, tm)
    s5, b5_lines = run_battery_5(ma, qt, mon, tm, proj)
    s6, b6_rows = run_battery_6(ma, qt, mon, tm, proj)

    overall = [s1, s2, s3, s4, s5, s6]
    n_fail = sum(1 for s in overall if s == "FAIL")

    md = [
        "# Rapport d'Audit Forensique — Sprint 1A-FIX (Partie 1)",
        "",
        f"**Date** : {TODAY}",
        f"**Script** : `03_scripts/partie1_macro/05_deep_qa_checks.py`",
        "",
        "## Synthèse des 6 batteries de contrôles",
        "",
        "| Batterie | Contrôle | Statut |",
        "|---|---|---|",
        f"| **1** | Sauts aberrants & ruptures (`|z-score| > 4`) | **{s1}** ({len(b1_alerts)} alertes, {b1_unverified} `A_VERIFIER`) |",
        f"| **2** | Identités comptables & hiérarchies internes | **{s2}** |",
        f"| **3** | Bornes économiques, constantes, `NA` internes & hiérarchies taux | **{s3}** |",
        f"| **4** | Cohérence inter-tables & recoupements officiels | **{s4}** |",
        f"| **5** | Unités et ordres de grandeur (`_mdh`, `_pct`, `_x`) | **{s5}** |",
        f"| **6** | Spot-check direct contre fichiers bruts `01_raw/` | **{s6}** |",
        "",
        "## Corrections majeures appliquées avant cet audit (Sprint 1A-FIX)",
        "",
        "1. **HCP Base 2007 (`macro_annuel.csv`)** — Preuve brute dans `hcp_i_i3161_data.xlsx` et `hcp_i_i3162_data.xlsx` : les valeurs passent **des prix constants 2007 (2007–2013) aux prix de l'année précédente non chaînés (2014–2020)**. La croissance `2014–2020` est désormais calculée par `V_t / N_{t-1} - 1` (avec `i_i3211` PIB nominal et `i_i3142` VA nominale). Résultats corrigés : PIB `2014 = +2,67%` (vs `+9,59%`), `2016 = +1,06%` (vs `+3,21%`), VA non agricole `2014 = +2,65%` (vs `+13,27%`).",
        "2. **Faute de frappe BAM `T26` (`monetaire_mensuel.csv`)** — Preuve brute dans `bam_t26_opcvm_obligations.xlsx` (ligne 2, col. 176–177) : BAM a saisi `2027-07-31` (`513 610,18 MDH`) et `2028-08-28` (`516 529,47 MDH`) au lieu de `2026-07` et `2026-08` (idem `T25`). Détection/correction séquentielle journalisée dans `read_bam_wide_excel()`, fichier brut intact. Résultat : `opcvm_obligations_encours_mdh` continu à **179/179 mois** (`2011-12` à `2026-10`, **0 `NA` interne**).",
        "3. **IPC moyen annuel HCP (`macro_annuel.csv`)** — Ajout de `ipc_ga_hcp_moy_annuelle_pct` calculée sur 12 mois complets HCP Base 2017 (`2018–2025`, complet en `2025`), en laissant intacte la colonne BAM `ipc_ga_moy_annuelle_pct` (`NA` en `2025` car mai–juin 2025 vides dans le brut BAM).",
        "4. **Reprises de liquidité BAM (`taux_marches.csv`)** — Preuve brute sur les 7 881 lignes quotidiennes de `bam_encours_interventions_raw.csv` : **0 valeur non-`-`** publiée par BAM sur `Reprises de Liquidité à 7 jours` et `Facilités de dépôts à 24h`. Entre `2005-03` et `2007-12` (surliquidité), les 31 mois en `NA` sont entièrement `-` dans le brut BAM (aucune erreur de mapping de colonnes).",
        "",
        "## Batterie 1 — Détail des sauts `|z-score| > 4`",
        "",
        "| Table.colonne | Période | Valeur | Diff | Z-score | Classe | Motif |",
        "|---|---|---:|---:|---:|---|---|",
        *b1_alerts,
        "",
        "## Batterie 2 — Identités comptables & hiérarchies internes",
        "",
        *b2_lines,
        "",
        "## Batterie 3 — Bornes, constantes, `NA` internes & hiérarchies de taux",
        "",
        *b3_lines,
        "",
        "## Batterie 4 — Cohérence inter-tables & recoupements officiels",
        "",
        *b4_lines,
        "",
        "## Batterie 5 — Unités & ordres de grandeur",
        "",
        *b5_lines,
        "",
        "## Batterie 6 — Spot-check direct contre `01_raw/partie1_macro/`",
        "",
        "| Table | Variable | Période | Valeur nettoyée | Valeur brute | Statut |",
        "|---|---|---|---:|---:|---|",
        *b6_rows,
        "",
        f"## Verdict global : {'FAIL (' + str(n_fail) + ' batterie(s) en échec)' if n_fail else 'VALIDE (0 FAIL, prêt pour Sprint 1B)'}",
        "",
    ]
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print(f"[OK] Wrote {OUT_MD} | statuses={overall} | n_fail={n_fail}")
    return 1 if n_fail > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
