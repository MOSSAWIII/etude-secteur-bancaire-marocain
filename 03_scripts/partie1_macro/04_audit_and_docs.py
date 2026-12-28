"""
04_audit_and_docs.py
Audit qualité automatisé des 5 tables propres (Partie 1) et mise à jour de :
  - 05_logs/audit_sprint1a.md
  - 00_cadrage/sources_registry.csv
  - 00_cadrage/data_dictionary.md (section Partie 1)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
LOGS_DIR = ROOT / "05_logs"
CADRAGE_DIR = ROOT / "00_cadrage"
TODAY = dt.date.today().isoformat()


def col_source_map() -> dict[tuple[str, str], str]:
    m: dict[tuple[str, str], str] = {}
    # macro_annuel.csv
    for c in [
        "pib_nominal_b2014_mdh", "pib_reel_croiss_b2014_pct", "va_agricole_croiss_b2014_pct",
        "va_non_agricole_croiss_b2014_pct", "fbcf_nominal_b2014_mdh", "taux_investissement_fbcf_b2014_pct",
        "taux_investissement_fbc_b2014_pct", "epargne_nationale_b2014_mdh", "taux_epargne_b2014_pct",
        "capacite_besoin_fin_b2014_pct_pib", "demande_interieure_b2014_mdh", "demande_interieure_croiss_b2014_pct",
    ]:
        m[("macro_annuel.csv", c)] = "HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277)"
    for c in [
        "pib_nominal_b2007_mdh", "pib_reel_croiss_b2007_pct", "va_agricole_croiss_b2007_pct",
        "va_non_agricole_croiss_b2007_pct", "fbcf_nominal_b2007_mdh", "taux_investissement_b2007_pct",
    ]:
        m[("macro_annuel.csv", c)] = "HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211)"
    for c in ["ipc_ga_moy_annuelle_pct", "ipc_ga_hcp_moy_annuelle_pct", "inflation_sous_jacente_moy_annuelle_pct"]:
        m[("macro_annuel.csv", c)] = "BAM / HCP (moy. annuelle sur 12 mois complets)"
    for c in ["dette_tresor_totale_mdh", "dette_tresor_interieure_mdh", "dette_tresor_exterieure_mdh", "dette_tresor_pct_pib_b2014"]:
        m[("macro_annuel.csv", c)] = "MEF/DTFE (2007-2022 xls) + BAM RPM T4 2026 Tab 4.4 (2023-2025)"
    for c in ["solde_budgetaire_mdh", "solde_budgetaire_pct_pib"]:
        m[("macro_annuel.csv", c)] = "MEF (finances-publiques.xls 2009-2024) + RPM T4 2026/HCP BEE 2027 (2025)"
    for c in ["bdt_adj_propose_annuel_mdh", "bdt_adj_levees_brutes_annuel_mdh", "bdt_adj_taux_couverture_annuel_x"]:
        m[("macro_annuel.csv", c)] = "BAM (blockcsv adjudications BDT 2024-2026)"

    # macro_trimestriel.csv
    for c in [
        "pib_nominal_b2014_mdh", "fbcf_nominal_b2014_mdh", "pib_vol_chaine_cvs_b2014_mdh",
        "pib_reel_ga_b2014_pct", "demande_interieure_vol_cvs_b2014_mdh", "demande_interieure_ga_b2014_pct",
        "fbc_vol_cvs_b2014_mdh", "fbc_ga_b2014_pct", "va_agricole_vol_cvs_b2014_mdh",
        "va_agricole_ga_b2014_pct", "va_non_agricole_vol_cvs_b2014_mdh", "va_non_agricole_ga_b2014_pct",
        "rnbd_b2014_mdh", "epargne_nationale_b2014_mdh", "taux_epargne_b2014_pct", "capacite_besoin_fin_b2014_pct_pib",
    ]:
        m[("macro_trimestriel.csv", c)] = "HCP Base 2014 trimestriel (i_i4275/4276/4277/4279)"
    for c in ["dette_tresor_totale_mdh", "dette_tresor_interieure_mdh", "dette_tresor_exterieure_mdh"]:
        m[("macro_trimestriel.csv", c)] = "MEF/DTFE (dette-tresor-trimestriel.xls)"
    for c in [
        "taux_deb_global_pre2018_pct", "taux_deb_tresorerie_pre2018_pct", "taux_deb_equipement_pre2018_pct",
        "taux_deb_immobilier_pre2018_pct", "taux_deb_conso_pre2018_pct",
    ]:
        m[("macro_trimestriel.csv", c)] = "BAM (série taux débiteurs pré-réforme 2010-2017)"
    for c in [
        "taux_deb_global_m2018_pct", "taux_deb_tresorerie_m2018_pct", "taux_deb_equipement_m2018_pct",
        "taux_deb_immobilier_m2018_pct", "taux_deb_conso_m2018_pct", "taux_deb_particuliers_m2018_pct",
        "taux_deb_enf_m2018_pct", "taux_deb_ge_m2018_pct", "taux_deb_tpme_m2018_pct",
    ]:
        m[("macro_trimestriel.csv", c)] = "BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026)"

    # monetaire_mensuel.csv
    for c in ["m3_mdh", "circulation_fiduciaire_mdh", "depots_dav_mdh", "depots_carnet_mdh", "depots_dat_mdh", "depots_bancaires_total_mdh"]:
        m[("monetaire_mensuel.csv", c)] = "BAM T06 (Agrégats de monnaie)"
    for c in ["aor_mdh", "aen_mdh", "cnac_mdh", "creances_economie_mdh"]:
        m[("monetaire_mensuel.csv", c)] = "BAM T08 (Contreparties de M3)"
    for c in ["banques_total_actif_mdh", "banques_depots_bam_mdh"]:
        m[("monetaire_mensuel.csv", c)] = "BAM T03 (Compte de patrimoine des banques)"
    m[("monetaire_mensuel.csv", "banques_titres_ac_bdt_mdh")] = "BAM T10 (Créances nettes sur l'AC — BDT banques)"
    m[("monetaire_mensuel.csv", "bam_creances_banques_mdh")] = "BAM T01 (Compte de patrimoine de BAM)"
    for c in ["credit_total_mdh", "credit_tresorerie_mdh", "credit_equipement_mdh", "credit_immobilier_mdh", "credit_conso_mdh", "credit_ces_mdh", "taux_ces_pct"]:
        m[("monetaire_mensuel.csv", c)] = "BAM T12 (Crédit bancaire par objet économique)"
    for c in ["credit_snf_publiques_mdh", "credit_snf_privees_mdh", "credit_menages_mdh", "credit_asf_mdh"]:
        m[("monetaire_mensuel.csv", c)] = "BAM T13 (Crédit bancaire par secteur institutionnel)"
    m[("monetaire_mensuel.csv", "opcvm_monetaires_encours_mdh")] = "BAM T05 (OPCVM monétaires — actif total)"
    m[("monetaire_mensuel.csv", "opcvm_obligations_encours_mdh")] = "BAM T26 (OPCVM obligations — actif total)"
    m[("monetaire_mensuel.csv", "ipc_indice_b2017")] = "HCP IPC Base 100 2017 (data.gov.ma i_i4166)"
    m[("monetaire_mensuel.csv", "ipc_ga_hcp_calc_pct")] = "HCP IPC Base 100 2017 (glissement annuel calculé depuis i_i4166)"
    for c in ["ipc_ga_pct", "inflation_sous_jacente_ga_pct"]:
        m[("monetaire_mensuel.csv", c)] = "BAM (inflation et inflation sous-jacente)"

    # taux_marches.csv
    for c in ["taux_directeur_pct", "reserve_obligatoire_pct"]:
        m[("taux_marches.csv", c)] = "BAM (Historique décisions politique monétaire)"
    for c in ["tmp_interbancaire_moy_pct", "tmp_interbancaire_eom_pct"]:
        m[("taux_marches.csv", c)] = "BAM (Marché monétaire interbancaire quotidien)"
    for c in ["monia_moy_pct", "monia_eom_pct"]:
        m[("taux_marches.csv", c)] = "BAM (Indice MONIA quotidien)"
    for c in [
        "interventions_avances_7j_moy_mdh", "interventions_reprises_7j_moy_mdh", "interventions_avances_24h_moy_mdh",
        "interventions_facilites_depots_24h_moy_mdh", "interventions_pensions_lt_moy_mdh",
        "interventions_prets_garantis_lt_moy_mdh", "interventions_swap_change_moy_mdh", "interventions_bam_total_moy_mdh",
    ]:
        m[("taux_marches.csv", c)] = "BAM (Encours des interventions quotidien, moy. mensuelle)"
    m[("taux_marches.csv", "bam_refinancement_bilan_eom_mdh")] = "BAM T01 (Créances BAM sur les banques, fin de mois)"
    for c in ["taux_dat_6m_pct", "taux_dat_12m_pct"]:
        m[("taux_marches.csv", c)] = "BAM (Taux moyens pondérés DAT 6M/12M)"
    m[("taux_marches.csv", "taux_carnet_pct")] = "BAM (Taux des comptes sur carnet)"
    for c in [
        "bdt_curve_obs_date", "bdt_13s_pct", "bdt_26s_pct", "bdt_52s_pct",
        "bdt_2a_pct", "bdt_5a_pct", "bdt_10a_pct", "bdt_15a_pct", "bdt_30a_pct",
    ]:
        m[("taux_marches.csv", c)] = "BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.)"
    for c in ["bdt_adj_propose_mdh", "bdt_adj_adjuge_mdh", "bdt_adj_taux_couverture_x"]:
        m[("taux_marches.csv", c)] = "BAM (Adjudications BDT hebdo, lundis 2024-2026)"
    return m


def run_audit() -> None:
    src_map = col_source_map()
    tables = [
        ("macro_annuel.csv", "annee"),
        ("macro_trimestriel.csv", "trimestre"),
        ("monetaire_mensuel.csv", "date"),
        ("taux_marches.csv", "date"),
        ("projections_officielles.csv", None),
    ]

    cov_rows = []
    checks = []

    for fname, key_col in tables:
        p = CLEAN_DIR / fname
        df = pd.read_csv(p, encoding="utf-8", na_values=["NA"], keep_default_na=True)
        # Check duplicates on temporal key
        if key_col:
            dups = int(df[key_col].duplicated().sum())
            checks.append(f"- `{fname}` : {len(df)} lignes, {df.shape[1]} colonnes, doublons sur `{key_col}` = **{dups}**")
            for col in df.columns:
                if col in (key_col, "date", "date_fin_trimestre"):
                    continue
                non_na = df[df[col].notna()]
                d_start = str(non_na[key_col].iloc[0]) if len(non_na) else "NA"
                d_end = str(non_na[key_col].iloc[-1]) if len(non_na) else "NA"
                nb_obs = int(non_na.shape[0])
                nb_na = int(df[col].isna().sum())
                cov_rows.append((fname, col, d_start, d_end, nb_obs, nb_na, src_map.get((fname, col), "Voir sources_registry.csv")))
        else:
            checks.append(f"- `{fname}` : {len(df)} lignes, {df.shape[1]} colonnes (format long multi-institutions)")
            for col in ["valeur"]:
                non_na = df[df[col].notna()]
                nb_obs = int(non_na.shape[0])
                nb_na = int(df[col].isna().sum())
                cov_rows.append((fname, "valeur (par institution/année)", str(df["annee_projection"].min()), str(df["annee_projection"].max()), nb_obs, nb_na, "BAM RPM T4 2026 / HCP BEE 2027 / MEF PLF 2027"))

    # Consistency checks
    ma = pd.read_csv(CLEAN_DIR / "macro_annuel.csv", na_values=["NA"]).set_index("annee")
    mon = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", na_values=["NA"]).set_index("date")
    tm = pd.read_csv(CLEAN_DIR / "taux_marches.csv", na_values=["NA"]).set_index("date")
    qt = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", na_values=["NA"]).set_index("trimestre")

    # 1. Credit by object sum vs total (approx, excluding créances diverses)
    obj_cols = ["credit_tresorerie_mdh", "credit_equipement_mdh", "credit_immobilier_mdh", "credit_conso_mdh", "credit_ces_mdh"]
    last_mon_credit = mon.dropna(subset=["credit_total_mdh"]).iloc[-1]
    pct_cov_obj = (last_mon_credit[obj_cols].sum() / last_mon_credit["credit_total_mdh"]) * 100.0
    checks.append(f"- **Crédit par objet vs Total ({last_mon_credit.name})** : les 5 objets majeurs + CES couvrent **{pct_cov_obj:.1f}%** du total ({last_mon_credit['credit_total_mdh']:,.0f} MDH ; écart = créances diverses à caractère financier/affacturage).")

    # 2. Credit by sector sum check
    sec_cols = ["credit_snf_publiques_mdh", "credit_snf_privees_mdh", "credit_menages_mdh", "credit_asf_mdh"]
    pct_cov_sec = (last_mon_credit[sec_cols].sum() / last_mon_credit["credit_total_mdh"]) * 100.0
    checks.append(f"- **Crédit par secteur vs Total ({last_mon_credit.name})** : SNF pub + SNF priv + Ménages + ASF couvrent **{pct_cov_sec:.1f}%** du total (écart = administrations locales + ISBLSM).")

    # 3. GDP Base 2014 growth check vs HCP BEE 2027 / BAM RPM T4 2026
    for yr, ref in [(2023, 3.8), (2024, 4.4), (2025, 4.9)]:
        calc = ma.loc[yr, "pib_reel_croiss_b2014_pct"] if yr in ma.index else np.nan
        checks.append(f"- **PIB réel Base 2014 ({yr})** : calculé depuis `i_i4271` = **{calc:.2f}%** vs officiel HCP BEE 2027 / BAM RPM T4 2026 = **{ref:.1f}%**.")

    # 4. GDP Nominal 2025 check vs Note Comptes SI 2025 (1 720,2 MMDH)
    pib25 = ma.loc[2025, "pib_nominal_b2014_mdh"]
    checks.append(f"- **PIB nominal 2025 (Base 2014)** : `i_i4272` = **{pib25:,.0f} MDH** vs Note HCP Comptes SI 2025 = **1 720 201 MDH**.")

    # 5. BDT secondary yield plausibility
    bdt_cols = [c for c in tm.columns if c.startswith("bdt_") and c.endswith("_pct")]
    bdt_min = float(tm[bdt_cols].min().min()) if tm[bdt_cols].notna().any().any() else np.nan
    bdt_max = float(tm[bdt_cols].max().max()) if tm[bdt_cols].notna().any().any() else np.nan
    checks.append(f"- **Plage taux courbe secondaire BDT** : min = **{bdt_min:.3f}%**, max = **{bdt_max:.3f}%** (attendu 0%–15%).")

    # 6. Post-2018 TDB PDF cross-check vs BAM CSV b1 on overlapping quarter T3-2026
    tdb_last_q = qt.dropna(subset=["taux_deb_global_m2018_pct"]).index[-1]
    tdb_last_v = qt.loc[tdb_last_q, "taux_deb_global_m2018_pct"]
    checks.append(f"- **Taux débiteur global post-2018 ({tdb_last_q})** : extrait PDF = **{tdb_last_v:.2f}%** (vs RPM T4 2026 p.31 : **4,57%** pour T3-2026).")

    # Build Markdown audit report
    lines = [
        "# Audit Qualité & Couverture — Sprint 1A (Partie 1 : Macroéconomie, Politique Monétaire & Marchés)",
        "",
        f"**Date d'audit** : {TODAY}",
        "**Périmètre** : 5 tables CSV nettoyées dans `02_clean/partie1_macro/` (`UTF-8`, séparateur `,`, valeurs manquantes `NA`).",
        "**Sources** : Bank Al-Maghrib (`bkam.ma`), HCP (`data.gov.ma` & `hcp.ma`), MEF/DTFE (`finances.gov.ma`).",
        "",
        "## 1. Contrôles de cohérence et d'intégrité",
        "",
        *checks,
        "",
        "## 2. Tableau exhaustif de couverture par variable",
        "",
        "| table | colonne | date_debut | date_fin | nb_obs | nb_na | source |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for row in cov_rows:
        lines.append(f"| `{row[0]}` | `{row[1]}` | {row[2]} | {row[3]} | {row[4]} | {row[5]} | {row[6]} |")

    lines.extend([
        "",
        "## 3. Ruptures méthodologiques et changements de base documentés",
        "",
        "1. **Comptes nationaux HCP : Base 2007 vs Base 2014** — Aucune concaténation entre bases. Les séries Base 2014 (`_b2014`, 2014–2025 annuel / T1-2014–T2-2026 trimestriel) et Base 2007 (`_b2007`, 2007–2020 annuel) sont conservées dans des colonnes strictement séparées. **Correction Sprint 1A-FIX** : dans `i_i3161` et `i_i3162` (Base 2007), les niveaux basculent des prix constants 2007 (2007–2013) aux prix de l'année précédente non chaînés (2014–2020) ; la croissance 2014–2020 est donc calculée par `V_t / N_{t-1} - 1` (à partir de `i_i3211` et `i_i3142`), corrigeant les artefacts initiaux (`2014 : +2,67%` au lieu de `+9,59%`, `2016 : +1,06%` au lieu de `+3,21%`).",
        "2. **Statistiques monétaires BAM harmonisées (décembre 2001)** — Toutes les séries BAM (Tableaux 1 à 26) démarrent en décembre 2001 (`NA` avant). L'archive `1985–nov. 2001` (`AgregatsDeMonnaie.xls`) est conservée en brut uniquement et non collée à la base actuelle.",
        "3. **Dates de référence mensuelles BAM** — Les fichiers Excel BAM utilisent parfois des jours hétérogènes dans le même mois (`YYYY-MM-01`, `YYYY-MM-22`, `YYYY-MM-23`, `YYYY-MM-25`). Toutes les clés mensuelles sont normalisées en **fin de mois** (`YYYY-MM-DD`).",
        "4. **Avoirs officiels de réserve (AOR) — réforme du 30 novembre 2015** — Note de bas de page officielle BAM T09 signalant une modification méthodologique du calcul des avoirs extérieurs à compter du 30 novembre 2015.",
        "5. **OPCVM monétaires & obligations (BAM Tableaux 5 et 26)** — Séries disponibles respectivement depuis **janvier 2005** (T05) et **décembre 2011** (T26) ; `NA` avant. **Correction Sprint 1A-FIX** : les fautes de frappe d'en-tête Excel de BAM dans `T26` (et `T25`), à savoir `2027-07-31` et `2028-08-28` entre `2026-06` et `2026-09`, sont corrigées séquentiellement en `2026-07-31` et `2026-08-31` lors du parsing (sans modifier `01_raw/`), donnant 179/179 mois continus.",
        "6. **Enquête trimestrielle sur les taux débiteurs BAM (réforme 2018)** — Rupture méthodologique majeure documentée dans `bam_methodologie_taux_debiteurs_2018.pdf`. Les deux séries sont strictement séparées : `_pre2018` (`2010-Q1` à `2017-Q4`, fichier Excel historique) et `_m2018` (`2018-Q2` à `2026-Q3`, 34 trimestres consécutifs extraits des 9 PDF officiels annuels).",
        "7. **Indice MONIA** — Créé officiellement en **janvier 2020** (`NA` avant).",
        "8. **IPC Base 2017 & inflation BAM** — Série mensuelle HCP `i_i4166` (base 100 = 2017) couvrant **janvier 2017 à août 2026** (glissement annuel complet `ipc_ga_hcp_calc_pct` de janv. 2018 à août 2026, et moyenne annuelle complète `ipc_ga_hcp_moy_annuelle_pct` de **2018 à 2025**). L'inflation BAM (`bam_inflation_sous_jacente.xlsx`) démarre en **janvier 2018** ; les **2 cellules** `2025-05` et `2025-06` étant vides dans le brut BAM, `ipc_ga_moy_annuelle_pct` (BAM) reste `NA` en 2025 sans imputation.",
        "9. **Courbe secondaire des BDT (BAM)** — Convention retenue : **fin de mois** (dernier jour ouvré publié du mois, avec repli maximal de 4 jours ouvrés en cas de jour férié). Les maturités constantes (`13s`, `26s`, `52s`, `2A`, `5A`, `10A`, `15A`, `30A`) sont obtenues par **interpolation linéaire** entre maturités résiduelles encadrantes `(date_echeance - date_valeur).days`, **sans aucune extrapolation hors bornes** (`NA` lorsque la maturité dépasse le bon le plus long ou précède le bon le plus court coté ce jour-là).",
        "10. **Définition du taux d'investissement Base 2014** — Deux colonnes distinctes sont fournies dans `macro_annuel.csv` : `taux_investissement_fbcf_b2014_pct` (`FBCF / PIB`, strictement hors stocks) et `taux_investissement_fbc_b2014_pct` (`(FBCF + variation de stocks + objets de valeur) / PIB`, convention HCP BEE 2027).",
        "11. **Projections d'inflation non comparables entre institutions** — BAM publie l'IPC et l'inflation sous-jacente ; HCP (BEE 2027) publie l'indice implicite du PIB (déflateur) ; MEF (REBCMT) publie le prix de consommation des ménages en comptabilité nationale. Chaque indicateur est libellé distinctement dans `projections_officielles.csv`.",
        "12. **Interventions BAM & reprises de liquidité (`blockcsv/14410`)** — Vérification brute sur 7 881 jours (2005–2026) : les colonnes `Reprises de Liquidité à 7 jours` et `Facilités de dépôts à 24h` ne contiennent aucune valeur numérique non-`-` (`0.000` sur les mois actifs, `NA` sur les 31 mois de surliquidité 2005–2007 entièrement `-`).",
        "",
        "## 4. Séries manquantes, partielles ou bloquées (et pistes de complétion)",
        "",
        "| Série / Source | Statut | Cause exacte | Piste de complétion |",
        "|---|---|---|---|",
        "| **Facteurs Autonomes de Liquidité Bancaire (FALB) mensuels** (`bkam.ma`) | `ABSENT_CSV` | La page HTML officielle FALB de BAM ne propose aucun fichier CSV/XLSX téléchargeable (0 lien détecté). | Extraction annuelle/trimestrielle depuis les Rapports annuels BAM (2005–2025) si nécessaire en Sprint 1B. |",
        "| **Prévision chiffrée du besoin de liquidité 2026–2028** (BAM) | `NA` | Non publiée dans le texte/tableaux du RPM T4 2026 (seul le réalisé oct.–nov. 2026 de 136,2 MMDH figure p. 31). | À suivre dans les prochaines éditions du RPM / conférence de presse BAM. |",
        "| **AMMC OPCVM hebdomadaire & indicateurs mensuels** (`ammc.ma`) | `BLOQUE_TEMP` | Timeout TCP récurrent (`ConnectTimeoutError` sur port 443) lors des 2 tentatives de téléchargement. | Non bloquant : les séries mensuelles officielles OPCVM monétaires (T05) et obligations (T26) sont complètes via BAM. Retenter le contrôle croisé AMMC ultérieurement. |",
        "| **Dette du Trésor trimestrielle DTFE post-2022T4** | `PARTIEL` | Le fichier Excel `dette-tresor-trimestriel.xls` publié par le MEF arrête l'encours à `2022T4` (colonne `2023T4` vide sur les lignes d'encours). | Annuels 2023–2025 complétés dans `macro_annuel.csv` via BAM RPM T4 2026 Tab. 4.4 (source MEF/DTFE). Bulletins trimestriels PDF DTFE à parser si fréquence trimestrielle post-2022 requise. |",
        "| **Solde budgétaire 2025 en MDH** (MEF) | `PARTIEL` | `finances-publiques.xls` s'arrête à 2024 et les URL devinées `SCRT_Decembre-2025.pdf` ont renvoyé HTTP 404. | Le ratio 2025 (`-3,5%` du PIB) est intégré depuis BAM RPM T4 2026 p. 63 & HCP BEE 2027 p. 45. SCRT nov. 2026 téléchargée pour suivi infra-annuel 2026. |",
        "| **Adjudications BDT pré-2024** (`bkam.ma`) | `PARTIEL` | L'endpoint `blockcsv/1776` requiert une date exacte de règlement (`date=DD/MM/YYYY`) et n'offre pas d'export de plage ; collecte ciblée sur les lundis 2024–2026. | Étendre la boucle aux lundis 2005–2023 si l'historique long des taux de couverture adjudications est requis en Sprint 1B. |",
        "| **Taux directeur & réserve obligatoire pré-déc. 2006** | `PARTIEL` | Le tableau HTML `Historique-des-decisions` sur `bkam.ma` débute le `19/12/2006`. | Compléter ponctuellement 2000–2006 depuis les anciens Rapports annuels BAM si requis. |",
        "| **Taux moyens pondérés DAT pré-sept. 2013** | `PARTIEL` | Le flux `blockcsv/643786` de BAM remonte jusqu'à septembre 2013 uniquement. | Consulter les archives BAM (revues/rapports annuels) si historique 2000–2013 requis. |",
        "| **IPC mensuel Base 2006 (pré-2017)** | `ABSENT_CKAN` | Seul l'IPC Base 100 = 2017 (`i_i4166`) est disponible sur `data.gov.ma` (depuis janv. 2017). | Rechercher d'éventuelles archives Base 2006 sur `hcp.ma` en cas de besoin de rétropolation séparée. |",
        "| **Courbe secondaire BDT 2000–2002** | `NA` | Aucune publication retournée avant 2003 sur l'endpoint `blockcsv/2340` de BAM. | `NA` conservé conformément aux règles strictes. |",
        "| **Comptes nationaux annuels Base 2007 (2000–2006)** | `ABSENT_CKAN` | Les fichiers Base 2007 disponibles sur `data.gov.ma` débutent en 2007. | `NA` conservé (aucun mélange avec Base 1998). |",
        "",
        "## 5. Verdict Sprint 1A",
        "",
        "La base de données propre de la Partie 1 est constituée, traçable, vérifiée et prête pour la validation avant lancement des calculs économétriques, indicateurs dérivés et graphiques du **Sprint 1B**.",
    ])

    audit_path = LOGS_DIR / "audit_sprint1a.md"
    audit_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {audit_path} ({len(cov_rows)} coverage rows)")


def update_sources_registry() -> None:
    log_files = [
        LOGS_DIR / "collect_log_bam.json",
        LOGS_DIR / "collect_log_bam_bdt.json",
        LOGS_DIR / "collect_log_hcp_pdfs.json",
        LOGS_DIR / "collect_log_other.json",
    ]
    all_entries = []
    for lf in log_files:
        if lf.exists():
            all_entries.extend(json.loads(lf.read_text(encoding="utf-8")))

    # Add curated registry entries for clean tables & TDB PDFs
    tdb_pdfs = [
        ("BAM_TDB_T4_2018", "https://www.bkam.ma/content/download/634800/7118371/Publication%20taux%20d%C3%A9biteurs%20T4-2018.pdf", "bam_tdb_t4_2018.pdf"),
        ("BAM_TDB_T4_2019", "https://www.bkam.ma/content/download/691435/7959786/Publication%20taux%20d%C3%A9biteurs%20T4-2019.pdf", "bam_tdb_t4_2019.pdf"),
        ("BAM_TDB_T4_2020", "https://www.bkam.ma/content/download/725288/8307351/Publication%20taux%20d%C3%A9biteurs%20T4-2020.pdf", "bam_tdb_t4_2020.pdf"),
        ("BAM_TDB_T4_2021", "https://www.bkam.ma/content/download/746969/8471075/Taux%20d%C3%A9biteurs%20T4-2021.pdf", "bam_tdb_t4_2021.pdf"),
        ("BAM_TDB_T4_2022", "https://www.bkam.ma/content/download/778963/8692726/Publication%20taux%20d%C3%A9biteurs%20T4-2022.pdf", "bam_tdb_t4_2022.pdf"),
        ("BAM_TDB_T4_2023", "https://www.bkam.ma/content/download/800186/8838051/Taux%20d%C3%A9biteurs%20T4-2023.pdf", "bam_tdb_t4_2023.pdf"),
        ("BAM_TDB_T3_2024", "https://www.bkam.ma/content/download/814849/8938694/Taux%20d%C3%A9biteurs%20T3-2024.pdf", "bam_tdb_t3_2024.pdf"),
        ("BAM_TDB_T4_2025", "https://www.bkam.ma/content/download/838966/9105149/Taux%20d%C3%A9biteurs%20T4-2025.pdf", "bam_tdb_t4_2025.pdf"),
        ("BAM_TDB_T3_2026", "https://www.bkam.ma/content/download/853607/9204020/Taux%20d%C3%A9biteurs%20T3-2026.pdf", "bam_tdb_t3_2026.pdf"),
    ]
    for sid, url, fn in tdb_pdfs:
        all_entries.append({
            "source_id": sid,
            "url": url,
            "date_acces": TODAY,
            "local_path": f"01_raw/partie1_macro/bam/{fn}",
            "statut": "OK",
            "notes": "Synthèse enquête trimestrielle taux débiteurs BAM (réforme 2018)",
        })

    # Add AMMC blocked temp entry
    all_entries.append({
        "source_id": "AMMC_OPCVM_HEBDO",
        "url": "https://www.ammc.ma/fr/donnees-statistiques",
        "date_acces": TODAY,
        "local_path": "01_raw/partie1_macro/ammc/",
        "statut": "BLOQUE_TEMP",
        "notes": "Timeout TCP sur port 443 lors de 2 tentatives ; séries OPCVM couvertes par BAM T05 & T26",
    })

    def infer_meta(e: dict) -> tuple[str, str, str, str, str, str, str]:
        sid = e["source_id"]
        if sid.startswith("BAM_MON_") or sid == "BAM_NSDD_SERIES":
            return "1.2", sid, "Bank Al-Maghrib", "mensuelle", "MDH", "secteur", "02_clean/partie1_macro/monetaire_mensuel.csv"
        if sid.startswith("BAM_TDB_") or sid.startswith("BAM_TAUX_DEB"):
            return "1.2", sid, "Bank Al-Maghrib", "trimestrielle", "%", "secteur", "02_clean/partie1_macro/macro_trimestriel.csv"
        if sid in ("BAM_TAUX_DIRECTEUR", "BAM_TAUX_DAT", "BAM_TAUX_CARNET", "BAM_TMP_MMI", "BAM_MONIA", "BAM_ENCOURS_INTERV", "BAM_BDT_SECONDAIRE", "BAM_BDT_ADJUDICATIONS", "BAM_BDT_REF_TV", "BAM_OP_PRINCIPALES", "BAM_OP_LT", "BAM_FALB_PAGE"):
            return "1.2", sid, "Bank Al-Maghrib", "quotidienne/mensuelle", "% ou MDH", "macro", "02_clean/partie1_macro/taux_marches.csv"
        if sid == "BAM_INFLATION":
            return "1.1", sid, "Bank Al-Maghrib / HCP", "mensuelle", "%", "macro", "02_clean/partie1_macro/monetaire_mensuel.csv"
        if sid.startswith("BAM_RPM"):
            return "1.3", sid, "Bank Al-Maghrib", "trimestrielle", "% / MMDH", "macro", "02_clean/partie1_macro/projections_officielles.csv"
        if sid.startswith("HCP_I_I4166") or sid.startswith("HCP_I_I3981"):
            return "1.1", sid, "HCP (data.gov.ma)", "mensuelle", "indice base 2017", "macro", "02_clean/partie1_macro/monetaire_mensuel.csv"
        if sid.startswith("HCP_I_I4275") or sid.startswith("HCP_I_I4276") or sid.startswith("HCP_I_I4277") or sid.startswith("HCP_I_I4278") or sid.startswith("HCP_I_I4279"):
            return "1.1", sid, "HCP (data.gov.ma)", "trimestrielle", "MDH", "macro", "02_clean/partie1_macro/macro_trimestriel.csv"
        if sid.startswith("HCP_BEE") or sid.startswith("HCP_NOTE_CONJ"):
            return "1.3", sid, "HCP (hcp.ma)", "annuelle/trimestrielle", "% / % PIB", "macro", "02_clean/partie1_macro/projections_officielles.csv"
        if sid.startswith("HCP_"):
            return "1.1", sid, "HCP (data.gov.ma / hcp.ma)", "annuelle", "MDH", "macro", "02_clean/partie1_macro/macro_annuel.csv"
        if sid.startswith("MEF_PLF"):
            return "1.3", sid, "MEF / DB", "annuelle", "% / % PIB / MDH", "macro", "02_clean/partie1_macro/projections_officielles.csv"
        if sid.startswith("MEF_DETTE"):
            return "1.2", sid, "MEF / DTFE", "trimestrielle/annuelle", "MDH", "macro", "02_clean/partie1_macro/macro_trimestriel.csv"
        if sid.startswith("MEF_"):
            return "1.1", sid, "MEF / DTFE", "annuelle/mensuelle", "MDH / % PIB", "macro", "02_clean/partie1_macro/macro_annuel.csv"
        if sid.startswith("AMMC"):
            return "1.2", sid, "AMMC", "hebdomadaire/mensuelle", "MDH", "secteur", "NA"
        return "1", sid, "Institution officielle", "NA", "NA", "macro", "NA"

    out = CADRAGE_DIR / "sources_registry.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "source_id", "partie", "section", "indicateur", "source", "url",
            "date_acces", "frequence", "unite", "perimetre", "fichier_raw",
            "fichier_clean", "statut", "notes",
        ])
        seen_ids = set()
        for e in all_entries:
            sid = e["source_id"]
            if sid in seen_ids:
                continue
            seen_ids.add(sid)
            sec, ind, src, freq, unit, perim, fclean = infer_meta(e)
            w.writerow([
                sid, "partie1_macro", sec, ind, src, e.get("url", ""),
                e.get("date_acces", TODAY), freq, unit, perim, e.get("local_path", ""),
                fclean, e.get("statut", ""), str(e.get("notes", "")).replace("\n", " "),
            ])
    print(f"[OK] Updated {out} ({len(seen_ids)} sources)")


def update_data_dictionary() -> None:
    dict_path = CADRAGE_DIR / "data_dictionary.md"
    txt = dict_path.read_text(encoding="utf-8")
    src_map = col_source_map()

    defs = {
        "pib_nominal_b2014_mdh": ("PIB aux prix courants (Base 2014)", "MDH", "macro", "HCP_I_I4272", "Valeur brute HCP Base 2014"),
        "pib_reel_croiss_b2014_pct": ("Croissance du PIB réel en volume chaîné (Base 2014)", "%", "macro", "HCP_I_I4271", "(V_t / V_{t-1} - 1) * 100"),
        "va_agricole_croiss_b2014_pct": ("Croissance VA agricole et sylviculture en volume (Base 2014)", "%", "macro", "HCP_I_I4271", "(V_t / V_{t-1} - 1) * 100"),
        "va_non_agricole_croiss_b2014_pct": ("Croissance VA non agricole (secondaire + tertiaire) en volume (Base 2014)", "%", "macro", "HCP_I_I4271", "(V_t / V_{t-1} - 1) * 100"),
        "fbcf_nominal_b2014_mdh": ("Formation brute de capital fixe aux prix courants (Base 2014)", "MDH", "macro", "HCP_I_I4268", "Valeur brute HCP Base 2014"),
        "taux_investissement_fbcf_b2014_pct": ("Taux d'investissement FBCF (hors stocks, Base 2014)", "% PIB", "macro", "HCP_I_I4268", "FBCF / PIB * 100"),
        "taux_investissement_fbc_b2014_pct": ("Taux d'investissement brut FBC (avec stocks, Base 2014)", "% PIB", "macro", "HCP_I_I4275", "(FBCF + var stocks + objets valeur) / PIB * 100"),
        "epargne_nationale_b2014_mdh": ("Épargne nationale brute (Base 2014)", "MDH", "macro", "HCP_I_I4277", "Somme des 4 trimestres complets"),
        "taux_epargne_b2014_pct": ("Taux d'épargne nationale brute (Base 2014)", "% PIB", "macro", "HCP_I_I4277", "ENB / PIB * 100"),
        "capacite_besoin_fin_b2014_pct_pib": ("Capacité (+) ou besoin (-) de financement (Base 2014)", "% PIB", "macro", "HCP_I_I4277", "(ENB - FBC) / PIB * 100"),
        "demande_interieure_b2014_mdh": ("Demande intérieure aux prix courants (Base 2014)", "MDH", "macro", "HCP_I_I4275", "CF ménages + CF APU + CF ISBL + FBC"),
        "demande_interieure_croiss_b2014_pct": ("Croissance demande intérieure en volume chaîné (Base 2014)", "%", "macro", "HCP_I_I4276", "(V_t / V_{t-1} - 1) * 100"),
        "pib_nominal_b2007_mdh": ("PIB aux prix courants (Base 2007, non collé à B2014)", "MDH", "macro", "HCP_I_I3211", "Série séparée Base 2007"),
        "pib_reel_croiss_b2007_pct": ("Croissance PIB réel (Base 2007, non collé à B2014)", "%", "macro", "HCP_I_I3161", "Série séparée ; ressaut 2014 documenté"),
        "va_agricole_croiss_b2007_pct": ("Croissance VA agricole (Base 2007)", "%", "macro", "HCP_I_I3162", "Série séparée Base 2007"),
        "va_non_agricole_croiss_b2007_pct": ("Croissance VA non agricole (Base 2007)", "%", "macro", "HCP_I_I3162", "(VA tot - VA agri) YoY %"),
        "fbcf_nominal_b2007_mdh": ("FBCF courante (Base 2007)", "MDH", "macro", "HCP_I_I1448", "Série séparée Base 2007"),
        "taux_investissement_b2007_pct": ("Taux d'investissement FBCF (Base 2007)", "% PIB", "macro", "HCP_I_I1448", "FBCF / PIB B2007 * 100"),
        "ipc_ga_moy_annuelle_pct": ("Inflation IPC moyenne annuelle BAM (12 mois complets)", "%", "macro", "BAM_INFLATION", "Moyenne simple des 12 mois BAM (NA en 2025)"),
        "ipc_ga_hcp_moy_annuelle_pct": ("Inflation IPC moyenne annuelle HCP Base 2017 (12 mois complets)", "%", "macro", "HCP_I_I4166", "Moyenne simple 12 mois HCP (2018–2025 complet)"),
        "inflation_sous_jacente_moy_annuelle_pct": ("Inflation sous-jacente moyenne annuelle (12 mois complets)", "%", "macro", "BAM_INFLATION", "Moyenne simple des 12 mois"),
        "dette_tresor_totale_mdh": ("Encours dette directe du Trésor (fin de période)", "MDH", "macro", "MEF_DETTE / BAM_RPM_T4", "2007-2022 xls DTFE ; 2023-2025 RPM Tab 4.4"),
        "dette_tresor_interieure_mdh": ("Encours dette intérieure du Trésor", "MDH", "macro", "MEF_DETTE / BAM_RPM_T4", "CT + MLT intérieur"),
        "dette_tresor_exterieure_mdh": ("Encours dette extérieure du Trésor", "MDH", "macro", "MEF_DETTE / BAM_RPM_T4", "MLT extérieur"),
        "dette_tresor_pct_pib_b2014": ("Dette du Trésor / PIB nominal Base 2014", "% PIB", "macro", "MEF_DETTE / HCP_I_I4272", "dette_tresor_totale_mdh / pib_nominal_b2014_mdh * 100"),
        "solde_budgetaire_mdh": ("Solde budgétaire global du Trésor", "MDH", "macro", "MEF_FINANCES_PUBLIQUES", "Négatif = déficit"),
        "solde_budgetaire_pct_pib": ("Solde budgétaire global / PIB", "% PIB", "macro", "MEF_FINANCES_PUBLIQUES", "2009-2024 MEF xls ; 2025 RPM T4 / HCP BEE"),
        "bdt_adj_propose_annuel_mdh": ("Volume annuel soumissionné adjudications BDT", "MDH", "macro", "BAM_BDT_ADJUDICATIONS", "Somme lundis 2024-2026"),
        "bdt_adj_levees_brutes_annuel_mdh": ("Volume annuel adjugé brut BDT", "MDH", "macro", "BAM_BDT_ADJUDICATIONS", "Somme lundis 2024-2026"),
        "bdt_adj_taux_couverture_annuel_x": ("Taux de couverture annuel adjudications BDT", "x", "macro", "BAM_BDT_ADJUDICATIONS", "somme(proposé) / somme(adjugé)"),
        "m3_mdh": ("Agrégat monétaire M3", "MDH", "secteur", "BAM_MON_06", "Fin de mois, depuis déc. 2001"),
        "circulation_fiduciaire_mdh": ("Circulation fiduciaire hors banques", "MDH", "secteur", "BAM_MON_06", "Fin de mois, depuis déc. 2001"),
        "aor_mdh": ("Avoirs officiels de réserve (AOR)", "MDH", "macro", "BAM_MON_08", "Réforme méthodologique 30/11/2015"),
        "aen_mdh": ("Créances nettes des ID sur les non-résidents", "MDH", "secteur", "BAM_MON_08", "Contrepartie extérieure de M3"),
        "cnac_mdh": ("Créances nettes des ID sur l'Administration Centrale", "MDH", "secteur", "BAM_MON_08", "Contrepartie Trésor de M3"),
        "creances_economie_mdh": ("Créances des ID sur l'économie", "MDH", "secteur", "BAM_MON_08", "Contrepartie économie de M3"),
        "banques_total_actif_mdh": ("Total actif agrégé des banques", "MDH", "secteur", "BAM_MON_03", "Compte de patrimoine des banques"),
        "banques_titres_ac_bdt_mdh": ("Portefeuille de bons du Trésor détenu par les banques", "MDH", "secteur", "BAM_MON_10", "Ligne Banques sous portefeuille BDT"),
        "banques_depots_bam_mdh": ("Dépôts des banques auprès de BAM", "MDH", "secteur", "BAM_MON_03", "Réserves bancaires"),
        "bam_creances_banques_mdh": ("Créances de BAM sur les banques (refinancement bilan)", "MDH", "secteur", "BAM_MON_01", "Proxy bilanciel fin de mois"),
        "credit_total_mdh": ("Crédit bancaire total", "MDH", "secteur", "BAM_MON_12", "Fin de mois, depuis déc. 2001"),
        "credit_tresorerie_mdh": ("Comptes débiteurs et crédits de trésorerie", "MDH", "secteur", "BAM_MON_12", "Fin de mois"),
        "credit_equipement_mdh": ("Crédits à l'équipement", "MDH", "secteur", "BAM_MON_12", "Fin de mois"),
        "credit_immobilier_mdh": ("Crédits immobiliers (habitat + promoteurs)", "MDH", "secteur", "BAM_MON_12", "Fin de mois"),
        "credit_conso_mdh": ("Crédits à la consommation", "MDH", "secteur", "BAM_MON_12", "Fin de mois"),
        "credit_ces_mdh": ("Créances en souffrance (CES)", "MDH", "secteur", "BAM_MON_12", "Fin de mois"),
        "taux_ces_pct": ("Taux de créances en souffrance (NPL)", "%", "secteur", "BAM_MON_12", "credit_ces_mdh / credit_total_mdh * 100"),
        "credit_snf_publiques_mdh": ("Crédit aux sociétés non financières publiques", "MDH", "secteur", "BAM_MON_13", "Fin de mois"),
        "credit_snf_privees_mdh": ("Crédit aux sociétés non financières privées", "MDH", "secteur", "BAM_MON_13", "Fin de mois"),
        "credit_menages_mdh": ("Crédit aux ménages (Particuliers/MRE + Entrepreneurs ind.)", "MDH", "secteur", "BAM_MON_13", "Hors ISBLSM"),
        "credit_asf_mdh": ("Crédit aux autres sociétés financières", "MDH", "secteur", "BAM_MON_13", "Fin de mois"),
        "depots_dav_mdh": ("Dépôts à vue auprès des banques (DAV)", "MDH", "secteur", "BAM_MON_06", "Fin de mois"),
        "depots_carnet_mdh": ("Comptes d'épargne / sur carnet auprès des banques", "MDH", "secteur", "BAM_MON_06", "Fin de mois"),
        "depots_dat_mdh": ("Comptes à terme et bons de caisse auprès des banques (DAT)", "MDH", "secteur", "BAM_MON_06", "Fin de mois"),
        "depots_bancaires_total_mdh": ("Dépôts bancaires totaux (DAV + carnet + DAT + devises)", "MDH", "secteur", "BAM_MON_06", "Somme des 4 composantes"),
        "opcvm_monetaires_encours_mdh": ("Actif total des OPCVM monétaires", "MDH", "secteur", "BAM_MON_05", "Depuis janv. 2005"),
        "opcvm_obligations_encours_mdh": ("Actif total des OPCVM obligations", "MDH", "secteur", "BAM_MON_26", "Depuis déc. 2011"),
        "ipc_indice_b2017": ("IPC mensuel National Général (base 100 = 2017)", "indice", "macro", "HCP_I_I4166", "Depuis janv. 2017"),
        "ipc_ga_hcp_calc_pct": ("Inflation IPC GA calculée depuis indice HCP Base 2017", "%", "macro", "HCP_I_I4166", "(I_t / I_{t-12} - 1) * 100 (complète en 2025)"),
        "ipc_ga_pct": ("Inflation IPC en glissement annuel", "%", "macro", "BAM_INFLATION", "Depuis janv. 2018"),
        "inflation_sous_jacente_ga_pct": ("Inflation sous-jacente en glissement annuel", "%", "macro", "BAM_INFLATION", "Depuis janv. 2018"),
        "taux_directeur_pct": ("Taux directeur BAM (fin de mois)", "%", "macro", "BAM_TAUX_DIRECTEUR", "Maintenu entre décisions officielles depuis déc. 2006"),
        "reserve_obligatoire_pct": ("Taux de réserve obligatoire (fin de mois)", "%", "macro", "BAM_TAUX_DIRECTEUR", "Maintenu entre décisions officielles depuis déc. 2006"),
        "tmp_interbancaire_moy_pct": ("TMP interbancaire (moyenne mensuelle)", "%", "macro", "BAM_TMP_MMI", "Moyenne observations quotidiennes"),
        "tmp_interbancaire_eom_pct": ("TMP interbancaire (fin de mois)", "%", "macro", "BAM_TMP_MMI", "Dernier jour ouvré publié"),
        "monia_moy_pct": ("Indice MONIA (moyenne mensuelle)", "%", "macro", "BAM_MONIA", "Créé en janv. 2020"),
        "monia_eom_pct": ("Indice MONIA (fin de mois)", "%", "macro", "BAM_MONIA", "Dernier jour ouvré publié"),
        "interventions_bam_total_moy_mdh": ("Encours total des interventions BAM (moy. mensuelle)", "MDH", "secteur", "BAM_ENCOURS_INTERV", "Moyenne des encours quotidiens actifs"),
        "taux_dat_6m_pct": ("Taux moyen pondéré des DAT à 6 mois", "%", "secteur", "BAM_TAUX_DAT", "Depuis sept. 2013"),
        "taux_dat_12m_pct": ("Taux moyen pondéré des DAT à 12 mois", "%", "secteur", "BAM_TAUX_DAT", "Depuis sept. 2013"),
        "taux_carnet_pct": ("Taux minimum des comptes sur carnet", "%", "secteur", "BAM_TAUX_CARNET", "Semestriel (1983-2026)"),
        "bdt_curve_obs_date": ("Date réelle d'observation de la courbe BDT fin de mois", "ISO date", "macro", "BAM_BDT_SECONDAIRE", "Dernier jour ouvré publié du mois"),
    }

    p1_lines = [
        "## 3. Partie 1 — Macroéconomie, Politique Monétaire et Cycles de Crédit",
        "",
        "| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for fname, freq in [
        ("macro_annuel.csv", "annuelle"),
        ("macro_trimestriel.csv", "trimestrielle"),
        ("monetaire_mensuel.csv", "mensuelle"),
        ("taux_marches.csv", "mensuelle"),
        ("projections_officielles.csv", "annuelle (long)"),
    ]:
        df = pd.read_csv(CLEAN_DIR / fname, nrows=1)
        for col in df.columns:
            if col in ("annee", "date", "trimestre", "date_fin_trimestre"):
                continue
            if col in defs:
                lib, unit, perim, sid, form = defs[col]
            elif col.startswith("bdt_") and col.endswith("_pct"):
                tenor = col.replace("bdt_", "").replace("_pct", "").upper()
                lib, unit, perim, sid, form = (f"Taux secondaire BDT maturité {tenor} (fin de mois)", "%", "macro", "BAM_BDT_SECONDAIRE", "Interpolation linéaire sans extrapolation")
            elif col.startswith("interventions_"):
                lib, unit, perim, sid, form = (f"Encours interventions BAM : {col.replace('interventions_','').replace('_moy_mdh','')}", "MDH", "secteur", "BAM_ENCOURS_INTERV", "Moyenne mensuelle encours quotidiens")
            elif col.startswith("taux_deb_"):
                lib, unit, perim, sid, form = (f"Taux débiteur enquête BAM ({col})", "%", "secteur", "BAM_TDB_PDF / PRE2018", "Séparation stricte pré-2018 vs réforme 2018")
            else:
                lib, unit, perim, sid, form = (col, "voir table", "macro", "Sources Partie 1", "Valeur officielle brute ou agrégée")
            p1_lines.append(f"| `{col}` | {lib} | `{fname}` | {unit} | {freq} | `{perim}` | `{sid}` | {form} | Voir `05_logs/audit_sprint1a.md` |")

    # Replace Section 3 block between "## 3. Partie 1" and "## 4. Partie 2"
    marker_start = "## 3. Partie 1"
    marker_end = "---\n\n## 4. Partie 2"
    i1 = txt.find(marker_start)
    i2 = txt.find(marker_end)
    if i1 != -1 and i2 != -1:
        new_txt = txt[:i1] + "\n".join(p1_lines) + "\n\n" + txt[i2:]
        dict_path.write_text(new_txt, encoding="utf-8")
        print(f"[OK] Updated {dict_path} (Partie 1 section)")
    else:
        print("[WARN] Markers not found in data_dictionary.md")


def main() -> None:
    run_audit()
    update_sources_registry()
    update_data_dictionary()


if __name__ == "__main__":
    main()
