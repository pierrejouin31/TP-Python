# TechStock – Gestion de stock et de ventes

> Modèle de README à compléter par votre équipe. Supprimez les lignes entre chevrons `< >` et remplacez-les par votre contenu.

## Équipe

- <Prénom NOM> – <rôle principal dans le projet>
- <Prénom NOM> – <rôle principal dans le projet>

## Présentation

<En 3 à 5 lignes : à quoi sert l'application, pour qui, quel problème elle résout.>

## Fonctionnalités

Socle :

- [ ] Import et validation de `produits.csv` (avec fichier de rejets)
- [ ] Stockage des produits dans SQLite
- [ ] Liste et recherche de produits
- [ ] Enregistrement d'une vente (contrôle du stock)
- [ ] Alertes de stock
- [ ] Statistiques : CA total et valeur du stock
- [ ] Menu en ligne de commande et tests pytest

Bonus réalisés :

- [ ] <ex. import de `ventes.csv`, CA par catégorie, suppression d'un produit…>

## Installation

```powershell
git clone <url-du-depot>
cd techstock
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
<collez ici votre arborescence et le rôle de chaque fichier>
```

## Base de données

<schéma des tables : nom, colonnes, clés, relation>

## Utilisation de l'IA

<résumé : quels agents, pour quoi faire, ce que vous avez gardé / rejeté>
