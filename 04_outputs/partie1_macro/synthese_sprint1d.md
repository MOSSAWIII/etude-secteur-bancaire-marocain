# Synthèse — Sprint 1D-2 : Enrichissement analytique de la Partie 1

**Périmètre** : exploitation des 8 tables propres du Sprint 1D-1 (`02_clean/partie1_enrichissement/`, commit `ee5915b`, QA Gate `GREEN`).  
**Isolation stricte** : `02_clean/` et l'ensemble des livrables `1A–1C` (`tab_11` à `tab_18`, `G1` à `G13`) restent en **lecture seule stricte**.  
**Scripts reproductibles** : `03_scripts/partie1_macro/15_analysis_1d.py` et `03_scripts/partie1_macro/16_charts_1d.py`.

---

## 1. Livrables produits

### Tables de synthèse (`04_outputs/partie1_macro/tables/`)
- `tab_19_ces_risque_net_1d.csv` (12 lignes, `2014–2025`) : ventilation CES, taux de couverture, risque net non provisionné (`encours − provisions`).
- `tab_20_secteurs_participatif_1d.csv` (18 lignes) : branches productives `BAM T15` (`2026-Q3` vs `2019-Q4`) et trajectoire de la finance participative (`2018–oct. 2026`).
- `tab_21_detenteurs_bdt_1d.csv` (17 lignes) : structure de détention de la dette intérieure sur **deux périmètres strictement séparés** (`BAM_comptes_patrimoine` `2014–2025` vs `DTFE_BDT_adjudication` `2021–2025`).
- `tab_22_exterieur_climat_1d.csv` (20 lignes) : moteurs des AOR (`2010–2025`) et comparaison objective `Sécheresse` vs `Normal` (`2007–2025` et `2015–2025` Base 2014).
- `tab_23_benchmark_chantiers_1d.csv` (43 lignes) : benchmark international (hors `cash/M3`, `annee_ref` exacte) et calendrier des chantiers `2026–2030` (`EEP` macro isolée).

### Graphiques haute résolution (`04_outputs/partie1_macro/figures/`, 300 DPI)
- `G14_ces_ventilation_couverture.png`
- `G15_credit_secteurs_participatif.png`
- `G16_detenteurs_bdt_structure.png`
- `G17_aor_moteurs_canal_climatique.png`
- `G18_benchmark_international_chantiers.png`

---

## 2. Principaux résultats analytiques

### 2.1 Qualité d'actifs & risque net non provisionné (`tab_19`, `G14`)
- Sur base sociale `BAM DSB 2025`, les CES des banques atteignent **`102,3 MMDH`** (**`8,3 %`**, en léger recul de `-10 pb` vs `2024`), mais masquent une sinistralité nettement plus élevée sur les **entreprises non financières (`11,2 %`, EC)** que sur les **ménages (`10,4 %`, EC)** (`+80 pb` d'écart).
- Le coussin de provisions atteint **`69,4 MMDH`** (**`68 %`** globalement ; **`71 %`** sur ENF vs **`65 %`** sur ménages, mieux garantis par des hypothèques).
- **Risque net non provisionné (`2025`) : `32,9 MMDH`**, soit **`2,62 %` du crédit bancaire total** (contre `20,1 MMDH` en `2018`, `+64 %` en 7 ans). En lien direct avec **1C (`E3` Passe 2)**, ce matelas non couvert reste sensible aux chocs de queue (type Covid) et au dénominateur crédit : dans le scénario **Baissier (`tab_13`, CES à `9,0–9,3 %`)**, la pression sur le coût du risque bancaire (Partie 3) proviendrait principalement du portefeuille **ENF** en cas de ralentissement conjoint de la VA non agricole et du crédit.

### 2.2 Moteurs sectoriels & finance participative (`tab_20`, `G15`)
- **Branches productives (`BAM T15`, `2026-Q3`)** : en isolant **`Services/Autres`** (**`804,8 MMDH`**, **`60,4 %`** du crédit total, `+13,8 % GA`) — *qui englobe ménages (Particuliers & MRE), ASF et collectivités locales* — les 7 branches productives totalisent **`528,6 MMDH`**. La poussée cyclique de `2026-Q3` est tirée par le **BTP / Construction (`117,4 MMDH`, `+16,5 % GA`)**, l'**Hôtellerie–Restauration (`17,6 MMDH`, `+15,3 % GA`)**, le **Commerce (`89,9 MMDH`, `+15,3 % GA`)** et **Énergie/Mines/Eau (`113,4 MMDH`, `+11,2 % GA`, meilleur CAGR `2019–2026` à `+8,9 %/an`)**. Seul **`Transports & Communications`** se contracte (`32,0 MMDH`, `-9,4 % GA`).
- **Finance participative (`BAM T04`, oct. `2026`)** : les financements atteignent **`50,3 MMDH`** (x11 depuis déc. `2018`), dominés à **`76,3 %`** par la **Mourabaha immobilière (`38,4 MMDH`)**, qui pèse désormais **`11,5 %`** du crédit immobilier total (`T12 r08` incluant déjà le participatif habitat). Les dépôts (`22,0 MMDH` = DAV + investissement) ne couvrent que **`43,7 %`** des financements (**ratio `Financements / Dépôts = 228,7 %`**), confirmant le besoin structurel de refinancement interbancaire / maisons mères.

### 2.3 Structure de détention de la dette intérieure (`tab_21`, `G16`)
Les deux périmètres officiels sont **strictement séparés** et livrent une lecture complémentaire :
- **`BAM_comptes_patrimoine` (dette intérieure totale `845,2 MMDH` en `2025`, OPCVM valorisés au marché)** : entre `2014` et `2025`, les **`OPCVM`** passent de `27,7 %` à **`41,4 %`** (`+13,7 pt`) et deviennent le premier détenteur devant les **`Banques`** (**`34,0 %`**, `+8,1 pt`), soit un écart **`OPCVM − Banques = +7,5 pt`** (`+14,8 pt` au pic `2021`). Les deux acteurs cumulent **`75,4 %`** de la dette intérieure.
- **`DTFE_BDT_adjudication` (`787,3 MMDH` en `2025`, valeur nominale officielle)** : les **`Banques`** repriment la 1re place (`30,0 %` en `2021` → **`40,1 %`** en `2025`, `+10,1 pt`), devant les **`OPCVM`** (**`32,6 %`**, `-6,4 pt`) et les **Assurances/Retraites** (**`12,5 %`**). *(Écart de `6,1 pt` sur les banques imputable à la valorisation marché des OPCVM et à l'inclusion de la dette non négociable / CDG côté BAM.)*
- **Lien avec 1C (`E4` Passe 2)** : cette concentration des `BDT` entre banques et OPCVM explique la persistance du mécanisme d'**éviction retardée** (`Granger p=0,003` à 6 mois en régime de déficit structurel `2012–2026`).

### 2.4 Socle de change & double canal climatique (`tab_22`, `G17`)
- **AOR et croisement `Voyages > MRE` (`2025`)** : les AOR culminent à **`442,9 MMDH`** à fin `2025` (**`5,4 mois` d'importations**, contre `4,1 mois` en `2012`). Fait marquant : les **recettes voyages (`138,6 MMDH`)** dépassent pour la première fois depuis l'après-Covid les **transferts MRE (`122,0 MMDH`)** (**`+16,5 MMDH`**). Ensemble (**`260,6 MMDH`**), ces deux piliers couvrent **`83,8 %`** du déficit commercial des biens (`-311,1 MMDH`). Le régime de change (`±5,0 %` depuis mars `2020`, panier `60 % EUR / 40 % USD`) reste ancré autour de `10,57 MAD/EUR` et `9,35 MAD/USD` en moyenne `2025` (WDI).
- **Canal sécheresse (`2007–2025`)** : sur les `19` années, **`7`** vérifient la règle objective (`récolte < 50 MQx` ou `VA agricole < −5 %` : `2007`, `2016`, `2019`, `2020`, `2022`, `2024`, `2025`). En base `2014` (`2015–2025`), les années de sécheresse (`n = 6`) affichent une récolte moyenne de **`37,6 MQx`** (vs `94,3 MQx`), une VA agricole de **`−6,9 %`** (vs `+12,5 %`), une VA non agricole freinée à **`+2,2 %`** (vs `+3,7 %`) et des importations de blé à **`16,0 MMDH`** (vs `11,9 MMDH`, `+34 %`).
- **Nuance honnête sur l'inflation** : l'`IPC alimentaire` moyen apparaît plus élevé en années « normales » (`5,46 %` vs `2,51 %`) **uniquement** à cause de l'année `2023` (`55,1 MQx`, classée `Normal` selon le seuil `50 MQx`, mais marquée par le pic inflationniste importé post-2022). L'effet de sécheresse sur les prix dépend donc fortement du contexte mondial de l'énergie et des grains.

### 2.5 Benchmark international & grands chantiers `2026–2030` (`tab_23`, `G18`)
- **Positionnement du Maroc (hors `cash/M3`, disponible uniquement pour `MAR` à `23,7 %` en `2025`)** :
  - **Profondeur crédit privé / PIB** : **`78,6 %` (`2025`)**, **`2e/8`** derrière `ZAF` (`85,4 %`, `2024`) et proche de la Zone euro (`EMU 76,9 %`, `2024`), nettement devant `TUN` (`57,9 %`, `2025`), `TUR` (`45,6 %`, `2025`) et `EGY` (`25,8 %`, `2025`).
  - **Qualité d'actifs vs provisionnement (`IMF Core FSI`)** : le Maroc affiche le **`taux de NPL` le plus élevé du panel (`8,06 %`, `2025`, `1er/7`)**, mais aussi la **`2e meilleure couverture par provisions` (`68,7 %`, `2025`, derrière `TUR 74,8 %`, devant `ZAF 47,7 % (2024)` et les pays européens `33,5–46,8 %`)**.
  - **Structure bilancielle (`LTD`)** : **`86,1 %` (`2025`, `8e/9`)** — profil de liquidité structurelle nettement plus confortable que `FRA` (`140,2 %`), `ZAF` (`130,7 %`, `2024`), `TUN` (`126,1 %`, `2021` GFDD) ou `DEU` (`125,2 %`). *(Pour mémoire, `EGY` est à `36,7 %` en `2021` GFDD.)*
- **Pipeline d'investissement `2026–2030`** : les 9 enveloppes sectorielles chiffrées (non sommées) s'étendent du **port Dakhla Atlantique (`15,0 MMDH`)** et de la **phase 1 des stades (`9,5 MMDH`)** aux programmes **aéroports ONDA (`38,0 MMDH`)**, **RER/rail NWM (`38,0 MMDH`)**, **ONEE (`72,3 MMDH`)**, **rail/LGV Kénitra–Marrakech (`96,0 MMDH`)**, **PNAEPI (`143,0 MMDH`)** et **Offre Maroc Hydrogène vert (`319,0 MMDH` de projets privés présélectionnés)**. La référence macro globale **`EEP 2026–2028 = 506,2 MMDH`** est présentée **à part et non additionnée** (risque de double comptage). Trois programmes (`Grand Stade Hassan II`, `Nador West Med` global, `Zones logistiques 750 ha`) restent sans montant consolidé unique (`NA` dans `PLF 2027`).

---

## 3. Pont avec les scénarios `tab_13` & clôture de la Partie 1

- **Scénario Central (`2026–2028`)** : la dynamique réelle du **BTP (`+16,5 %`)**, de l'**Énergie (`+11,2 %`)** et la visibilité du pipeline `EEP` (`159–180 MMDH/an`) soutiennent l'ancrage de croissance du crédit SNF hors ASF (`10,0 %` puis `6,7 %`) et la légère baisse mécanique du taux de CES (`8,1 % → 7,7 %`).
- **Scénario Haussier** : un rebond céréalier normal (`> 50 MQx`) combiné à des recettes voyages élevées et aux décaissements PPP/hydrogène consolide les AOR, allège le besoin de liquidité BAM (`-120 MMDH`) et comprime le risque net ENF.
- **Scénario Baissier** : une nouvelle séquence de sécheresse (`< 50 MQx`) couplée à un choc importé (blé/énergie) et à un ralentissement de la VA non agricole pèserait simultanément sur la balance commerciale, le besoin de liquidité (`-190 MMDH`), le taux de CES (`9,0–9,3 %`, tiré par les **ENF à `11,2 %`**) et le risque d'éviction via le portage souverain des banques (`40,1 %` des BDT nominaux DTFE).

La **Partie 1** (1A, 1B, 1C Passes 1–2, 1D-1 et 1D-2) est désormais **complète, auditée et prête pour la Partie 2** (Cadre réglementaire, structure concurrentielle et mutations stratégiques).
