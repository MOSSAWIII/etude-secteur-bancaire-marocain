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

| variable | libelle | fichier_clean | unite | frequence | perimetre | source_id | formule_retraitement | notes_na |
|---|---|---|---|---|---|---|---|---|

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
