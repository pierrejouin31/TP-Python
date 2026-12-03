# Conception TechStock

## Architecture en trois couches

| Couche | Fichiers | Rôle | Interdit |
|---|---|---|---|
| Présentation | `main.py` | Menu, saisies, affichage, capture des erreurs | SQL, règles de gestion |
| Métier | `metier.py` | Règles RG1 à RG10, enchaînement CSV → validation → base, `commit` / `rollback` | `print`, `input` |
| Données | `csv_service.py`, `validation.py`, `database.py` | Lire/écrire les CSV, nettoyer les valeurs, exécuter le SQL | Règles métier, `commit` |

Le sens des appels est toujours main → metier → (csv_service, validation, database), jamais l'inverse.

## Règles de gestion → fonctions

| Règle | Énoncé | Fonction(s) | Garantie en base |
|---|---|---|---|
| RG1 | Référence unique | `metier.importer_produits` (set des références vues) | `reference UNIQUE` |
| RG2 | Prix ≥ 0, quantité entière ≥ 0 | `validation.convertir_prix`, `validation.convertir_entier` | `CHECK (prix >= 0)`, `CHECK (quantite >= 0)` |
| RG3 | Seuil absent → 5, fournisseur absent → « Inconnu » | `validation.valider_produit` | `DEFAULT 5` |
| RG4 | Vente : 0 < quantité ≤ stock | `metier.enregistrer_vente` | `CHECK (quantite > 0)` sur `ventes` |
| RG5 | Une vente diminue le stock | `metier.enregistrer_vente` → `database.modifier_quantite` | Transaction (un seul `commit`) |
| RG6 | Alerte si quantité ≤ seuil | `database.produits_en_alerte`, retour de `enregistrer_vente` | - |
| RG7 | Pas de suppression d'un produit vendu | `metier.supprimer_produit` (bonus) | `REFERENCES produits(id)` |
| RG8 | Lignes invalides listées avec la raison | `metier.importer_produits` → `csv_service.ecrire_csv` | - |
| RG9 | L'historique ne modifie pas le stock | `metier.importer_ventes` (bonus) | - |
| RG10 | Prix de vente figé au moment de la vente | `metier.enregistrer_vente` (copie du prix) | colonne `ventes.prix_unitaire` |

## Parcours d'une ligne de produits.csv

1. `csv_service.lire_csv` : la ligne devient un dictionnaire de textes bruts.
2. `metier.lire_csv_verifie` : vérifie que les 7 colonnes attendues existent.
3. `validation.valider_produit` : textes → valeurs typées, ou `ErreurValidation`.
4. `metier.importer_produits` : doublon ? sinon `database.inserer_produit`, sinon la ligne part dans les rejets.
5. Un seul `commit()` à la fin de l'import, puis écriture de `exports/rejets_produits.csv`.

## Tables

```
produits (id PK, reference UNIQUE NOT NULL, nom NOT NULL, categorie NOT NULL,
          prix REAL >= 0, quantite INTEGER >= 0, seuil_alerte DEFAULT 5, fournisseur)
ventes   (id PK, produit_id FK → produits.id, date_vente AAAA-MM-JJ,
          quantite INTEGER > 0, prix_unitaire REAL)

1 produit → 0..N ventes
```
