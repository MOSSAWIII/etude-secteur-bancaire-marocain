# Dictionnaire de Données — Étude du Secteur Bancaire Marocain

## 1. Conventions générales

- **Nommage des variables** : `snake_case`, sans accents ni espaces (ex. `pib_reel_var_pct`, `taux_directeur_pct`).
- **Suffixes d'unités recommandés** :
  - `_pct` : pourcentage (%)
  - `_pb` : points de base (pb)
  - `_mdh` : millions de dirhams (MDH)
  - `_mmdh` : milliards de dirhams (MMDH)
  - `_idx` : indice (base précisée dans la colonne `unite`)
  - `_x` : multiple (ex. P/B, P/E)
- **Dates** : format ISO 8601 (`YYYY` pour annuel, `YYYY-QX` pour trimestriel, `YYYY-MM` pour mensuel, `YYYY-MM-DD` pour journalier).
- **Valeurs manquantes** : codées explicitement `NA` dans les fichiers CSV et documentées dans `05_logs/`. Aucune interpolation silencieuse.
- **Périmètres** :
  - `macro` : agrégat macroéconomique ou monétaire national (Maroc)
  - `secteur` : agrégat sectoriel bancaire (BAM / marché)
  - `conso` : états financiers consolidés (normes IFRS le cas échéant)
  - `social` : états financiers sociaux (normes comptables bancaires locales / PCEC)

## 2. Conventions statistiques et comptables

- **Agrégation transversale des ratios** : utiliser systématiquement les ratios agrégés `somme(numérateur) / somme(dénominateur)` ou, à défaut, des médianes explicitement labellisées. Ne jamais calculer de moyenne arithmétique simple entre banques de tailles hétérogènes.
- **Traitement du panel des 10 banques** :
  - Les 7 banques cotées (**AWB, BCP, BOA, CIH, BMCI, CDM, CFG**) sont distinguées des 3 banques non cotées / publiques (**Saham Bank, CAM, ABB**) en Partie 4 (valorisation boursière vs valorisation implicite / stratégique comparative).
  - Les spécificités de modèle (**CFG Bank** : petite taille / hybride ; **ABB** : collecte/placement et statut public ; **CAM** : statut public / mandat agricole) doivent être documentées dans la colonne `notes_na` ou dans des colonnes indicatrices dédiées lorsque cela affecte la comparabilité d'un ratio.

---

## 3. Partie 1 — Macroéconomie, Politique Monétaire et Cycles de Crédit

### Règles d'usage & garde-fous pour les Sprints 1B / 1C

- **PIB long (`2000–2025`)** : `pib_nominal_wdi_mdh` et `pib_reel_croiss_wdi_pct` (rétropolés Base 2014 par la Banque Mondiale avec `0,000 %` / `0,000 pt` d'écart sur `2014–2025`) servent de série longue ; en revanche **`va_agricole_croiss_wdi_pct`** (inclut la pêche) est marquée **`PERIMETRE_DIFFERENT_NE_PAS_CHAINER`** vis-à-vis de la VA agricole HCP (`va_agricole_croiss_b2014_pct`).
- **Dette publique vs. Dette du Trésor** : **`dette_publique_pct_pib_imf`** (*General Government*, FMI WEO) est marquée **`CONTEXTE_2000_2006_UNIQUEMENT`** ; à partir de `2007`, la série de référence est `dette_tresor_*` (DTFE / BAM).
- **Colonnes archivées hors modèles** : marquer explicitement **`ARCHIVE_EXCLUE_MODELES`** les 3 colonnes `interventions_reprises_7j_moy_mdh`, `interventions_facilites_depots_24h_moy_mdh` (constantes à `0` dans le flux brut BAM `blockcsv/14410`) et `bdt_30a_pct` (20 observations ponctuelles).

| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |
|---|---|---|---|---|---|---|---|---|
| `pib_nominal_b2014_mdh` | PIB aux prix courants (Base 2014) | `macro_annuel.csv` | MDH | annuelle | `macro` | `HCP_I_I4272` | Valeur brute HCP Base 2014 | Voir `05_logs/audit_sprint1a.md` |
| `pib_reel_croiss_b2014_pct` | Croissance du PIB réel en volume chaîné (Base 2014) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I4271` | (V_t / V_{t-1} - 1) * 100 | Voir `05_logs/audit_sprint1a.md` |
| `va_agricole_croiss_b2014_pct` | Croissance VA agricole et sylviculture en volume (Base 2014) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I4271` | (V_t / V_{t-1} - 1) * 100 | Voir `05_logs/audit_sprint1a.md` |
| `va_non_agricole_croiss_b2014_pct` | Croissance VA non agricole (secondaire + tertiaire) en volume (Base 2014) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I4271` | (V_t / V_{t-1} - 1) * 100 | Voir `05_logs/audit_sprint1a.md` |
| `fbcf_nominal_b2014_mdh` | Formation brute de capital fixe aux prix courants (Base 2014) | `macro_annuel.csv` | MDH | annuelle | `macro` | `HCP_I_I4268` | Valeur brute HCP Base 2014 | Voir `05_logs/audit_sprint1a.md` |
| `taux_investissement_fbcf_b2014_pct` | Taux d'investissement FBCF (hors stocks, Base 2014) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `HCP_I_I4268` | FBCF / PIB * 100 | Voir `05_logs/audit_sprint1a.md` |
| `epargne_nationale_b2014_mdh` | Épargne nationale brute (Base 2014) | `macro_annuel.csv` | MDH | annuelle | `macro` | `HCP_I_I4277` | Somme des 4 trimestres complets | Voir `05_logs/audit_sprint1a.md` |
| `taux_epargne_b2014_pct` | Taux d'épargne nationale brute (Base 2014) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `HCP_I_I4277` | ENB / PIB * 100 | Voir `05_logs/audit_sprint1a.md` |
| `taux_investissement_fbc_b2014_pct` | Taux d'investissement brut FBC (avec stocks, Base 2014) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `HCP_I_I4275` | (FBCF + var stocks + objets valeur) / PIB * 100 | Voir `05_logs/audit_sprint1a.md` |
| `capacite_besoin_fin_b2014_pct_pib` | Capacité (+) ou besoin (-) de financement (Base 2014) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `HCP_I_I4277` | (ENB - FBC) / PIB * 100 | Voir `05_logs/audit_sprint1a.md` |
| `demande_interieure_b2014_mdh` | Demande intérieure aux prix courants (Base 2014) | `macro_annuel.csv` | MDH | annuelle | `macro` | `HCP_I_I4275` | CF ménages + CF APU + CF ISBL + FBC | Voir `05_logs/audit_sprint1a.md` |
| `demande_interieure_croiss_b2014_pct` | Croissance demande intérieure en volume chaîné (Base 2014) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I4276` | (V_t / V_{t-1} - 1) * 100 | Voir `05_logs/audit_sprint1a.md` |
| `pib_nominal_b2007_mdh` | PIB aux prix courants (Base 2007, non collé à B2014) | `macro_annuel.csv` | MDH | annuelle | `macro` | `HCP_I_I3211` | Série séparée Base 2007 | Voir `05_logs/audit_sprint1a.md` |
| `pib_reel_croiss_b2007_pct` | Croissance PIB réel (Base 2007, non collé à B2014) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I3161` | Série séparée ; ressaut 2014 documenté | Voir `05_logs/audit_sprint1a.md` |
| `va_agricole_croiss_b2007_pct` | Croissance VA agricole (Base 2007) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I3162` | Série séparée Base 2007 | Voir `05_logs/audit_sprint1a.md` |
| `va_non_agricole_croiss_b2007_pct` | Croissance VA non agricole (Base 2007) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I3162` | (VA tot - VA agri) YoY % | Voir `05_logs/audit_sprint1a.md` |
| `fbcf_nominal_b2007_mdh` | FBCF courante (Base 2007) | `macro_annuel.csv` | MDH | annuelle | `macro` | `HCP_I_I1448` | Série séparée Base 2007 | Voir `05_logs/audit_sprint1a.md` |
| `taux_investissement_b2007_pct` | Taux d'investissement FBCF (Base 2007) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `HCP_I_I1448` | FBCF / PIB B2007 * 100 | Voir `05_logs/audit_sprint1a.md` |
| `ipc_ga_moy_annuelle_pct` | Inflation IPC moyenne annuelle BAM (12 mois complets) | `macro_annuel.csv` | % | annuelle | `macro` | `BAM_INFLATION` | Moyenne simple des 12 mois BAM (NA en 2025) | Voir `05_logs/audit_sprint1a.md` |
| `ipc_ga_hcp_moy_annuelle_pct` | Inflation IPC moyenne annuelle HCP Base 2017 (12 mois complets) | `macro_annuel.csv` | % | annuelle | `macro` | `HCP_I_I4166` | Moyenne simple 12 mois HCP (2018–2025 complet) | Voir `05_logs/audit_sprint1a.md` |
| `inflation_sous_jacente_moy_annuelle_pct` | Inflation sous-jacente moyenne annuelle (12 mois complets) | `macro_annuel.csv` | % | annuelle | `macro` | `BAM_INFLATION` | Moyenne simple des 12 mois | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_totale_mdh` | Encours dette directe du Trésor (fin de période) | `macro_annuel.csv` | MDH | annuelle | `macro` | `MEF_DETTE / BAM_RPM_T4` | 2007-2022 xls DTFE ; 2023-2025 RPM Tab 4.4 | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_interieure_mdh` | Encours dette intérieure du Trésor | `macro_annuel.csv` | MDH | annuelle | `macro` | `MEF_DETTE / BAM_RPM_T4` | CT + MLT intérieur | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_exterieure_mdh` | Encours dette extérieure du Trésor | `macro_annuel.csv` | MDH | annuelle | `macro` | `MEF_DETTE / BAM_RPM_T4` | MLT extérieur | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_pct_pib_b2014` | Dette du Trésor / PIB nominal Base 2014 | `macro_annuel.csv` | % PIB | annuelle | `macro` | `MEF_DETTE / HCP_I_I4272` | dette_tresor_totale_mdh / pib_nominal_b2014_mdh * 100 | Voir `05_logs/audit_sprint1a.md` |
| `solde_budgetaire_mdh` | Solde budgétaire global du Trésor | `macro_annuel.csv` | MDH | annuelle | `macro` | `MEF_FINANCES_PUBLIQUES` | Négatif = déficit | Voir `05_logs/audit_sprint1a.md` |
| `solde_budgetaire_pct_pib` | Solde budgétaire global / PIB | `macro_annuel.csv` | % PIB | annuelle | `macro` | `MEF_FINANCES_PUBLIQUES` | 2009-2024 MEF xls ; 2025 RPM T4 / HCP BEE | Voir `05_logs/audit_sprint1a.md` |
| `ipc_ga_wdi_pct` | Inflation IPC moyenne annuelle (Banque Mondiale WDI) | `macro_annuel.csv` | % | annuelle | `macro` | `WDI_IPC_GA` | Série dédiée 2000-2025 (FP.CPI.TOTL.ZG) | Voir `05_logs/audit_sprint1a.md` |
| `pib_nominal_wdi_mdh` | PIB nominal en dirhams (Banque Mondiale WDI) | `macro_annuel.csv` | MDH | annuelle | `macro` | `WDI_PIB_NOMINAL` | NY.GDP.MKTP.CN / 1e6 (2000-2025) | Voir `05_logs/audit_sprint1a.md` |
| `pib_reel_croiss_wdi_pct` | Croissance du PIB réel (Banque Mondiale WDI) | `macro_annuel.csv` | % | annuelle | `macro` | `WDI_PIB_REEL` | NY.GDP.MKTP.KD.ZG (2000-2025) | Voir `05_logs/audit_sprint1a.md` |
| `va_agricole_croiss_wdi_pct` | Croissance VA agricole (Banque Mondiale WDI) | `macro_annuel.csv` | % | annuelle | `macro` | `WDI_VA_AGRI` | NV.AGR.TOTL.KD.ZG (2000-2025) | `PERIMETRE_DIFFERENT_NE_PAS_CHAINER` (inclut la pêche ; ne pas chaîner avec `va_agricole_croiss_b2014_pct`) |
| `fbcf_pct_pib_wdi` | FBCF en % du PIB (Banque Mondiale WDI) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `WDI_FBCF_PCT` | NE.GDI.FTOT.ZS (2000-2025) | Voir `05_logs/audit_sprint1a.md` |
| `epargne_pct_pib_wdi` | Épargne nationale brute en % du PIB (WDI) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `WDI_EPARGNE_PCT` | NY.GNS.ICTR.ZS (2000-2025) | Voir `05_logs/audit_sprint1a.md` |
| `dette_publique_pct_pib_imf` | Dette brute administrations publiques % PIB (FMI WEO) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `IMF_WEO_DEBT` | GGXWDG_NGDP (2000-2025 hors projections, périmètre GG) | `CONTEXTE_2000_2006_UNIQUEMENT` (GG FMI ; dès 2007 utiliser `dette_tresor_*` DTFE/BAM) |
| `solde_budgetaire_pct_pib_imf` | Solde budgétaire net administrations publiques % PIB (FMI WEO) | `macro_annuel.csv` | % PIB | annuelle | `macro` | `IMF_WEO_BAL` | GGXCNL_NGDP (2000-2025 hors projections, périmètre GG) | Voir `05_logs/audit_sprint1a.md` |
| `bdt_adj_propose_annuel_mdh` | Volume annuel soumissionné adjudications BDT | `macro_annuel.csv` | MDH | annuelle | `macro` | `BAM_BDT_ADJUDICATIONS` | Somme lundis 2024-2026 | Voir `05_logs/audit_sprint1a.md` |
| `bdt_adj_levees_brutes_annuel_mdh` | Volume annuel adjugé brut BDT | `macro_annuel.csv` | MDH | annuelle | `macro` | `BAM_BDT_ADJUDICATIONS` | Somme lundis 2024-2026 | Voir `05_logs/audit_sprint1a.md` |
| `bdt_adj_taux_couverture_annuel_x` | Taux de couverture annuel adjudications BDT | `macro_annuel.csv` | x | annuelle | `macro` | `BAM_BDT_ADJUDICATIONS` | somme(proposé) / somme(adjugé) | Voir `05_logs/audit_sprint1a.md` |
| `pib_nominal_b2014_mdh` | PIB aux prix courants (Base 2014) | `macro_trimestriel.csv` | MDH | trimestrielle | `macro` | `HCP_I_I4272` | Valeur brute HCP Base 2014 | Voir `05_logs/audit_sprint1a.md` |
| `fbcf_nominal_b2014_mdh` | Formation brute de capital fixe aux prix courants (Base 2014) | `macro_trimestriel.csv` | MDH | trimestrielle | `macro` | `HCP_I_I4268` | Valeur brute HCP Base 2014 | Voir `05_logs/audit_sprint1a.md` |
| `pib_vol_chaine_cvs_b2014_mdh` | pib_vol_chaine_cvs_b2014_mdh | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `pib_reel_ga_b2014_pct` | pib_reel_ga_b2014_pct | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `demande_interieure_vol_cvs_b2014_mdh` | demande_interieure_vol_cvs_b2014_mdh | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `demande_interieure_ga_b2014_pct` | demande_interieure_ga_b2014_pct | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `fbc_vol_cvs_b2014_mdh` | fbc_vol_cvs_b2014_mdh | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `fbc_ga_b2014_pct` | fbc_ga_b2014_pct | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `va_agricole_vol_cvs_b2014_mdh` | va_agricole_vol_cvs_b2014_mdh | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `va_agricole_ga_b2014_pct` | va_agricole_ga_b2014_pct | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `va_non_agricole_vol_cvs_b2014_mdh` | va_non_agricole_vol_cvs_b2014_mdh | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `va_non_agricole_ga_b2014_pct` | va_non_agricole_ga_b2014_pct | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `rnbd_b2014_mdh` | rnbd_b2014_mdh | `macro_trimestriel.csv` | voir table | trimestrielle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `epargne_nationale_b2014_mdh` | Épargne nationale brute (Base 2014) | `macro_trimestriel.csv` | MDH | trimestrielle | `macro` | `HCP_I_I4277` | Somme des 4 trimestres complets | Voir `05_logs/audit_sprint1a.md` |
| `taux_epargne_b2014_pct` | Taux d'épargne nationale brute (Base 2014) | `macro_trimestriel.csv` | % PIB | trimestrielle | `macro` | `HCP_I_I4277` | ENB / PIB * 100 | Voir `05_logs/audit_sprint1a.md` |
| `capacite_besoin_fin_b2014_pct_pib` | Capacité (+) ou besoin (-) de financement (Base 2014) | `macro_trimestriel.csv` | % PIB | trimestrielle | `macro` | `HCP_I_I4277` | (ENB - FBC) / PIB * 100 | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_totale_mdh` | Encours dette directe du Trésor (fin de période) | `macro_trimestriel.csv` | MDH | trimestrielle | `macro` | `MEF_DETTE / BAM_RPM_T4` | 2007-2022 xls DTFE ; 2023-2025 RPM Tab 4.4 | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_interieure_mdh` | Encours dette intérieure du Trésor | `macro_trimestriel.csv` | MDH | trimestrielle | `macro` | `MEF_DETTE / BAM_RPM_T4` | CT + MLT intérieur | Voir `05_logs/audit_sprint1a.md` |
| `dette_tresor_exterieure_mdh` | Encours dette extérieure du Trésor | `macro_trimestriel.csv` | MDH | trimestrielle | `macro` | `MEF_DETTE / BAM_RPM_T4` | MLT extérieur | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_global_pre2018_pct` | Taux débiteur enquête BAM (taux_deb_global_pre2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_tresorerie_pre2018_pct` | Taux débiteur enquête BAM (taux_deb_tresorerie_pre2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_equipement_pre2018_pct` | Taux débiteur enquête BAM (taux_deb_equipement_pre2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_immobilier_pre2018_pct` | Taux débiteur enquête BAM (taux_deb_immobilier_pre2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_conso_pre2018_pct` | Taux débiteur enquête BAM (taux_deb_conso_pre2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_global_m2018_pct` | Taux débiteur enquête BAM (taux_deb_global_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_tresorerie_m2018_pct` | Taux débiteur enquête BAM (taux_deb_tresorerie_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_equipement_m2018_pct` | Taux débiteur enquête BAM (taux_deb_equipement_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_immobilier_m2018_pct` | Taux débiteur enquête BAM (taux_deb_immobilier_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_conso_m2018_pct` | Taux débiteur enquête BAM (taux_deb_conso_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_particuliers_m2018_pct` | Taux débiteur enquête BAM (taux_deb_particuliers_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_tpme_m2018_pct` | Taux débiteur enquête BAM (taux_deb_tpme_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_enf_m2018_pct` | Taux débiteur enquête BAM (taux_deb_enf_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `taux_deb_ge_m2018_pct` | Taux débiteur enquête BAM (taux_deb_ge_m2018_pct) | `macro_trimestriel.csv` | % | trimestrielle | `secteur` | `BAM_TDB_PDF / PRE2018` | Séparation stricte pré-2018 vs réforme 2018 | Voir `05_logs/audit_sprint1a.md` |
| `m3_mdh` | Agrégat monétaire M3 | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_06` | Fin de mois, depuis déc. 2001 | Voir `05_logs/audit_sprint1a.md` |
| `circulation_fiduciaire_mdh` | Circulation fiduciaire hors banques | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_06` | Fin de mois, depuis déc. 2001 | Voir `05_logs/audit_sprint1a.md` |
| `aor_mdh` | Avoirs officiels de réserve (AOR) | `monetaire_mensuel.csv` | MDH | mensuelle | `macro` | `BAM_MON_08` | Réforme méthodologique 30/11/2015 | Voir `05_logs/audit_sprint1a.md` |
| `aen_mdh` | Créances nettes des ID sur les non-résidents | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_08` | Contrepartie extérieure de M3 | Voir `05_logs/audit_sprint1a.md` |
| `cnac_mdh` | Créances nettes des ID sur l'Administration Centrale | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_08` | Contrepartie Trésor de M3 | Voir `05_logs/audit_sprint1a.md` |
| `creances_economie_mdh` | Créances des ID sur l'économie | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_08` | Contrepartie économie de M3 | Voir `05_logs/audit_sprint1a.md` |
| `banques_total_actif_mdh` | Total actif agrégé des banques | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_03` | Compte de patrimoine des banques | Voir `05_logs/audit_sprint1a.md` |
| `banques_titres_ac_bdt_mdh` | Portefeuille de bons du Trésor détenu par les banques | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_10` | Ligne Banques sous portefeuille BDT | Voir `05_logs/audit_sprint1a.md` |
| `banques_depots_bam_mdh` | Dépôts des banques auprès de BAM | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_03` | Réserves bancaires | Voir `05_logs/audit_sprint1a.md` |
| `bam_creances_banques_mdh` | Créances de BAM sur les banques (refinancement bilan) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_01` | Proxy bilanciel fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_total_mdh` | Crédit bancaire total | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_12` | Fin de mois, depuis déc. 2001 | Voir `05_logs/audit_sprint1a.md` |
| `credit_tresorerie_mdh` | Comptes débiteurs et crédits de trésorerie | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_12` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_equipement_mdh` | Crédits à l'équipement | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_12` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_immobilier_mdh` | Crédits immobiliers (habitat + promoteurs) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_12` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_conso_mdh` | Crédits à la consommation | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_12` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_ces_mdh` | Créances en souffrance (CES) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_12` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `taux_ces_pct` | Taux de créances en souffrance (NPL) | `monetaire_mensuel.csv` | % | mensuelle | `secteur` | `BAM_MON_12` | credit_ces_mdh / credit_total_mdh * 100 | Voir `05_logs/audit_sprint1a.md` |
| `credit_snf_publiques_mdh` | Crédit aux sociétés non financières publiques | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_13` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_snf_privees_mdh` | Crédit aux sociétés non financières privées | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_13` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `credit_menages_mdh` | Crédit aux ménages (Particuliers/MRE + Entrepreneurs ind.) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_13` | Hors ISBLSM | Voir `05_logs/audit_sprint1a.md` |
| `credit_asf_mdh` | Crédit aux autres sociétés financières | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_13` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `depots_dav_mdh` | Dépôts à vue auprès des banques (DAV) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_06` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `depots_carnet_mdh` | Comptes d'épargne / sur carnet auprès des banques | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_06` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `depots_dat_mdh` | Comptes à terme et bons de caisse auprès des banques (DAT) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_06` | Fin de mois | Voir `05_logs/audit_sprint1a.md` |
| `depots_bancaires_total_mdh` | Dépôts bancaires totaux (DAV + carnet + DAT + devises) | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_06` | Somme des 4 composantes | Voir `05_logs/audit_sprint1a.md` |
| `opcvm_monetaires_encours_mdh` | Actif total des OPCVM monétaires | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_05` | Depuis janv. 2005 | Voir `05_logs/audit_sprint1a.md` |
| `opcvm_obligations_encours_mdh` | Actif total des OPCVM obligations | `monetaire_mensuel.csv` | MDH | mensuelle | `secteur` | `BAM_MON_26` | Depuis déc. 2011 | Voir `05_logs/audit_sprint1a.md` |
| `ipc_indice_b2017` | IPC mensuel National Général (base 100 = 2017) | `monetaire_mensuel.csv` | indice | mensuelle | `macro` | `HCP_I_I4166` | Depuis janv. 2017 | Voir `05_logs/audit_sprint1a.md` |
| `ipc_ga_hcp_calc_pct` | Inflation IPC GA calculée depuis indice HCP Base 2017 | `monetaire_mensuel.csv` | % | mensuelle | `macro` | `HCP_I_I4166` | (I_t / I_{t-12} - 1) * 100 (complète en 2025) | Voir `05_logs/audit_sprint1a.md` |
| `ipc_ga_pct` | Inflation IPC en glissement annuel | `monetaire_mensuel.csv` | % | mensuelle | `macro` | `BAM_INFLATION` | Depuis janv. 2018 | Voir `05_logs/audit_sprint1a.md` |
| `inflation_sous_jacente_ga_pct` | Inflation sous-jacente en glissement annuel | `monetaire_mensuel.csv` | % | mensuelle | `macro` | `BAM_INFLATION` | Depuis janv. 2018 | Voir `05_logs/audit_sprint1a.md` |
| `ipc_ga_hist_mensuel_pct` | Inflation IPC mensuelle GA (FMI IFS, historique long) | `monetaire_mensuel.csv` | % | mensuelle | `macro` | `IMF_IFS_CPI_M` | M.MA.PCPI_IX pct_change(12)*100 (2000-01..2025-06) | Voir `05_logs/audit_sprint1a.md` |
| `taux_directeur_pct` | Taux directeur BAM (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_TAUX_DIRECTEUR` | Maintenu entre décisions officielles depuis déc. 2006 | Voir `05_logs/audit_sprint1a.md` |
| `reserve_obligatoire_pct` | Taux de réserve obligatoire (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_TAUX_DIRECTEUR` | Maintenu entre décisions officielles depuis déc. 2006 | Voir `05_logs/audit_sprint1a.md` |
| `taux_directeur_long_pct` | Taux directeur BAM long (2000-01 à 2026-12) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_RA_2000 / BIS_CBPOL / BAM` | 2000 RA2000 (5.00%) ; 2001-2006-11 BIS D.MA ; >=2006-12 exact BAM | Voir `05_logs/audit_sprint1a.md` |
| `tmp_interbancaire_moy_pct` | TMP interbancaire (moyenne mensuelle) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_TMP_MMI` | Moyenne observations quotidiennes | Voir `05_logs/audit_sprint1a.md` |
| `tmp_interbancaire_eom_pct` | TMP interbancaire (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_TMP_MMI` | Dernier jour ouvré publié | Voir `05_logs/audit_sprint1a.md` |
| `monia_moy_pct` | Indice MONIA (moyenne mensuelle) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_MONIA` | Créé en janv. 2020 | Voir `05_logs/audit_sprint1a.md` |
| `monia_eom_pct` | Indice MONIA (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_MONIA` | Dernier jour ouvré publié | Voir `05_logs/audit_sprint1a.md` |
| `interventions_avances_7j_moy_mdh` | Encours interventions BAM : avances_7j | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | Voir `05_logs/audit_sprint1a.md` |
| `interventions_reprises_7j_moy_mdh` | Encours interventions BAM : reprises_7j | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | `ARCHIVE_EXCLUE_MODELES` (constante à 0 dans `blockcsv/14410`) |
| `interventions_avances_24h_moy_mdh` | Encours interventions BAM : avances_24h | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | Voir `05_logs/audit_sprint1a.md` |
| `interventions_facilites_depots_24h_moy_mdh` | Encours interventions BAM : facilites_depots_24h | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | `ARCHIVE_EXCLUE_MODELES` (constante à 0 dans `blockcsv/14410`) |
| `interventions_pensions_lt_moy_mdh` | Encours interventions BAM : pensions_lt | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | Voir `05_logs/audit_sprint1a.md` |
| `interventions_prets_garantis_lt_moy_mdh` | Encours interventions BAM : prets_garantis_lt | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | Voir `05_logs/audit_sprint1a.md` |
| `interventions_swap_change_moy_mdh` | Encours interventions BAM : swap_change | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne mensuelle encours quotidiens | Voir `05_logs/audit_sprint1a.md` |
| `interventions_bam_total_moy_mdh` | Encours total des interventions BAM (moy. mensuelle) | `taux_marches.csv` | MDH | mensuelle | `secteur` | `BAM_ENCOURS_INTERV` | Moyenne des encours quotidiens actifs | Voir `05_logs/audit_sprint1a.md` |
| `bam_refinancement_bilan_eom_mdh` | bam_refinancement_bilan_eom_mdh | `taux_marches.csv` | voir table | mensuelle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `taux_dat_6m_pct` | Taux moyen pondéré des DAT à 6 mois | `taux_marches.csv` | % | mensuelle | `secteur` | `BAM_TAUX_DAT` | Depuis sept. 2013 | Voir `05_logs/audit_sprint1a.md` |
| `taux_dat_12m_pct` | Taux moyen pondéré des DAT à 12 mois | `taux_marches.csv` | % | mensuelle | `secteur` | `BAM_TAUX_DAT` | Depuis sept. 2013 | Voir `05_logs/audit_sprint1a.md` |
| `taux_carnet_pct` | Taux minimum des comptes sur carnet | `taux_marches.csv` | % | mensuelle | `secteur` | `BAM_TAUX_CARNET` | Semestriel (1983-2026) | Voir `05_logs/audit_sprint1a.md` |
| `bdt_curve_obs_date` | Date réelle d'observation de la courbe BDT fin de mois | `taux_marches.csv` | ISO date | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Dernier jour ouvré publié du mois | Voir `05_logs/audit_sprint1a.md` |
| `bdt_13s_pct` | Taux secondaire BDT maturité 13S (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_26s_pct` | Taux secondaire BDT maturité 26S (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_52s_pct` | Taux secondaire BDT maturité 52S (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_2a_pct` | Taux secondaire BDT maturité 2A (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_5a_pct` | Taux secondaire BDT maturité 5A (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_10a_pct` | Taux secondaire BDT maturité 10A (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_15a_pct` | Taux secondaire BDT maturité 15A (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | Voir `05_logs/audit_sprint1a.md` |
| `bdt_30a_pct` | Taux secondaire BDT maturité 30A (fin de mois) | `taux_marches.csv` | % | mensuelle | `macro` | `BAM_BDT_SECONDAIRE` | Interpolation linéaire sans extrapolation | `ARCHIVE_EXCLUE_MODELES` (20 observations ponctuelles uniquement) |
| `bdt_adj_propose_mdh` | bdt_adj_propose_mdh | `taux_marches.csv` | voir table | mensuelle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `bdt_adj_adjuge_mdh` | bdt_adj_adjuge_mdh | `taux_marches.csv` | voir table | mensuelle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `bdt_adj_taux_couverture_x` | bdt_adj_taux_couverture_x | `taux_marches.csv` | voir table | mensuelle | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `besoin_liquidite_moy_mdh` | Excédent (+) ou besoin (-) moyen annuel de liquidité bancaire | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | PSLB - Réserves obligatoires (négatif = déficit) | Voir `05_logs/audit_sprint1a.md` |
| `pslb_moy_mdh` | Position structurelle de liquidité des banques (moy. annuelle) | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | AOR + PNT_liq + Autres - CF | Voir `05_logs/audit_sprint1a.md` |
| `reserves_obligatoires_moy_mdh` | Réserves obligatoires moyennes annuelles | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | Moy. 12 mois Tab A7.3 ou prose officielle | Voir `05_logs/audit_sprint1a.md` |
| `effet_circulation_fiduciaire_mdh` | Effet liquidité annuel de la circulation fiduciaire (Déc N - Déc N-1) | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | -(CF_dec_N - CF_dec_N-1) ; <0 = ponction (NA en 2016) | Voir `05_logs/audit_sprint1a.md` |
| `effet_aor_mdh` | Effet liquidité annuel des avoirs extérieurs nets de BAM | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | AOR_dec_N - AOR_dec_N-1 ; >0 = injection | Voir `05_logs/audit_sprint1a.md` |
| `effet_tresor_mdh` | Effet liquidité annuel de la position nette du Trésor (signe unifié) | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | PNT_liq_dec_N - PNT_liq_dec_N-1 (PNT inversé dans RA 2024-2025) | Voir `05_logs/audit_sprint1a.md` |
| `effet_autres_facteurs_mdh` | Effet liquidité annuel des autres facteurs nets | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | Autres_dec_N - Autres_dec_N-1 ; >0 = injection | Voir `05_logs/audit_sprint1a.md` |
| `delta_pslb_dec_dec_mdh` | Variation annuelle de la PSLB (Déc N - Déc N-1) | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | effet_cf + effet_aor + effet_tresor + effet_autres | Voir `05_logs/audit_sprint1a.md` |
| `interventions_bam_moy_mdh` | Interventions totales de BAM (moy. annuelle) | `falb_annuel.csv` | MDH | annuelle | `secteur` | `BAM_RA_2008..2025` | Moy. 12 mois Tab A7.3 ou prose officielle | Voir `05_logs/audit_sprint1a.md` |
| `source_doc` | Rapport annuel BAM source | `falb_annuel.csv` | texte | annuelle | `secteur` | `BAM_RA_2008..2025` | Référence documentaire | Voir `05_logs/audit_sprint1a.md` |
| `page_source` | Page / tableau PDF source | `falb_annuel.csv` | texte | annuelle | `secteur` | `BAM_RA_2008..2025` | Référence exacte | Voir `05_logs/audit_sprint1a.md` |
| `notes` | Notes de contrôle, anomalies PDF et conventions | `falb_annuel.csv` | texte | annuelle | `secteur` | `BAM_RA_2008..2025` | Traçabilité | Voir `05_logs/audit_sprint1a.md` |
| `institution` | institution | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `document` | document | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `date_publication` | date_publication | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `url` | url | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `annee_projection` | annee_projection | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `indicateur` | indicateur | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `valeur` | valeur | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `unite` | unite | `projections_officielles.csv` | voir table | annuelle (long) | `macro` | `Sources Partie 1` | Valeur officielle brute ou agrégée | Voir `05_logs/audit_sprint1a.md` |
| `page_source` | Page / tableau PDF source | `projections_officielles.csv` | texte | annuelle (long) | `secteur` | `BAM_RA_2008..2025` | Référence exacte | Voir `05_logs/audit_sprint1a.md` |
| `notes` | Notes de contrôle, anomalies PDF et conventions | `projections_officielles.csv` | texte | annuelle (long) | `secteur` | `BAM_RA_2008..2025` | Traçabilité | Voir `05_logs/audit_sprint1a.md` |

---

## 4. Partie 2 — Cadre Réglementaire, Structure Concurrentielle et Mutations Stratégiques

| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |
|---|---|---|---|---|---|---|---|---|

---

## 5. Partie 3 — Performance Financière des 10 Banques

| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |
|---|---|---|---|---|---|---|---|---|

---

## 6. Partie 4 — Valorisation et Modélisation

| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |
|---|---|---|---|---|---|---|---|---|
