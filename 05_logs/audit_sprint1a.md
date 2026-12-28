# Audit Qualité & Couverture — Sprint 1A / 1A-FIX / 1A-bis (Partie 1 : Macroéconomie, Politique Monétaire & Marchés)

**Date d'audit** : 2026-12-28
**Périmètre** : 6 tables CSV nettoyées dans `02_clean/partie1_macro/` (`UTF-8`, séparateur `,`, valeurs manquantes `NA`).
**Sources** : Bank Al-Maghrib (`bkam.ma`, Rapports annuels 2000–2025), HCP (`data.gov.ma` & `hcp.ma`), MEF/DTFE (`finances.gov.ma`), Banque Mondiale WDI, FMI WEO/IFS & BRI (via DBnomics).

## 1. Contrôles de cohérence et d'intégrité

- `macro_annuel.csv` : 27 lignes, 40 colonnes, doublons sur `annee` = **0**
- `macro_trimestriel.csv` : 79 lignes, 35 colonnes, doublons sur `trimestre` = **0**
- `monetaire_mensuel.csv` : 324 lignes, 33 colonnes, doublons sur `date` = **0**
- `taux_marches.csv` : 324 lignes, 32 colonnes, doublons sur `date` = **0**
- `falb_annuel.csv` : 19 lignes, 14 colonnes, doublons sur `annee` = **0**
- `projections_officielles.csv` : 53 lignes, 10 colonnes (format long multi-institutions)
- **Crédit par objet vs Total (2026-10-31)** : les 5 objets majeurs + CES couvrent **85.5%** du total (1,323,611 MDH ; écart = créances diverses à caractère financier/affacturage).
- **Crédit par secteur vs Total (2026-10-31)** : SNF pub + SNF priv + Ménages + ASF couvrent **94.1%** du total (écart = administrations locales + ISBLSM).
- **PIB réel Base 2014 (2023)** : calculé depuis `i_i4271` = **3.79%** vs officiel HCP BEE 2027 / BAM RPM T4 2026 = **3.8%**.
- **PIB réel Base 2014 (2024)** : calculé depuis `i_i4271` = **4.36%** vs officiel HCP BEE 2027 / BAM RPM T4 2026 = **4.4%**.
- **PIB réel Base 2014 (2025)** : calculé depuis `i_i4271` = **4.86%** vs officiel HCP BEE 2027 / BAM RPM T4 2026 = **4.9%**.
- **PIB nominal 2025 (Base 2014)** : `i_i4272` = **1,720,201 MDH** vs Note HCP Comptes SI 2025 = **1 720 201 MDH**.
- **Plage taux courbe secondaire BDT** : min = **1.347%**, max = **5.944%** (attendu 0%–15%).
- **Taux débiteur global post-2018 (2026-Q3)** : extrait PDF = **4.57%** (vs RPM T4 2026 p.31 : **4,57%** pour T3-2026).

## 2. Tableau exhaustif de couverture par variable

| table | colonne | date_debut | date_fin | nb_obs | nb_na | source |
|---|---|---|---|---:|---:|---|
| `macro_annuel.csv` | `pib_nominal_b2014_mdh` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `pib_reel_croiss_b2014_pct` | 2015 | 2025 | 11 | 16 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `va_agricole_croiss_b2014_pct` | 2015 | 2025 | 11 | 16 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `va_non_agricole_croiss_b2014_pct` | 2015 | 2025 | 11 | 16 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `fbcf_nominal_b2014_mdh` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `taux_investissement_fbcf_b2014_pct` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `epargne_nationale_b2014_mdh` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `taux_epargne_b2014_pct` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `taux_investissement_fbc_b2014_pct` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `capacite_besoin_fin_b2014_pct_pib` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `demande_interieure_b2014_mdh` | 2014 | 2025 | 12 | 15 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `demande_interieure_croiss_b2014_pct` | 2015 | 2025 | 11 | 16 | HCP Base 2014 (data.gov.ma i_i4268/4271/4272/4275/4276/4277) |
| `macro_annuel.csv` | `pib_nominal_b2007_mdh` | 2007 | 2019 | 13 | 14 | HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211) |
| `macro_annuel.csv` | `pib_reel_croiss_b2007_pct` | 2008 | 2020 | 13 | 14 | HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211) |
| `macro_annuel.csv` | `va_agricole_croiss_b2007_pct` | 2008 | 2020 | 13 | 14 | HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211) |
| `macro_annuel.csv` | `va_non_agricole_croiss_b2007_pct` | 2008 | 2020 | 13 | 14 | HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211) |
| `macro_annuel.csv` | `fbcf_nominal_b2007_mdh` | 2007 | 2020 | 14 | 13 | HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211) |
| `macro_annuel.csv` | `taux_investissement_b2007_pct` | 2007 | 2019 | 13 | 14 | HCP Base 2007 (data.gov.ma i_i1448/3161/3162/3211) |
| `macro_annuel.csv` | `ipc_ga_moy_annuelle_pct` | 2018 | 2024 | 7 | 20 | BAM / HCP (moy. annuelle sur 12 mois complets) |
| `macro_annuel.csv` | `ipc_ga_hcp_moy_annuelle_pct` | 2018 | 2025 | 8 | 19 | BAM / HCP (moy. annuelle sur 12 mois complets) |
| `macro_annuel.csv` | `inflation_sous_jacente_moy_annuelle_pct` | 2018 | 2025 | 8 | 19 | BAM / HCP (moy. annuelle sur 12 mois complets) |
| `macro_annuel.csv` | `dette_tresor_totale_mdh` | 2007 | 2025 | 19 | 8 | MEF/DTFE (2007-2022 xls) + BAM RPM T4 2026 Tab 4.4 (2023-2025) |
| `macro_annuel.csv` | `dette_tresor_interieure_mdh` | 2007 | 2025 | 19 | 8 | MEF/DTFE (2007-2022 xls) + BAM RPM T4 2026 Tab 4.4 (2023-2025) |
| `macro_annuel.csv` | `dette_tresor_exterieure_mdh` | 2007 | 2025 | 19 | 8 | MEF/DTFE (2007-2022 xls) + BAM RPM T4 2026 Tab 4.4 (2023-2025) |
| `macro_annuel.csv` | `dette_tresor_pct_pib_b2014` | 2014 | 2025 | 12 | 15 | MEF/DTFE (2007-2022 xls) + BAM RPM T4 2026 Tab 4.4 (2023-2025) |
| `macro_annuel.csv` | `solde_budgetaire_mdh` | 2009 | 2025 | 17 | 10 | MEF (finances-publiques.xls 2009-2024) + RPM T4 2026/HCP BEE 2027 (2025) |
| `macro_annuel.csv` | `solde_budgetaire_pct_pib` | 2009 | 2025 | 17 | 10 | MEF (finances-publiques.xls 2009-2024) + RPM T4 2026/HCP BEE 2027 (2025) |
| `macro_annuel.csv` | `ipc_ga_wdi_pct` | 2000 | 2025 | 26 | 1 | Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi) |
| `macro_annuel.csv` | `pib_nominal_wdi_mdh` | 2000 | 2025 | 26 | 1 | Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi) |
| `macro_annuel.csv` | `pib_reel_croiss_wdi_pct` | 2000 | 2025 | 26 | 1 | Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi) |
| `macro_annuel.csv` | `va_agricole_croiss_wdi_pct` | 2000 | 2025 | 26 | 1 | Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi) |
| `macro_annuel.csv` | `fbcf_pct_pib_wdi` | 2000 | 2025 | 26 | 1 | Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi) |
| `macro_annuel.csv` | `epargne_pct_pib_wdi` | 2000 | 2025 | 26 | 1 | Banque Mondiale WDI API v2 (MAR, 2000-2025, complément dédié *_wdi) |
| `macro_annuel.csv` | `dette_publique_pct_pib_imf` | 2000 | 2025 | 26 | 1 | FMI WEO via DBnomics (MAR, GG % PIB, 2000-2025 hors proj. >2025) |
| `macro_annuel.csv` | `solde_budgetaire_pct_pib_imf` | 2000 | 2025 | 26 | 1 | FMI WEO via DBnomics (MAR, GG % PIB, 2000-2025 hors proj. >2025) |
| `macro_annuel.csv` | `bdt_adj_propose_annuel_mdh` | 2024 | 2026 | 3 | 24 | BAM (blockcsv adjudications BDT 2024-2026) |
| `macro_annuel.csv` | `bdt_adj_levees_brutes_annuel_mdh` | 2024 | 2026 | 3 | 24 | BAM (blockcsv adjudications BDT 2024-2026) |
| `macro_annuel.csv` | `bdt_adj_taux_couverture_annuel_x` | 2024 | 2026 | 3 | 24 | BAM (blockcsv adjudications BDT 2024-2026) |
| `macro_trimestriel.csv` | `pib_nominal_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `fbcf_nominal_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `pib_vol_chaine_cvs_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `pib_reel_ga_b2014_pct` | 2015-Q1 | 2026-Q2 | 46 | 33 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `demande_interieure_vol_cvs_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `demande_interieure_ga_b2014_pct` | 2015-Q1 | 2026-Q2 | 46 | 33 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `fbc_vol_cvs_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `fbc_ga_b2014_pct` | 2015-Q1 | 2026-Q2 | 46 | 33 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `va_agricole_vol_cvs_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `va_agricole_ga_b2014_pct` | 2015-Q1 | 2026-Q2 | 46 | 33 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `va_non_agricole_vol_cvs_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `va_non_agricole_ga_b2014_pct` | 2015-Q1 | 2026-Q2 | 46 | 33 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `rnbd_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `epargne_nationale_b2014_mdh` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `taux_epargne_b2014_pct` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `capacite_besoin_fin_b2014_pct_pib` | 2014-Q1 | 2026-Q2 | 50 | 29 | HCP Base 2014 trimestriel (i_i4275/4276/4277/4279) |
| `macro_trimestriel.csv` | `dette_tresor_totale_mdh` | 2007-Q1 | 2022-Q4 | 64 | 15 | MEF/DTFE (dette-tresor-trimestriel.xls) |
| `macro_trimestriel.csv` | `dette_tresor_interieure_mdh` | 2007-Q1 | 2022-Q4 | 64 | 15 | MEF/DTFE (dette-tresor-trimestriel.xls) |
| `macro_trimestriel.csv` | `dette_tresor_exterieure_mdh` | 2007-Q1 | 2022-Q4 | 64 | 15 | MEF/DTFE (dette-tresor-trimestriel.xls) |
| `macro_trimestriel.csv` | `taux_deb_global_pre2018_pct` | 2010-Q1 | 2017-Q4 | 32 | 47 | BAM (série taux débiteurs pré-réforme 2010-2017) |
| `macro_trimestriel.csv` | `taux_deb_tresorerie_pre2018_pct` | 2010-Q1 | 2017-Q4 | 32 | 47 | BAM (série taux débiteurs pré-réforme 2010-2017) |
| `macro_trimestriel.csv` | `taux_deb_equipement_pre2018_pct` | 2010-Q1 | 2017-Q4 | 32 | 47 | BAM (série taux débiteurs pré-réforme 2010-2017) |
| `macro_trimestriel.csv` | `taux_deb_immobilier_pre2018_pct` | 2010-Q1 | 2017-Q4 | 32 | 47 | BAM (série taux débiteurs pré-réforme 2010-2017) |
| `macro_trimestriel.csv` | `taux_deb_conso_pre2018_pct` | 2010-Q1 | 2017-Q4 | 32 | 47 | BAM (série taux débiteurs pré-réforme 2010-2017) |
| `macro_trimestriel.csv` | `taux_deb_global_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_tresorerie_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_equipement_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_immobilier_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_conso_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_particuliers_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_tpme_m2018_pct` | 2018-Q2 | 2026-Q3 | 34 | 45 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_enf_m2018_pct` | 2021-Q4 | 2026-Q3 | 20 | 59 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `macro_trimestriel.csv` | `taux_deb_ge_m2018_pct` | 2021-Q4 | 2026-Q3 | 20 | 59 | BAM (9 PDF enquête taux débiteurs T4-2018..T3-2026) |
| `monetaire_mensuel.csv` | `m3_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T06 (Agrégats de monnaie) |
| `monetaire_mensuel.csv` | `circulation_fiduciaire_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T06 (Agrégats de monnaie) |
| `monetaire_mensuel.csv` | `aor_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T08 (Contreparties de M3) |
| `monetaire_mensuel.csv` | `aen_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T08 (Contreparties de M3) |
| `monetaire_mensuel.csv` | `cnac_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T08 (Contreparties de M3) |
| `monetaire_mensuel.csv` | `creances_economie_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T08 (Contreparties de M3) |
| `monetaire_mensuel.csv` | `banques_total_actif_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T03 (Compte de patrimoine des banques) |
| `monetaire_mensuel.csv` | `banques_titres_ac_bdt_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T10 (Créances nettes sur l'AC — BDT banques) |
| `monetaire_mensuel.csv` | `banques_depots_bam_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T03 (Compte de patrimoine des banques) |
| `monetaire_mensuel.csv` | `bam_creances_banques_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T01 (Compte de patrimoine de BAM) |
| `monetaire_mensuel.csv` | `credit_total_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `credit_tresorerie_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `credit_equipement_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `credit_immobilier_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `credit_conso_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `credit_ces_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `taux_ces_pct` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T12 (Crédit bancaire par objet économique) |
| `monetaire_mensuel.csv` | `credit_snf_publiques_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T13 (Crédit bancaire par secteur institutionnel) |
| `monetaire_mensuel.csv` | `credit_snf_privees_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T13 (Crédit bancaire par secteur institutionnel) |
| `monetaire_mensuel.csv` | `credit_menages_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T13 (Crédit bancaire par secteur institutionnel) |
| `monetaire_mensuel.csv` | `credit_asf_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T13 (Crédit bancaire par secteur institutionnel) |
| `monetaire_mensuel.csv` | `depots_dav_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T06 (Agrégats de monnaie) |
| `monetaire_mensuel.csv` | `depots_carnet_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T06 (Agrégats de monnaie) |
| `monetaire_mensuel.csv` | `depots_dat_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T06 (Agrégats de monnaie) |
| `monetaire_mensuel.csv` | `depots_bancaires_total_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T06 (Agrégats de monnaie) |
| `monetaire_mensuel.csv` | `opcvm_monetaires_encours_mdh` | 2005-01-31 | 2026-10-31 | 262 | 62 | BAM T05 (OPCVM monétaires — actif total) |
| `monetaire_mensuel.csv` | `opcvm_obligations_encours_mdh` | 2011-12-31 | 2026-10-31 | 179 | 145 | BAM T26 (OPCVM obligations — actif total) |
| `monetaire_mensuel.csv` | `ipc_indice_b2017` | 2017-01-31 | 2026-08-31 | 116 | 208 | HCP IPC Base 100 2017 (data.gov.ma i_i4166) |
| `monetaire_mensuel.csv` | `ipc_ga_hcp_calc_pct` | 2018-01-31 | 2026-08-31 | 104 | 220 | HCP IPC Base 100 2017 (glissement annuel calculé depuis i_i4166) |
| `monetaire_mensuel.csv` | `ipc_ga_pct` | 2018-01-31 | 2026-11-30 | 105 | 219 | BAM (inflation et inflation sous-jacente) |
| `monetaire_mensuel.csv` | `inflation_sous_jacente_ga_pct` | 2018-01-31 | 2026-11-30 | 107 | 217 | BAM (inflation et inflation sous-jacente) |
| `monetaire_mensuel.csv` | `ipc_ga_hist_mensuel_pct` | 2000-01-31 | 2025-06-30 | 306 | 18 | FMI IFS via DBnomics (M.MA.PCPI_IX, GA calculé 2000-01..2025-06) |
| `taux_marches.csv` | `taux_directeur_pct` | 2006-12-31 | 2026-12-31 | 241 | 83 | BAM (Historique décisions politique monétaire) |
| `taux_marches.csv` | `reserve_obligatoire_pct` | 2006-12-31 | 2026-12-31 | 241 | 83 | BAM (Historique décisions politique monétaire) |
| `taux_marches.csv` | `taux_directeur_long_pct` | 2000-01-31 | 2026-12-31 | 324 | 0 | BAM RA 2000 (2000) + BIS WS_CBPOL D.MA (2001-2006-11) + BAM officiel (dès 2006-12) |
| `taux_marches.csv` | `tmp_interbancaire_moy_pct` | 2001-01-31 | 2026-12-31 | 312 | 12 | BAM (Marché monétaire interbancaire quotidien) |
| `taux_marches.csv` | `tmp_interbancaire_eom_pct` | 2001-01-31 | 2026-12-31 | 312 | 12 | BAM (Marché monétaire interbancaire quotidien) |
| `taux_marches.csv` | `monia_moy_pct` | 2020-01-31 | 2026-12-31 | 84 | 240 | BAM (Indice MONIA quotidien) |
| `taux_marches.csv` | `monia_eom_pct` | 2020-01-31 | 2026-12-31 | 84 | 240 | BAM (Indice MONIA quotidien) |
| `taux_marches.csv` | `interventions_avances_7j_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_reprises_7j_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_avances_24h_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_facilites_depots_24h_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_pensions_lt_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_prets_garantis_lt_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_swap_change_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `interventions_bam_total_moy_mdh` | 2005-02-28 | 2026-12-31 | 232 | 92 | BAM (Encours des interventions quotidien, moy. mensuelle) |
| `taux_marches.csv` | `bam_refinancement_bilan_eom_mdh` | 2001-12-31 | 2026-10-31 | 299 | 25 | BAM T01 (Créances BAM sur les banques, fin de mois) |
| `taux_marches.csv` | `taux_dat_6m_pct` | 2013-09-30 | 2026-11-30 | 159 | 165 | BAM (Taux moyens pondérés DAT 6M/12M) |
| `taux_marches.csv` | `taux_dat_12m_pct` | 2013-09-30 | 2026-11-30 | 159 | 165 | BAM (Taux moyens pondérés DAT 6M/12M) |
| `taux_marches.csv` | `taux_carnet_pct` | 2000-01-31 | 2026-12-31 | 324 | 0 | BAM (Taux des comptes sur carnet) |
| `taux_marches.csv` | `bdt_curve_obs_date` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_13s_pct` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_26s_pct` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_52s_pct` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_2a_pct` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_5a_pct` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_10a_pct` | 2004-02-29 | 2026-12-31 | 275 | 49 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_15a_pct` | 2004-03-31 | 2026-12-31 | 274 | 50 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_30a_pct` | 2006-11-30 | 2025-03-31 | 20 | 304 | BAM (Courbe secondaire BDT fin de mois, interp. linéaire sans extrapol.) |
| `taux_marches.csv` | `bdt_adj_propose_mdh` | 2024-01-31 | 2026-12-31 | 36 | 288 | BAM (Adjudications BDT hebdo, lundis 2024-2026) |
| `taux_marches.csv` | `bdt_adj_adjuge_mdh` | 2024-01-31 | 2026-12-31 | 36 | 288 | BAM (Adjudications BDT hebdo, lundis 2024-2026) |
| `taux_marches.csv` | `bdt_adj_taux_couverture_x` | 2024-01-31 | 2026-12-31 | 36 | 288 | BAM (Adjudications BDT hebdo, lundis 2024-2026) |
| `falb_annuel.csv` | `besoin_liquidite_moy_mdh` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `pslb_moy_mdh` | 2007 | 2025 | 17 | 2 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `reserves_obligatoires_moy_mdh` | 2007 | 2025 | 16 | 3 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `effet_circulation_fiduciaire_mdh` | 2007 | 2025 | 18 | 1 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `effet_aor_mdh` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `effet_tresor_mdh` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `effet_autres_facteurs_mdh` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `delta_pslb_dec_dec_mdh` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `interventions_bam_moy_mdh` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `source_doc` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `page_source` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `falb_annuel.csv` | `notes` | 2007 | 2025 | 19 | 0 | BAM Rapports annuels 2008-2025 (Tab A7.3 / XI-1 / A8.3 & prose Ch. 2.2/1.9) |
| `projections_officielles.csv` | `valeur (par institution/année)` | 2026 | 2028 | 50 | 3 | BAM RPM T4 2026 / HCP BEE 2027 / MEF PLF 2027 |

## 3. Ruptures méthodologiques et changements de base documentés

1. **Comptes nationaux HCP : Base 2007 vs Base 2014** — Aucune concaténation entre bases. Les séries Base 2014 (`_b2014`, 2014–2025 annuel / T1-2014–T2-2026 trimestriel) et Base 2007 (`_b2007`, 2007–2020 annuel) sont conservées dans des colonnes strictement séparées. **Correction Sprint 1A-FIX** : dans `i_i3161` et `i_i3162` (Base 2007), les niveaux basculent des prix constants 2007 (2007–2013) aux prix de l'année précédente non chaînés (2014–2020) ; la croissance 2014–2020 est donc calculée par `V_t / N_{t-1} - 1` (à partir de `i_i3211` et `i_i3142`), corrigeant les artefacts initiaux (`2014 : +2,67%` au lieu de `+9,59%`, `2016 : +1,06%` au lieu de `+3,21%`).
2. **Statistiques monétaires BAM harmonisées (décembre 2001)** — Toutes les séries BAM (Tableaux 1 à 26) démarrent en décembre 2001 (`NA` avant). L'archive `1985–nov. 2001` (`AgregatsDeMonnaie.xls`) est conservée en brut uniquement et non collée à la base actuelle.
3. **Dates de référence mensuelles BAM** — Les fichiers Excel BAM utilisent parfois des jours hétérogènes dans le même mois (`YYYY-MM-01`, `YYYY-MM-22`, `YYYY-MM-23`, `YYYY-MM-25`). Toutes les clés mensuelles sont normalisées en **fin de mois** (`YYYY-MM-DD`).
4. **Avoirs officiels de réserve (AOR) — réforme du 30 novembre 2015** — Note de bas de page officielle BAM T09 signalant une modification méthodologique du calcul des avoirs extérieurs à compter du 30 novembre 2015.
5. **OPCVM monétaires & obligations (BAM Tableaux 5 et 26)** — Séries disponibles respectivement depuis **janvier 2005** (T05) et **décembre 2011** (T26) ; `NA` avant. **Correction Sprint 1A-FIX** : les fautes de frappe d'en-tête Excel de BAM dans `T26` (et `T25`), à savoir `2027-07-31` et `2028-08-28` entre `2026-06` et `2026-09`, sont corrigées séquentiellement en `2026-07-31` et `2026-08-31` lors du parsing (sans modifier `01_raw/`), donnant 179/179 mois continus.
6. **Enquête trimestrielle sur les taux débiteurs BAM (réforme 2018)** — Rupture méthodologique majeure documentée dans `bam_methodologie_taux_debiteurs_2018.pdf`. Les deux séries sont strictement séparées : `_pre2018` (`2010-Q1` à `2017-Q4`, fichier Excel historique) et `_m2018` (`2018-Q2` à `2026-Q3`, 34 trimestres consécutifs extraits des 9 PDF officiels annuels).
7. **Indice MONIA** — Créé officiellement en **janvier 2020** (`NA` avant).
8. **IPC Base 2017 & inflation BAM** — Série mensuelle HCP `i_i4166` (base 100 = 2017) couvrant **janvier 2017 à août 2026** (glissement annuel complet `ipc_ga_hcp_calc_pct` de janv. 2018 à août 2026, et moyenne annuelle complète `ipc_ga_hcp_moy_annuelle_pct` de **2018 à 2025**). L'inflation BAM (`bam_inflation_sous_jacente.xlsx`) démarre en **janvier 2018** ; les **2 cellules** `2025-05` et `2025-06` étant vides dans le brut BAM, `ipc_ga_moy_annuelle_pct` (BAM) reste `NA` en 2025 sans imputation.
9. **Courbe secondaire des BDT (BAM)** — Convention retenue : **fin de mois** (dernier jour ouvré publié du mois, avec repli maximal de 4 jours ouvrés en cas de jour férié). Les maturités constantes (`13s`, `26s`, `52s`, `2A`, `5A`, `10A`, `15A`, `30A`) sont obtenues par **interpolation linéaire** entre maturités résiduelles encadrantes `(date_echeance - date_valeur).days`, **sans aucune extrapolation hors bornes** (`NA` lorsque la maturité dépasse le bon le plus long ou précède le bon le plus court coté ce jour-là).
10. **Définition du taux d'investissement Base 2014** — Deux colonnes distinctes sont fournies dans `macro_annuel.csv` : `taux_investissement_fbcf_b2014_pct` (`FBCF / PIB`, strictement hors stocks) et `taux_investissement_fbc_b2014_pct` (`(FBCF + variation de stocks + objets de valeur) / PIB`, convention HCP BEE 2027).
11. **Projections d'inflation non comparables entre institutions** — BAM publie l'IPC et l'inflation sous-jacente ; HCP (BEE 2027) publie l'indice implicite du PIB (déflateur) ; MEF (REBCMT) publie le prix de consommation des ménages en comptabilité nationale. Chaque indicateur est libellé distinctement dans `projections_officielles.csv`.
12. **Interventions BAM & reprises de liquidité (`blockcsv/14410`)** — Vérification brute sur 7 881 jours (2005–2026) : les colonnes `Reprises de Liquidité à 7 jours` et `Facilités de dépôts à 24h` ne contiennent aucune valeur numérique non-`-` (`0.000` sur les mois actifs, `NA` sur les 31 mois de surliquidité 2005–2007 entièrement `-`).
13. **Compléments historiques internationaux Sprint 1A-bis (`*_wdi`, `*_imf`, `ipc_ga_hist_mensuel_pct`, `taux_directeur_long_pct`)** — Aucune colonne primaire BAM ou HCP Base 2014 n'est modifiée ou écrasée. Les séries WDI (`2000–2025`, `NY.GDP.MKTP.CN` converti en MDH) et FMI WEO (`2000–2025`, hors projections `2026–2030`, périmètre *General Government* vs Administration Centrale DTFE/MEF) sont stockées dans des colonnes dédiées. L'IPC mensuel FMI IFS (`M.MA.PCPI_IX`) couvre `2000-01` à `2025-06`. Le taux directeur long `taux_directeur_long_pct` raccorde `2000` (5,00%, RA 2000 p.79/173), `2001-01..2006-11` (BIS `WS_CBPOL D.MA`) et `2006-12..2026-12` (copie exacte BAM).
14. **Convention unifiée & normalisation dans `falb_annuel.csv` (`2007–2025`, 19 années complètes)** — Tous les effets annuels sont exprimés en impact sur la liquidité bancaire (`> 0` expansif, `< 0` restrictif), soit `effet_cf + effet_aor + effet_tresor + effet_autres == delta_pslb_dec_dec_mdh`. Couverture : **13 années en encours mensuels** (`2007–2010`, `2017–2025`) et **6 années en variations mensuelles** (`2011–2016`). **Conventions et anomalies sources BAM PDF identifiées et vérifiées** : (a) dans les `RA 2024` et `RA 2025` (Tab. A7.3), `PNT` est affiché avec le signe opposé à `2007–2023` (normalisé par `-PNT`, identité exacte à ≤ 1 MDH sur chaque mois) ; (b) dans les `RA 2011` (Tab. A8.3) et `RA 2013` (Tab. A7.3), `Billets et monnaies` est déjà affiché en signe d'impact liquidité (`+` expansif, `-` restrictif), contrairement à `2012/2014/2015/2016` ; (c) dans `RA 2016 p.272`, `Déc-15 (-66)` est dupliqué en `Janv-16`, décalant `Billets et Monnaies` d'une colonne et tronquant `Déc-16` (aucun effet annuel FALB CF cité en prose dans `RA 2016` ni `RA 2017` → laissé `NA`, sans imputation) ; (d) dans `RA 2018 p.263`, `Juil-18` imprime `-64 484` au lieu de `-63 784` (`PSLB - RO`) ; (e) dans `RA 2012 p.276`, écarts source de `+83 MDH` (Mai-12) et `-39 MDH` (Juin-12).

## 4. Séries manquantes, partielles ou bloquées (et pistes de complétion)

| Série / Source | Statut | Cause exacte | Piste de complétion |
|---|---|---|---|
| **Facteurs Autonomes de Liquidité Bancaire (FALB)** (`bkam.ma`) | `RESOLU_ANNUEL` | Pas de CSV mensuel sur `bkam.ma`, mais **série annuelle continue 2007–2025** extraite dans `falb_annuel.csv` (13 ans en niveaux + 6 ans en variations Tab A7.3/A8.3/XI-1/A9.3 ; `effet_cf` `NA` en 2016 uniquement pour coquille PDF BAM). | Série prête pour l'analyse structurelle Sprint 1B. |
| **Prévision chiffrée du besoin de liquidité 2026–2028** (BAM) | `NA` | Non publiée dans le texte/tableaux du RPM T4 2026 (seul le réalisé oct.–nov. 2026 de 136,2 MMDH figure p. 31). | À suivre dans les prochaines éditions du RPM / conférence de presse BAM. |
| **AMMC OPCVM hebdomadaire & indicateurs mensuels** (`ammc.ma`) | `BLOQUE_TEMP` | Timeout TCP récurrent (`ConnectTimeoutError` sur port 443) lors des 2 tentatives de téléchargement. | Non bloquant : les séries mensuelles officielles OPCVM monétaires (T05) et obligations (T26) sont complètes via BAM. |
| **Dette du Trésor trimestrielle DTFE post-2022T4** | `PARTIEL` | `dette-tresor-trimestriel.xls` arrête l'encours à `2022T4`. | Annuels 2023–2025 complétés (BAM RPM T4 2026 Tab. 4.4) + série longue FMI WEO `2000–2025` (`dette_publique_pct_pib_imf`). |
| **Solde budgétaire 2025 en MDH** (MEF) | `RESOLU` | `finances-publiques.xls` s'arrête à 2024 et `SCRT_Decembre-2025.pdf` a renvoyé 404. | Complété via **MEF REBCMT PLF 2027 p.24 Tab. 11** (`-60 501 MDH`, base SCRT DTFE, soit `-3,52%` du PIB 2025) + série longue FMI WEO `2000–2025`. |
| **Adjudications BDT pré-2024** (`bkam.ma`) | `PARTIEL` | L'endpoint `blockcsv/1776` requiert une date exacte de règlement (`date=DD/MM/YYYY`) ; collecte ciblée sur 2024–2026. | Étendre la boucle si l'historique long des taux de couverture adjudications est requis. |
| **Taux directeur & réserve obligatoire pré-déc. 2006** | `RESOLU_TD` | Le tableau HTML `bkam.ma` débute le `19/12/2006`. | `taux_directeur_long_pct` complété **2000-01..2006-11** (BAM RA 2000 + BIS `WS_CBPOL D.MA`). Réserve obligatoire pré-2006 non backfilée. |
| **Taux moyens pondérés DAT pré-sept. 2013** | `PARTIEL` | Le flux `blockcsv/643786` de BAM remonte jusqu'à septembre 2013 uniquement. | Consulter les archives BAM si historique 2000–2013 requis. |
| **IPC mensuel pré-2017** | `RESOLU_IFS` | Seul l'IPC HCP Base 2017 (`i_i4166`) est disponible sur `data.gov.ma` depuis janv. 2017. | Complété en colonne dédiée `ipc_ga_hist_mensuel_pct` (`2000-01..2025-06`) via **FMI IFS `M.MA.PCPI_IX`** (et annuel `ipc_ga_wdi_pct` `2000–2025`). |
| **Courbe secondaire BDT 2000–2002** | `NA` | Aucune publication retournée avant 2003 sur l'endpoint `blockcsv/2340` de BAM. | `NA` conservé conformément aux règles strictes. |
| **Comptes nationaux annuels 2000–2006** | `RESOLU_WDI` | Les fichiers HCP Base 2007 (`data.gov.ma`) débutent en 2007. | Complétés `2000–2025` en colonnes dédiées `*_wdi` (Banque Mondiale WDI, sans mélange avec HCP Base 2014). |

## 5. Règles d'usage & garde-fous pour les Sprints 1B / 1C

- **PIB long (`2000–2025`)** : `pib_nominal_wdi_mdh` et `pib_reel_croiss_wdi_pct` (rétropolés Base 2014 par la Banque Mondiale avec `0,000 %` / `0,000 pt` d'écart sur `2014–2025`) servent de série longue ; en revanche **`va_agricole_croiss_wdi_pct`** (inclut la pêche) est marquée **`PERIMETRE_DIFFERENT_NE_PAS_CHAINER`** vis-à-vis de la VA agricole HCP (`va_agricole_croiss_b2014_pct`).
- **Dette publique vs. Dette du Trésor** : **`dette_publique_pct_pib_imf`** (*General Government*, FMI WEO) est marquée **`CONTEXTE_2000_2006_UNIQUEMENT`** ; à partir de `2007`, la série de référence est `dette_tresor_*` (DTFE / BAM).
- **Colonnes archivées hors modèles** : marquer explicitement **`ARCHIVE_EXCLUE_MODELES`** les 3 colonnes `interventions_reprises_7j_moy_mdh`, `interventions_facilites_depots_24h_moy_mdh` (constantes à `0` dans le flux brut BAM `blockcsv/14410`) et `bdt_30a_pct` (20 observations ponctuelles).

## 6. Verdict Sprint 1A (clôturé — 1A / 1A-FIX / 1A-bis / 1A-FINAL)

La base de données propre de la Partie 1 (6 tables CSV, couverture `2000–2026` enrichie, FALB `2007–2025` complet, règles d'usage verrouillées) est constituée, traçable, auditée et prête pour le lancement du **Sprint 1B**.
