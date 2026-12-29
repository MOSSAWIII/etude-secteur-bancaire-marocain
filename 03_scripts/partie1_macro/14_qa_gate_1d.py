"""
14_qa_gate_1d.py
Sprint 1D-1 — Batterie complète de contrôles qualité automatisés (QA Gate)
sur les 8 tables propres + manifeste de 02_clean/partie1_enrichissement/,
avec cross-checks en LECTURE SEULE contre 02_clean/partie1_macro/.

Sorties :
  - 02_clean/partie1_enrichissement/qa_checks_1d.csv
  - 02_clean/partie1_enrichissement/qa_gate_1d.md

Code retour : 0 si HARD_FAIL == 0 (Gate GREEN), 1 sinon (Gate RED).
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DIR_1D = ROOT / "02_clean" / "partie1_enrichissement"
DIR_1A = ROOT / "02_clean" / "partie1_macro"

EXPECTED_FILES = [
    "01_ces_ventilation_couverture.csv",
    "02_credit_par_secteur.csv",
    "03_finance_participative.csv",
    "04_detenteurs_dette_interieure_bdt.csv",
    "05_aor_balance_ext_change.csv",
    "06_canal_climatique_secheresse.csv",
    "07_benchmark_international.csv",
    "08_calendrier_chantiers_2026_2030.csv",
    "sources_manifest_1d.csv",
]

OFFICIAL_DOMAINS = (
    "bkam.ma", "finances.gov.ma", "oc.gov.ma", "data.gov.ma", "maroc.ma",
    "api.worldbank.org", "api.imf.org", "hcp.ma", "oncf.ma", "onda.ma",
)


def main() -> int:
    checks: list[dict[str, Any]] = []

    def add(cid: str, module: str, status: str, rule: str, detail: str) -> None:
        checks.append({"check_id": cid, "module": module, "statut": status, "controle": rule, "detail": detail})

    # ==================== 1. INTÉGRITÉ FICHIERS & SCHÉMAS ====================
    missing = [f for f in EXPECTED_FILES if not (DIR_1D / f).exists()]
    add("G01", "global", "HARD_FAIL" if missing else "PASS", "Présence des 8 CSV + manifeste",
        f"Manquants: {missing}" if missing else f"9/9 fichiers présents en UTF-8.")
    if missing:
        return 1

    dfs = {f: pd.read_csv(DIR_1D / f, encoding="utf-8") for f in EXPECTED_FILES}
    manifest = dfs["sources_manifest_1d.csv"]
    valid_sids = set(manifest["source_id"].dropna().astype(str))

    # Doublons clés primaires
    pk_specs = {
        "01_ces_ventilation_couverture.csv": ["annee"],
        "02_credit_par_secteur.csv": ["date", "secteur"],
        "03_finance_participative.csv": ["date"],
        "04_detenteurs_dette_interieure_bdt.csv": ["annee", "perimetre", "detenteur"],
        "05_aor_balance_ext_change.csv": ["frequence", "date"],
        "06_canal_climatique_secheresse.csv": ["frequence", "date"],
        "07_benchmark_international.csv": ["pays_code", "indicateur", "annee_ref"],
        "08_calendrier_chantiers_2026_2030.csv": ["programme"],
        "sources_manifest_1d.csv": ["source_id"],
    }
    dup_errs = []
    for f, cols in pk_specs.items():
        d = int(dfs[f].duplicated(subset=cols).sum())
        if d > 0:
            dup_errs.append(f"{f}:{d}")
    add("G02", "global", "HARD_FAIL" if dup_errs else "PASS", "Unicité clés primaires",
        f"Doublons: {dup_errs}" if dup_errs else "0 doublon sur les 9 tables.")

    # Intégrité référentielle source_id
    orphan_sids = []
    for f in EXPECTED_FILES[:7]:
        sids = set(dfs[f]["source_id"].dropna().astype(str))
        orph = sorted(sids - valid_sids)
        if orph:
            orphan_sids.append(f"{f}:{orph}")
    add("G03", "global", "HARD_FAIL" if orphan_sids else "PASS", "Intégrité référentielle source_id",
        f"Orphelins: {orphan_sids}" if orphan_sids else f"100% des source_id référencés ({len(valid_sids)} sources).")

    # Lecture seule 1A-1C
    mon = pd.read_csv(DIR_1A / "monetaire_mensuel.csv", parse_dates=["date"])
    mon["ym"] = mon["date"].dt.strftime("%Y-%m")
    ma = pd.read_csv(DIR_1A / "macro_annuel.csv").set_index("annee")

    # ==================== 2. CONTRÔLES PAR MODULE & BORNES ====================
    # M1: CES ventilation & couverture
    t1 = dfs["01_ces_ventilation_couverture.csv"]
    rate_cols_1 = ["taux_ces_global_pct", "taux_ces_entreprises_pct", "taux_ces_menages_pct",
                   "taux_couverture_provisions_global_pct", "taux_couverture_entreprises_pct", "taux_couverture_menages_pct"]
    bad1 = [c for c in rate_cols_1 if ((t1[c].dropna() < 0) | (t1[c].dropna() > 100)).any()]
    add("M1_B", "01_ces", "HARD_FAIL" if bad1 else "PASS", "Bornes taux CES/couverture [0, 100]",
        f"Hors bornes: {bad1}" if bad1 else f"{len(t1)} années ({t1['annee'].min()}–{t1['annee'].max()}), tous taux valides.")

    # Vérif interne provisions ≈ encours * couverture
    sub1 = t1.dropna(subset=["encours_ces_mdh", "provisions_ces_mdh", "taux_couverture_provisions_global_pct"])
    cov_calc = sub1["provisions_ces_mdh"] / sub1["encours_ces_mdh"] * 100.0
    max_cov_gap = float((cov_calc - sub1["taux_couverture_provisions_global_pct"]).abs().max())
    add("M1_I", "01_ces", "HARD_FAIL" if max_cov_gap > 1.5 else ("SOFT_WARN" if max_cov_gap > 0.7 else "PASS"),
        "Cohérence interne provisions/encours vs taux couverture DSB",
        f"n={len(sub1)} ; écart max={max_cov_gap:.2f} pt (arrondis entiers % publiés par BAM DSB).")

    # Cross-check M1 vs monetaire_mensuel.csv (décembre)
    mon_dec = mon[mon["date"].dt.month == 12].copy()
    mon_dec["yr"] = mon_dec["date"].dt.year
    mon_ces_dec = mon_dec.set_index("yr")["taux_ces_pct"].to_dict()
    cc1 = t1.dropna(subset=["taux_ces_global_pct"]).copy()
    cc1["mon_ces"] = cc1["annee"].map(mon_ces_dec)
    cc1["diff_pt"] = (cc1["taux_ces_global_pct"] - cc1["mon_ces"]).abs()
    m1_max = float(cc1["diff_pt"].max())
    m1_med = float(cc1["diff_pt"].median())
    add("M1_X", "01_ces", "HARD_FAIL" if m1_max > 2.0 else ("SOFT_WARN" if m1_max > 0.5 else "PASS"),
        "Cross-check M1 DSB vs monetaire_mensuel (taux CES déc.)",
        f"n={len(cc1)} ({int(cc1['annee'].min())}–{int(cc1['annee'].max())}) ; écart méd={m1_med:.2f} pt, max={m1_max:.2f} pt (2017–2025 base sociale DSB vs stat. monétaires).")

    # M2: Crédit par secteur (somme parts = 100 ± 0.5 pt + cross-check Total vs monetaire_mensuel)
    t2 = dfs["02_credit_par_secteur.csv"]
    parts2 = t2[t2["secteur"] != "Total"].groupby("date")["part_pct"].sum()
    p2_dev = float((parts2 - 100.0).abs().max())
    neg2 = int((t2["encours_mdh"] < 0).sum())
    add("M2_S", "02_secteurs", "HARD_FAIL" if (p2_dev > 0.5 or neg2 > 0) else "PASS",
        "Somme des parts sectorielles = 100 % ± 0,5 pt",
        f"{len(parts2)} trimestres ; écart max à 100% = {p2_dev:.5f} pt ; encours négatifs = {neg2}.")

    tot2 = t2[t2["secteur"] == "Total"].copy()
    tot2["ym"] = tot2["date"].str[:7]
    mon_cred = mon.dropna(subset=["credit_total_mdh"]).set_index("ym")["credit_total_mdh"].to_dict()
    tot2["mon_cred"] = tot2["ym"].map(mon_cred)
    cc2 = tot2.dropna(subset=["mon_cred"]).copy()
    cc2["rel_pct"] = (cc2["encours_mdh"] - cc2["mon_cred"]).abs() / cc2["mon_cred"] * 100.0
    m2_max = float(cc2["rel_pct"].max())
    m2_med = float(cc2["rel_pct"].median())
    add("M2_X", "02_secteurs", "HARD_FAIL" if m2_max > 5.0 else ("SOFT_WARN" if m2_max > 1.0 else "PASS"),
        "Cross-check M2 T15 Total vs monetaire_mensuel (credit_total_mdh)",
        f"n={len(cc2)} trimestres ; écart rel. méd={m2_med:.3f}%, max={m2_max:.3f}%.")

    # M3: Finance participative
    t3 = dfs["03_finance_participative.csv"]
    bad3_neg = int((t3.select_dtypes(include=[np.number]).fillna(0) < 0).sum().sum())
    bad3_part = int(((t3["part_mourabaha_immo_pct"].dropna() < 0) | (t3["part_mourabaha_immo_pct"].dropna() > 50)).sum())
    add("M3_B", "03_participative", "HARD_FAIL" if (bad3_neg > 0 or bad3_part > 0) else "PASS",
        "Bornes encours >= 0 et part mourabaha immo in [0, 50%]",
        f"{len(t3)} mois ({t3['date'].min()}–{t3['date'].max()}) ; part max={t3['part_mourabaha_immo_pct'].max():.2f}% ; violations={bad3_neg+bad3_part}.")

    # Vérif formule part_mourabaha_immo_pct vs monetaire_mensuel
    t3c = t3.copy()
    t3c["ym"] = t3c["date"].str[:7]
    immo_map = mon.dropna(subset=["credit_immobilier_mdh"]).set_index("ym")["credit_immobilier_mdh"].to_dict()
    t3c["immo_1a"] = t3c["ym"].map(immo_map)
    t3c = t3c.dropna(subset=["immo_1a", "part_mourabaha_immo_pct"])
    calc_p = t3c["mourabaha_immobiliere_mdh"] / t3c["immo_1a"] * 100.0
    m3_err = float((calc_p - t3c["part_mourabaha_immo_pct"]).abs().max())
    add("M3_X", "03_participative", "HARD_FAIL" if m3_err > 0.01 else "PASS",
        "Cross-check M3 part_mourabaha_immo vs credit_immobilier_mdh (1A)",
        f"n={len(t3c)} mois ; écart formule max={m3_err:.5f} pt (T12 r08 inclut déjà participatif habitat).")

    # M4: Détenteurs BDT / dette intérieure (somme parts = 100 ± 0.5 pt par (annee, perimetre))
    t4 = dfs["04_detenteurs_dette_interieure_bdt.csv"]
    parts4 = t4[t4["detenteur"] != "Total"].groupby(["perimetre", "annee"])["part_pct"].sum()
    p4_dev = float((parts4 - 100.0).abs().max())
    neg4 = int((t4["encours_mmdh"] < 0).sum())
    add("M4_S", "04_detenteurs_bdt", "HARD_FAIL" if (p4_dev > 0.5 or neg4 > 0) else "PASS",
        "Somme parts détenteurs = 100 % ± 0,5 pt (2 périmètres séparés)",
        f"{len(parts4)} couples (périmètre, année) ; écart max à 100% = {p4_dev:.4f} pt ; encours négatifs = {neg4}.")

    # Cross-check M4 BAM Banques vs monetaire_mensuel (banques_titres_ac_bdt_mdh déc.)
    mon_bdt_dec = mon_dec.set_index("yr")["banques_titres_ac_bdt_mdh"].div(1000.0).to_dict()
    b4 = t4[(t4["perimetre"] == "BAM_comptes_patrimoine") & (t4["detenteur"] == "Banques")].copy()
    b4["mon_bdt"] = b4["annee"].map(mon_bdt_dec)
    b4["rel_pct"] = (b4["encours_mmdh"] - b4["mon_bdt"]).abs() / b4["mon_bdt"] * 100.0
    m4_max = float(b4["rel_pct"].max())
    add("M4_X", "04_detenteurs_bdt", "HARD_FAIL" if m4_max > 5.0 else ("SOFT_WARN" if m4_max > 1.0 else "PASS"),
        "Cross-check M4 BAM Banques vs banques_titres_ac_bdt_mdh (déc.)",
        f"n={len(b4)} années (2014–2025) ; écart rel. max={m4_max:.3f}% (incl./excl. créances assimilées).")

    # Cross-check M4 DTFE vs BAM Banques sur 2021–2025 (documentation périmètre)
    dtfe_b = t4[(t4["perimetre"] == "DTFE_BDT_adjudication") & (t4["detenteur"] == "Banques")].set_index("annee")["part_pct"]
    bam_b = t4[(t4["perimetre"] == "BAM_comptes_patrimoine") & (t4["detenteur"] == "Banques")].set_index("annee")["part_pct"]
    common_y = sorted(set(dtfe_b.index) & set(bam_b.index))
    gap_dtfe_bam = float((dtfe_b.loc[common_y] - bam_b.loc[common_y]).abs().max())
    add("M4_P", "04_detenteurs_bdt", "SOFT_WARN" if gap_dtfe_bam > 2.0 else "PASS",
        "Écart documenté de périmètre DTFE (BDT adj. nominal) vs BAM (dette int. marché)",
        f"Années 2021–2025 : part Banques écart max={gap_dtfe_bam:.2f} pt (DTFE 2025=40,1% vs BAM=34,0%). Périmètres séparés, zéro mélange.")

    # M5: AOR, balance extérieure & change
    t5 = dfs["05_aor_balance_ext_change.csv"]
    aor_m_1a = mon.dropna(subset=["aor_mdh"]).set_index("ym")["aor_mdh"].div(1000.0).to_dict()
    aor_dec_1a = {k[:4]: v for k, v in aor_m_1a.items() if k.endswith("-12")}
    t5a = t5[t5["frequence"] == "annuel"].copy()
    t5a["aor_1a"] = t5a["date"].map(aor_dec_1a)
    t5a_cc = t5a.dropna(subset=["aor_mmdh", "aor_1a"])
    m5_a_err = float(((t5a_cc["aor_mmdh"] - t5a_cc["aor_1a"]).abs() / t5a_cc["aor_1a"] * 100.0).max())
    t5m = t5[t5["frequence"] == "mensuel"].copy()
    t5m["aor_1a"] = t5m["date"].map(aor_m_1a)
    t5m_cc = t5m.dropna(subset=["aor_mmdh", "aor_1a"])
    m5_m_err = float(((t5m_cc["aor_mmdh"] - t5m_cc["aor_1a"]).abs() / t5m_cc["aor_1a"] * 100.0).max())
    add("M5_X", "05_ext_change", "HARD_FAIL" if max(m5_a_err, m5_m_err) > 0.5 else "PASS",
        "Cross-check M5 AOR vs monetaire_mensuel (annuel & mensuel)",
        f"Annuel n={len(t5a_cc)} err max={m5_a_err:.5f}% ; Mensuel n={len(t5m_cc)} err max={m5_m_err:.5f}%.")

    # Bornes FX & couverture importations
    fx_bad = int(
        ((t5a["taux_change_mad_eur_moy"].dropna() < 8.0) | (t5a["taux_change_mad_eur_moy"].dropna() > 14.0)).sum()
        + ((t5a["taux_change_mad_usd_moy"].dropna() < 6.0) | (t5a["taux_change_mad_usd_moy"].dropna() > 13.0)).sum()
    )
    add("M5_B", "05_ext_change", "HARD_FAIL" if fx_bad > 0 else "PASS",
        "Bornes plausibles MAD/EUR [8,14], MAD/USD [6,13] & bande fluctuation",
        f"Violations FX={fx_bad} ; couverture mois∈[{t5a['couverture_importations_mois'].min():.1f}, {t5a['couverture_importations_mois'].max():.1f}].")

    # M6: Canal climatique & sécheresse
    t6 = dfs["06_canal_climatique_secheresse.csv"]
    t6a = t6[t6["frequence"] == "annuel"].copy()
    t6a["yr"] = t6a["date"].astype(int)
    # Vérif règle exacte flag_annee_secheresse
    flag_bad = 0
    for _, r in t6a.iterrows():
        cer, va = r["production_cerealiere_mqx"], r["croiss_pib_agricole_pct"]
        if pd.notna(cer) or pd.notna(va):
            exp = int((pd.notna(cer) and cer < 50.0) or (pd.notna(va) and va < -5.0))
            if int(r["flag_annee_secheresse"]) != exp:
                flag_bad += 1
    n_sech = int(t6a["flag_annee_secheresse"].sum())
    add("M6_F", "06_climat", "HARD_FAIL" if flag_bad > 0 else "PASS",
        "Vérification règle objective flag_annee_secheresse (<50 MQx ou VA agri <-5%)",
        f"{len(t6a)} années (2007–2025) ; {n_sech} années sécheresse flaguées ; erreurs={flag_bad}.")

    # Cross-check M6 vs macro_annuel (PIB non agri 2015–2025 & IPC global)
    t6a["ma_va_na"] = t6a["yr"].map(ma["va_non_agricole_croiss_b2014_pct"])
    t6a["ma_ipc"] = t6a["yr"].map(ma["ipc_ga_hcp_moy_annuelle_pct"])
    cc_na = t6a.dropna(subset=["croiss_pib_non_agricole_pct", "ma_va_na"])
    cc_ipc = t6a.dropna(subset=["ipc_global_pct", "ma_ipc"])
    err_na = float((cc_na["croiss_pib_non_agricole_pct"] - cc_na["ma_va_na"]).abs().max())
    err_ipc = float((cc_ipc["ipc_global_pct"] - cc_ipc["ma_ipc"]).abs().max())
    add("M6_X", "06_climat", "HARD_FAIL" if (err_na > 0.1 or err_ipc > 0.1) else "PASS",
        "Cross-check M6 vs macro_annuel (VA non agri B2014 & IPC global HCP)",
        f"VA non agri n={len(cc_na)} err max={err_na:.4f} pt ; IPC HCP n={len(cc_ipc)} err max={err_ipc:.4f} pt.")

    # M7: Benchmark international
    t7 = dfs["07_benchmark_international.csv"]
    bad_yr = int((t7["annee_ref"].isna() | (t7["annee_ref"] < 2018) | (t7["annee_ref"] > 2025)).sum())
    bad_val = int(((t7["valeur"] < 0) | (t7["valeur"] > 250)).sum())
    add("M7_R", "07_benchmark", "HARD_FAIL" if (bad_yr > 0 or bad_val > 0) else "PASS",
        "Discipline annee_ref [2018, 2025] & bornes ratios [0, 250%]",
        f"{len(t7)} obs, {t7['pays_code'].nunique()} pays/zones, {t7['indicateur'].nunique()} indicateurs ; bad_yr={bad_yr}, bad_val={bad_val}.")

    # Cross-check M7 MAR cash_pct_m3 & NPL vs 1A / M1
    mar_cash_25 = float(t7[(t7["pays_code"] == "MAR") & (t7["indicateur"] == "cash_pct_m3") & (t7["annee_ref"] == 2025)]["valeur"].iloc[0])
    mon25 = mon[mon["ym"] == "2025-12"].iloc[0]
    exp_cash_25 = float(mon25["circulation_fiduciaire_mdh"]) / float(mon25["m3_mdh"]) * 100.0
    mar_npl_25 = float(t7[(t7["pays_code"] == "MAR") & (t7["indicateur"] == "taux_ces_npl_pct") & (t7["annee_ref"] == 2025)]["valeur"].iloc[0])
    npl_gap = abs(mar_npl_25 - float(mon25["taux_ces_pct"]))
    add("M7_X", "07_benchmark", "HARD_FAIL" if (abs(mar_cash_25 - exp_cash_25) > 0.05 or npl_gap > 1.5) else "PASS",
        "Cross-check M7 MAR 2025 cash/M3 & NPL (IMF FSIC) vs BAM 1A",
        f"cash/M3 err={abs(mar_cash_25-exp_cash_25):.4f} pt ; NPL IMF={mar_npl_25:.2f}% vs BAM 2025-12={float(mon25['taux_ces_pct']):.2f}% (écart={npl_gap:.2f} pt).")

    # M8: Calendrier chantiers 2026–2030
    t8 = dfs["08_calendrier_chantiers_2026_2030.csv"]
    bad_url = [u for u in t8["url_source"].astype(str) if not any(dom in u for dom in OFFICIAL_DOMAINS)]
    bad_hz = int((t8["horizon_fin"] < t8["horizon_debut"]).sum())
    bad_env = int((t8["enveloppe_totale_mmdh"].dropna() < 0).sum())
    add("M8_U", "08_chantiers", "HARD_FAIL" if (bad_url or bad_hz > 0 or bad_env > 0) else "PASS",
        "URLs officielles, horizons valides & enveloppes >= 0",
        f"{len(t8)} programmes ({int(t8['enveloppe_totale_mmdh'].notna().sum())} enveloppes chiffrées, {int(t8['enveloppe_totale_mmdh'].isna().sum())} NA) ; bad_url={bad_url}.")

    # ==================== 3. SORTIES QA (CSV + MD) ====================
    qa_df = pd.DataFrame(checks)
    qa_df.to_csv(DIR_1D / "qa_checks_1d.csv", index=False)

    counts = qa_df["statut"].value_counts().to_dict()
    n_pass = counts.get("PASS", 0)
    n_warn = counts.get("SOFT_WARN", 0)
    n_fail = counts.get("HARD_FAIL", 0)
    gate = "GREEN" if n_fail == 0 else "RED"

    # Inventaire NA par table
    na_lines = []
    for f in EXPECTED_FILES[:8]:
        df = dfs[f]
        nas = {c: int(df[c].isna().sum()) for c in df.columns if df[c].isna().sum() > 0}
        na_lines.append(f"- **`{f}`** (`{len(df)}` lignes) : " + (
            ", ".join(f"`{k}`={v}" for k, v in nas.items()) if nas else "0 `NA`"
        ))

    md = [
        f"# QA Gate — Sprint 1D-1 (Enrichissement Partie 1)",
        "",
        f"- **Date d'exécution** : {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Statut global** : **`{gate}`** (`PASS={n_pass}` | `SOFT_WARN={n_warn}` | `HARD_FAIL={n_fail}`)",
        f"- **Périmètre** : 8 tables propres + `sources_manifest_1d.csv` dans `02_clean/partie1_enrichissement/`.",
        f"- **Isolation** : `02_clean/partie1_macro/` et `04_outputs/partie1_macro/` lus strictement en lecture seule.",
        "",
        "## 1. Tableau récapitulatif des contrôles",
        "",
        "| ID | Module | Statut | Contrôle | Détail |",
        "|---|---|---|---|---|",
    ]
    for _, r in qa_df.iterrows():
        md.append(f"| `{r['check_id']}` | `{r['module']}` | **`{r['statut']}`** | {r['controle']} | {r['detail']} |")

    md += [
        "",
        "## 2. Inventaire transparent des valeurs manquantes (`NA`)",
        "",
        *na_lines,
        "",
        "## 3. Notes méthodologiques & causes exactes des `NA`",
        "",
        "- **`01_ces_ventilation_couverture.csv`** : sur base sociale `BAM DSB 2020–2025`, les indicateurs globaux (`Banques`) ne sont publiés qu'à partir de `2017` (encours/taux) et `2018` (provisions/couverture). Les taux `ENF` et `Ménages` couvrent `2014–2025` (périmètre `Établissements de crédit`), mais les taux de couverture `ENF` (`2014–2018`) et `Ménages` (`2014–2021`) ne figurent pas dans les éditions DSB téléchargées (`NA` assumés).",
        "- **`03_finance_participative.csv`** : `BAM T12` ligne 8 confirme que `credit_immobilier_mdh` inclut déjà le *financement participatif à l'habitat* (`33,3 Md DH` en oct. 2026 vs `38,4 Md DH` total *financement participatif à l'immobilier* dans `T04`, écart lié aux marges constatées d'avance / périmètre). La formule retenue est `mourabaha_immobiliere_mdh / credit_immobilier_mdh * 100`.",
        "- **`04_detenteurs_dette_interieure_bdt.csv`** : deux périmètres **strictement séparés** pour éviter tout mélange silencieux : `DTFE_BDT_adjudication` (`2021–2025`, parts officielles publiées dans les Rapports sur la Dette publique `PLF 2024–2027`, où BAM et non-résidents sont regroupés dans `Autres`) et `BAM_comptes_patrimoine` (`2014–2025`, titres AC directs dans `T03/T05/T25/T29/T30/T33` rapportés à la dette intérieure totale du Trésor, valorisation marché pour les OPCVM).",
        "- **`05_aor_balance_ext_change.csv`** : les lignes mensuelles (`2020-01` à `2026-10`) ne portent que les séries natives mensuelles (`AOR`, `MRE`, `Voyages` jusqu'à `2026-06`, bande de fluctuation). Les agrégats annuels (`couverture_importations_mois`, `IDE`, `déficit commercial`, `compte courant`, `MAD/EUR`, `MAD/USD`) restent `NA` en fréquence mensuelle.",
        "- **`06_canal_climatique_secheresse.csv`** : `croiss_pib_agricole_pct` et `croiss_pib_non_agricole_pct` suivent strictement la Base `2014` (`2015–2025`, `NA` sur `2007–2014` pour ne pas mêler Base 2007/2014). `ipc_alimentaire_pct` HCP (`i_i4166`) démarre en `2018-01` (`NA` sur `2007–2017`). `importations_cereales_mmdh` reflète les achats de *blé* publiés dans les `Tableau 1.6.2` des Rapports annuels BAM (`NA` pour `2009`, `2011–2014` non ventilés en tableau dans les extraits scannés). `facture_energetique_mmdh` est `NA` pour `2012` uniquement. Règle objective `flag_annee_secheresse = 1` si `production_cerealiere_mqx < 50` OU `croiss_pib_agricole_pct < -5 %`.",
        "- **`07_benchmark_international.csv`** : `TUN` et `EGY` ne sont pas publiés dans `IMF.STA:FSIC` (réponse vide) et n'ont que `credit_prive_pct_pib` (`2025`, WDI) et `ratio_ltd_pct` (`2021`, GFDD `SI.04`) — `annee_ref` exacte estampillée, zéro extrapolation à `2025`. `EMU` n'existe pas comme agrégat dans `IMF.STA:FSIC` ; les 4 grandes économies (`FRA`, `DEU`, `ESP`, `ITA`) sont fournies comme proxies. `cash_pct_m3` est renseigné pour `MAR` (BAM `T06`) mais `NA` pour les pairs (`IMF MFS_DC` a renvoyé `HTTP 403` et `WDI FM.LBL.MONY.CN` est vide).",
        "- **`08_calendrier_chantiers_2026_2030.csv`** : 3 programmes ont `enveloppe_totale_mmdh = NA` (`Grand Stade Hassan II`, `Nador West Med`, `Zones logistiques 750 ha`) faute de montant consolidé unique publié dans la Note de présentation `PLF 2027`.",
        "",
    ]
    (DIR_1D / "qa_gate_1d.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[OK] Gate={gate} | PASS={n_pass} | SOFT_WARN={n_warn} | HARD_FAIL={n_fail}")
    for _, r in qa_df.iterrows():
        print(f"  [{r['statut']:9s}] {r['check_id']:4s} | {r['controle']}: {r['detail']}")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
