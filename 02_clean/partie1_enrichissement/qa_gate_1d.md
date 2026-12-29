# QA Gate — Sprint 1D-1 (Enrichissement Partie 1)

- **Date d'exécution** : 2026-12-29 15:48 UTC
- **Statut global** : **`GREEN`** (`PASS=19` | `SOFT_WARN=1` | `HARD_FAIL=0`)
- **Périmètre** : 8 tables propres + `sources_manifest_1d.csv` dans `02_clean/partie1_enrichissement/`.
- **Isolation** : `02_clean/partie1_macro/` et `04_outputs/partie1_macro/` lus strictement en lecture seule.

## 1. Tableau récapitulatif des contrôles

| ID | Module | Statut | Contrôle | Détail |
|---|---|---|---|---|
| `G01` | `global` | **`PASS`** | Présence des 8 CSV + manifeste | 9/9 fichiers présents en UTF-8. |
| `G02` | `global` | **`PASS`** | Unicité clés primaires | 0 doublon sur les 9 tables. |
| `G03` | `global` | **`PASS`** | Intégrité référentielle source_id | 100% des source_id référencés (19 sources). |
| `M1_B` | `01_ces` | **`PASS`** | Bornes taux CES/couverture [0, 100] | 12 années (2014–2025), tous taux valides. |
| `M1_I` | `01_ces` | **`PASS`** | Cohérence interne provisions/encours vs taux couverture DSB | n=8 ; écart max=0.55 pt (arrondis entiers % publiés par BAM DSB). |
| `M1_X` | `01_ces` | **`PASS`** | Cross-check M1 DSB vs monetaire_mensuel (taux CES déc.) | n=9 (2017–2025) ; écart méd=0.04 pt, max=0.22 pt (2017–2025 base sociale DSB vs stat. monétaires). |
| `M2_S` | `02_secteurs` | **`PASS`** | Somme des parts sectorielles = 100 % ± 0,5 pt | 80 trimestres ; écart max à 100% = 0.00020 pt ; encours négatifs = 0. |
| `M2_X` | `02_secteurs` | **`PASS`** | Cross-check M2 T15 Total vs monetaire_mensuel (credit_total_mdh) | n=80 trimestres ; écart rel. méd=0.000%, max=0.000%. |
| `M3_B` | `03_participative` | **`PASS`** | Bornes encours >= 0 et part mourabaha immo in [0, 50%] | 97 mois (2018-10-31–2026-10-31) ; part max=11.50% ; violations=0. |
| `M3_X` | `03_participative` | **`PASS`** | Cross-check M3 part_mourabaha_immo vs credit_immobilier_mdh (1A) | n=97 mois ; écart formule max=0.00005 pt (T12 r08 inclut déjà participatif habitat). |
| `M4_S` | `04_detenteurs_bdt` | **`PASS`** | Somme parts détenteurs = 100 % ± 0,5 pt (2 périmètres séparés) | 17 couples (périmètre, année) ; écart max à 100% = 0.0100 pt ; encours négatifs = 0. |
| `M4_X` | `04_detenteurs_bdt` | **`PASS`** | Cross-check M4 BAM Banques vs banques_titres_ac_bdt_mdh (déc.) | n=12 années (2014–2025) ; écart rel. max=0.000% (incl./excl. créances assimilées). |
| `M4_P` | `04_detenteurs_bdt` | **`SOFT_WARN`** | Écart documenté de périmètre DTFE (BDT adj. nominal) vs BAM (dette int. marché) | Années 2021–2025 : part Banques écart max=6.12 pt (DTFE 2025=40,1% vs BAM=34,0%). Périmètres séparés, zéro mélange. |
| `M5_X` | `05_ext_change` | **`PASS`** | Cross-check M5 AOR vs monetaire_mensuel (annuel & mensuel) | Annuel n=16 err max=0.00026% ; Mensuel n=82 err max=0.00016%. |
| `M5_B` | `05_ext_change` | **`PASS`** | Bornes plausibles MAD/EUR [8,14], MAD/USD [6,13] & bande fluctuation | Violations FX=0 ; couverture mois∈[4.1, 7.1]. |
| `M6_F` | `06_climat` | **`PASS`** | Vérification règle objective flag_annee_secheresse (<50 MQx ou VA agri <-5%) | 19 années (2007–2025) ; 7 années sécheresse flaguées ; erreurs=0. |
| `M6_X` | `06_climat` | **`PASS`** | Cross-check M6 vs macro_annuel (VA non agri B2014 & IPC global HCP) | VA non agri n=11 err max=0.0005 pt ; IPC HCP n=8 err max=0.0004 pt. |
| `M7_R` | `07_benchmark` | **`PASS`** | Discipline annee_ref [2018, 2025] & bornes ratios [0, 250%] | 169 obs, 12 pays/zones, 5 indicateurs ; bad_yr=0, bad_val=0. |
| `M7_X` | `07_benchmark` | **`PASS`** | Cross-check M7 MAR 2025 cash/M3 & NPL (IMF FSIC) vs BAM 1A | cash/M3 err=0.0000 pt ; NPL IMF=8.05% vs BAM 2025-12=8.08% (écart=0.02 pt). |
| `M8_U` | `08_chantiers` | **`PASS`** | URLs officielles, horizons valides & enveloppes >= 0 | 12 programmes (9 enveloppes chiffrées, 3 NA) ; bad_url=[]. |

## 2. Inventaire transparent des valeurs manquantes (`NA`)

- **`01_ces_ventilation_couverture.csv`** (`12` lignes) : `taux_ces_global_pct`=3, `taux_couverture_provisions_global_pct`=4, `taux_couverture_entreprises_pct`=5, `taux_couverture_menages_pct`=8, `encours_ces_mdh`=3, `provisions_ces_mdh`=4
- **`02_credit_par_secteur.csv`** (`720` lignes) : `croiss_ga_pct`=36
- **`03_finance_participative.csv`** (`97` lignes) : 0 `NA`
- **`04_detenteurs_dette_interieure_bdt.csv`** (`85` lignes) : 0 `NA`
- **`05_aor_balance_ext_change.csv`** (`98` lignes) : `couverture_importations_mois`=82, `transferts_mre_mmdh`=10, `recettes_voyages_mmdh`=4, `ide_flux_net_mmdh`=83, `deficit_commercial_mmdh`=86, `compte_courant_pct_pib`=82, `taux_change_mad_eur_moy`=82, `taux_change_mad_usd_moy`=82
- **`06_canal_climatique_secheresse.csv`** (`123` lignes) : `croiss_pib_agricole_pct`=112, `croiss_pib_non_agricole_pct`=112, `production_cerealiere_mqx`=104, `ipc_global_pct`=11, `ipc_alimentaire_pct`=11, `ipc_sous_jacent_pct`=11, `importations_cereales_mmdh`=109, `facture_energetique_mmdh`=105, `flag_annee_secheresse`=104
- **`07_benchmark_international.csv`** (`169` lignes) : 0 `NA`
- **`08_calendrier_chantiers_2026_2030.csv`** (`12` lignes) : `enveloppe_totale_mmdh`=3

## 3. Notes méthodologiques & causes exactes des `NA`

- **`01_ces_ventilation_couverture.csv`** : sur base sociale `BAM DSB 2020–2025`, les indicateurs globaux (`Banques`) ne sont publiés qu'à partir de `2017` (encours/taux) et `2018` (provisions/couverture). Les taux `ENF` et `Ménages` couvrent `2014–2025` (périmètre `Établissements de crédit`), mais les taux de couverture `ENF` (`2014–2018`) et `Ménages` (`2014–2021`) ne figurent pas dans les éditions DSB téléchargées (`NA` assumés).
- **`03_finance_participative.csv`** : `BAM T12` ligne 8 confirme que `credit_immobilier_mdh` inclut déjà le *financement participatif à l'habitat* (`33,3 Md DH` en oct. 2026 vs `38,4 Md DH` total *financement participatif à l'immobilier* dans `T04`, écart lié aux marges constatées d'avance / périmètre). La formule retenue est `mourabaha_immobiliere_mdh / credit_immobilier_mdh * 100`.
- **`04_detenteurs_dette_interieure_bdt.csv`** : deux périmètres **strictement séparés** pour éviter tout mélange silencieux : `DTFE_BDT_adjudication` (`2021–2025`, parts officielles publiées dans les Rapports sur la Dette publique `PLF 2024–2027`, où BAM et non-résidents sont regroupés dans `Autres`) et `BAM_comptes_patrimoine` (`2014–2025`, titres AC directs dans `T03/T05/T25/T29/T30/T33` rapportés à la dette intérieure totale du Trésor, valorisation marché pour les OPCVM).
- **`05_aor_balance_ext_change.csv`** : les lignes mensuelles (`2020-01` à `2026-10`) ne portent que les séries natives mensuelles (`AOR`, `MRE`, `Voyages` jusqu'à `2026-06`, bande de fluctuation). Les agrégats annuels (`couverture_importations_mois`, `IDE`, `déficit commercial`, `compte courant`, `MAD/EUR`, `MAD/USD`) restent `NA` en fréquence mensuelle.
- **`06_canal_climatique_secheresse.csv`** : `croiss_pib_agricole_pct` et `croiss_pib_non_agricole_pct` suivent strictement la Base `2014` (`2015–2025`, `NA` sur `2007–2014` pour ne pas mêler Base 2007/2014). `ipc_alimentaire_pct` HCP (`i_i4166`) démarre en `2018-01` (`NA` sur `2007–2017`). `importations_cereales_mmdh` reflète les achats de *blé* publiés dans les `Tableau 1.6.2` des Rapports annuels BAM (`NA` pour `2009`, `2011–2014` non ventilés en tableau dans les extraits scannés). `facture_energetique_mmdh` est `NA` pour `2012` uniquement. Règle objective `flag_annee_secheresse = 1` si `production_cerealiere_mqx < 50` OU `croiss_pib_agricole_pct < -5 %`.
- **`07_benchmark_international.csv`** : `TUN` et `EGY` ne sont pas publiés dans `IMF.STA:FSIC` (réponse vide) et n'ont que `credit_prive_pct_pib` (`2025`, WDI) et `ratio_ltd_pct` (`2021`, GFDD `SI.04`) — `annee_ref` exacte estampillée, zéro extrapolation à `2025`. `EMU` n'existe pas comme agrégat dans `IMF.STA:FSIC` ; les 4 grandes économies (`FRA`, `DEU`, `ESP`, `ITA`) sont fournies comme proxies. `cash_pct_m3` est renseigné pour `MAR` (BAM `T06`) mais `NA` pour les pairs (`IMF MFS_DC` a renvoyé `HTTP 403` et `WDI FM.LBL.MONY.CN` est vide).
- **`08_calendrier_chantiers_2026_2030.csv`** : 3 programmes ont `enveloppe_totale_mmdh = NA` (`Grand Stade Hassan II`, `Nador West Med`, `Zones logistiques 750 ha`) faute de montant consolidé unique publié dans la Note de présentation `PLF 2027`.
