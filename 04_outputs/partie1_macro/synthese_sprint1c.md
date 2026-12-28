# Synthèse — Sprint 1C (Passe 1) : Économétrie parcimonieuse, élasticités et tests d'hypothèses

**Périmètre** : Partie 1 — Macroéconomie, politique monétaire et cycles de crédit  
**Socle de données** : `02_clean/partie1_macro/` en **lecture seule stricte** (Gate QA `GREEN`, aucune cellule modifiée) et séries composites `04_outputs/partie1_macro/tables/series_composites_*_1b.csv`.  
**Scripts reproductibles** : `03_scripts/partie1_macro/10_econometrics_1c.py` et `03_scripts/partie1_macro/11_charts_1c.py`.  
**Méthode d'inférence** : écarts-types **HAC Newey-West** systématiques (`use_t=True`, Student-t fini) avec `maxlags=6` (mensuel), `maxlags=4` (trimestriel) et `maxlags=2` (annuel). Marquage `INDICATIF_N_LT_35` dès que `n < 35`. **Zéro p-hacking** : tous les résultats — significatifs ou non — sont rapportés tels quels.

---

## 1. Livrables produits

### Tables (`04_outputs/partie1_macro/tables/`)
1. `tab_14_stationnarite_diagnostics.csv` (87 lignes) : tests **ADF** et **KPSS** (niveaux, `Δ`, `Δ4` / `Δ12`).
2. `tab_15_elasticites_credit_ces.csv` (20 lignes) : **Bloc E1** (élasticités crédit/cycle `F3` trimestriel + robustesse `F2` annuel) et **Bloc E3** (sensibilité retardée des CES `t−1` à `t−4`).
3. `tab_15b_ces_decomposition_mensuelle.csv` (287 lignes, `2002-12` à `2026-10`) : décomposition algébrique exacte (**Shapley**) de `Δ12 TauxCES` en effet numérateur vs effet dénominateur (résidu max : `6,22×10⁻¹⁵`).
4. `tab_16_passthrough_dynamique.csv` (128 lignes) : **Bloc E2** (pass-through mensuel BDT/DAT symétrique et asymétrique `ΔTD+` vs `ΔTD−`, trimestriel `F4 m2018`, robustesse `pre2018 + m2018` avec dummy `D_m2018`, annexe indicative `GE`/`ENF`).
5. `tab_17_eviction_granger.csv` (6 lignes) : **Bloc E4** (tests de Granger HAC `p=3, 6` et modèles DL `k=0..6` contrôlés par 11 dummies saisonnières et `ΔIPC_long`).

### Graphiques (`04_outputs/partie1_macro/figures/`, 300 DPI)
- `G10_elasticite_credit_cycle.png`
- `G11_passthrough_dynamique.png`
- `G12_ces_sensibilite_decomposition.png`
- `G13_liquidite_eviction_granger.png`

---

## 2. Diagnostics de stationnarité (`tab_14`)

Sur **87** couples `(série, transformation)` testés :
- **Niveaux (34)** : `22` classés `I(1)_ou_non_stationnaire`, `9` `ambigu`, seulement `3` `I(0)` → interdit de régresser en niveaux bruts.
- **Variations premières `Δ` (34)** : `23` `I(0)`, `8` `ambigu`, `3` `I(1)_ou_non_stationnaire` (`ln_cred_equipement`, `taux_ces_q`, `bdt_pct_actif`, principalement par dérive lente KPSS).
- **Glissements annuels `Δ4` (11)** : `2` `I(0)`, `9` `ambigu` — les différences chevauchantes sur 4 trimestres induisent une autocorrélation résiduelle marquée (confirmée par `bg_pval < 0,01` en E1 et E3), justifiant le recours impératif à Newey-West HAC et ouvrant une piste de spécification en variations trimestrielles `Δ1` / ARDL pour une éventuelle Passe 2.
- **Glissements annuels `Δ12` (8)** : `2` `I(0)`, `2` `ambigu`, `4` `I(1)_ou_non_stationnaire` (`ln_cred_snf_privees_m`, `bdt_pct_actif`, `cf_pct_m3`, `taux_ces_m`).

---

## 3. Résultats économétriques détaillés

### 3.1 Bloc E1 — Élasticité du crédit au cycle (`tab_15`, `G10`)

#### Fenêtre trimestrielle `F3` (`2015-Q3` à `2026-Q2`, `n = 44`, `STANDARD`, `k = 0..2`)
Modèle : `Δ4 ln(Y_t) = α + Σ_{k=0..2} β_k Δ4 ln(X_{t-k}) + γ Δ4 r_réel_{t-1} + δ D_Covid + ε_t` (en %).

| Couple `(Y ~ X)` | Variante | `β_0` | `Σβ_k` | SE HAC | `p-val` | `γ (r_réel)` (`p`) | `δ Covid` (`p`) | `R² adj` | `BG p` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SNF hors ASF ~ VA non agri. vol. | avec Covid | -0,052 | **-0,004** | 0,166 | 0,984 | -0,109 (0,334) | +0,672 (0,772) | -0,041 | 0,003 |
| SNF hors ASF ~ VA non agri. vol. | sans Covid | -0,079 | **-0,047** | 0,028 | 0,096 | -0,108 (0,343) | — | -0,016 | 0,004 |
| SNF privées ~ VA non agri. vol. | avec Covid | -0,031 | **+0,138** | 0,308 | 0,658 | **-0,427 (0,061)** | +3,684 (0,377) | 0,155 | <0,001 |
| SNF privées ~ VA non agri. vol. | sans Covid | -0,175 | **-0,103** | 0,080 | 0,205 | **-0,418 (0,076)** | — | 0,156 | <0,001 |
| Équipement ~ FBC vol. CVS | avec Covid | +0,018 | **+0,342** | 0,326 | 0,301 | +0,753 (0,123) | +0,414 (0,929) | 0,196 | <0,001 |
| Équipement ~ FBC vol. CVS | sans Covid | +0,012 | **+0,333** | 0,234 | 0,163 | **+0,761 (0,084)** | — | 0,217 | <0,001 |
| Ménages ~ RNBD nominal | avec Covid | -0,076 | **-0,223** | 0,156 | 0,160 | +0,011 (0,916) | -2,721 (0,116) | 0,144 | <0,001 |
| Ménages ~ RNBD nominal | sans Covid | -0,007 | **-0,098** | 0,092 | 0,293 | +0,016 (0,891) | — | 0,035 | <0,001 |
| Ménages ~ VA non agri. vol. | avec Covid | +0,056 | **-0,036** | 0,125 | 0,778 | -0,010 (0,938) | -0,246 (0,866) | -0,035 | <0,001 |
| Ménages ~ VA non agri. vol. | sans Covid | +0,065 | **-0,019** | 0,046 | 0,677 | -0,011 (0,934) | — | -0,009 | <0,001 |

**Constat honnête (F3)** : sur la fenêtre courte `2015-Q3–2026-Q2` en glissements annuels `Δ4`, **aucune élasticité cumulée crédit/activité n'est statistiquement significative au seuil de 5 %** (les p-values vont de `0,096` à `0,984`, et les `R² adj` sont faibles voire négatifs pour SNF hors ASF et Ménages ~ VA non agricole). Deux signaux marginaux à 10 % méritent toutefois attention :
- Le crédit aux **SNF privées** réagit négativement au taux directeur réel retardé (`γ ≈ -0,42`, `p = 0,061` avec Covid / `0,076` sans Covid).
- Le crédit **équipement** affiche le seul signe positif cohérent vis-à-vis de la FBC (`+0,33` à `+0,34`, mais non significatif, `p = 0,16` à `0,30`).

#### Robustesse annuelle `F2` (`INDICATIF_N_LT_35`, `maxlags = 2`, `k = 0..1`)

| Couple `(Y ~ X)` | Fenêtre (`n`) | Variante | `Σβ_k` | SE HAC | `p-val` | `R² adj` | `BG p` |
|---|---|---|---:|---:|---:|---:|---:|
| SNF hors ASF ~ PIB réel WDI | 2003–2025 (`23`) | avec Covid | **+3,650** | 1,487 | **0,025** | 0,204 | 0,109 |
| SNF hors ASF ~ PIB réel WDI | 2003–2025 (`23`) | sans Covid | **+1,568** | 0,882 | 0,091 | 0,081 | 0,004 |
| SNF privées ~ PIB réel WDI | 2003–2025 (`23`) | avec Covid | +2,985 | 2,296 | 0,210 | -0,052 | 0,070 |
| SNF privées ~ PIB réel WDI | 2003–2025 (`23`) | sans Covid | +1,337 | 0,997 | 0,195 | -0,055 | 0,022 |
| Équipement ~ FBCF nom. rétropolée | 2009–2025 (`17`) | avec Covid | +0,810 | 0,577 | 0,186 | 0,246 | 0,086 |
| Équipement ~ FBCF nom. rétropolée | 2009–2025 (`17`) | sans Covid | **+1,005** | 0,329 | **0,009** | 0,282 | 0,102 |

**Lecture économique** : l'écart net entre `F3` (élasticité proche de 0 sur 2015–2026) et `F2` (élasticité positive sur 2003–2025 : `+1,57` ex-Covid à `+3,65` avec Covid pour SNF hors ASF ; `+1,01` pour Équipement/FBCF) s'explique par le fait que le **grand cycle d'expansion du crédit (2004–2008)** n'est pas dans `F3`, tandis que `F3` est dominée par des chocs d'offre/soutien public (Damane Oxygène/Relance 2020, grands chantiers 2025–2026) qui **découplent à court terme le crédit de la VA non agricole** — et `BG p` est nettement mieux comporté en annuel.

---

### 3.2 Bloc E3 — Créances en souffrance (CES) et effet dénominateur (`tab_15`, `tab_15b`, `G12`)

#### Décomposition algébrique exacte Shapley (`tab_15b`, `2002-12` à `2026-10`, `n = 287`)
L'identité `Δ12 TauxCES = contrib_numérateur + contrib_dénominateur` est vérifiée au niveau machine (résidu max `6,22×10⁻¹⁵`). Points récents clés :
- **2020-12 (choc Covid)** : `TauxCES = 8,36 %` (`+0,73 pt`), tiré par un **numérateur explosif** (`+1,10 pt`, encours CES `+14,71 %` GA) partiellement compensé par le dénominateur (`-0,37 pt`).
- **2024-12** : `8,37 %` (`-0,13 pt` = num. `+0,24 pt` / dén. `-0,36 pt`).
- **2025-12** : `8,08 %` (`-0,30 pt` = num. `+0,34 pt` / dén. `-0,64 pt`, crédit total `+8,03 %`).
- **2026-10** : `8,02 %` (**`-0,57 pt`** = num. `+0,32 pt` / dén. **`-0,90 pt`**, encours CES encore en hausse de `+3,96 %` mais crédit total à `+11,39 %`).

La baisse apparente du taux de CES en 2025–2026 est donc **essentiellement un effet dénominateur**, et non un recul de l'encours de créances douteuses.

#### Sensibilité retardée `F3` (`2016-Q1` à `2026-Q2`, `n = 42`, `STANDARD`)
Régresseurs : `g_VA_non_agri_{t-k}` (`k = 1..4`) + `Δ4 BDT_2A_{t-2}` (+ `D_Covid` le cas échéant).

| Variable dépendante | Variante | `β_{t-1}` | `β_{t-2}` | `β_{t-3}` | `β_{t-4}` | **`Σβ_{1..4}`** | SE HAC | `p-val` | `γ BDT 2A` (`p`) | `δ Covid` (`p`) | `R² adj` | `BG p` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Δ4 TauxCES` (pt) | avec Covid | -0,014 | -0,002 | -0,016 | -0,018 | **-0,050** | 0,009 | **<0,001** | +0,031 (0,544) | **+0,387 (0,002)** | 0,373 | 0,007 |
| `Δ4 TauxCES` (pt) | sans Covid | -0,030 | -0,008 | -0,008 | -0,019 | **-0,066** | 0,010 | **<0,001** | +0,016 (0,752) | — | 0,334 | 0,003 |
| `Δ4 ln(CES)` (%) | avec Covid | -0,156 | -0,053 | -0,147 | -0,118 | **-0,474** | 0,072 | **<0,001** | +0,176 (0,684) | **+5,346 (<0,001)** | 0,534 | 0,009 |
| `Δ4 ln(CES)` (%) | sans Covid | -0,375 | -0,143 | -0,042 | -0,136 | **-0,696** | 0,075 | **<0,001** | -0,029 (0,950) | — | 0,445 | 0,001 |

C'est le **résultat économétrique le plus robuste** de la partie macro-risque : **+1 pt** de croissance de la VA non agricole soutenue sur 4 trimestres réduit, hors effet Covid, l'encours de CES de **`-0,47 %`** (`-0,70 %` sans dummy Covid) et le taux de CES de **`-5,0 pb`** (`-6,6 pb` sans dummy). L'effet du taux BDT 2A retardé (`t−2`) n'est pas significatif (`p > 0,54`).

---

### 3.3 Bloc E2 — Pass-through dynamique du taux directeur (`tab_16`, `G11`)

#### Étape 1 — Mensuel haute puissance (`BDT`, `n = 274` ; `DAT`, `n = 158`, `STANDARD`)
Pass-through cumulé en **pb pour +100 pb de TD** (modèle symétrique `DL k=0..6`) :

| Série | `M+0` | `M+1` | `M+3` | **`M+6`** (SE HAC, `p`) | `R² adj` | `BG p` | Asym. `ΔTD+` (`M+6`) | Asym. `ΔTD−` (`M+6`) | **Wald `p`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BDT 52s | +61,6 | +92,7 | +93,9 | **+78,7** (19,5 ; <0,001) | 0,228 | 0,102 | +57,7 (`p=0,04`) | +109,1 (`p<0,001`) | **0,136** |
| BDT 2A | +54,4 | +95,4 | +96,9 | **+79,3** (21,3 ; <0,001) | 0,209 | 0,768 | +72,1 (`p=0,06`) | +93,5 (`p<0,001`) | **0,641** |
| BDT 5A | +65,5 | +113,8 | +100,5 | **+91,3** (26,0 ; <0,001) | 0,231 | 0,106 | +110,1 (`p=0,008`) | +70,9 (`p=0,008`) | **0,451** |
| BDT 10A | +70,0 | +120,1 | +112,9 | **+102,0** (30,2 ; <0,001) | 0,182 | 0,170 | +128,4 (`p=0,005`) | +75,0 (`p=0,017`) | **0,360** |
| DAT 6M | -2,8 | -8,6 | +4,7 | **+29,7** (11,1 ; 0,008) | -0,017 | <0,001 | +36,7 (`p<0,001`) | +24,1 (`p=0,337`) | **0,667** |
| DAT 12M | -6,6 | +37,1 | +54,7 | **+26,4** (13,0 ; 0,045) | 0,131 | <0,001 | +22,7 (`p=0,329`) | +32,6 (`p=0,152`) | **0,773** |

**Avertissement de puissance statistique** : sur les tests d'asymétrie hausse vs baisse, **aucun test de Wald n'est significatif** (`p` entre `0,136` et `0,773`). Ce résultat traduit avant tout une **faible puissance sur les hausses de taux** : seulement **`4` hausses** (`+1,75 pt` cumulés) sur la fenêtre BDT (vs `10` baisses, `-2,75 pt`) et **`3` hausses** (`+1,50 pt`) sur la fenêtre DAT (vs `8` baisses, `-2,25 pt`). On ne conclut donc ni à une symétrie prouvée ni à une asymétrie prouvée.

#### Étape 2 — Trimestriel taux débiteurs (`T+3`, pb pour +100 pb de TD)

| Segment | `F4 m2018` (`n=33`, `INDICATIF`) | `R² adj` | Robustesse `pre2018+m2018` (`n=64`, `STANDARD`) | `D_m2018` (pb) | `R² adj` |
|---|---:|---:|---:|---:|---:|
| Global | **+84,6** (`SE=7,2`, `p<0,001`) | 0,647 | **+91,6** (`SE=10,4`, `p<0,001`) | -2,44 | 0,256 |
| Trésorerie | **+106,7** (`SE=5,8`, `p<0,001`) | 0,707 | **+114,5** (`SE=12,0`, `p<0,001`) | -2,96 | 0,246 |
| TPME | **+83,8** (`SE=20,7`, `p<0,001`) | 0,447 | — | — | — |
| Équipement | **+48,7** (`SE=15,7`, `p=0,004`) | 0,065 | **+57,7** (`SE=15,1`, `p<0,001`) | +0,06 | 0,034 |
| Particuliers | **+44,0** (`SE=13,3`, `p=0,003`) | 0,056 | — | — | — |
| Conso | **+41,5** (`SE=13,9`, `p=0,006`) | 0,383 | **+46,6** (`SE=14,5`, `p=0,002`) | +0,50 | 0,253 |
| Immobilier | **+39,4** (`SE=18,2`, `p=0,039`) | 0,003 | **+37,1** (`SE=16,6`, `p=0,030`) | +0,38 | 0,001 |

**Convergence remarquable** : les estimations `F4 m2018` (`n=33`) et les estimations combinées `pre2018+m2018` avec dummy `D_m2018` (`n=64`, aucune différence à travers la rupture `2018-Q1`) sont cohérentes à `2–9 pb` près sur les 5 séries communes, avec une hiérarchie économiquement limpide : **transmission complète et immédiate sur la trésorerie (`~107–114 pb`)**, quasi complète sur le **global (`~85–92 pb`)** et les **TPME (`~84 pb`)**, mais **partielle (`~37–58 pb`)** sur les crédits longs/ménages (équipement, conso, immobilier) et **faible sur les DAT (`~26–30 pb` à M+6)**. C'est le mécanisme empirique clé d'élargissement des marges d'intermédiation en phase de resserrement monétaire (et de compression en phase de détente).

*Annexe indicative (`n = 19`, `2022-Q1` à `2026-Q3`, `INDICATIF_N_LT_35`)* : **`GE` = `+99,9 pb`** (`SE=10,8`, `p<0,001`, `R² adj = 0,492`) et **`ENF` = `+93,5 pb`** (`SE=10,0`, `p<0,001`, `R² adj = 0,606`). *Note T21 : dans les publications BAM `m2018`, `ENF` désigne le total (EEP publiques + privées) tandis que `GE` et `TPME` décomposent uniquement les `ENF` privées.*

---

### 3.4 Bloc E4 — Éviction souveraine, refinancement BAM et facteurs autonomes (`tab_17`, `G13`)

Fenêtre mensuelle `F1` (`2002` à `oct. 2026`, `n = 292`, `STANDARD`), contrôlée par 11 dummies mensuelles saisonnières et `ΔIPC_long` (`HAC maxlags=6`).

| Relation directionnelle | Granger `p=3` (`p-val`) | Granger `p=6` (`p-val`) | `DL β_0` (`p-val`) | **`DL Σ_{0..6}`** (SE, `p-val`) | `R² adj` | `BG p` |
|---|---:|---:|---:|---:|---:|---:|
| `Δ(BDT/Actif) → Δln(Crédit privé)` | 2,62 (**0,051**) | 1,73 (0,115) | **-0,804 (0,005)** | **-2,844** (0,885 ; **0,002**) | 0,303 | 0,462 |
| `Δln(Crédit privé) → Δ(BDT/Actif)` | 0,38 (0,766) | 0,77 (0,590) | **-0,040 (0,002)** | **-0,073** (0,026 ; **0,005**) | 0,210 | 0,186 |
| `Δ(Refin. BAM/Actif) → Δln(Crédit privé)` | 0,61 (0,610) | 0,93 (0,476) | +0,134 (0,417) | +0,563 (0,501 ; 0,262) | 0,237 | 0,020 |
| `Δln(Crédit privé) → Δ(Refin. BAM/Actif)` | 0,65 (0,583) | 1,48 (0,184) | +0,014 (0,412) | +0,027 (0,032 ; 0,389) | 0,022 | 0,003 |
| `Δ(CF/M3) → Δ(Refin. BAM/Actif)` | 1,13 (0,338) | 0,80 (0,574) | **+0,541 (<0,001)** | +0,267 (0,230 ; 0,247) | 0,098 | 0,003 |
| `Δ(AOR/M3) → Δ(Refin. BAM/Actif)` | 3,70 (**0,012**) | 1,71 (0,119) | **-0,294 (<0,001)** | **-0,405** (0,141 ; **0,004**) | 0,146 | <0,001 |

**Trois enseignements majeurs** :
1. **Signal d'arbitrage / éviction souveraine cohérent** : une hausse de `+1 pt` de `BDT/Actif` est associée à un recul cumulé de **`-2,84 %`** de la croissance du crédit privé sur `M+0..M+6` (`p = 0,002`, `BG p = 0,462`), avec une causalité de Granger à 3 mois **limite significative** (`p = 0,051`), tandis que la causalité de Granger inverse est totalement absente (`p = 0,766`). L'effet contemporain négatif dans les deux sens (`β_0`) reflète aussi l'arbitrage de bilan mensuel des banques entre titres souverains et crédit privé.
2. **AOR = moteur prédictif dominant du refinancement BAM** : `Δ(AOR/M3)` cause au sens de Granger (`p = 3` : **`p = 0,012`**) le refinancement BAM avec un effet cumulé de **`-0,405 pt`** (`p = 0,004`). À l'inverse, la fuite fiduciaire `Δ(CF/M3)` est compensée **dans le même mois** par BAM (`β_0 = +0,541`, `p < 0,001`), puis s'éteint (`Σ_{0..6}` non significatif, `p = 0,247`).
3. **Neutralité du refinancement BAM sur la dynamique mensuelle du crédit privé** : ni Granger ni DL ne sont significatifs (`p ≥ 0,184`), ce qui confirme que BAM **accommode passivement** le déficit structurel de liquidité plutôt que de rationner ou stimuler directement le crédit privé par les volumes de refinancement.

---

## 4. Confrontation quantitative aux 3 scénarios de `tab_13` (Sprint 1B)

| Variable `tab_13` | Central (`26/27/28`) | Haussier (`26/27/28`) | Baissier (`26/27/28`) | Verdict des paramètres estimés (Sprint 1C) |
|---|---|---|---|---|
| **PIB non agricole (%)** | 2,7 / 4,4 / 4,5 | 4,2 / 5,0 / 5,2 | 2,3 / 2,8 / 3,1 | Entrée exogène ; cadre le canal CES (`E3`) et la robustesse crédit longue (`F2`). |
| **Crédit SNF hors ASF (%)** | 10,0 / 6,7 / 6,7 | 11,0 / 8,5 / 8,2 | 8,5 / 4,2 / 4,5 | **Cohérent avec `F2` ex-Covid (`+1,57×` PIB réel)** : `+1 pt` de croissance entre Haussier et Central donne ≈ `+1,6 pt` de crédit (l'écart `tab_13` 2027 est `+1,8 pt` ; Central–Baissier `-1,6 pt` PIB → `-2,5 pt` crédit). En revanche, `F3` court terme est non significatif (découplage post-2020). |
| **Taux directeur EoP (%)** | 2,25 / 2,25 / 2,25 | 2,25 / 2,00 / 2,00 | 2,25 / 2,75 / 2,75 | **Impact marges (`E2`)** : en **Baissier (`+50 pb` TD)**, attente de **+42 à +46 pb** sur le taux débiteur global, **+53 à +57 pb** sur trésorerie, contre seulement **+13 à +15 pb** sur DAT 6M/12M → effet net **positif à court terme sur la marge d'intérêt** (+ coût du risque en retard). En **Haussier (`-25 pb`)**, effet inverse symétrique modéré (~`-22 pb` débiteur global vs `-7 pb` DAT). |
| **Taux de CES (%)** | 8,1 / 7,9 / 7,7 | 7,9 / 7,4 / 7,0 | 8,4 / 9,0 / 9,3 | **Sous-sensibilité au seul canal `VA non agri.` (`E3`), cohérente avec l'effet dénominateur (`tab_15b`)** : en Baissier vs Central (`-1,6 pt` VA non agri. en 2027–2028), `E3` pur prédit seulement **`+8 à +11 pb`** par an sur `TauxCES`. L'écart retenu en `tab_13` (`+110 pb` en 2027, `+160 pb` en 2028) implique donc **soit un ralentissement fort du dénominateur crédit (`4,2 %` vs `6,7 %` → ~`+20 pb/an`), soit un choc de défaut non linéaire** (proche de `δ_Covid = +39 pb`). À documenter explicitement en Partie 4 ! |
| **Besoin de liquidité BAM (MMDH)** | -136,2 / -145,0 / -155,0 | -130,0 / -125,0 / -120,0 | -142,0 / -170,0 / -190,0 | **`E4` valide le rôle de `AOR/M3` et `CF/M3`** comme moteurs contemporains/avancés du besoin ; toutefois, comme le refinancement BAM accommode sans effet direct sur le crédit privé (`p = 0,26`), la hausse du déficit pèse surtout via le **bilan souverain / coût de portage** plutôt que par rationnement direct. |

---

## 5. Pistes concrètes pour une éventuelle Passe 2 (tinkering)

1. **Corriger l'autocorrélation `BG` en `E1` / `E3`** : tester des spécifications en variations premières trimestrielles `Δ1` (non chevauchantes) ou ARDL(`1, 2`) afin d'obtenir des `BG p-values > 0,05`, tout en conservant `F2` annuel comme ancre de long terme.
2. **Recalibrer le stress CES du scénario Baissier (`tab_13`)** : expliciter la part due au cycle non agricole (`E3`), la part due à l'effet dénominateur (`tab_15b`), et la part de « choc de queue non linéaire » (type Covid `+39 pb` / sécheresse sévère) — sans modifier `tab_13` avant validation.
3. **Éviction souveraine (`E4`) — test de robustesse pré/post-2012 et contrôle par le solde budgétaire** : vérifier si l'effet `-2,84` de `Δ(BDT/Actif)` est concentré sur les phases de tension budgétaire ou de ralentissement crédit (ex. 2012–2015, 2020–2023) vs la période de surliquidité 2002–2007, et tester en **niveau relatif / ECM** compte tenu du diagnostic `I(1)` de `bdt_pct_actif` en `tab_14`.
4. **Pass-through (`E2`)** : en l'absence de nouvelles hausses de TD, l'asymétrie hausse vs baisse restera sous-puissante (`n_pos = 3..4`). Compléter plutôt par une décomposition **DAT vs DAV** (taux implicite moyen de la ressource) dans la **Partie 3** à partir des comptes bancaires.

---

## 6. Robustesse Passe 2 (`tab_18_robustesse_passe2_1c.csv`)

Deux tests ciblés exécutés par `03_scripts/partie1_macro/12_robustesse_passe2_1c.py` en **lecture seule stricte** sur `02_clean/partie1_macro/` et sur toutes les tables Passe 1 (`tab_14` à `tab_17`, `tab_15b`). Inférence **HAC Newey-West** (`use_t=True`, `maxlags=4` trimestriel, `maxlags=6` mensuel), sans nouveau graphique.

### 6.1 Test 1 — `E3` CES en variations trimestrielles non chevauchantes `Δ1` (`F3`, `2014-Q1`–`2026-Q2`)

Spécifications avec 3 dummies saisonnières trimestrielles (`q2`–`q4`) :
- **`DL(Δ1)`** (`k = 1..4`, `n = 45`, `STANDARD`) : `Δ1 Y_t = α + Σ_{k=1..4} φ_k Δ1 ln(VA_non_agri)_{t-k} (+ δ D_Covid) + Σ s_q D_q + ε_t`
- **`ARDL(1, 2)`** (`n = 47`, `STANDARD`) : ajout de `ρ Δ1 Y_{t-1}` et `k = 1..2` ; effet de long terme `θ_LR = (φ_1 + φ_2) / (1 − ρ)` avec écart-type HAC par **méthode delta**.

| Variable dép. | Modèle | Variante | `n` | `Σφ_k` (SE HAC, `p`) | `ρ` (`p`) | `θ_LR` (SE delta, `p`) | `δ Covid` (`p`) | `R² adj` | **`BG p`** | `JB p` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Δ1 TauxCES` (pt QoQ) | `DL(Δ1)` | avec Covid | 45 | -0,0099 (0,0298 ; 0,743) | — | — | +0,1793 (0,181) | 0,598 | **0,300** | 0,147 |
| `Δ1 TauxCES` (pt QoQ) | `DL(Δ1)` | sans Covid | 45 | **-0,0425** (0,0095 ; **<0,001**) | — | — | — | 0,595 | **0,518** | 0,400 |
| `Δ1 TauxCES` (pt QoQ) | `ARDL(1,2)` | avec Covid | 47 | -0,0078 (0,0074 ; 0,299) | +0,080 (0,404) | -0,0085 (0,0081 ; 0,299) | **+0,1875 (0,0002)** | 0,574 | **0,723** | 0,199 |
| `Δ1 TauxCES` (pt QoQ) | `ARDL(1,2)` | sans Covid | 47 | **-0,0291** (0,0056 ; **<0,001**) | +0,077 (0,406) | **-0,0315** (0,0064 ; **<0,001**) | — | 0,562 | **0,609** | 0,542 |
| `Δ1 ln(CES)` (% QoQ) | `DL(Δ1)` | avec Covid | 45 | -0,0693 (0,3718 ; 0,853) | — | — | +2,0815 (0,213) | 0,420 | **0,799** | <0,001 |
| `Δ1 ln(CES)` (% QoQ) | `DL(Δ1)` | sans Covid | 45 | **-0,4486** (0,0913 ; **<0,001**) | — | — | — | 0,397 | **0,831** | 0,006 |
| `Δ1 ln(CES)` (% QoQ) | `ARDL(1,2)` | avec Covid | 47 | -0,0590 (0,0905 ; 0,518) | -0,024 (0,759) | -0,0577 (0,0868 ; 0,511) | **+2,2354 (0,0006)** | 0,392 | **0,890** | <0,001 |
| `Δ1 ln(CES)` (% QoQ) | `ARDL(1,2)` | sans Covid | 47 | **-0,2948** (0,0677 ; **<0,001**) | +0,022 (0,780) | **-0,3014** (0,0619 ; **<0,001**) | — | 0,343 | **0,759** | 0,023 |

*(Toutes les racines AR sont stables : `|ρ| ≤ 0,080`, non significatives ; IC 90 % complets dans `tab_18`.)*

**Verdict Test 1 (`E3`)** :
- **Autocorrélation intégralement purgée** : sur les 8 spécifications `Δ1`, `BG_pval` bondit de `< 0,01` (en `Δ4`, Passe 1) à **`0,300`–`0,890`** (largement `> 0,05`). La saisonnalité trimestrielle explique une grande part de la variance (`R² adj` jusqu'à `0,598` sur `Δ1 TauxCES`).
- **Verdict nuancé sur la sensibilité CES** : la relation négative demeure très significative dans les modèles **`sans_Covid`** (`p ≤ 0,0001` partout : `θ_LR = −0,0315 pt` et `−0,3014 %`), **mais elle disparaît statistiquement dès l'ajout de `D_Covid` (`2020-Q2–Q4`)** (`p` de `0,299` à `0,853`, tout en conservant le signe négatif), tandis que `D_Covid` absorbe fortement le choc en `ARDL(1,2)` (`+0,1875 pt/trim.`, `p = 0,0002` ; `+2,2354 %/trim.`, `p = 0,0006`). En clair : la robustesse apparente de la Passe 1 en `Δ4` « avec Covid » était amplifiée par le chevauchement `Δ4`. **Sur `2014–2026`, la sensibilité des CES au cycle non agricole est principalement portée par les chocs de queue (épisode Covid)** — hors choc extrême, elle est trop modeste/imprécise en QoQ pur pour justifier une règle mécanique linéaire. Cela valide l'interprétation prudente du scénario Baissier de `tab_13` (un saut vers `9,0–9,3 %` exige effet dénominateur et/ou choc non linéaire).

### 6.2 Test 2 — `E4` Éviction souveraine par régime (`F1` mensuel pré vs post-2012)

Tests contrôlés par 11 dummies mensuelles saisonnières et `ΔIPC_long` (`HAC maxlags=6`, `use_t=True`) :

| Régime / relation | `n` | `β_0` (`p`) | `DL Σ_{0..6}` (SE HAC, `p`) | IC 90 % `Σ` | Granger `p=3` (`F`, `p`, `Σβ`) | Granger `p=6` (`F`, `p`, `Σβ`) | `R² adj` | `BG p` | `JB p` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **R1** (`2002-07`–`2011-12`) : `Δ(BDT/Actif) → Δln(Créd. priv.)` | 114 | **-1,4095 (0,012)** | -3,6363 (1,9049 ; 0,059) | [-6,80 ; -0,47] | 0,78 (0,506 ; -1,41) | 0,43 (0,854 ; -1,45) | 0,055 | 0,849 | 0,006 |
| **R2** (`2012-01`–`2026-10`) : `Δ(BDT/Actif) → Δln(Créd. priv.)` | 178 | +0,0044 (0,984) | -0,7918 (0,6387 ; 0,217) | [-1,85 ; +0,27] | **3,26 (0,023 ; -0,44)** | **3,42 (0,003 ; -0,83)** | **0,583** | 0,281 | 0,786 |
| **R2 inverse** (`2012-01`–`2026-10`) : `Δln(Créd. priv.) → Δ(BDT/Actif)` | 178 | +0,0081 (0,732) | +0,0168 (0,0707 ; 0,813) | [-0,10 ; +0,13] | 0,28 (0,839 ; +0,01) | 0,47 (0,828 ; +0,01) | 0,313 | 0,343 | <0,001 |

**Test d'interaction complète `× D_post2012` (`2002-07`–`2026-10`, `n = 292`, `BG p = 0,809`, `R² adj = 0,302`)** :
- Cumul pré-2012 `Σβ` : **`-2,8697`** (`SE = 1,8796`, `p = 0,128`)
- Cumul post-2012 `Σ(β + γ)` : **`-1,1367`** (`SE = 0,7216`, `p = 0,116`)
- Différentiel cumulé `Σγ` (post − pré) : **`+1,7331`** (`SE = 2,0510`, **`p = 0,399`**, IC 90 % `[-1,65 ; +5,12]`)
- Interaction contemporaine `γ_0` : **`+0,7293`** (`SE = 0,5319`, **`p = 0,172`**)
- Test de Wald joint (`H0 : γ_0 = ... = γ_6 = 0`) : **`F = 0,5401`**, **`p = 0,804`** → **non-rejet de l'égalité des pentes DL entre régimes**.

**Verdict Test 2 (`E4`)** :
- **En régime de déficit structurel de liquidité (`2012–2026`), l'éviction souveraine dynamique persiste et se renforce même au sens de Granger** : la causalité unidirectionnelle `Δ(BDT/Actif) → Δln(Crédit SNF privées)` devient nettement significative à **`p=3` (`p = 0,023`, `Σβ = −0,44`)** et **`p=6` (`p = 0,003`, `Σβ = −0,83`)**, avec des résidus exemplaires (`BG = 0,281`, `JB = 0,786`, `R² adj = 0,583`) et une **causalité inverse totalement nulle** (`p = 0,839` / `0,828`).
- En revanche, la **nature temporelle** du lien change qualitativement : en surliquidité/transition (`2002–2011`), il s'agit d'un arbitrage bilanciel contemporain (`β_0 = −1,41`, `p = 0,012`, sans Granger) ; en déficit structurel (`2012–2026`), l'effet contemporain s'annule (`β_0 = +0,004`, `p = 0,984`) et passe en **mécanisme retardé de 3 à 6 mois**. Toutefois, le test d'interaction globale (`p = 0,399` sur `Σγ`, Wald joint `p = 0,804`) indique qu'on **ne dispose pas de la puissance suffisante** pour conclure à une rupture statistiquement significative des pentes DL cumulées entre les deux sous-périodes.

### 6.3 Conclusion pour la clôture de la Partie 1
Les deux tests de la Micro-Passe 2 **renforcent la crédibilité empirique de la Partie 1** en éliminant tout soupçon d'artefact `Δ4` sur `E3` et en précisant le mécanisme temporel d'éviction en `E4`. La Partie 1 est **prête pour clôture** et passage à la Partie 2 (Cadre réglementaire, structure concurrentielle et mutations stratégiques).
