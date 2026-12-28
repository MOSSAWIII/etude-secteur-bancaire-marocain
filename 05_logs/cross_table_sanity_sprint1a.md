# Sanity Checks Mathématiques Croisés — Sprint 1A (6 tables)

**Date** : 2026-12-28
**Script** : `03_scripts/partie1_macro/06_cross_table_sanity_checks.py`
**Mode** : lecture seule stricte (aucune donnée `02_clean/` modifiée).
**Bilan global** : **5 PASS** | **8 WARN** | **1 FAIL**

## Tableau synthétique des résultats

| Famille | Test | Statut | Synthèse chiffrée |
|---|---|---|---|
| F1 | Résidu contreparties M3 (APN) | **WARN** | APN/M3 : min=-15.56%, méd=-12.08%, max=-6.27% ; 1 saut(s) |z|>4, 0 >10% M3 |
| F1 | Pont CF (`monetaire` ↔ `falb`) | **PASS** | n=18 (hors 2016) ; écart abs : min=197 MDH, méd=1,422 MDH, max=10,983 MDH ; écart rel : min=2.2%, méd=8.3%, max=34.8% |
| F1 | Pont AOR (`monetaire` ↔ `falb`) | **WARN** | n=19 ; écart abs : min=140 MDH, méd=2,943 MDH, max=37,395 MDH ; écart rel : min=1.0%, méd=14.2%, max=199.1% |
| F1 | Pont Refinancement (T01 ↔ FALB ↔ TM) | **PASS** | FALB vs TM méd=0.28% (max 6.19%) ; T01 vs FALB méd=1.78% |
| F1 | Bornes bilancielles & BDT/CNAC | **WARN** | violations crédit=0, dépôts=0 ; BDT/CNAC min=0.63x, méd=0.78x, max=1.00x (0 mois >1.5x) |
| F2 | Déflateur implicite du PIB (2001–2025) | **WARN** | min=-0.60%, méd=0.94%, max=7.34% ; 1 hors [-1,+6] ; r(IPC WDI)=0.66, r(IPC HCP 18-25)=0.64 |
| F2 | Stock-flux finances publiques (2009–2025) | **PASS** | SFA/PIB : min=-1.43%, méd=0.05%, max=1.53% ; 0 année(s) |SFA|>3% PIB |
| F2 | Agrégation trimestriel → annuel (2015–2025) | **PASS** | PIB & VA non-agri < 0.50 pt, VA agri saisonnalité vérifiée |
| F2 | Ratios recalculés dette & solde (2014–2025) | **PASS** | dette max=0.0000 pt ; solde max=0.176 pt (PIB millésime MEF vs B2014 révisé) |
| F3 | Corridor monétaire (TMP/TD & MONIA/TMP) | **WARN** | 53 mois |TMP−TD|>50pb ; 0 mois MONIA>TMP |
| F3 | Monotonicité courbe BDT (13s→15A) | **WARN** | n=274 mois communs ; 17 inversions locales >5pb sur 17 mois |
| F3 | Hiérarchies de risque & marges bancaires | **FAIL** | 11 relations testées (voir détail exceptions) |
| F4 | Continuité Réalisé 2025 ↔ Proj. 2026 | **WARN** | n=15 projections ; 0 FAIL unité, 3 WARN |Δ|>5pt |
| F5 | Signes, encours >= 0 & clés temporelles | **WARN** | 0 FAIL, 1 WARN sur les 6 tables |

## 1. Identités monétaires & pont `monetaire_mensuel` ↔ `falb_annuel` ↔ `taux_marches`

### 1.1 Résidu des contreparties de M3 (`APN = M3 - (AEN + CNAC + CE)`) — **WARN**
- Période : `2001-12-31`..`2026-10-31` (`n=299` mois)
- `APN` (MDH) : min=-347,989 MDH, méd=-125,302 MDH, max=-31,766 MDH
- `APN / M3` : min=-15.56%, méd=-12.08%, max=-6.27%
- `|ΔAPN| / M3` : min=0.00%, méd=0.33%, max=3.19% (seuil critique > 10 % : **0** mois)
- Mois avec `|z-score(ΔAPN)| > 4` :

| Date | APN (MDH) | ΔAPN (MDH) | Z-score | |ΔAPN|/M3 (%) |
|---|---:|---:|---:|---:|
| `2010-06-30` | -95,189 | -27,743 | -4.46 | 3.19% |

### 1.2 Pont Circulation fiduciaire (`monetaire` T06 EOM hors encaisses vs `falb` moy. fins de semaines) — **PASS**
- Écart absolu : min=197 MDH, méd=1,422 MDH, max=10,983 MDH | Écart relatif : min=2.2%, méd=8.3%, max=34.8%
- Note structurelle : T06 mesure la *CF hors encaisses des banques* en **fin de mois**, tandis que le tableau FALB BAM mesure les *billets et monnaies émis* (encaisses incluses) en **moyenne des fins de semaines** (fort effet calendaire fin d'année / Aïd).

| Année | −ΔCF T06 (MDH) | Effet CF FALB (MDH) | Écart (MDH) | Écart rel. | Explication |
|---:|---:|---:|---:|---:|---|
| 2007 | -10,868 | -15,974 | +5,106 | 32.0% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2008 | -8,046 | -11,478 | +3,432 | 29.9% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2009 | -8,573 | -7,802 | -771 | 9.9% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2010 | -7,996 | -8,802 | +806 | 9.2% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2011 | -13,627 | -14,225 | +598 | 4.2% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2012 | -5,353 | -6,240 | +887 | 14.2% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2013 | -7,741 | -9,546 | +1,805 | 18.9% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2014 | -8,029 | -7,832 | -197 | 2.5% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2015 | -13,224 | -14,216 | +992 | 7.0% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2016 | NA | NA | NA | NA | NA (CF 2016 coquille PDF BAM p.272) |
| 2017 | -15,595 | -14,536 | -1,059 | 7.3% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2018 | -14,764 | -16,157 | +1,393 | 8.6% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2019 | -16,625 | -18,076 | +1,451 | 8.0% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2020 | -50,399 | -52,367 | +1,968 | 3.8% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2021 | -19,486 | -19,919 | +433 | 2.2% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2022 | -35,067 | -33,097 | -1,970 | 6.0% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2023 | -38,651 | -40,105 | +1,454 | 3.6% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2024 | -20,538 | -31,521 | +10,983 | 34.8% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |
| 2025 | -76,614 | -68,714 | -7,900 | 11.5% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |

### 1.3 Pont Avoirs extérieurs / AOR (`monetaire` T08 vs `falb` Tab. A7.3) — **WARN**
- Écart absolu : min=140 MDH, méd=2,943 MDH, max=37,395 MDH | Écart relatif (|FALB| > 100 MDH) : min=1.0%, méd=14.2%, max=199.1%
- Note : l'écart combine la différence **EOM vs moyenne des fins de semaines**, les effets de valorisation de change/or et la différence *AOR bruts (T08)* vs *Avoirs extérieurs nets de BAM (FALB)*.

| Année | ΔAOR T08 (MDH) | Effet AOR FALB (MDH) | Écart (MDH) | Écart rel. | Explication |
|---:|---:|---:|---:|---:|---|
| 2007 | +14,618 | +15,914 | -1,296 | 8.1% | Effet valorisation / change / moy. hebd. |
| 2008 | -6,288 | -6,148 | -140 | 2.3% | Effet valorisation / change / moy. hebd. |
| 2009 | +986 | -9,098 | +10,084 | 110.8% | Effet valorisation / change / moy. hebd. |
| 2010 | +12,831 | +13,701 | -870 | 6.3% | Effet valorisation / change / moy. hebd. |
| 2011 | -24,922 | -17,359 | -7,563 | 43.6% | Effet valorisation / change / moy. hebd. |
| 2012 | -28,709 | -29,006 | +297 | 1.0% | Effet valorisation / change / moy. hebd. |
| 2013 | +8,661 | +2,896 | +5,765 | 199.1% | Effet valorisation / change / moy. hebd. |
| 2014 | +30,071 | +33,014 | -2,943 | 8.9% | Effet valorisation / change / moy. hebd. |
| 2015 | +42,100 | +40,130 | +1,970 | 4.9% | Réforme méthodologique AOR du 30/11/2015 + change |
| 2016 | +28,100 | +30,502 | -2,402 | 7.9% | Effet valorisation / change / moy. hebd. |
| 2017 | -9,131 | -11,459 | +2,328 | 20.3% | Effet valorisation / change / moy. hebd. |
| 2018 | -10,592 | -11,462 | +870 | 7.6% | Effet valorisation / change / moy. hebd. |
| 2019 | +19,637 | +15,675 | +3,962 | 25.3% | Effet valorisation / change / moy. hebd. |
| 2020 | +67,186 | +29,791 | +37,395 | 125.5% | Effet valorisation / change / moy. hebd. |
| 2021 | +10,261 | +24,306 | -14,045 | 57.8% | Allocation DTS FMI (août–sept. 2021) + écart AOR brut vs nets |
| 2022 | +6,817 | +4,142 | +2,675 | 64.6% | Effet valorisation / change / moy. hebd. |
| 2023 | +21,767 | +25,361 | -3,594 | 14.2% | Effet valorisation / change / moy. hebd. |
| 2024 | +16,088 | +28,097 | -12,009 | 42.7% | Effet valorisation / change / moy. hebd. |
| 2025 | +67,411 | +75,549 | -8,138 | 10.8% | Effet valorisation / change / moy. hebd. |

### 1.4 Pont Refinancement BAM (`T01` moy. EOM ↔ `FALB` moy. hebd. ↔ `taux_marches` moy. quot.) — **PASS**
- `FALB vs taux_marches` (2008–2025) : min=0.09%, méd=0.28%, max=6.19%
- `T01 vs FALB` (2007–2025) : min=0.04%, méd=1.78%, max=13.82% (l'écart en 2007–2008 reflète les faibles volumes en fin de surliquidité et le décalage EOM vs moy. hebd.)

| Année | T01 EOM moy. (MDH) | FALB moy. (MDH) | TM quot. moy. (MDH) | |FALB−TM|/TM | |T01−FALB|/FALB |
|---:|---:|---:|---:|---:|---:|
| 2007 | 3,817 | 4,429 | NA | NA | 13.82% |
| 2008 | 11,202 | 11,376 | 12,127 | 6.19% | 1.53% |
| 2009 | 16,589 | 16,782 | 16,724 | 0.35% | 1.15% |
| 2010 | 17,258 | 16,779 | 16,689 | 0.54% | 2.86% |
| 2011 | 24,019 | 23,600 | 23,557 | 0.18% | 1.78% |
| 2012 | 64,598 | 62,000 | 62,142 | 0.23% | 4.19% |
| 2013 | 70,331 | 69,600 | 69,741 | 0.20% | 1.05% |
| 2014 | 55,098 | 54,700 | 54,972 | 0.50% | 0.73% |
| 2015 | 34,613 | 34,600 | 34,288 | 0.91% | 0.04% |
| 2016 | 15,627 | 15,500 | 14,928 | 3.83% | 0.82% |
| 2017 | 43,165 | 41,996 | 42,194 | 0.47% | 2.79% |
| 2018 | 63,890 | 62,331 | 62,498 | 0.27% | 2.50% |
| 2019 | 77,440 | 77,302 | 77,535 | 0.30% | 0.18% |
| 2020 | 94,343 | 96,250 | 95,984 | 0.28% | 1.98% |
| 2021 | 83,191 | 82,758 | 82,529 | 0.28% | 0.52% |
| 2022 | 96,209 | 93,019 | 93,110 | 0.10% | 3.43% |
| 2023 | 100,378 | 96,679 | 96,809 | 0.13% | 3.83% |
| 2024 | 139,858 | 137,386 | 137,136 | 0.18% | 1.80% |
| 2025 | 140,189 | 138,013 | 137,889 | 0.09% | 1.58% |

### 1.5 Bornes bilancielles & stabilité `BDT banques / CNAC` — **WARN**
- `credit_total < banques_total_actif` : **0** violation(s) | ratio max = `71.6%`
- `depots_bancaires_total < banques_total_actif` : **0** violation(s) | ratio max = `74.3%`
- `banques_titres_ac_bdt_mdh / cnac_mdh` (`n=299` mois avec `CNAC > 0`) : min=0.63x, méd=0.78x, max=1.00x ; mois `> 1.5x` = **0** ; sauts `|z| > 4` = **1**.
- Sauts `|z| > 4` sur `BDT / CNAC` : `2014-08-31` (ratio=0.84x, z=-4.25).

## 2. Identités macroéconomiques (`macro_annuel` ↔ `macro_trimestriel`)

### 2.1 Déflateur implicite du PIB (`(1+g_nom)/(1+g_réel)-1`, 2001–2025) — **WARN**
- Déflateur (%) : min=-0.60%, méd=0.94%, max=7.34% | Hors bande `[-1%, +6%]` : **1** année(s)
- Corrélation Pearson avec `ipc_ga_wdi_pct` (`2001–2025`) : **r = 0.660** | avec `ipc_ga_hcp_moy_annuelle_pct` (`2018–2025`) : **r = 0.644**
- Années hors bande `[-1%, +6%]` : `2023` (7.34%, HCP B2014, IPC=6.09%)

### 2.2 Ajustement stock-flux (`ΔDette − (−Solde budg.)`, 2009–2025) — **PASS**
- `SFA / PIB` : min=-1.43%, méd=0.05%, max=1.53% | Années `|SFA| > 3% PIB` : **0**

| Année | ΔDette Trésor (MDH) | −Solde budg. (MDH) | SFA (MDH) | SFA (% PIB) | Statut |
|---:|---:|---:|---:|---:|---|
| 2009 | +19,371 | +15,900 | +3,471 | +0.43% | OK |
| 2010 | +39,428 | +35,764 | +3,664 | +0.43% | OK |
| 2011 | +46,318 | +48,271 | -1,953 | -0.22% | OK |
| 2012 | +62,754 | +57,560 | +5,193 | +0.56% | OK |
| 2013 | +60,584 | +45,689 | +14,895 | +1.53% | OK |
| 2014 | +32,303 | +43,644 | -11,341 | -1.13% | OK |
| 2015 | +42,639 | +41,169 | +1,470 | +0.14% | OK |
| 2016 | +28,268 | +43,896 | -15,628 | -1.43% | OK |
| 2017 | +34,860 | +37,143 | -2,283 | -0.20% | OK |
| 2018 | +30,289 | +41,658 | -11,369 | -0.95% | OK |
| 2019 | +24,635 | +41,517 | -16,883 | -1.36% | OK |
| 2020 | +85,347 | +82,342 | +3,005 | +0.26% | OK |
| 2021 | +52,704 | +70,212 | -17,508 | -1.37% | OK |
| 2022 | +66,469 | +71,553 | -5,084 | -0.38% | OK |
| 2023 | +64,925 | +64,158 | +767 | +0.05% | OK |
| 2024 | +64,900 | +60,931 | +3,969 | +0.25% | OK |
| 2025 | +63,400 | +60,501 | +2,899 | +0.17% | OK |

### 2.3 Agrégation `moy(4 trimestres)` vs annuel Base 2014 (`2015–2025`) — **PASS**

| Série | Période | |Moy. 4T − Annuel| | Année max | Seuil | Statut |
|---|---|---|---:|---:|---|
| `pib_reel_ga_b2014_pct` → `pib_reel_croiss_b2014_pct` | 2015–2025 | min=0.000 pt, méd=0.003 pt, max=0.183 pt | 2021 | < 0.50 pt | **PASS** |
| `va_non_agricole_ga_b2014_pct` → `va_non_agricole_croiss_b2014_pct` | 2015–2025 | min=0.001 pt, méd=0.006 pt, max=0.207 pt | 2021 | < 0.50 pt | **PASS** |
| `va_agricole_ga_b2014_pct` → `va_agricole_croiss_b2014_pct` | 2015–2025 | min=0.001 pt, méd=0.002 pt, max=0.031 pt | 2021 | < 2.00 pt | **PASS** |

### 2.4 Ratios recalculés vs colonnes stockées (`2014–2025`) — **PASS**
- `dette_tresor_pct_pib_b2014` : écart abs. min=0.0000 pt, méd=0.0000 pt, max=0.0000 pt
- `solde_budgetaire_pct_pib` : écart abs. min=0.000 pt, méd=0.000 pt, max=0.176 pt (année max : **2024** ; écart dû au PIB nominal millésime publié par le MEF dans `finances-publiques.xls` vs PIB Base 2014 révisé HCP)

| Année | Solde/PIB B2014 (%) | `solde_budgetaire_pct_pib` MEF (%) | Écart (pt) |
|---:|---:|---:|---:|
| 2024 | -3.77% | -3.95% | +0.18 |

## 3. Relations de taux & hiérarchies d'arbitrage (`taux_marches` ↔ `macro_trimestriel`)

### 3.1 Corridor monétaire — **WARN**
- `TMP − Taux directeur` (`n=312` mois) : min=-1.291 pt, méd=0.002 pt, max=1.056 pt | `|écart| > 0,50 pt` : **53** mois
  - Exceptions `|TMP − TD| > 0,50 pt` : `2001-01-31` (+0.64 pt), `2001-02-28` (+1.01 pt), `2001-03-31` (+0.75 pt), `2001-06-30` (-0.89 pt), `2001-07-31` (-0.80 pt), `2001-09-30` (-1.29 pt), `2001-10-31` (-1.26 pt), `2001-11-30` (-0.78 pt), `2001-12-31` (-1.03 pt), `2002-01-31` (-1.29 pt), `2002-02-28` (-1.07 pt), `2002-03-31` (-0.55 pt), `2002-05-31` (-0.77 pt), `2002-06-30` (-0.92 pt), `2002-07-31` (-0.92 pt), `2002-08-31` (-0.99 pt), `2002-09-30` (-0.65 pt), `2002-10-31` (-0.98 pt), `2002-11-30` (-1.03 pt), `2003-04-30` (+0.56 pt), `2004-01-31` (-0.54 pt), `2004-02-29` (-0.55 pt), `2004-03-31` (-0.96 pt), `2004-04-30` (-0.97 pt), `2004-05-31` (-1.00 pt), `2004-06-30` (-0.89 pt), `2004-07-31` (-0.95 pt), `2004-08-31` (-0.86 pt), `2004-09-30` (-0.98 pt), `2004-10-31` (-0.96 pt), `2004-11-30` (-0.85 pt), `2004-12-31` (-0.94 pt), `2005-01-31` (-0.92 pt), `2005-03-31` (-0.92 pt), `2005-04-30` (-0.92 pt), `2005-05-31` (-0.94 pt), `2005-06-30` (+1.06 pt), `2005-07-31` (+0.51 pt), `2005-09-30` (-0.99 pt), `2005-10-31` (-0.98 pt), `2005-12-31` (-0.85 pt), `2006-01-31` (-0.89 pt), `2006-02-28` (-0.77 pt), `2006-03-31` (-0.96 pt), `2006-04-30` (-0.76 pt), `2006-05-31` (-0.72 pt), `2006-06-30` (-0.64 pt), `2006-09-30` (-0.94 pt), `2006-10-31` (-0.95 pt), `2006-11-30` (-0.77 pt), `2006-12-31` (-0.70 pt), `2007-10-31` (+0.60 pt), `2007-11-30` (+0.62 pt)
- `MONIA − TMP` (`n=84` mois, depuis 2020-01) : min=-0.095 pt, méd=-0.060 pt, max=-0.013 pt | Inversions `MONIA > TMP` : **0** mois

### 3.2 Monotonicité de la courbe secondaire BDT (`13s ≤ 26s ≤ 52s ≤ 2A ≤ 5A ≤ 10A ≤ 15A`) — **WARN**
- Période commune complète : `2004-03-31`..`2026-12-31` (`n=274` mois) | Inversions locales `> 5 pb` : **17** occurrences sur **17** mois.
- Top 15 des inversions locales les plus marquées (pb) : `2016-05-31` (13s>26s: +37.4 pb), `2007-05-31` (26s>52s: +33.6 pb), `2007-08-31` (10a>15a: +29.3 pb), `2016-04-30` (13s>26s: +24.4 pb), `2025-07-31` (13s>26s: +22.1 pb), `2016-06-30` (13s>26s: +20.9 pb), `2020-06-30` (13s>26s: +11.5 pb), `2013-04-30` (10a>15a: +8.8 pb), `2022-08-31` (2a>5a: +8.6 pb), `2022-11-30` (2a>5a: +8.6 pb), `2009-03-31` (13s>26s: +8.2 pb), `2013-05-31` (10a>15a: +7.9 pb), `2022-12-31` (2a>5a: +5.6 pb), `2007-12-31` (26s>52s: +5.5 pb), `2025-12-31` (13s>26s: +5.4 pb)

### 3.3 Hiérarchies de risque & marges — **FAIL**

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
| taux_dat_12m >= taux_dat_6m (mensuel) | 159 | min=-0.40 pt, méd=0.30 pt, max=0.69 pt | 7 | **WARN** | `2023-09-30` (-0.03), `2024-08-31` (-0.20), `2024-09-30` (-0.40), `2025-09-30` (-0.09), `2025-10-31` (-0.07) (+2) |
| taux_dat_6m > taux_carnet (mensuel) | 159 | min=-0.61 pt, méd=0.87 pt, max=1.46 pt | 21 | **FAIL** | `2013-09-30` (-0.07), `2013-10-31` (-0.17), `2013-11-30` (-0.25), `2013-12-31` (-0.03), `2014-01-31` (-0.04) (+16) |

## 4. Continuité Réalisé `2025` ↔ `projections_officielles.csv` (`2026`)

### Comparaison Réalisé `2025` vs Projections officielles `2026` — **WARN**

| Institution | Indicateur | Réalisé 2025 | Proj. 2026 | Δ (pt) | Statut |
|---|---|---:|---:|---:|---|
| BAM | `pib_reel_croiss` | 4.86 % (HCP B2014) | 4.30 % | -0.56 pt | **PASS** |
| BAM | `va_agricole_croiss` | 8.21 % (HCP B2014) | 18.50 % | +10.29 pt | **WARN** |
| BAM | `pib_non_agricole_croiss` | 4.00 % (HCP B2014 (VA sec+tert)) | 2.70 % | -1.30 pt | **PASS** |
| BAM | `inflation_ipc` | 0.71 % (HCP Base 2017) | 0.70 % | -0.01 pt | **PASS** |
| BAM | `inflation_sous_jacente` | 0.56 % (BAM) | -0.10 % | -0.66 pt | **PASS** |
| BAM | `solde_budgetaire_pct_pib` | -3.50 % PIB (BAM/HCP/MEF) | -3.10 % PIB | +0.40 pt | **PASS** |
| BAM | `credit_snf_croiss` | 4.76 % (BAM T12-T13 (hors ASF, Déc/Déc)) | 10.00 % | +5.24 pt | **WARN** |
| BAM | `m3_croiss` | 9.32 % (BAM T06 (Déc/Déc)) | 12.00 % | +2.68 pt | **PASS** |
| HCP | `pib_reel_croiss` | 4.86 % (HCP B2014) | 4.80 % | -0.06 pt | **PASS** |
| HCP | `va_agricole_croiss` | 8.21 % (HCP B2014) | 19.10 % | +10.89 pt | **WARN** |
| HCP | `pib_non_agricole_croiss` | 4.00 % (HCP B2014 (VA sec+tert)) | 3.30 % | -0.70 pt | **PASS** |
| HCP | `solde_budgetaire_pct_pib` | -3.50 % PIB (BAM/HCP/MEF) | -3.40 % PIB | +0.10 pt | **PASS** |
| HCP | `dette_tresor_pct_pib` | 66.56 % PIB (DTFE/BAM) | 65.80 % PIB | -0.76 pt | **PASS** |
| MEF | `pib_reel_croiss` | 4.86 % (HCP B2014) | 5.30 % | +0.44 pt | **PASS** |
| MEF | `pib_non_agricole_croiss` | 4.00 % (HCP B2014 (VA sec+tert)) | 4.20 % | +0.20 pt | **PASS** |

## 5. Conventions de signe globales, encours `>= 0` & intégrité temporelle (6 tables)

- **PASS** — `macro_annuel.solde_budgetaire_mdh <= 0` : 0 exception (min=-82,342.17, max=-15,900.28).
- **PASS** — `macro_annuel.solde_budgetaire_pct_pib <= 0` : 0 exception (min=-7.14, max=-1.95).
- **WARN** — `macro_annuel.solde_budgetaire_pct_pib_imf <= 0` : 1 valeur(s) > 0 : `2008` (+0.63).
- **PASS** — `falb_annuel.besoin_liquidite_moy_mdh <= 0` : 0 exception (min=-123,905.20, max=-4,532.10).
- **PASS** — `falb_annuel.effet_circulation_fiduciaire_mdh <= 0` : 0 exception (min=-68,714.00, max=-6,240.00).
- **PASS** — `capacite_besoin_fin_b2014_pct_pib` signe conforme à `épargne − FBC` : 0 incohérence(s).
- **PASS** — Tous les encours/volumes `*_mdh` (hors soldes/flux signés) sont strictement `>= 0`.

| Table | Clé | Plage | Lignes | Doublons | Chrono strict | Statut |
|---|---|---|---:|---:|---|---|
| `macro_annuel` | `annee` | 2000 → 2026 | 27 | 0 | Oui | **PASS** |
| `macro_trimestriel` | `trimestre` | 2007-Q1 → 2026-Q3 | 79 | 0 | Oui | **PASS** |
| `monetaire_mensuel` | `date` | 2000-01-31 → 2026-12-31 | 324 | 0 | Oui | **PASS** |
| `taux_marches` | `date` | 2000-01-31 → 2026-12-31 | 324 | 0 | Oui | **PASS** |
| `falb_annuel` | `annee` | 2007 → 2025 | 19 | 0 | Oui | **PASS** |
| `projections_officielles` | clé composite (4 cols) | 2026 → 2028 | 53 | 0 | N/A | **PASS** |

