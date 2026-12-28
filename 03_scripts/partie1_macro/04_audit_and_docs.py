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
    for c in ["ipc_ga_wdi_pct", "pib_nominal_wdi_mdh", "pib_reel_croiss_wdi_pct", "va_agricole_croiss_wdi_pct", "fbcf_pct_pib_wdi", "epargne_pct_pib_wdi"]:
        m[("macro_annuel.csv", c)] = "Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi)"
    for c in ["dette_publique_pct_pib_imf", "solde_budgetaire_pct_pib_imf"]:
        m[("macro_annuel.csv", c)] = "FMI WEO via DBnomics (MAR, GG % PIB, 2000-2025 hors proj. >2025)"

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
    m[("monetaire_mensuel.csv", "ipc_ga_hist_mensuel_pct")] = "FMI IFS via DBnomics (M.MA.PCPI_IX, GA calculé 2000-01..2025-06)"

    # taux_marches.csv
    for c in ["taux_directeur_pct", "reserve_obligatoire_pct"]:
        m[("taux_marches.csv", c)] = "BAM (Historique décisions politique monétaire)"
    m[("taux_marches.csv", "taux_directeur_long_pct")] = "BAM RA 2000 (2000) + BIS WS_CBPOL D.MA (2001-2006-11) + BAM officiel (dès 2006-12)"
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

    # falb_annuel.csv
    for c in [
        "besoin_liquidite_moy_mdh", "pslb_moy_mdh", "reserves_obligatoires_moy_mdh",
        "effet_circulation_fiduciaire_mdh", "effet_aor_mdh", "effet_tresor_mdh",
        "effet_autres_facteurs_mdh", "delta_pslb_dec_dec_mdh", "interventions_bam_moy_mdh",
        "source_doc", "page_source", "notes",
    ]:
        m[("falb_annuel.csv", c)] = "BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9)"
    return m


def run_audit() -> None:
    src_map = col_source_map()
    tables = [
        ("macro_annuel.csv", "annee"),
        ("macro_trimestriel.csv", "trimestre"),
        ("monetaire_mensuel.csv", "date"),
        ("taux_marches.csv", "date"),
        ("falb_annuel.csv", "annee"),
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
        "# Audit Qualité & Couverture — Sprint 1A / 1A-FIX / 1A-bis (Partie 1 : Macroéconomie, Politique Monétaire & Marchés)",
        "",
        f"**Date d'audit** : {TODAY}",
        "**Périmètre** : 6 tables CSV nettoyées dans `02_clean/partie1_macro/` (`UTF-8`, séparateur `,`, valeurs manquantes `NA`).",
        "**Sources** : Bank Al-Maghrib (`bkam.ma`, Rapports annuels 2000–2025), HCP (`data.gov.ma` & `hcp.ma`), MEF/DTFE (`finances.gov.ma`), Banque Mondiale WDI, FMI WEO/IFS & BRI (via DBnomics).",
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
        "13. **Compléments historiques internationaux Sprint 1A-bis (`*_wdi`, `*_imf`, `ipc_ga_hist_mensuel_pct`, `taux_directeur_long_pct`)** — Aucune colonne primaire BAM ou HCP Base 2014 n'est modifiée ou écrasée. Les séries WDI (`2000–2025`, `NY.GDP.MKTP.CN` converti en MDH) et FMI WEO (`2000–2025`, hors projections `2026–2030`, périmètre *General Government* vs Administration Centrale DTFE/MEF) sont stockées dans des colonnes dédiées. L'IPC mensuel FMI IFS (`M.MA.PCPI_IX`) couvre `2000-01` à `2025-06`. Le taux directeur long `taux_directeur_long_pct` raccorde `2000` (5,00%, RA 2000 p.79/173), `2001-01..2006-11` (BIS `WS_CBPOL D.MA`) et `2006-12..2026-12` (copie exacte BAM).",
        "14. **Convention unifiée & normalisation dans `falb_annuel.csv` (`2007–2025`, 19 années complètes)** — Tous les effets annuels sont exprimés en impact sur la liquidité bancaire (`> 0` expansif, `< 0` restrictif), soit `effet_cf + effet_aor + effet_tresor + effet_autres == delta_pslb_dec_dec_mdh`. Couverture : **13 années en encours mensuels** (`2007–2010`, `2017–2025`) et **6 années en variations mensuelles** (`2011–2016`). **Conventions et anomalies sources BAM PDF identifiées et vérifiées** : (a) dans les `RA 2024` et `RA 2025` (Tab. A7.3), `PNT` est affiché avec le signe opposé à `2007–2023` (normalisé par `-PNT`, identité exacte à ≤ 1 MDH sur chaque mois) ; (b) dans les `RA 2011` (Tab. A8.3) et `RA 2013` (Tab. A7.3), `Billets et monnaies` est déjà affiché en signe d'impact liquidité (`+` expansif, `-` restrictif), contrairement à `2012/2014/2015/2016` ; (c) dans `RA 2016 p.272`, `Déc-15 (-66)` est dupliqué en `Janv-16`, décalant `Billets et Monnaies` d'une colonne et tronquant `Déc-16` (aucun effet annuel FALB CF cité en prose dans `RA 2016` ni `RA 2017` → laissé `NA`, sans imputation) ; (d) dans `RA 2018 p.263`, `Juil-18` imprime `-64 484` au lieu de `-63 784` (`PSLB - RO`) ; (e) dans `RA 2012 p.276`, écarts source de `+83 MDH` (Mai-12) et `-39 MDH` (Juin-12).",
        "",
        "## 4. Séries manquantes, partielles ou bloquées (et pistes de complétion)",
        "",
        "| Série / Source | Statut | Cause exacte | Piste de complétion |",
        "|---|---|---|---|",
        "| **Facteurs Autonomes de Liquidité Bancaire (FALB)** (`bkam.ma`) | `RESOLU_ANNUEL` | Pas de CSV mensuel sur `bkam.ma`, mais **série annuelle continue 2007–2025** extraite dans `falb_annuel.csv` (13 ans en niveaux + 6 ans en variations Tab A7.3/A8.3/XI-1/A9.3 ; `effet_cf` `NA` en 2016 uniquement pour coquille PDF BAM). | Série prête pour l'analyse structurelle Sprint 1B. |",
        "| **Prévision chiffrée du besoin de liquidité 2026–2028** (BAM) | `NA` | Non publiée dans le texte/tableaux du RPM T4 2026 (seul le réalisé oct.–nov. 2026 de 136,2 MMDH figure p. 31). | À suivre dans les prochaines éditions du RPM / conférence de presse BAM. |",
        "| **AMMC OPCVM hebdomadaire & indicateurs mensuels** (`ammc.ma`) | `BLOQUE_TEMP` | Timeout TCP récurrent (`ConnectTimeoutError` sur port 443) lors des 2 tentatives de téléchargement. | Non bloquant : les séries mensuelles officielles OPCVM monétaires (T05) et obligations (T26) sont complètes via BAM. |",
        "| **Dette du Trésor trimestrielle DTFE post-2022T4** | `PARTIEL` | `dette-tresor-trimestriel.xls` arrête l'encours à `2022T4`. | Annuels 2023–2025 complétés (BAM RPM T4 2026 Tab. 4.4) + série longue FMI WEO `2000–2025` (`dette_publique_pct_pib_imf`). |",
        "| **Solde budgétaire 2025 en MDH** (MEF) | `RESOLU` | `finances-publiques.xls` s'arrête à 2024 et `SCRT_Decembre-2025.pdf` a renvoyé 404. | Complété via **MEF REBCMT PLF 2027 p.24 Tab. 11** (`-60 501 MDH`, base SCRT DTFE, soit `-3,52%` du PIB 2025) + série longue FMI WEO `2000–2025`. |",
        "| **Adjudications BDT pré-2024** (`bkam.ma`) | `PARTIEL` | L'endpoint `blockcsv/1776` requiert une date exacte de règlement (`date=DD/MM/YYYY`) ; collecte ciblée sur 2024–2026. | Étendre la boucle si l'historique long des taux de couverture adjudications est requis. |",
        "| **Taux directeur & réserve obligatoire pré-déc. 2006** | `RESOLU_TD` | Le tableau HTML `bkam.ma` débute le `19/12/2006`. | `taux_directeur_long_pct` complété **2000-01..2006-11** (BAM RA 2000 + BIS `WS_CBPOL D.MA`). Réserve obligatoire pré-2006 non backfilée. |",
        "| **Taux moyens pondérés DAT pré-sept. 2013** | `PARTIEL` | Le flux `blockcsv/643786` de BAM remonte jusqu'à septembre 2013 uniquement. | Consulter les archives BAM si historique 2000–2013 requis. |",
        "| **IPC mensuel pré-2017** | `RESOLU_IFS` | Seul l'IPC HCP Base 2017 (`i_i4166`) est disponible sur `data.gov.ma` depuis janv. 2017. | Complété en colonne dédiée `ipc_ga_hist_mensuel_pct` (`2000-01..2025-06`) via **FMI IFS `M.MA.PCPI_IX`** (et annuel `ipc_ga_wdi_pct` `2000–2025`). |",
        "| **Courbe secondaire BDT 2000–2002** | `NA` | Aucune publication retournée avant 2003 sur l'endpoint `blockcsv/2340` de BAM. | `NA` conservé conformément aux règles strictes. |",
        "| **Comptes nationaux annuels 2000–2006** | `RESOLU_WDI` | Les fichiers HCP Base 2007 (`data.gov.ma`) débutent en 2007. | Complétés `2000–2025` en colonnes dédiées `*_wdi` (Banque Mondiale WDI, sans mélange avec HCP Base 2014). |",
        "",
        "## 5. Règles d'usage & garde-fous pour les Sprints 1B / 1C",
        "",
        "- **PIB long (`2000–2025`)** : `pib_nominal_wdi_mdh` et `pib_reel_croiss_wdi_pct` (rétropolés Base 2014 par la Banque Mondiale avec `0,000 %` / `0,000 pt` d'écart sur `2014–2025`) servent de série longue ; en revanche **`va_agricole_croiss_wdi_pct`** (inclut la pêche) est marquée **`PERIMETRE_DIFFERENT_NE_PAS_CHAINER`** vis-à-vis de la VA agricole HCP (`va_agricole_croiss_b2014_pct`).",
        "- **Dette publique vs. Dette du Trésor** : **`dette_publique_pct_pib_imf`** (*General Government*, FMI WEO) est marquée **`CONTEXTE_2000_2006_UNIQUEMENT`** ; à partir de `2007`, la série de référence est `dette_tresor_*` (DTFE / BAM).",
        "- **Colonnes archivées hors modèles** : marquer explicitement **`ARCHIVE_EXCLUE_MODELES`** les 3 colonnes `interventions_reprises_7j_moy_mdh`, `interventions_facilites_depots_24h_moy_mdh` (constantes à `0` dans le flux brut BAM `blockcsv/14410`) et `bdt_30a_pct` (20 observations ponctuelles).",
        "",
        "## 6. Verdict Sprint 1A (clôturé — 1A / 1A-FIX / 1A-bis / 1A-FINAL)",
        "",
        "La base de données propre de la Partie 1 (6 tables CSV, couverture `2000–2026` enrichie, FALB `2007–2025` complet, règles d'usage verrouillées) est constituée, traçable, auditée et prête pour le lancement du **Sprint 1B**.",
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
        LOGS_DIR / "collect_log_backfill.json",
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

    # Explicit Sprint 1A-bis provenance rows for pre-2006 policy rate decisions & 2025 fiscal balance
    pre2006_td = [
        ("BAM_TD_DEC_2000_01_01", "https://www.bkam.ma/content/download/17854/145723/rp2000.pdf", "01_raw/partie1_macro/bam/bam_ra_2000.pdf", "Taux directeur (avances à 7j) = 5.00% sur toute l'année 2000 (BAM RA 2000, p. 79 & p. 173)"),
        ("BAM_TD_DEC_2001_03_21", "https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/D.MA?observations=1", "01_raw/partie1_macro/backfill_intl/bis_cbpol_daily.json", "Baisse de 25 pb : 5.00% -> 4.75% effective le 2001-03-21 (BIS WS_CBPOL D.MA & BAM RA 2000)"),
        ("BAM_TD_DEC_2001_11_08", "https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/D.MA?observations=1", "01_raw/partie1_macro/backfill_intl/bis_cbpol_daily.json", "Baisse de 50 pb : 4.75% -> 4.25% effective le 2001-11-08 (BIS WS_CBPOL D.MA)"),
        ("BAM_TD_DEC_2002_03_19", "https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/D.MA?observations=1", "01_raw/partie1_macro/backfill_intl/bis_cbpol_daily.json", "Baisse de 50 pb : 4.25% -> 3.75% effective le 2002-03-19 (BIS WS_CBPOL D.MA)"),
        ("BAM_TD_DEC_2002_12_26", "https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/D.MA?observations=1", "01_raw/partie1_macro/backfill_intl/bis_cbpol_daily.json", "Baisse de 50 pb : 3.75% -> 3.25% effective le 2002-12-26 (BIS WS_CBPOL D.MA ; confirmé 3.25% jusqu'au 19/12/2006)"),
        ("MEF_REBCMT_SOLDE_2025", "https://www.finances.gov.ma/Publication/db/2025/REBCMT-PLF2027VF.pdf", "01_raw/partie1_macro/dtfe_mef/mef_plf2027_rebcmt.pdf", "Solde budgétaire 2025 = -60 501 MDH (p.24 Tab. 11, base SCRT DTFE ; -3.5% du PIB p.15)"),
    ]
    for sid, url, lp, note in pre2006_td:
        all_entries.append({
            "source_id": sid,
            "url": url,
            "date_acces": TODAY,
            "local_path": lp,
            "statut": "OK",
            "notes": note,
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
        if sid.startswith("WDI_"):
            return "1.1", sid, "Banque Mondiale (WDI API v2)", "annuelle", "% ou MDH", "macro", "02_clean/partie1_macro/macro_annuel.csv"
        if sid == "IMF_IFS_CPI_M":
            return "1.1", sid, "FMI IFS (via DBnomics)", "mensuelle", "indice / %", "macro", "02_clean/partie1_macro/monetaire_mensuel.csv"
        if sid.startswith("IMF_WEO_"):
            return "1.1", sid, "FMI WEO (via DBnomics)", "annuelle", "% PIB", "macro", "02_clean/partie1_macro/macro_annuel.csv"
        if sid.startswith("BIS_CBPOL") or sid.startswith("BAM_TD_DEC_"):
            return "1.2", sid, "BRI / BAM RA 2000", "quotidienne/mensuelle", "%", "macro", "02_clean/partie1_macro/taux_marches.csv"
        if sid == "BAM_RA_2000":
            return "1.2", sid, "Bank Al-Maghrib (RA 2000)", "annuelle", "%", "macro", "02_clean/partie1_macro/taux_marches.csv"
        if sid.startswith("BAM_RA_"):
            return "1.2", sid, "Bank Al-Maghrib (Rapports annuels)", "annuelle", "MDH", "secteur", "02_clean/partie1_macro/falb_annuel.csv"
        if sid == "MEF_REBCMT_SOLDE_2025":
            return "1.1", sid, "MEF / DB (REBCMT PLF 2027)", "annuelle", "MDH", "macro", "02_clean/partie1_macro/macro_annuel.csv"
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
        "ipc_ga_wdi_pct": ("Inflation IPC moyenne annuelle (Banque Mondiale WDI)", "%", "macro", "WDI_IPC_GA", "Série dédiée 2000-2025 (FP.CPI.TOTL.ZG)"),
        "pib_nominal_wdi_mdh": ("PIB nominal en dirhams (Banque Mondiale WDI)", "MDH", "macro", "WDI_PIB_NOMINAL", "NY.GDP.MKTP.CN / 1e6 (2000-2025)"),
        "pib_reel_croiss_wdi_pct": ("Croissance du PIB réel (Banque Mondiale WDI)", "%", "macro", "WDI_PIB_REEL", "NY.GDP.MKTP.KD.ZG (2000-2025)"),
        "va_agricole_croiss_wdi_pct": ("Croissance VA agricole (Banque Mondiale WDI)", "%", "macro", "WDI_VA_AGRI", "NV.AGR.TOTL.KD.ZG (2000-2025)"),
        "fbcf_pct_pib_wdi": ("FBCF en % du PIB (Banque Mondiale WDI)", "% PIB", "macro", "WDI_FBCF_PCT", "NE.GDI.FTOT.ZS (2000-2025)"),
        "epargne_pct_pib_wdi": ("Épargne nationale brute en % du PIB (WDI)", "% PIB", "macro", "WDI_EPARGNE_PCT", "NY.GNS.ICTR.ZS (2000-2025)"),
        "dette_publique_pct_pib_imf": ("Dette brute administrations publiques % PIB (FMI WEO)", "% PIB", "macro", "IMF_WEO_DEBT", "GGXWDG_NGDP (2000-2025 hors projections, périmètre GG)"),
        "solde_budgetaire_pct_pib_imf": ("Solde budgétaire net administrations publiques % PIB (FMI WEO)", "% PIB", "macro", "IMF_WEO_BAL", "GGXCNL_NGDP (2000-2025 hors projections, périmètre GG)"),
        "ipc_ga_hist_mensuel_pct": ("Inflation IPC mensuelle GA (FMI IFS, historique long)", "%", "macro", "IMF_IFS_CPI_M", "M.MA.PCPI_IX pct_change(12)*100 (2000-01..2025-06)"),
        "taux_directeur_long_pct": ("Taux directeur BAM long (2000-01 à 2026-12)", "%", "macro", "BAM_RA_2000 / BIS_CBPOL / BAM", "2000 RA2000 (5.00%) ; 2001-2006-11 BIS D.MA ; >=2006-12 exact BAM"),
        "besoin_liquidite_moy_mdh": ("Excédent (+) ou besoin (-) moyen annuel de liquidité bancaire", "MDH", "secteur", "BAM_RA_2008..2025", "PSLB - Réserves obligatoires (négatif = déficit)"),
        "pslb_moy_mdh": ("Position structurelle de liquidité des banques (moy. annuelle)", "MDH", "secteur", "BAM_RA_2008..2025", "AOR + PNT_liq + Autres - CF"),
        "reserves_obligatoires_moy_mdh": ("Réserves obligatoires moyennes annuelles", "MDH", "secteur", "BAM_RA_2008..2025", "Moy. 12 mois Tab A7.3 ou prose officielle"),
        "effet_circulation_fiduciaire_mdh": ("Effet liquidité annuel de la circulation fiduciaire (Déc N - Déc N-1)", "MDH", "secteur", "BAM_RA_2008..2025", "-(CF_dec_N - CF_dec_N-1) ; <0 = ponction (NA en 2016)"),
        "effet_aor_mdh": ("Effet liquidité annuel des avoirs extérieurs nets de BAM", "MDH", "secteur", "BAM_RA_2008..2025", "AOR_dec_N - AOR_dec_N-1 ; >0 = injection"),
        "effet_tresor_mdh": ("Effet liquidité annuel de la position nette du Trésor (signe unifié)", "MDH", "secteur", "BAM_RA_2008..2025", "PNT_liq_dec_N - PNT_liq_dec_N-1 (PNT inversé dans RA 2024-2025)"),
        "effet_autres_facteurs_mdh": ("Effet liquidité annuel des autres facteurs nets", "MDH", "secteur", "BAM_RA_2008..2025", "Autres_dec_N - Autres_dec_N-1 ; >0 = injection"),
        "delta_pslb_dec_dec_mdh": ("Variation annuelle de la PSLB (Déc N - Déc N-1)", "MDH", "secteur", "BAM_RA_2008..2025", "effet_cf + effet_aor + effet_tresor + effet_autres"),
        "interventions_bam_moy_mdh": ("Interventions totales de BAM (moy. annuelle)", "MDH", "secteur", "BAM_RA_2008..2025", "Moy. 12 mois Tab A7.3 ou prose officielle"),
        "source_doc": ("Rapport annuel BAM source", "texte", "secteur", "BAM_RA_2008..2025", "Référence documentaire"),
        "page_source": ("Page / tableau PDF source", "texte", "secteur", "BAM_RA_2008..2025", "Référence exacte"),
        "notes": ("Notes de contrôle, anomalies PDF et conventions", "texte", "secteur", "BAM_RA_2008..2025", "Traçabilité"),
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
        "### Règles d'usage & garde-fous pour les Sprints 1B / 1C",
        "",
        "- **PIB long (`2000–2025`)** : `pib_nominal_wdi_mdh` et `pib_reel_croiss_wdi_pct` (rétropolés Base 2014 par la Banque Mondiale avec `0,000 %` / `0,000 pt` d'écart sur `2014–2025`) servent de série longue ; en revanche **`va_agricole_croiss_wdi_pct`** (inclut la pêche) est marquée **`PERIMETRE_DIFFERENT_NE_PAS_CHAINER`** vis-à-vis de la VA agricole HCP (`va_agricole_croiss_b2014_pct`).",
        "- **Dette publique vs. Dette du Trésor** : **`dette_publique_pct_pib_imf`** (*General Government*, FMI WEO) est marquée **`CONTEXTE_2000_2006_UNIQUEMENT`** ; à partir de `2007`, la série de référence est `dette_tresor_*` (DTFE / BAM).",
        "- **Colonnes archivées hors modèles** : marquer explicitement **`ARCHIVE_EXCLUE_MODELES`** les 3 colonnes `interventions_reprises_7j_moy_mdh`, `interventions_facilites_depots_24h_moy_mdh` (constantes à `0` dans le flux brut BAM `blockcsv/14410`) et `bdt_30a_pct` (20 observations ponctuelles).",
        "",
        "| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    usage_tags = {
        "va_agricole_croiss_wdi_pct": "`PERIMETRE_DIFFERENT_NE_PAS_CHAINER` (inclut la pêche ; ne pas chaîner avec `va_agricole_croiss_b2014_pct`)",
        "dette_publique_pct_pib_imf": "`CONTEXTE_2000_2006_UNIQUEMENT` (GG FMI ; dès 2007 utiliser `dette_tresor_*` DTFE/BAM)",
        "interventions_reprises_7j_moy_mdh": "`ARCHIVE_EXCLUE_MODELES` (constante à 0 dans `blockcsv/14410`)",
        "interventions_facilites_depots_24h_moy_mdh": "`ARCHIVE_EXCLUE_MODELES` (constante à 0 dans `blockcsv/14410`)",
        "bdt_30a_pct": "`ARCHIVE_EXCLUE_MODELES` (20 observations ponctuelles uniquement)",
    }
    for fname, freq in [
        ("macro_annuel.csv", "annuelle"),
        ("macro_trimestriel.csv", "trimestrielle"),
        ("monetaire_mensuel.csv", "mensuelle"),
        ("taux_marches.csv", "mensuelle"),
        ("falb_annuel.csv", "annuelle"),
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
            note_col = usage_tags.get(col, "Voir `05_logs/audit_sprint1a.md`")
            p1_lines.append(f"| `{col}` | {lib} | `{fname}` | {unit} | {freq} | `{perim}` | `{sid}` | {form} | {note_col} |")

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
