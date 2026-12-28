# Synthèse Sprint 1B — Niveau 1 : Analytique descriptive, décompositions et scénarios 2026–2028 (Partie 1)

**Base de référence** : commit `2163e39` (Sprint 1A clôturé, Gate `GREEN`, 0 cellule modifiée dans `02_clean/`).  
**Règle respectée** : tous les chiffres ci-dessous proviennent strictement des scripts `07_build_composites_1b.py`, `08_analytics_1b.py` et `09_charts_1b.py`.

---

## 1. Livrables générés (`04_outputs/partie1_macro/`)

- **Séries composites (`tables/`)** :
  - `series_composites_mensuel_1b.csv` (`324 × 10`, `2000-01` → `2026-12`) : `ipc_ga_long_composite_pct` (`323` obs. non-NA, comblement explicite des `2` NA BAM `2025-05` = `0,422 %` et `2025-06` = `0,420 %` via HCP Base 2017), `td_reel_pct`, `bdt_10a_reel_pct`.
  - `series_composites_trimestriel_1b.csv` (`79 × 7`, `2007-Q1` → `2026-Q3`) : taux débiteur global réel ex-post séparé strictement entre `pre2018` et `m2018`.
  - `series_composites_annuel_1b.csv` (`27 × 14`, `2000` → `2026`) : `pib_nominal_long_b2014_mdh`, `dette_tresor_pct_pib_b2014_composite`, rétropolations flaguées `is_retropole` (`fbcf_nominal_b2014_retropole_mdh`, facteur `2014 = 0,979420`), `is_retropole_va_na`, et colonne résidu séparée `effet_cf_residu_calc_mdh` pour 2016 (`-12 188,0 MDH`).
- **Tables analytiques (`tables/`)** :
  - `tab_11_cycles_credit_epargne.csv` (`73 × 42`)
  - `tab_12_bam_liquidite_passthrough.csv` (`93 × 44`)
  - `tab_13_synthese_cyclique_scenarios.csv` (`74 × 14`)
- **Graphiques haute résolution 300 DPI (`figures/`)** : `G1_credit_pib_gap.png` à `G9_scenarios_2026_2028.png`.

---

## 2. Faits stylisés majeurs — Section 1.1 : Cycles de crédit, dépôts, épargne & éviction

1. **Cycle du crédit et absence d'excès en 2025 (`G1`, `tab_11`)** :
   - Le ratio `Crédit / PIB` (Base 2014 / WDI) est passé de **`41,35 %` en 2001** à **`76,23 %` en 2014**, culminant à **`83,30 %` en 2020** (choc PIB Covid, `gap = +6,48 pt`), avant de se normaliser à **`72,13 %` en 2024** (`gap = -3,09 pt`) et **`73,14 %` en 2025** (`gap = -1,53 pt`, HP annuel `λ = 100`).
   - Sur base trimestrielle annualisée (`2026-Q2`), le ratio remonte à **`73,87 %`** (`gap λ=1600 = +2,58 pt` vs `gap Bâle III λ=400 000 = -0,98 pt`), reflétant le redémarrage conjoncturel sans bulle structurelle.
   - À fin **octobre 2026**, le crédit total atteint **`1 323 611 MDH`**, en accélération marquée à **`+11,39 %` g.a.** (contre `+4,46 %` en moyenne 2014–2025, soit `+6,94 pt`).

2. **Recomposition du crédit et plateau des CES (`G2`, `tab_11`)** :
   - Par objet (oct. 2026) : équipement **`26,9 %`** (**`+30,1 %` g.a.**), immobilier **`25,2 %`** (`+4,4 %`), trésorerie **`20,5 %`** (`+7,8 %`), consommation **`4,9 %`** (`+5,2 %`).
   - Par agent (oct. 2026) : SNF privées **`38,5 %`**, ménages **`30,8 %`**, autres sociétés financières **`18,0 %`**, SNF publiques **`6,8 %`**.
   - Après le désendettement des CES entre 2001 (`16,76 %`) et 2008 (`5,76 %`), le taux de CES évolue dans un plateau résilient autour de **`8,02 %` en oct. 2026** (vs moyenne 2014–2025 de `7,89 %`, soit `+0,13 pt`).

3. **Déformation de la collecte vers les DAV, baisse du LTD et concurrence OPCVM (`G3`, `tab_11`)** :
   - La part des **dépôts à vue (DAV)** a bondi de **`51,7 %` (2001)** à **`73,7 %` (2025)** et **`73,6 %` (oct. 2026)**, tandis que la part des **DAT** s'est comprimée de **`33,6 %` (2001)** à **`8,4 %` (2025)** (`8,5 %` oct. 2026 ; carnet = `14,2 %`).
   - Le ratio **`LTD` (Crédits / Dépôts)** est revenu de **`100,53 %` (2014)** à **`92,82 %` (2025)** et **`93,06 %` (oct. 2026)** (vs `95,62 %` moy. 2014–2025).
   - La concurrence de l'épargne financière (`OPCVM monétaires + obligataires / M3`) s'est hissée à **`29,13 %` en oct. 2026** (`30,8 %` fin 2025, `32,0 %` fin 2020 vs `25,6 %` fin 2014).

4. **Déficit structurel d'épargne et poids souverain dans les bilans (`G4`, `tab_11`)** :
   - En 2025, l'épargne nationale reste inférieure à l'investissement brut FBC (`-2,44 pt` du PIB ; `-5,51 pt` en 2014 ; `-1,17 pt` en 2020).
   - La part souveraine dans les bilans bancaires s'est redressée sur la décennie : `BDT banques / Total actif` passe de **`10,15 %` (2014)** à **`13,73 %` (2025)** et **`13,26 %` (oct. 2026)** (vs moy. 2014–2025 de `11,33 %`), tandis que `CNAC / M3` ressort à **`17,35 %` (oct. 2026)** (`17,18 %` fin 2025 vs `13,23 %` fin 2014).

---

## 3. Faits stylisés majeurs — Section 1.2 : BAM, liquidité & transmission des taux

1. **Creusement structurel du besoin de liquidité porté par la circulation fiduciaire (`G5`, `tab_12`)** :
   - Le besoin moyen annuel de liquidité bancaire est passé de **`-4,5 MMDH` (2007)** à **`-69,2 MMDH` (2013)**, s'est allégé à **`-14,4 MMDH` (2016)** avant de s'enfoncer à **`-90,4 MMDH` (2020)**, **`-123,0 MMDH` (2024)** et **`-123,9 MMDH` (2025)**.
   - Les interventions moyennes de BAM suivent la même trajectoire : **`138,0 MMDH` en 2025** et **`150,28 MMDH` en déc. 2026** (vs moy. 2014–2025 de `77,54 MMDH`). En 2025, elles se répartissent entre **avances à 7j (`42,6 %`)**, **pensions livrées LT (`32,9 %`)** et **prêts garantis LT (`24,5 %`)**.
   - Le ratio **`CF / M3`** a grimpé de **`17,00 %` (2007)** et **`16,90 %` (2016)** à **`23,74 %` (2025)** et **`24,92 %` (oct. 2026)**, confirmant le rôle moteur du cash dans la dépendance structurelle au refinancement central.

2. **Corridor monétaire resserré et retour d'un taux directeur réel négatif fin 2026 (`G6`, `tab_12`)** :
   - Après la surliquidité `2001–2007` (`TMP < TD`), le corridor `TD / TMP / MONIA` est étroitement piloté par BAM.
   - Le taux directeur réel ex-post a plongé à **`-3,23 %` en moyenne en 2023**, est redevenu positif en **2024 (`+1,84 %`)** et **2025 (`+1,58 %`)**, puis repasse à **`-0,65 %` en nov. 2026** (`TD = 2,25 %`, `IPC = 2,90 %`, vs moy. 2014–2025 de `+0,39 %`).

3. **Repentification marquée de la courbe des BDT (`G7`, `tab_12`)** :
   - Le taux **`BDT 10A`** s'établit à **`3,81 %` fin déc. 2026** (vs moy. 2014–2025 de `3,24 %`, `+0,57 pt`).
   - La pente **`10A − 52s`** se retend fortement à **`+137,7 pb` fin déc. 2026** (moy. annuelle 2026 : `+100,6 pb`, contre `+59,1 pb` en 2025 et `+80,2 pb` en moyenne 2014–2025).
   - Les adjudications BDT restent largement couvertes : **`2,54x` (2024)**, **`2,36x` (2025)** et **`2,96x` (2026)**.

4. **Transmission des taux : compression des marges globales et prime TPME (`G8`, `tab_12`)** :
   - En régime `m2018` (`34` trimestres), le spread médian `taux_deb_global − TD` ressort à **`+263 pb`**, et se comprime à **`+232 pb` en `2026-Q3`** (`taux_deb_global = 4,57 %` vs `TD = 2,25 %`).
   - Par segment (médianes `m2018` vs `TD`) : consommation **`+458 pb`**, TPME privées **`+319 pb`**, immobilier **`+291 pb`**, équipement **`+249 pb`**, trésorerie **`+244 pb`**, GE privées **`+230 pb`**, contre **`+72 pb`** pour les `DAT 12M` et **`-35 pb`** pour le `carnet`.

---

## 4. Positionnement fin 2026 & grille des 3 scénarios 2026–2028 (`G9`, `tab_13`)

### Positionnement cyclique (dernières observations vs moyenne 2014–2025)
- **Croissance** : PIB réel 2025 **`4,86 %`** (`+1,98 pt` vs moy.) ; VA non agricole 2025 **`4,00 %`** (`+1,14 pt`).
- **Taux & inflation** : IPC nov. 2026 **`2,90 %`** (`+1,00 pt`) ; TD **`2,25 %`** (`-0,04 pt`) ; BDT 10A **`3,81 %`** (`+0,57 pt`) ; pente `10A−52s` **`137,7 pb`** (`+57,5 pb`) ; taux débiteur global T3-2026 **`4,57 %`** (`-0,27 pt`).
- **Banques & liquidité** : crédit g.a. oct. 2026 **`+11,39 %`** (`+6,94 pt`) ; CES **`8,02 %`** (`+0,13 pt`) ; LTD **`93,06 %`** (`-2,56 pt`) ; besoin 2025 **`-123,91 MMDH`** (`-52,98 MMDH`) ; interventions BAM déc. 2026 **`150,28 MMDH`** (`+72,73 MMDH`).
- **Finances publiques** : dette du Trésor 2025 **`66,56 %` PIB** (`+2,15 pt`) ; solde budgétaire 2025 **`-3,50 %` PIB** (`+0,84 pt`).

### Grille quantifiée des 3 scénarios (`2026–2028`, entrées Partie 4)

| Variable | Scénario | 2026 | 2027 | 2028 | Ancrage officiel |
|---|---|---:|---:|---:|---|
| Croissance PIB non agricole (%) | **Central** | 2,7 | 4,4 | 4,5 | BAM RPM T4 2026 (HCP BEE : 3,3 / 4,2 ; MEF : 4,2 / 4,0) |
| | **Haussier** | 4,2 | 5,0 | 5,2 | Investissement MEF / CAN-CM2030 |
| | **Baissier** | 2,3 | 2,8 | 3,1 | Ralentissement ext. / consolidation budgétaire |
| Inflation IPC moyenne (%) | **Central** | 0,7 | 2,0 | 1,4 | 2026 : réalisé 11M `0,65 %` + est. déc. / BAM RPM T4 2026 |
| | **Haussier** | 0,7 | 1,7 | 1,5 | 2026 ancré sur 11M ; désinflation maîtrisée 2027–2028 |
| | **Baissier** | 0,8 | 3,2 | 2,6 | 2026 ancré sur 11M ; choc énergie / alimentaire 2027–2028 |
| Taux directeur fin de période (%) | **Central** | 2,25 | 2,25 | 2,25 | Statu quo BAM |
| | **Haussier** | 2,25 | 2,00 | 2,00 | Assouplissement −25 pb |
| | **Baissier** | 2,25 | 2,75 | 2,75 | Resserrement +50 pb anti-inflation |
| Besoin moyen liquidité BAM (MMDH) | **Central** | −136,2 | −145,0 | −155,0 | 2026 = réalisé oct–nov 2026 (BAM RPM T4 p.31) |
| | **Haussier** | −130,0 | −125,0 | −120,0 | Renforcement AOR / moindre fuite CF |
| | **Baissier** | −142,0 | −170,0 | −190,0 | Pression CF & sorties devises |
| Croissance crédit SNF hors ASF (%) | **Central** | 10,0 | 6,7 | 6,7 | Secteur non financier (SNF + ménages, hors ASF = `18,0 %` en oct. 2026) ; BAM RPM T4 2026 |
| | **Haussier** | 11,0 | 8,5 | 8,2 | Cycle d'équipement prolongé (hors ASF) |
| | **Baissier** | 8,5 | 4,2 | 4,5 | Durcissement offre / demande faible (hors ASF) |
| Taux de CES (%) | **Central** | 8,1 | 7,9 | 7,7 | Ancré oct. 2026 (`8,02 %`) |
| | **Haussier** | 7,9 | 7,4 | 7,0 | Amélioration qualité d'actifs |
| | **Baissier** | 8,4 | 9,0 | 9,3 | Stress TPME / immobilier |

---

## 5. Limites méthodologiques et garde-fous respectés

- **Zéro modification de `02_clean/`** : vérifié par `git diff -- 02_clean/` vide et Gate `GREEN` de `06_cross_table_sanity_checks.py`.
- **Rupture enquête taux débiteurs (`2018-Q1`)** : `pre2018` et `m2018` ne sont jamais chaînés ni comparés en niveau brut dans les séries et graphiques.
- **Note `T21` (périmètre `ENF`)** : dans l'enquête BAM `m2018`, la ligne `ENF` inclut les **EEP publiques**, tandis que `GE` et `TPME` couvrent uniquement les **ENF privées**.
- **Comblement documenté des `2` NA BAM (`2025-05/06`)** : effectué uniquement dans la série composite `ipc_ga_long_composite_pct` via HCP Base 2017 (`ipc_source_flag = HCP_B2017_COMBLE_NA_BAM`).
- **FALB `CF 2016`** : laissé **`NA`** dans la série officielle (coquille PDF BAM `RA 2016` p. 272) ; la valeur implicite par résidu (`-12 188,0 MDH`) est isolée dans `effet_cf_residu_calc_mdh` (`is_cf_residu_calc = True`).
- **Colonnes archivées / garde-fous Sprint 1A-FINAL** : `interventions_reprises_7j_moy_mdh`, `interventions_facilites_depots_24h_moy_mdh` et `bdt_30a_pct` sont exclues ; `va_agricole_croiss_wdi_pct` n'est jamais chaînée avec la VA agricole HCP ; `dette_publique_pct_pib_imf` n'est pas utilisée après 2006.
- **Note de fréquence du scénario `besoin_liquidite_moy_bam_mmdh`** : le point `2026 Central` (`-136,2 MMDH`) reprend le réalisé oct–nov 2026 cité dans le RPM T4 2026 (p. 31), la prévision annuelle 2026–2028 n'étant pas publiée par BAM.
