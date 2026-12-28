# Sanity Checks Mathématiques Croisés v2 — Sprint 1A (6 tables)

**Date** : 2026-12-28 | **Commit de référence** : `73df423`
**Script** : `03_scripts/partie1_macro/06_cross_table_sanity_checks.py` (v2 — lecture seule stricte)
**Gate** : **`GREEN`** | **PASS : 12** | **HARD_FAIL : 0** | **SOFT_WARN : 3** | **ECONOMIC_SIGNAL : 10** | Total : **25** contrôles

## Tableau synthétique des 25 contrôles

| ID | Famille | Test | Statut | Synthèse chiffrée |
|---|---|---|---|---|
| `T01` | F1 | Résidu contreparties M3 (APN) | **ECONOMIC_SIGNAL** | APN/M3 : min=-15.56%, méd=-12.08%, max=-6.27% ; 1 saut(s) |z|>4, 0 >10% M3 |
| `T02` | F1 | Pont CF (`monetaire` ↔ `falb`) | **PASS** | n=18 (hors 2016) ; écart abs : min=197 MDH, méd=1,422 MDH, max=10,983 MDH ; écart rel : min=2.2%, méd=8.3%, max=34.8% |
| `T03` | F1 | Pont AOR (`monetaire` ↔ `falb`) | **SOFT_WARN** | n=19 ; écart abs : min=140 MDH, méd=2,943 MDH, max=37,395 MDH ; écart rel : min=1.0%, méd=14.2%, max=199.1% |
| `T04` | F1 | Pont Refinancement (T01 ↔ FALB ↔ TM) | **PASS** | FALB vs TM méd=0.28% (max 6.19%) ; T01 vs FALB méd=1.78% |
| `T05` | F1 | Bornes bilancielles & BDT/CNAC | **ECONOMIC_SIGNAL** | violations crédit=0, dépôts=0 ; BDT/CNAC min=0.63x, méd=0.78x, max=1.00x (0 >1.5x, 1 |z|>4) |
| `T06` | F2 | Déflateur implicite du PIB (2001–2025) | **ECONOMIC_SIGNAL** | min=-0.60%, méd=0.94%, max=7.34% ; 1 hors [-1,+6] ; r(IPC WDI)=0.66, r(IPC HCP 18-25)=0.64 |
| `T07` | F2 | Stock-flux finances publiques (2009–2025) | **PASS** | SFA/PIB : min=-1.43%, méd=0.05%, max=1.53% ; 0 année(s) |SFA|>3% PIB |
| `T08` | F2 | Agrégation trimestriel → annuel (2015–2025) | **PASS** | PIB & VA non-agri < 0.50 pt, VA agri < 2.00 pt |
| `T09` | F2 | Ratios recalculés dette & solde (2014–2025) | **PASS** | dette max=0.0000 pt ; solde max=0.176 pt (millésime MEF 2024) |
| `T10` | F3 | Corridor monétaire (TMP/TD & MONIA/TMP) | **ECONOMIC_SIGNAL** | 53 mois |TMP−TD|>50pb (tous 2001–2007) ; 0 mois MONIA>TMP |
| `T11` | F3 | Monotonicité courbe BDT (13s→15A) | **ECONOMIC_SIGNAL** | n=274 mois ; 17 inversions locales >5pb sur 17 mois |
| `T12` | F3 | Hiérarchies de risque & marges bancaires | **ECONOMIC_SIGNAL** | 9/9 débiteurs/marges PASS ; 2 signaux dépôts (7 DAT12<6, 21 DAT6≤carnet) |
| `T13` | F4 | Continuité Réalisé 2025 ↔ Proj. 2026 | **ECONOMIC_SIGNAL** | n=15 ; 0 HARD_FAIL unité, 3 signaux |Δ|>5pt |
| `T14` | F5 | Signes, encours >= 0 & clés temporelles | **ECONOMIC_SIGNAL** | 0 HARD_FAIL, 1 signal (excédent budgétaire FMI 2008 +0.63%) |
| `T15` | F6 | Encadrement moy. pondérées taux débiteurs | **PASS** | 66 trimestres vérifiés (pre2018+m2018) ; 0 violation(s) |
| `T16` | F6 | Encadrement macro PIB vs [VA agri, VA non-agri] | **PASS** | n=57 obs ; dépassement max=0.135 pt (0 >1.5 pt) |
| `T17` | F6 | Inégalité structurelle M3 | **PASS** | n=299 mois ; violations=0 ; couverture min=78.85%, méd=84.19%, max=89.43% |
| `T18` | F6 | Identité interne FALB (PSLB − RO == Besoin) | **SOFT_WARN** | n=16 ans ; écart max=100.0 MDH (2013) ; 2 >5 MDH, 0 >100 MDH |
| `T19` | F6 | Cohérence d'échelle & position extérieure | **ECONOMIC_SIGNAL** | Vitesse∈[0.78,1.43], Créd/PIB∈[40.4%,83.3%], LTD∈[75.2%,107.7%], 1 saut(s) AEN−AOR |
| `T20` | F6 | Recalcul exact IPC HCP (`i_i4166`) | **PASS** | n=104 mois ; écart max=0.000050 pt ; violations=0 |
| `T21` | F6 | Encadrement sectoriel taux débiteurs | **SOFT_WARN** | Global∈[Part.,ENF] : 20 (0 v.) ; ENF≤TPME : 20 (0 v.) ; ENF_tot<GE_priv : 2 SOFT_WARN (périmètre EEP) |
| `T22` | F6 | Agrégation mensuelle → annuelle adj. BDT | **PASS** | 2024–2026 : écart max proposé=0.0000%, adjugé=0.0000%, couv=0.000023x |
| `T23` | F6 | Identités internes comptes nationaux | **PASS** | DI>PIB (0 v.), FBCF<DI (0 v.), RNBD>PIB (0 v.) ; épargne/PIB err max ann=0.00004 pt, trim=0.00005 pt |
| `T24` | F6 | Alignement BDT obs_date & moy vs EOM | **ECONOMIC_SIGNAL** | BDT n=275 (0 décalage mois, délai max=6j) ; TMP>0.5pt=15, MONIA>0.5pt=1 |
| `T25` | F6 | Cohérence interne projections_officielles | **PASS** | 6 couples (institution, année) vérifiés ; 0 violation(s) |

## 1. Identités monétaires & pont `monetaire_mensuel` ↔ `falb_annuel` ↔ `taux_marches`

### 1.1 [T01] Résidu des contreparties de M3 (`APN = M3 - (AEN + CNAC + CE)`) — **ECONOMIC_SIGNAL**
- Période : `2001-12-31`..`2026-10-31` (`n=299` mois)
- `APN` (MDH) : min=-347,989 MDH, méd=-125,302 MDH, max=-31,766 MDH | `APN / M3` : min=-15.56%, méd=-12.08%, max=-6.27%
- `|ΔAPN| / M3` : min=0.00%, méd=0.33%, max=3.19% (seuil > 10 % : **0** mois)

| Date | APN (MDH) | ΔAPN (MDH) | Z-score | |ΔAPN|/M3 (%) | Diagnostic |
|---|---:|---:|---:|---:|---|
| `2010-06-30` | -95,189 | -27,743 | -4.46 | 3.19% | Entrée d'Al Barid Bank (juin 2010) |

### 1.2 [T02] Pont Circulation fiduciaire (`T06` EOM hors caisses vs `FALB` moy. hebd.) — **PASS**
- Écart absolu : min=197 MDH, méd=1,422 MDH, max=10,983 MDH | Écart relatif : min=2.2%, méd=8.3%, max=34.8%

| Année | −ΔCF T06 (MDH) | Effet CF FALB (MDH) | Écart (MDH) | Écart rel. | Explication |
|---:|---:|---:|---:|---:|---|
| 2007 | -10,868 | -15,974 | +5,106 | 32.0% | EOM hors caisses vs moy. hebd. brute |
| 2008 | -8,046 | -11,478 | +3,432 | 29.9% | EOM hors caisses vs moy. hebd. brute |
| 2009 | -8,573 | -7,802 | -771 | 9.9% | EOM hors caisses vs moy. hebd. brute |
| 2010 | -7,996 | -8,802 | +806 | 9.2% | EOM hors caisses vs moy. hebd. brute |
| 2011 | -13,627 | -14,225 | +598 | 4.2% | EOM hors caisses vs moy. hebd. brute |
| 2012 | -5,353 | -6,240 | +887 | 14.2% | EOM hors caisses vs moy. hebd. brute |
| 2013 | -7,741 | -9,546 | +1,805 | 18.9% | EOM hors caisses vs moy. hebd. brute |
| 2014 | -8,029 | -7,832 | -197 | 2.5% | EOM hors caisses vs moy. hebd. brute |
| 2015 | -13,224 | -14,216 | +992 | 7.0% | EOM hors caisses vs moy. hebd. brute |
| 2016 | NA | NA | NA | NA | NA (coquille PDF BAM p.272) |
| 2017 | -15,595 | -14,536 | -1,059 | 7.3% | EOM hors caisses vs moy. hebd. brute |
| 2018 | -14,764 | -16,157 | +1,393 | 8.6% | EOM hors caisses vs moy. hebd. brute |
| 2019 | -16,625 | -18,076 | +1,451 | 8.0% | EOM hors caisses vs moy. hebd. brute |
| 2020 | -50,399 | -52,367 | +1,968 | 3.8% | EOM hors caisses vs moy. hebd. brute |
| 2021 | -19,486 | -19,919 | +433 | 2.2% | EOM hors caisses vs moy. hebd. brute |
| 2022 | -35,067 | -33,097 | -1,970 | 6.0% | EOM hors caisses vs moy. hebd. brute |
| 2023 | -38,651 | -40,105 | +1,454 | 3.6% | EOM hors caisses vs moy. hebd. brute |
| 2024 | -20,538 | -31,521 | +10,983 | 34.8% | EOM hors caisses vs moy. hebd. brute |
| 2025 | -76,614 | -68,714 | -7,900 | 11.5% | EOM hors caisses vs moy. hebd. brute |

### 1.3 [T03] Pont Avoirs extérieurs / AOR (`T08` vs `FALB`) — **SOFT_WARN**
- Écart absolu : min=140 MDH, méd=2,943 MDH, max=37,395 MDH | Écart relatif (|FALB|>100 MDH) : min=1.0%, méd=14.2%, max=199.1%

| Année | ΔAOR T08 (MDH) | Effet AOR FALB (MDH) | Écart (MDH) | Écart rel. | Explication |
|---:|---:|---:|---:|---:|---|
| 2007 | +14,618 | +15,914 | -1,296 | 8.1% | Valorisation change / EOM vs moy. hebd. |
| 2008 | -6,288 | -6,148 | -140 | 2.3% | Valorisation change / EOM vs moy. hebd. |
| 2009 | +986 | -9,098 | +10,084 | 110.8% | Valorisation change / EOM vs moy. hebd. |
| 2010 | +12,831 | +13,701 | -870 | 6.3% | Valorisation change / EOM vs moy. hebd. |
| 2011 | -24,922 | -17,359 | -7,563 | 43.6% | Valorisation change / EOM vs moy. hebd. |
| 2012 | -28,709 | -29,006 | +297 | 1.0% | Valorisation change / EOM vs moy. hebd. |
| 2013 | +8,661 | +2,896 | +5,765 | 199.1% | Valorisation change / EOM vs moy. hebd. |
| 2014 | +30,071 | +33,014 | -2,943 | 8.9% | Valorisation change / EOM vs moy. hebd. |
| 2015 | +42,100 | +40,130 | +1,970 | 4.9% | Réforme méthodo AOR 30/11/2015 + change |
| 2016 | +28,100 | +30,502 | -2,402 | 7.9% | Valorisation change / EOM vs moy. hebd. |
| 2017 | -9,131 | -11,459 | +2,328 | 20.3% | Valorisation change / EOM vs moy. hebd. |
| 2018 | -10,592 | -11,462 | +870 | 7.6% | Valorisation change / EOM vs moy. hebd. |
| 2019 | +19,637 | +15,675 | +3,962 | 25.3% | Valorisation change / EOM vs moy. hebd. |
| 2020 | +67,186 | +29,791 | +37,395 | 125.5% | Émissions Eurobond / tirage LPL FMI fin 2020 |
| 2021 | +10,261 | +24,306 | -14,045 | 57.8% | Allocation DTS FMI (août–sept. 2021) |
| 2022 | +6,817 | +4,142 | +2,675 | 64.6% | Valorisation change / EOM vs moy. hebd. |
| 2023 | +21,767 | +25,361 | -3,594 | 14.2% | Valorisation change / EOM vs moy. hebd. |
| 2024 | +16,088 | +28,097 | -12,009 | 42.7% | Valorisation change / EOM vs moy. hebd. |
| 2025 | +67,411 | +75,549 | -8,138 | 10.8% | Valorisation change / EOM vs moy. hebd. |

### 1.4 [T04] Pont Refinancement BAM (`T01` ↔ `FALB` ↔ `taux_marches`) — **PASS**
- `FALB vs TM` (2008–2025) : min=0.09%, méd=0.28%, max=6.19% | `T01 vs FALB` (2007–2025) : min=0.04%, méd=1.78%, max=13.82%

### 1.5 [T05] Bornes bilancielles & stabilité `BDT banques / CNAC` — **ECONOMIC_SIGNAL**
- `credit_total < banques_total_actif` : **0** violation(s) (max `71.6%`)
- `depots_bancaires_total < banques_total_actif` : **0** violation(s) (max `74.3%`)
- `BDT / CNAC` (`n=299`) : min=0.63x, méd=0.78x, max=1.00x | mois `>1.5x` : **0** | sauts `|z|>4` : **1** (`2014-08-31` ratio=0.84x z=-4.25)

## 2. Identités macroéconomiques (`macro_annuel` ↔ `macro_trimestriel`)

### 2.1 [T06] Déflateur implicite du PIB (`2001–2025`) — **ECONOMIC_SIGNAL**
- Déflateur : min=-0.60%, méd=0.94%, max=7.34% | `r(IPC WDI)` = **0.660** | `r(IPC HCP 2018–2025)` = **0.644**
- Signal hors `[-1%, +6%]` : `2023` (7.34%, IPC=6.09%)

### 2.2 [T07] Ajustement stock-flux (`ΔDette − (−Solde)`, 2009–2025) — **PASS**
- `SFA / PIB` : min=-1.43%, méd=0.05%, max=1.53% | Années `|SFA|>3% PIB` : **0**

### 2.3 [T08] Agrégation `moy(4 trimestres)` vs annuel Base 2014 (`2015–2025`) — **PASS**

| Série | |Moy. 4T − Annuel| | Année max | Statut |
|---|---|---:|---|
| `pib_reel_ga_b2014_pct` → `pib_reel_croiss_b2014_pct` | min=0.000 pt, méd=0.003 pt, max=0.183 pt | 2021 | **PASS** |
| `va_non_agricole_ga_b2014_pct` → `va_non_agricole_croiss_b2014_pct` | min=0.001 pt, méd=0.006 pt, max=0.207 pt | 2021 | **PASS** |
| `va_agricole_ga_b2014_pct` → `va_agricole_croiss_b2014_pct` | min=0.001 pt, méd=0.002 pt, max=0.031 pt | 2021 | **PASS** |

### 2.4 [T09] Ratios recalculés vs stockés (`2014–2025`) — **PASS**
- `dette_tresor_pct_pib_b2014` : min=0.0000 pt, méd=0.0000 pt, max=0.0000 pt | `solde_budgetaire_pct_pib` : min=0.000 pt, méd=0.000 pt, max=0.176 pt (année max : `2024`)

## 3. Relations de taux & hiérarchies d'arbitrage (`taux_marches` ↔ `macro_trimestriel`)

### 3.1 [T10] Corridor monétaire — **ECONOMIC_SIGNAL**
- `TMP − TD` (`n=312`) : min=-1.291 pt, méd=0.002 pt, max=1.056 pt | `|écart| > 0,50 pt` : **53** mois (surliquidité `2001–2007` ; **0 exception dès déc. 2007**)
- `MONIA − TMP` (`n=84`) : min=-0.095 pt, méd=-0.060 pt, max=-0.013 pt | Inversions `MONIA > TMP` : **0** mois

### 3.2 [T11] Monotonicité courbe secondaire BDT (`13s→15A`) — **ECONOMIC_SIGNAL**
- Période commune : `2004-03-31`..`2026-12-31` (`n=274` mois) | Inversions `>5 pb` : **17** sur **17** mois.

### 3.3 [T12] Hiérarchies de risque & marges — **ECONOMIC_SIGNAL**

| Relation | n | Spread | Violations | Statut | Exceptions |
|---|---:|---|---:|---|---|
| taux_deb_global_pre2018 > bdt_52s | 32 | min=1.82 pt, méd=2.85 pt, max=3.46 pt | 0 | **PASS** | — |
| taux_deb_global_m2018 > bdt_52s | 34 | min=1.54 pt, méd=2.54 pt, max=2.90 pt | 0 | **PASS** | — |
| taux_deb_global_pre2018 > taux_directeur | 32 | min=2.83 pt, méd=3.12 pt, max=3.52 pt | 0 | **PASS** | — |
| taux_deb_global_m2018 > taux_directeur | 34 | min=2.26 pt, méd=2.63 pt, max=2.95 pt | 0 | **PASS** | — |
| taux_deb_tpme_m2018 > taux_deb_ge_m2018 | 20 | min=0.34 pt, méd=0.70 pt, max=1.20 pt | 0 | **PASS** | — |
| taux_deb_conso_pre2018 > taux_deb_immo_pre2018 | 32 | min=0.74 pt, méd=1.27 pt, max=1.51 pt | 0 | **PASS** | — |
| taux_deb_conso_m2018 > taux_deb_immo_m2018 | 34 | min=1.29 pt, méd=1.73 pt, max=2.29 pt | 0 | **PASS** | — |
| taux_deb_global_pre2018 > taux_dat_12m | 18 | min=1.70 pt, méd=2.10 pt, max=2.67 pt | 0 | **PASS** | — |
| taux_deb_global_m2018 > taux_dat_12m | 34 | min=1.53 pt, méd=2.03 pt, max=2.73 pt | 0 | **PASS** | — |
| taux_dat_12m >= taux_dat_6m (mensuel) | 159 | min=-0.40 pt, méd=0.30 pt, max=0.69 pt | 7 | **ECONOMIC_SIGNAL** | `2023-09-30` (-0.03), `2024-08-31` (-0.20), `2024-09-30` (-0.40), `2025-09-30` (-0.09) (+3) |
| taux_dat_6m > taux_carnet (mensuel) | 159 | min=-0.61 pt, méd=0.87 pt, max=1.46 pt | 21 | **ECONOMIC_SIGNAL** | `2013-09-30` (-0.07), `2013-10-31` (-0.17), `2013-11-30` (-0.25), `2013-12-31` (-0.03) (+17) |

## 4. Continuité Réalisé `2025` ↔ `projections_officielles.csv` (`2026`)

### [T13] Comparaison `2025` vs `2026` — **ECONOMIC_SIGNAL**
- Signaux macro/crédit `|Δ| > 5 pt` : `BAM.va_agricole_croiss` (8.21→18.50), `BAM.credit_snf_croiss` (4.76→10.00), `HCP.va_agricole_croiss` (8.21→19.10).

## 5. Conventions de signe, encours `>= 0` & intégrité temporelle (6 tables)

### [T14] Conventions de signe & intégrité structurelle — **ECONOMIC_SIGNAL**
- **PASS** — `macro_annuel.solde_budgetaire_mdh <= 0` (0 exception).
- **PASS** — `macro_annuel.solde_budgetaire_pct_pib <= 0` (0 exception).
- **ECONOMIC_SIGNAL** — `macro_annuel.solde_budgetaire_pct_pib_imf` : excédent réel en `2008` (+0.63).
- **PASS** — `falb_annuel.besoin_liquidite_moy_mdh <= 0` (0 exception).
- **PASS** — `falb_annuel.effet_circulation_fiduciaire_mdh <= 0` (0 exception).
- **PASS** — signe `capacite_besoin_fin_b2014_pct_pib` == signe(`épargne − FBC`) : 0 incohérence(s).
- **PASS** — Tous les encours/volumes `*_mdh` (hors soldes/flux signés) sont `>= 0`.
- **PASS** — Doublons clés (6 tables) = **0**, ruptures chronologiques = **0**.

## 6. Nouveaux invariants mathématiques purs (Sprint 1A Sanity v2)

### 6.1 [T15] Encadrement `taux_deb_global ∈ [min(4 objets)−0,05 ; max(4 objets)+0,05]` — **PASS**
- Trimestres complets testés : **66** (`pre2018` + `m2018`) | Violations : **0**.

### 6.2 [T16] Encadrement `PIB réel ∈ [min(VA agri, VA non-agri), max(...)]` — **PASS**
- Observations testées : **57** (annuel `2015–2025` + trimestriel `2015-Q1..2026-Q2`) | Dépassement max hors bande : **0.135 pt** (tol. impôts nets sur produits : `1,5 pt` ; bloquant `> 3,0 pt`).

### 6.3 [T17] Inégalité structurelle `CF + DAV + Carnet + DAT ≤ M3` — **PASS**
- Période : `2001-12-31`..`2026-10-31` (`n=299` mois) | Violations : **0**
- Couverture `(CF + DAV + Carnet + DAT) / M3` : min=78.85%, méd=84.19%, max=89.43% (résidu = dépôts devises + OPCVM monétaires + dépôts Trésor/CCP).

### 6.4 [T18] Identité interne FALB (`|(PSLB − RO) − Besoin| ≤ 100 MDH`) — **SOFT_WARN**
- Années vérifiées : **16** | Écart abs. : min=0.0 MDH, méd=0.0 MDH, max=100.0 MDH
- Écarts `> 5 MDH` (arrondis prose MMDH / coquille Juil-18 BAM) : `2013` (100.0 MDH), `2018` (58.5 MDH)

### 6.5 [T19] Cohérence d'échelle inter-tables & position extérieure (`AEN − AOR`) — **ECONOMIC_SIGNAL**
- `Vitesse M3` (`2001–2025`, borne `[0,5 ; 2,0]`) : min=0.776, méd=0.938, max=1.433 | max `|Δ%|` annuel = **14.22%** (seuil 20%)
- `Crédit / PIB` (`2001–2025`, borne `[30% ; 120%]`) : min=40.4%, méd=73.1%, max=83.3%
- `LTD` (`2001-12..2026-10`, borne `[60% ; 130%]`) : min=75.2%, méd=95.3%, max=107.7%
- `AEN − AOR` (`n=299` mois) : min=-32,266 MDH, méd=1,608 MDH, max=53,905 MDH | sauts `|z|>4` : **1** mois
  - Mois `|z(Δ(AEN−AOR))| > 4` : `2020-04-30` (Δ=-29,277 MDH, z=-6.47)

### 6.6 [T20] Recalcul exact de l'IPC HCP Base 2017 — **PASS**
- Mois vérifiés : **104** | Écart abs. : min=0.000000 pt, méd=0.000028 pt, max=0.000050 pt | Violations `> 0,001 pt` : **0**.

### 6.7 [T21] Encadrement sectoriel des taux débiteurs (`macro_trimestriel.csv`) — **SOFT_WARN**
- `min(Part., ENF) − 0,05 ≤ Global ≤ max(Part., ENF) + 0,05` (`n=20`) : **0** violation(s) (`HARD_FAIL` si > 0).
- `ENF ≤ TPME + 0,05` (`2021-Q4..2026-Q3`, `n=20`) : **0** violation(s) (`HARD_FAIL` si > 0).
- `ENF_total < GE_privées − 0,05` (`n=20`) : **2** occurrence(s) (`SOFT_WARN` de périmètre institutionnel).
  - Occurrences : `2024-Q4` (GE_priv=5.08, ENF_tot=5.00, TPME_priv=5.70), `2025-Q1` (GE_priv=4.96, ENF_tot=4.84, TPME_priv=5.61)
  - Preuve brute `bam_tdb_t4_2025.pdf` : `ENF` regroupe **publiques + privées** (EEP empruntant sous le taux des GE privées), tandis que `GE` et `TPME` décomposent uniquement **ENF privées** (`T4-2024 : ENF privées = 5,26% ∈ [5,08 ; 5,70]` ; `T1-2025 : ENF privées = 5,17% ∈ [4,96 ; 5,61]`).

### 6.8 [T22] Agrégation mensuelle → annuelle des adjudications BDT (`2024–2026`) — **PASS**

| Année | Σ mens. proposé | Annuel proposé (écart) | Σ mens. adjugé | Annuel adjugé (écart) | Ratio agrégé | Couv. stockée (écart) |
|---:|---:|---:|---:|---:|---:|---:|
| 2024 | 263,858 | 263,858 (0.0000%) | 103,776 | 103,776 (0.0000%) | 2.5426x | 2.5426x (0.000023) |
| 2025 | 311,373 | 311,373 (0.0000%) | 131,977 | 131,977 (0.0000%) | 2.3593x | 2.3593x (0.000003) |
| 2026 | 310,803 | 310,803 (0.0000%) | 104,980 | 104,980 (0.0000%) | 2.9606x | 2.9606x (0.000004) |

### 6.9 [T23] Identités internes des comptes nationaux (Base 2014) — **PASS**
- Annuel `2014–2025` (`n=12`) : `DI > PIB` (**0** viol.), `FBCF < DI` (**0** viol.)
- Trimestriel `2014-Q1..2026-Q2` (`n=50`) : `RNBD > PIB` (**0** viol.)
- Formule `taux_epargne_b2014_pct` : vs `ENB/PIB*100` (annuel max = **0.000042 pt**, trim. max = **0.000047 pt**) ; vs `ENB/RNBD*100` (trim. max = **2.113 pt** — confirme dénominateur = **PIB**).

### 6.10 [T24] Alignement temporel `bdt_curve_obs_date` & écarts `moy` vs `eom` (`taux_marches.csv`) — **ECONOMIC_SIGNAL**
- `bdt_curve_obs_date` même `YYYY-MM` que `date` (`n=275` mois) : **0** décalage(s) | délai `(EOM − obs_date)` : min=0 j, méd=0 j, max=6 j
- `|TMP_moy − TMP_eom|` (`n=312`) : min=0.000 pt, méd=0.027 pt, max=1.855 pt | `> 0,50 pt` : **15** mois (`2001-02-28` (0.73), `2001-03-31` (0.65), `2001-06-30` (1.17), `2001-07-31` (1.85), `2001-08-31` (1.24), `2001-10-31` (0.61), `2002-03-31` (1.26), `2002-04-30` (0.57) (+7))
- `|MONIA_moy − MONIA_eom|` (`n=84`) : min=0.001 pt, méd=0.026 pt, max=0.508 pt | `> 0,50 pt` : **1** mois

### 6.11 [T25] Cohérence interne `projections_officielles.csv` (`PIB ∈ [min(agri, non-agri)−1 ; max(...)+1]`) — **PASS**

| Institution | Année | PIB réel | VA agri | PIB non-agri | Bande tolérée | Statut |
|---|---:|---:|---:|---:|---:|---|
| BAM | 2026 | 4.30% | 18.50% | 2.70% | [1.70 ; 19.50] | **PASS** |
| BAM | 2027 | 3.00% | -9.00% | 4.40% | [-10.00 ; 5.40] | **PASS** |
| BAM | 2028 | 4.40% | 3.00% | 4.50% | [2.00 ; 5.50] | **PASS** |
| HCP | 2026 | 4.80% | 19.10% | 3.30% | [2.30 ; 20.10] | **PASS** |
| HCP | 2027 | 3.00% | -6.80% | 4.20% | [-7.80 ; 5.20] | **PASS** |
| MEF | 2027 | 3.70% | 0.50% | 4.00% | [-0.50 ; 5.00] | **PASS** |

## 7. Contrôle de non-régression (`git show HEAD:02_clean/partie1_macro/*.csv`)

- Statut global non-régression : **PASS**

| Table | Shape HEAD | Shape disque | Cellules modifiées | Statut |
|---|---|---|---:|---|
| `macro_annuel.csv` | 27x40 | 27x40 | 0 | **PASS** |
| `macro_trimestriel.csv` | 79x35 | 79x35 | 0 | **PASS** |
| `monetaire_mensuel.csv` | 324x33 | 324x33 | 0 | **PASS** |
| `taux_marches.csv` | 324x32 | 324x32 | 0 | **PASS** |
| `falb_annuel.csv` | 19x14 | 19x14 | 0 | **PASS** |
| `projections_officielles.csv` | 53x10 | 53x10 | 0 | **PASS** |

