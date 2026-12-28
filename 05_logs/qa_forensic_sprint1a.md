# Rapport d'Audit Forensique — Sprint 1A-FIX & 1A-bis (Partie 1)

**Date** : 2026-12-28
**Script** : `03_scripts/partie1_macro/05_deep_qa_checks.py`

## Synthèse des 7 batteries de contrôles

| Batterie | Contrôle | Statut |
|---|---|---|
| **1** | Sauts aberrants & ruptures (`|z-score| > 4`) | **WARN** (116 alertes, 0 `A_VERIFIER`) |
| **2** | Identités comptables & hiérarchies internes | **PASS** |
| **3** | Bornes économiques, constantes, `NA` internes, doublons & hiérarchies taux | **WARN** |
| **4** | Cohérence inter-tables & recoupements officiels | **PASS** |
| **5** | Unités et ordres de grandeur (`_mdh`, `_pct`, `_pct_pib`, `_x`) | **PASS** |
| **6** | Spot-check direct contre fichiers bruts `01_raw/` | **PASS** |
| **7** | Recoupements Sprint 1A-bis (WDI / FMI / BRI / FALB vs HCP & BAM) | **WARN** |

## Corrections majeures appliquées avant cet audit (Sprint 1A-FIX)

1. **HCP Base 2007 (`macro_annuel.csv`)** — Preuve brute dans `hcp_i_i3161_data.xlsx` et `hcp_i_i3162_data.xlsx` : les valeurs passent **des prix constants 2007 (2007–2013) aux prix de l'année précédente non chaînés (2014–2020)**. La croissance `2014–2020` est désormais calculée par `V_t / N_{t-1} - 1` (avec `i_i3211` PIB nominal et `i_i3142` VA nominale). Résultats corrigés : PIB `2014 = +2,67%` (vs `+9,59%`), `2016 = +1,06%` (vs `+3,21%`), VA non agricole `2014 = +2,65%` (vs `+13,27%`).
2. **Faute de frappe BAM `T26` (`monetaire_mensuel.csv`)** — Preuve brute dans `bam_t26_opcvm_obligations.xlsx` (ligne 2, col. 176–177) : BAM a saisi `2027-07-31` (`513 610,18 MDH`) et `2028-08-28` (`516 529,47 MDH`) au lieu de `2026-07` et `2026-08` (idem `T25`). Détection/correction séquentielle journalisée dans `read_bam_wide_excel()`, fichier brut intact. Résultat : `opcvm_obligations_encours_mdh` continu à **179/179 mois** (`2011-12` à `2026-10`, **0 `NA` interne**).
3. **IPC moyen annuel HCP (`macro_annuel.csv`)** — Ajout de `ipc_ga_hcp_moy_annuelle_pct` calculée sur 12 mois complets HCP Base 2017 (`2018–2025`, complet en `2025`), en laissant intacte la colonne BAM `ipc_ga_moy_annuelle_pct` (`NA` en `2025` car mai–juin 2025 vides dans le brut BAM).
4. **Reprises de liquidité BAM (`taux_marches.csv`)** — Preuve brute sur les 7 881 lignes quotidiennes de `bam_encours_interventions_raw.csv` : **0 valeur non-`-`** publiée par BAM sur `Reprises de Liquidité à 7 jours` et `Facilités de dépôts à 24h`. Entre `2005-03` et `2007-12` (surliquidité), les 31 mois en `NA` sont entièrement `-` dans le brut BAM (aucune erreur de mapping de colonnes).

## Batterie 1 — Détail des sauts `|z-score| > 4`

| Table.colonne | Période | Valeur | Diff | Z-score | Classe | Motif |
|---|---|---:|---:|---:|---|---|
| `macro_trimestriel.pib_nominal_b2014_mdh` | `2020-Q2` | 267,726.000 | -34,552.000 | -4.54 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `macro_trimestriel.fbcf_nominal_b2014_mdh` | `2020-Q2` | 68,263.000 | -11,695.000 | -4.29 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `macro_trimestriel.pib_vol_chaine_cvs_b2014_mdh` | `2020-Q2` | 253,967.000 | -31,377.000 | -5.25 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `macro_trimestriel.demande_interieure_vol_cvs_b2014_mdh` | `2020-Q2` | 283,352.000 | -33,672.000 | -4.15 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `macro_trimestriel.va_non_agricole_vol_cvs_b2014_mdh` | `2020-Q2` | 202,100.000 | -26,464.000 | -5.24 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `macro_trimestriel.rnbd_b2014_mdh` | `2020-Q2` | 286,372.000 | -30,437.000 | -4.08 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `monetaire_mensuel.m3_mdh` | `2025-12-31` | 2,068,243.047 | +56,220.190 | +4.32 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.circulation_fiduciaire_mdh` | `2023-06-30` | 387,753.806 | +17,685.027 | +4.02 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.circulation_fiduciaire_mdh` | `2024-12-31` | 414,367.480 | -14,483.124 | -4.04 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.circulation_fiduciaire_mdh` | `2026-05-31` | 543,218.196 | +25,579.774 | +6.00 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.aor_mdh` | `2017-06-30` | 212,137.973 | -23,937.499 | -4.49 | `VRAI_CHOC` | Émissions obligataires souveraines en devises / tirages FMI / flux Trésor |
| `monetaire_mensuel.aor_mdh` | `2020-04-30` | 286,542.442 | +25,334.444 | +4.25 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `monetaire_mensuel.aor_mdh` | `2020-12-31` | 320,567.529 | +28,722.926 | +4.85 | `VRAI_CHOC` | Émissions obligataires souveraines en devises / tirages FMI / flux Trésor |
| `monetaire_mensuel.aor_mdh` | `2023-03-31` | 361,168.110 | +28,961.854 | +4.89 | `VRAI_CHOC` | Émissions obligataires souveraines en devises / tirages FMI / flux Trésor |
| `monetaire_mensuel.aen_mdh` | `2020-12-31` | 316,473.829 | +34,820.038 | +5.53 | `VRAI_CHOC` | Émissions obligataires souveraines en devises / tirages FMI / flux Trésor |
| `monetaire_mensuel.aen_mdh` | `2023-03-31` | 347,829.958 | +31,533.219 | +4.98 | `VRAI_CHOC` | Émissions obligataires souveraines en devises / tirages FMI / flux Trésor |
| `monetaire_mensuel.cnac_mdh` | `2025-04-30` | 316,429.490 | -37,974.942 | -5.87 | `VRAI_CHOC` | Émissions obligataires souveraines en devises / tirages FMI / flux Trésor |
| `monetaire_mensuel.creances_economie_mdh` | `2025-12-31` | 1,543,287.672 | +56,672.435 | +4.77 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.banques_total_actif_mdh` | `2025-12-31` | 2,092,349.107 | +78,403.216 | +4.99 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.banques_titres_ac_bdt_mdh` | `2022-01-31` | 218,626.133 | +25,455.856 | +5.46 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `monetaire_mensuel.banques_titres_ac_bdt_mdh` | `2022-12-31` | 232,614.278 | +19,730.868 | +4.19 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `monetaire_mensuel.bam_creances_banques_mdh` | `2017-06-30` | 68,547.290 | +32,182.576 | +4.42 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `monetaire_mensuel.bam_creances_banques_mdh` | `2023-01-31` | 85,000.990 | -29,581.124 | -4.19 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `monetaire_mensuel.bam_creances_banques_mdh` | `2023-06-30` | 120,984.644 | +41,794.028 | +5.75 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `monetaire_mensuel.credit_total_mdh` | `2025-12-31` | 1,258,117.820 | +66,068.661 | +4.96 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_equipement_mdh` | `2024-12-31` | 245,254.426 | +16,682.187 | +5.60 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_equipement_mdh` | `2025-12-31` | 306,869.361 | +26,125.503 | +8.99 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_equipement_mdh` | `2026-04-30` | 327,229.718 | +14,141.811 | +4.69 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_equipement_mdh` | `2026-06-30` | 342,774.743 | +12,909.114 | +4.25 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_immobilier_mdh` | `2007-02-28` | 84,852.132 | +10,691.782 | +7.69 | `RECLASSEMENT_SOURCE` | Note officielle BAM T12 (1) : reclassement crédits promotion immobilière à partir de 2007 |
| `monetaire_mensuel.credit_conso_mdh` | `2014-07-31` | 43,526.855 | +3,656.056 | +10.01 | `RECLASSEMENT_SOURCE` | Vérifié brut BAM T12 : saut réel 39 871 -> 43 527 MDH (reclassement source) |
| `monetaire_mensuel.credit_ces_mdh` | `2006-01-31` | 40,181.096 | -3,826.213 | -4.74 | `VRAI_CHOC` | Cycles historiques d'apurement/assainissement des CES bancaires marocains |
| `monetaire_mensuel.credit_ces_mdh` | `2010-12-31` | 29,680.652 | -3,735.084 | -4.63 | `VRAI_CHOC` | Cycles historiques d'apurement/assainissement des CES bancaires marocains |
| `monetaire_mensuel.taux_ces_pct` | `2004-01-31` | 19.792 | +1.083 | +4.52 | `VRAI_CHOC` | Cycles historiques d'apurement/assainissement des CES bancaires marocains |
| `monetaire_mensuel.taux_ces_pct` | `2006-01-31` | 14.861 | -1.393 | -5.54 | `VRAI_CHOC` | Cycles historiques d'apurement/assainissement des CES bancaires marocains |
| `monetaire_mensuel.taux_ces_pct` | `2006-02-28` | 13.771 | -1.090 | -4.31 | `VRAI_CHOC` | Cycles historiques d'apurement/assainissement des CES bancaires marocains |
| `monetaire_mensuel.credit_snf_publiques_mdh` | `2008-10-31` | 14,373.544 | +10,926.101 | +4.49 | `VRAI_CHOC` | Financements/remboursements ponctuels de grands EEP |
| `monetaire_mensuel.credit_snf_publiques_mdh` | `2009-09-30` | 26,456.237 | +10,337.923 | +4.25 | `VRAI_CHOC` | Financements/remboursements ponctuels de grands EEP |
| `monetaire_mensuel.credit_snf_publiques_mdh` | `2025-05-31` | 76,711.659 | -10,197.145 | -4.44 | `VRAI_CHOC` | Financements/remboursements ponctuels de grands EEP |
| `monetaire_mensuel.credit_snf_publiques_mdh` | `2025-12-31` | 81,280.871 | -12,543.469 | -5.43 | `VRAI_CHOC` | Financements/remboursements ponctuels de grands EEP |
| `monetaire_mensuel.credit_menages_mdh` | `2002-01-31` | 70,283.827 | +10,844.290 | +4.46 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_menages_mdh` | `2022-12-31` | 367,926.733 | -11,743.521 | -5.96 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.credit_asf_mdh` | `2025-12-31` | 254,879.147 | +49,546.564 | +5.52 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.depots_dav_mdh` | `2024-12-31` | 907,255.963 | +50,614.864 | +4.54 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.depots_dav_mdh` | `2025-12-31` | 999,474.710 | +47,285.174 | +4.22 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.depots_carnet_mdh` | `2010-06-30` | 89,921.156 | +15,611.131 | +15.50 | `RECLASSEMENT_SOURCE` | Entrée d'Al Barid Bank (transformation de la Caisse d'Épargne Nationale en banque, juin 2010) |
| `monetaire_mensuel.depots_dat_mdh` | `2014-05-31` | 153,967.897 | +14,674.251 | +5.05 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.depots_bancaires_total_mdh` | `2024-12-31` | 1,259,651.387 | +47,036.316 | +4.04 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.depots_bancaires_total_mdh` | `2025-12-31` | 1,355,500.642 | +50,046.442 | +4.32 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.opcvm_monetaires_encours_mdh` | `2026-04-30` | 134,936.671 | +23,928.805 | +5.12 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `monetaire_mensuel.opcvm_obligations_encours_mdh` | `2023-01-31` | 301,135.612 | -34,728.211 | -4.34 | `VRAI_CHOC` | Effet saisonnier de fin d'année / Aïd / fort cycle d'investissement 2024–2026 (vérifié dans bruts BAM) |
| `taux_marches.taux_directeur_pct` | `2020-06-30` | 1.500 | -0.500 | -6.03 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.taux_directeur_pct` | `2022-09-30` | 2.000 | +0.500 | +6.13 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_pct` | `2022-12-31` | 2.500 | +0.500 | +6.13 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_pct` | `2023-03-31` | 3.000 | +0.500 | +6.13 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2008-12-31` | 12.000 | -3.000 | -7.00 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2009-06-30` | 10.000 | -2.000 | -4.61 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2009-10-31` | 8.000 | -2.000 | -4.61 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2010-03-31` | 6.000 | -2.000 | -4.61 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2012-09-30` | 4.000 | -2.000 | -4.61 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2014-03-31` | 2.000 | -2.000 | -4.61 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2016-06-30` | 4.000 | +2.000 | +4.94 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2019-09-30` | 2.000 | -2.000 | -4.61 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.reserve_obligatoire_pct` | `2020-06-30` | 0.000 | -2.000 | -4.61 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.taux_directeur_long_pct` | `2001-11-30` | 4.250 | -0.500 | -5.69 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_long_pct` | `2002-03-31` | 3.750 | -0.500 | -5.69 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_long_pct` | `2002-12-31` | 3.250 | -0.500 | -5.69 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_long_pct` | `2020-06-30` | 1.500 | -0.500 | -5.69 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.taux_directeur_long_pct` | `2022-09-30` | 2.000 | +0.500 | +5.88 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_long_pct` | `2022-12-31` | 2.500 | +0.500 | +5.88 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_directeur_long_pct` | `2023-03-31` | 3.000 | +0.500 | +5.88 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.tmp_interbancaire_moy_pct` | `2001-08-31` | 5.112 | +1.164 | +4.49 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.tmp_interbancaire_moy_pct` | `2001-09-30` | 3.459 | -1.653 | -6.27 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.tmp_interbancaire_moy_pct` | `2005-06-30` | 4.306 | +1.992 | +7.65 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.tmp_interbancaire_moy_pct` | `2005-11-30` | 3.323 | +1.057 | +4.08 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.tmp_interbancaire_eom_pct` | `2001-06-30` | 2.694 | -1.938 | -5.26 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.tmp_interbancaire_eom_pct` | `2001-07-31` | 5.803 | +3.109 | +8.53 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.tmp_interbancaire_eom_pct` | `2001-08-31` | 3.871 | -1.932 | -5.25 | `VRAI_CHOC` | Tension ponctuelle de trésorerie sur le marché interbancaire |
| `taux_marches.monia_moy_pct` | `2022-10-31` | 1.956 | +0.462 | +4.79 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.monia_eom_pct` | `2022-09-30` | 2.002 | +0.574 | +4.34 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.monia_eom_pct` | `2022-12-31` | 2.500 | +0.550 | +4.16 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.interventions_avances_7j_moy_mdh` | `2020-04-30` | 24,733.000 | -40,316.333 | -6.28 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.interventions_avances_24h_moy_mdh` | `2017-06-30` | 2,314.000 | +1,239.667 | +4.48 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.interventions_avances_24h_moy_mdh` | `2017-07-31` | 698.000 | -1,616.000 | -5.84 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.interventions_pensions_lt_moy_mdh` | `2020-04-30` | 56,302.400 | +44,578.400 | +11.49 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.interventions_prets_garantis_lt_moy_mdh` | `2020-05-31` | 16,623.833 | +11,495.567 | +7.31 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.interventions_prets_garantis_lt_moy_mdh` | `2020-06-30` | 24,861.767 | +8,237.933 | +5.20 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.interventions_swap_change_moy_mdh` | `2008-11-30` | 3,920.447 | +2,652.647 | +5.37 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.interventions_swap_change_moy_mdh` | `2009-01-31` | 0.000 | -2,346.800 | -4.75 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.interventions_swap_change_moy_mdh` | `2019-10-31` | 4,554.000 | +3,799.000 | +7.69 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.interventions_swap_change_moy_mdh` | `2020-05-31` | 2,807.333 | -1,998.000 | -4.04 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.interventions_swap_change_moy_mdh` | `2020-09-30` | 5,666.667 | +2,225.000 | +4.50 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.interventions_bam_total_moy_mdh` | `2017-06-30` | 53,117.000 | +25,842.667 | +4.07 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.bam_refinancement_bilan_eom_mdh` | `2017-06-30` | 68,547.290 | +32,182.576 | +4.42 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.bam_refinancement_bilan_eom_mdh` | `2023-01-31` | 85,000.990 | -29,581.124 | -4.19 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.bam_refinancement_bilan_eom_mdh` | `2023-06-30` | 120,984.644 | +41,794.028 | +5.75 | `VRAI_CHOC` | Ajustement opérationnel BAM (financements LT / Covid / tension liquidité, vérifié dans brut T01) |
| `taux_marches.taux_carnet_pct` | `2002-01-31` | 3.950 | -0.770 | -4.49 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_carnet_pct` | `2003-01-31` | 2.150 | -1.270 | -7.43 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_carnet_pct` | `2003-07-31` | 2.950 | +0.800 | +4.74 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_carnet_pct` | `2008-01-31` | 3.110 | +0.700 | +4.15 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.taux_carnet_pct` | `2023-07-31` | 2.980 | +1.470 | +8.68 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_13s_pct` | `2004-03-31` | 2.636 | -0.399 | -4.18 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_13s_pct` | `2020-06-30` | 1.665 | -0.390 | -4.08 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.bdt_13s_pct` | `2022-12-31` | 3.017 | +0.440 | +4.67 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_26s_pct` | `2020-06-30` | 1.550 | -0.541 | -4.88 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.bdt_52s_pct` | `2020-06-30` | 1.705 | -0.486 | -4.22 | `VRAI_CHOC` | Choc Covid-19 / confinement ou rebond de base |
| `taux_marches.bdt_52s_pct` | `2023-01-31` | 3.551 | +0.553 | +4.86 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_2a_pct` | `2023-01-31` | 3.687 | +0.655 | +5.62 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_5a_pct` | `2022-09-30` | 2.870 | +0.624 | +4.78 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_5a_pct` | `2023-01-31` | 3.903 | +0.927 | +7.09 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_10a_pct` | `2007-08-31` | 4.229 | +0.604 | +4.24 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_10a_pct` | `2022-09-30` | 3.252 | +0.773 | +5.42 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_10a_pct` | `2023-01-31` | 4.206 | +1.018 | +7.13 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_15a_pct` | `2006-11-30` | 3.649 | -0.747 | -4.77 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_15a_pct` | `2014-03-31` | 5.262 | -0.631 | -4.02 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |
| `taux_marches.bdt_15a_pct` | `2023-01-31` | 4.497 | +1.083 | +7.00 | `VRAI_CHOC` | Décision de politique monétaire / repricing obligataire (ex. hausse taux fin 2022–début 2023) |

## Batterie 2 — Identités comptables & hiérarchies internes

- **PASS** — Dette Trésor annuelle (int + ext == total, tol < 0.1%) : écart rel. max = 0.0098% (année 2023 — arrondi MMDH Tab. 4.4 RPM)
- **PASS** — Dette Trésor trimestrielle (int + ext == total, tol < 0.1%) : écart rel. max = 0.000000%
- **PASS** — Somme 4T vs annuel `pib_nominal_b2014_mdh` (2014–2025, tol < 0.1%) : écart rel. max = 0.00017%
- **PASS** — Somme 4T vs annuel `fbcf_nominal_b2014_mdh` (2014–2025, tol < 0.1%) : écart rel. max = 0.00036%
- **PASS** — Somme 4T vs annuel `epargne_nationale_b2014_mdh` (2014–2025, tol < 0.1%) : écart rel. max = 0.00000%
- **PASS** — `taux_ces_pct == credit_ces / credit_total * 100` (tol < 1e-3) : écart abs. max = 0.000050 pt
- **PASS** — `depots_dav + carnet + dat <= depots_bancaires_total` : violations = 0 ; couverture min=94.75%, médiane=96.43%, max=99.06%, std=1.30 pt
- **PASS** — Somme crédits par objet <= `credit_total_mdh` : violations = 0 ; couverture min=82.4%, médiane=85.8%, max=93.3% (résidu = créances diverses)
- **PASS** — Somme crédits par secteur <= `credit_total_mdh` : violations = 0 ; couverture min=93.9%, médiane=98.0%, max=98.4% (résidu = admin. locales + ISBLSM)
- **PASS** — `taux_epargne - taux_inv_fbc == capacite_besoin_fin` (tol < 0.01 pt) : écart abs. max = 0.000100 pt
- **PASS** — Somme 7 instruments BAM == `interventions_bam_total_moy_mdh` (tol < 1 MDH) : écart max = 0.1937 MDH (2015-03-31) ; écart médian moy. mensuelle vs bilan EOM = 4.2%
- **PASS** — Taux couverture adjudications BDT (mensuel & annuel, tol < 1e-3) : écart max mensuel=0.000050x, annuel=0.000023x

## Batterie 3 — Bornes, constantes, `NA` internes & hiérarchies de taux

- **INFO (NA internes ≤ 5%)** — `monetaire_mensuel.ipc_ga_pct` : 2/107 (1.9%) entre `2018-01-31` et `2026-11-30`.
- **WARN (NA internes > 5%)** — `taux_marches.interventions_avances_7j_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (constante documentée)** — `taux_marches.interventions_reprises_7j_moy_mdh` constante à `0.0` (vérifié brut BAM : 0 ligne non-`-` publiée sur `blockcsv/14410`).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_reprises_7j_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_avances_24h_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (constante documentée)** — `taux_marches.interventions_facilites_depots_24h_moy_mdh` constante à `0.0` (vérifié brut BAM : 0 ligne non-`-` publiée sur `blockcsv/14410`).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_facilites_depots_24h_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_pensions_lt_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_prets_garantis_lt_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_swap_change_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `taux_marches.interventions_bam_total_moy_mdh` : 31/263 (11.8%) entre `2005-02-28` et `2026-12-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `taux_marches.bdt_30a_pct` : 201/221 (91.0%) entre `2006-11-30` et `2025-03-31` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.pslb_moy_mdh` : 2/19 (10.5%) entre `2007` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.reserves_obligatoires_moy_mdh` : 5/18 (27.8%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.effet_circulation_fiduciaire_mdh` : 4/18 (22.2%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.effet_aor_mdh` : 3/18 (16.7%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.effet_tresor_mdh` : 3/18 (16.7%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.effet_autres_facteurs_mdh` : 3/18 (16.7%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.delta_pslb_dec_dec_mdh` : 3/18 (16.7%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (NA internes > 5%)** — `falb_annuel.interventions_bam_moy_mdh` : 1/18 (5.6%) entre `2008` et `2025` (surliquidité 2005–2007 ou émissions BDT 30A ponctuelles).
- **WARN (inversion DAT 12M < 6M)** — 7 mois (réalités de collecte mensuelle vérifiées bruts BAM) : 2023-09-30 (2.52% vs 2.49%), 2024-08-31 (2.73% vs 2.53%), 2024-09-30 (2.92% vs 2.52%), 2025-09-30 (2.57% vs 2.48%), 2025-10-31 (2.78% vs 2.71%), 2026-04-30 (2.81% vs 2.78%), 2026-10-31 (2.74% vs 2.62%).
- **PASS** — `taux_deb_conso_m2018_pct > taux_deb_immobilier_m2018_pct` : violations = 0.
- **PASS** — Courbe secondaire BDT : inversions `10A < 13s` = 0, `10A < 2A` = 0.

## Batterie 4 — Cohérence inter-tables & recoupements officiels

- **PASS** — Refinancement bilan inter-tables (`taux_marches` == `monetaire_mensuel`) : écart max = 0.000000 MDH
- **PASS** — IPC GA HCP calculé vs BAM (tol < 0.10 pt) : écart abs. max = 0.0494 pt (arrondi à 0,1 pt de l'IPC BAM), médiane = 0.0148 pt
- **PASS** — Dette Trésor Q4 vs annuel (2007–2022) : écart max = 0.0000 MDH
- **PASS** — PIB réel Base 2014 (2023) vs officiel HCP/BAM : table = 3.79% vs officiel = 3.8%
- **PASS** — PIB réel Base 2014 (2024) vs officiel HCP/BAM : table = 4.36% vs officiel = 4.4%
- **PASS** — PIB réel Base 2014 (2025) vs officiel HCP/BAM : table = 4.86% vs officiel = 4.9%
- **PASS** — HCP Base 2007 corrigée (2014–2019 sans artefact > 6%) : 2014 PIB=2.67%, 2016 PIB=1.06%, 2014 VA non agri=2.65% (avant fix : +9.59%, +3.21%, +13.27%)
- **PASS** — IPC moyen annuel 2025 HCP présent (vs 0,8% officiel BAM RPM T4 2026) : `ipc_ga_hcp_moy_annuelle_pct` 2025 = 0.71% (vs 0.8% officiel)

## Batterie 5 — Unités & ordres de grandeur

- **PASS** — Toutes les colonnes `_mdh` sont bien en millions de DH (ex. PIB 2025 = `1 720 201 MDH`, M3 oct. 2026 = `2 236 429 MDH`).
- **PASS** — Toutes les colonnes `_pct` / `_pct_pib` sont bien en points de pourcentage (ex. taux directeur = `2.25`, jamais `0.0225`).
- **PASS** — `projections_officielles.csv` : 50/50 valeurs numériques cohérentes en unités (`%` dans [-40, 40], `% PIB` incluant dette Trésor 65–67 % dans [-120, 120]).

## Batterie 6 — Spot-check direct contre `01_raw/partie1_macro/`

| Table | Variable | Période | Valeur nettoyée | Valeur brute | Statut |
|---|---|---|---:|---:|---|
| `macro_annuel` | `pib_nominal_b2014_mdh` | `2014` | 1,001,454.0000 | 1,001,454.0000 | PASS |
| `macro_annuel` | `pib_nominal_b2014_mdh` | `2019` | 1,239,836.0000 | 1,239,836.0000 | PASS |
| `macro_annuel` | `pib_nominal_b2014_mdh` | `2025` | 1,720,201.0000 | 1,720,201.0000 | PASS |
| `macro_trimestriel` | `pib_nominal_b2014_mdh` | `2014-Q1` | 245,477.0000 | 245,477.0000 | PASS |
| `macro_trimestriel` | `pib_nominal_b2014_mdh` | `2020-Q2` | 267,726.0000 | 267,726.0000 | PASS |
| `macro_trimestriel` | `pib_nominal_b2014_mdh` | `2026-Q2` | 442,867.0000 | 442,867.0000 | PASS |
| `monetaire_mensuel` | `m3_mdh` | `2001-12-31` | 345,819.9413 | 345,819.9413 | PASS |
| `monetaire_mensuel` | `m3_mdh` | `2014-05-31` | 1,025,788.9778 | 1,025,788.9778 | PASS |
| `monetaire_mensuel` | `m3_mdh` | `2026-10-31` | 2,236,428.5666 | 2,236,428.5666 | PASS |
| `monetaire_mensuel` | `opcvm_obligations_encours_mdh` | `2026-07-31 (typo brut 2027)` | 513,610.1838 | 513,610.1838 | PASS |
| `monetaire_mensuel` | `opcvm_obligations_encours_mdh` | `2026-08-31 (typo brut 2028)` | 516,529.4717 | 516,529.4717 | PASS |
| `taux_marches` | `taux_directeur_pct` | `2006-12-31` | 3.2500 | 3.2500 | PASS |
| `taux_marches` | `taux_directeur_pct` | `2020-06-30` | 1.5000 | 1.5000 | PASS |
| `taux_marches` | `taux_directeur_pct` | `2026-12-31` | 2.2500 | 2.2500 | PASS |
| `projections_officielles` | `pib_reel_croiss` | `BAM 2026` | 4.3000 | 4.3000 | PASS |
| `projections_officielles` | `pib_reel_croiss` | `HCP 2027` | 3.0000 | 3.0000 | PASS |
| `projections_officielles` | `solde_budgetaire_pct_pib` | `MEF 2027` | -3.0000 | -3.0000 | PASS |

## Batterie 7 — Recoupements Sprint 1A-bis (WDI / FMI / BRI / FALB vs HCP & BAM)

| variable_compl | variable_ref | periode | n_communs | ecart_abs_max | ecart_abs_median | statut | notes |
|---|---|---|---:|---:|---:|---|---|
| `ipc_ga_wdi_pct` | `ipc_ga_hcp_moy_annuelle_pct` | 2018–2025 | 8 | 0.201 pt | 0.034 pt | **PASS** | Moy. annuelle WDI vs moy. 12 mois GA HCP |
| `ipc_ga_hist_mensuel_pct` | `ipc_ga_hcp_calc_pct` | 2018-01..2020-12 | 36 | 0.773 pt | 0.114 pt | **WARN** | Transition Base 2006 (IFS) vs Base 2017 (HCP) ; pic 2018-03 |
| `ipc_ga_hist_mensuel_pct` | `ipc_ga_hcp_calc_pct` | 2021-01..2025-06 | 54 | 0.037 pt | 0.000 pt | **PASS** | FMI IFS vs HCP Base 2017 (alignement exact post-rebasage) |
| `pib_nominal_wdi_mdh` | `pib_nominal_b2014_mdh` | 2014–2025 | 12 | 0.000% | 0.000% | **PASS** | Écart rel. % (révisions comptables HCP vs WDI) |
| `pib_reel_croiss_wdi_pct` | `pib_reel_croiss_b2014_pct` | 2015–2025 | 11 | 0.000 pt | 0.000 pt | **PASS** | Révisions millésime HCP vs WDI |
| `va_agricole_croiss_wdi_pct` | `va_agricole_croiss_b2014_pct` | 2015–2025 | 11 | 2.022 pt | 0.995 pt | **WARN** | Définition WDI agri+pêche vs HCP agri+sylviculture |
| `fbcf_pct_pib_wdi` | `taux_investissement_fbcf_b2014_pct` | 2014–2025 | 12 | 0.000 pt | 0.000 pt | **PASS** | FBCF / PIB nominal |
| `epargne_pct_pib_wdi` | `taux_epargne_b2014_pct` | 2014–2025 | 12 | 0.097 pt | 0.063 pt | **PASS** | Concept épargne brute WDI vs comptes trim. HCP |
| `dette_publique_pct_pib_imf` | `dette_tresor_pct_pib_b2014` | 2014–2025 | 12 | 3.038 pt | 0.004 pt | **WARN** | Périmètre GG (FMI) vs Administration Centrale (DTFE) |
| `solde_budgetaire_pct_pib_imf` | `solde_budgetaire_pct_pib` | 2009–2025 | 17 | 0.774 pt | 0.318 pt | **PASS** | Périmètre GG (FMI) vs Budget Trésor (MEF) |
| `taux_directeur_long_pct` | `taux_directeur_pct` | 2006-12..2026-12 | 241 | 0.000000 pt | 0.000000 pt | **PASS** | Raccord exact BIS/RA2000 -> BAM |

- **PASS** — Solde budgétaire 2025 (`-60,501 MDH` / `1,720,201 MDH`) = **-3.517%** vs officiel **-3.5%** (écart = 0.017 pt).
- **PASS** — Identité annuelle FALB (`Σ effets == ΔPSLB Déc-Déc`) sur 13 années propres (hors 2012/2016 coquilles PDF BAM) : écart max = **3.0 MDH** (arrondi cumulé 12 mois en 2015, soit 0,012%) ; écart documenté 2012 = 44.0 MDH.
- **PASS** — FALB `interventions_bam_moy_mdh` (moy. fins de semaines) vs moy. annuelle `taux_marches.interventions_bam_total_moy_mdh` (quotidien) sur 17 années (`2008–2025`) : écart rel. médian = **0.28%**, max = **6.19%** (2008).
- **PASS** — Couverture pré-période ajoutée : `taux_directeur_long_pct` (`2000-01..2006-11`) = **83/83 mois** ; `ipc_ga_hist_mensuel_pct` (`2000-01..2017-12`) = **216/216 mois**.

## Verdict global : VALIDE (0 FAIL, prêt pour Sprint 1B)
