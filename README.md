# TechStock – Gestion de stock et de ventes

## Équipe

- Pierre JOUIN – dépôt GitHub, documentation, coordination
- Josué – à préciser par l'équipe
- Ange-Kevin – à préciser par l'équipe

## Présentation

TechStock est une application en ligne de commande pour une boutique informatique. Elle importe le
tableur des produits (`produits.csv`), écarte les lignes invalides en expliquant pourquoi, range les
produits dans une base SQLite, enregistre les ventes en contrôlant le stock, signale les produits à
recommander et calcule le chiffre d'affaires et la valeur du stock.

## Fonctionnalités

Socle :

- [x] Import et validation de `produits.csv` (avec fichier de rejets) : 24 produits importés, 8 rejetés
- [x] Stockage des produits dans SQLite
- [x] Liste et recherche de produits (insensible à la casse et aux accents)
- [x] Enregistrement d'une vente (contrôle du stock, une seule transaction)
- [x] Alertes de stock (quantité <= seuil)
- [x] Statistiques : CA total et valeur du stock (21 918,48 € après import)
- [x] Menu en ligne de commande et tests pytest (40 tests)

Bonus réalisés :

- [x] Import de l'historique `ventes.csv` (le stock n'est pas modifié, RG9)
- [x] Ajout d'un produit, modification du prix, suppression d'un produit jamais vendu (RG7)
- [x] CA par catégorie et top 5 des produits les plus vendus
- [x] Export des rapports CSV dans `exports/`

## Installation

```powershell
git clone https://github.com/pierrejouin31/TP-Python.git
cd TP-Python
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement

```powershell
python main.py
```

## Tests

```powershell
python -m pytest -v
```

## Architecture

```
TP-Python/
├── main.py            Présentation : menu, saisies, affichage, capture des erreurs
├── metier.py          Métier : règles RG1 à RG10, commit / rollback
├── csv_service.py     Données : lecture et écriture des CSV
├── validation.py      Données : nettoyage et contrôle des valeurs
├── database.py        Données : requêtes SQL paramétrées
├── schema.sql         Création des tables
├── config.py          Chemins, séparateur, catégories autorisées
├── data/              produits.csv, ventes.csv
├── exports/           rejets et rapports générés
├── tests/             conftest.py (base en mémoire), test_techstock.py
├── backlog.md         User Stories priorisées
├── conception.md      Architecture et tableau RG → fonction
└── journal_de_bord_IA.md
```

Chaque couche n'appelle que la couche du dessous : `main` → `metier` → (`csv_service`, `validation`, `database`).

## Base de données

```
produits (id PK, reference UNIQUE NOT NULL, nom NOT NULL, categorie NOT NULL,
          prix REAL CHECK >= 0, quantite INTEGER CHECK >= 0, seuil_alerte DEFAULT 5, fournisseur)
ventes   (id PK, produit_id FK → produits.id, date_vente TEXT, quantite INTEGER CHECK > 0,
          prix_unitaire REAL)

1 produit → 0..N ventes
```

## Utilisation de l'IA

- Étapes 1 et 2 : backlog et conception rédigés avec Claude (chat).
- Étapes 3 à 9 : le code et les tests ont été générés par Claude Code, en dehors des quatre agents du kit.
- Le détail et l'auto-évaluation de la part de code écrite par l'équipe sont dans `journal_de_bord_IA.md`.
