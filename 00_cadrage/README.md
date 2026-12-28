# Étude du Secteur Bancaire Marocain

## 1. Objectif et périmètre

Étude sectorielle, stratégique, financière et de valorisation du secteur bancaire marocain, conduite de manière séquentielle à partir de sources primaires uniquement.

- **Horizon de travail** : séries longues historiques (idéalement 2005/2008–2026 pour la macroéconomie et le crédit ; historique récent homogène pour les comptes bancaires) et projections prospectives.
- **Périmètre bancaire strict** : panel de **10 banques** conservées dans la base de données et les analyses sectorielles.

### Panel des 10 banques

| Catégorie | Banque | Sigle | Cotation | Spécificités & traitement méthodologique |
|---|---|---|---|---|
| Top 3 (cotées) | Attijariwafa Bank | AWB | Cotée (BVC) | Banque universelle leader ; périmètre consolidé (Maroc + Afrique) et social à séparer strictement. |
| Top 3 (cotées) | Banque Centrale Populaire | BCP | Cotée (BVC) | Structure mutualiste / coopérative (Banques Populaires Régionales) ; attention aux périmètres consolidé et social. |
| Top 3 (cotées) | Bank of Africa | BOA | Cotée (BVC) | Forte exposition internationale / africaine ; distinguer Maroc et Afrique. |
| Autres cotées | CIH Bank | CIH | Cotée (BVC) | Historique immobilier / banque universelle en transformation. |
| Autres cotées | BMCI | BMCI | Cotée (BVC) | Filiale de groupe bancaire international ; comparer avec les acteurs locaux et documenter tout changement stratégique. |
| Autres cotées | Crédit du Maroc | CDM | Cotée (BVC) | Recomposition actionnariale récente à documenter dans les parties dédiées. |
| Autres cotées | CFG Bank | CFG | Cotée (BVC) | Petite taille et modèle hybride (banque de marché, banque d'investissement, banque commerciale) : signaler et isoler lors des comparaisons de ratios pour éviter les biais. |
| Non cotées / publiques | Saham Bank | — | Non cotée | Valorisation implicite / stratégique comparative en Partie 4 (pas de valorisation boursière directe). |
| Non cotées / publiques | Crédit Agricole du Maroc | CAM | Non cotée / Publique | Statut public et mandat agricole/rural : signaler les spécificités bilancielles et de risque ; valorisation implicite / comparative en Partie 4. |
| Non cotées / publiques | Al Barid Bank | ABB | Non cotée / Publique | Statut public et modèle spécifique de collecte/placement (fort poids des dépôts, faible transformation crédit classique) : ne pas biaiser les moyennes/ratios de transformation ou de marge ; valorisation implicite / comparative en Partie 4. |

## 2. Plan directeur de l'étude

- **Ouverture : Synthèse & Thèse d'Investissement**
  - Question centrale et conviction sectorielle
  - Positionnement relatif des 10 banques étudiées (Top 3, challengers cotés et banques non cotées/publiques)
  - Catalyseurs majeurs et risques clés
- **Partie 1 : Macroéconomie, Politique Monétaire et Cycles de Crédit**
  - 1.1 Cycles économiques, cycles de crédit et rôle macroéconomique des banques
  - 1.2 Banque Centrale, politique monétaire, liquidité et transmission financière
  - 1.3 Synthèse cyclique et scénarios prospectifs
- **Partie 2 : Cadre Réglementaire, Structure Concurrentielle et Mutations Stratégiques**
  - 2.1 Positionnement stratégique du secteur et structure concurrentielle
  - 2.2 Notations, cadre prudentiel et contraintes bilancielles
  - 2.3 Retrait des banques françaises et recomposition du paysage local
  - 2.4 Intérêt stratégique des banques marocaines pour l'Afrique
- **Partie 3 : De la Stratégie à la Performance Financière des Banques**
  - 3.1 Trajectoires historiques et changements de stratégies
  - 3.2 Confrontation transversale des performances financières
  - 3.3 Analyse détaillée par banque (structure homogène appliquée aux 10 banques)
- **Partie 4 : Valorisation et Verdict Final**
  - 4.1 Cadre de modélisation et hypothèses clés
  - 4.2 Valorisation comparative du Top 3 et des challengers (7 banques cotées en valorisation boursière ; 3 non cotées en valorisation implicite / stratégique comparative)
  - 4.3 Sensibilités, risques de baisse et conclusion d'investissement
- **Annexes**
  - Tableaux financiers historiques (consolidés et sociaux) et prévisionnels
  - Méthodologie, définitions des ratios et retraitements
  - Sources institutionnelles, réglementaires et documentaires

## 3. Arborescence du projet

```text
.
├── 00_cadrage/               # Plan directeur, registre des sources, dictionnaire de données
├── 01_raw/
│   └── partie1_macro/        # Fichiers bruts téléchargés conservés intacts
├── 02_clean/
│   └── partie1_macro/        # Séries et tableaux nettoyés, documentés
├── 03_scripts/
│   └── partie1_macro/        # Scripts Python reproductibles (collecte, nettoyage, calculs, graphiques)
├── 04_outputs/
│   └── partie1_macro/        # Tableaux de synthèse et graphiques exportés
└── 05_logs/                  # Journal de collecte, anomalies, données manquantes
```

## 4. Règles strictes d'exécution

1. **Sources primaires uniquement** : Bank Al-Maghrib (BAM), Haut-Commissariat au Plan (HCP), Ministère de l'Économie et des Finances / DTFE / TGR, AMMC, Bourse de Casablanca, agences de notation, et états financiers officiels publiés par les 10 banques.
2. **Zéro chiffre inventé ou estimé sans marquage** : toute donnée manquante est marquée explicitement (`NA`) et documentée dans un log dans `05_logs/`. Aucune interpolation ni saisie manuelle non autorisée.
3. **Traçabilité complète** : les fichiers bruts dans `01_raw/` ne sont jamais modifiés. Chaque série nettoyée dans `02_clean/` est enregistrée dans `00_cadrage/sources_registry.csv` (`source`, `url`, `date_acces`, `frequence`, `unite`, `perimetre`) et documentée dans `00_cadrage/data_dictionary.md`.
4. **Discipline comptable et statistique** :
   - Séparation stricte des périmètres **consolidé** et **social** (disponibilité vérifiée banque par banque).
   - Aucune moyenne arithmétique simple de ratios entre banques de tailles différentes : privilégier les **ratios agrégés** `somme(numérateur) / somme(dénominateur)` ou les **médianes explicitement labellisées**.
   - Tous les calculs et graphiques sont générés par des scripts Python reproductibles dans `03_scripts/`.
5. **Exécution séquentielle** : avancement partie par partie sur validation méthodologique explicite.

## 5. Suivi d'avancement

| Étape | Statut | Notes |
|---|---|---|
| Initialisation du workspace et cadrage | Terminé | Arborescence et squelettes `00_cadrage/` créés. |
| Partie 1 : Macroéconomie, Politique Monétaire et Cycles de Crédit | En attente du brief | Aucune collecte lancée. |
| Partie 2 : Cadre Réglementaire, Structure Concurrentielle et Mutations | Non démarré | — |
| Partie 3 : Performance Financière des 10 banques | Non démarré | — |
| Partie 4 : Valorisation et Verdict Final | Non démarré | — |
| Synthèse finale & Annexes | Non démarré | — |
