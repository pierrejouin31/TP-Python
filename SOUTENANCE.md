# Soutenance TechStock : kit d'entraînement

Format : 3 minutes de démonstration, puis des questions sur le code, sans IA.
Équipe : Pierre, Josué, Ange-Kevin. Chacun parle environ 1 minute.

## Avant de passer (2 minutes)

```powershell
cd TP-Python
.venv\Scripts\activate
del techstock.db
python main.py
```

Supprimer `techstock.db` repart d'une base propre : les chiffres de la démo seront ceux ci-dessous.
Agrandir la police du terminal (Ctrl + molette) pour que la salle puisse lire.

## Le script de démonstration (3 minutes)

### Pierre : le besoin et l'architecture (45 secondes)

> « TechStock, c'est l'application d'une boutique informatique qui gérait son stock dans un tableur
> plein d'erreurs. L'application importe ce tableur, écarte les lignes fausses en expliquant
> pourquoi, range les produits dans une base SQLite, enregistre les ventes en contrôlant le stock
> et calcule les indicateurs.
> Le code est en trois couches : `main.py` affiche le menu, `metier.py` applique les dix règles de
> gestion, et trois modules de données lisent les CSV, valident les valeurs et parlent à la base.
> Chaque couche n'appelle que celle du dessous. »

### Josué : l'import et la recherche (1 minute)

| Taper | Ce qui s'affiche | Ce qu'on dit |
|---|---|---|
| `1` | `Produits : 24 importés, 8 rejetés` | « Le fichier a 32 lignes. 8 sont refusées, et on sait pourquoi. » |
| Ouvrir `exports/rejets_produits.csv` | Ligne 9 : prix manquant. Ligne 18 : référence en double REF005. Ligne 19 : prix « abc ». | « Chaque rejet a son numéro de ligne dans le tableur et sa raison : le gérant sait quoi corriger. » |
| `3` puis `ÉCRAN` | 3 produits : REF003, REF004, REF022 | « La recherche ignore les majuscules et les accents : ÉCRAN trouve Écran. » |

### Ange-Kevin : la vente, les alertes, les chiffres (1 minute 15)

| Taper | Ce qui s'affiche | Ce qu'on dit |
|---|---|---|
| `4`, `REF001`, `5` | `Vente OK : 99.50 €. Stock restant : 40.` | « La vente baisse le stock de 45 à 40. Les deux écritures sont faites dans une seule transaction. » |
| `4`, `REF011`, `1` | `Erreur : Stock insuffisant pour REF011 : 0 disponible(s)` | « Une vente au-delà du stock est refusée, et l'application ne plante pas. » |
| `4`, `REF001`, `abc`, puis `0` | La quantité est redemandée, puis `0` est refusé | « Une saisie qui n'est pas un nombre est redemandée, et une quantité nulle est refusée. » |
| `5` | REF011, REF004, REF022 marqués « ! » | « Un produit est en alerte quand son stock est inférieur ou égal à son seuil. » |
| `6` | Valeur du stock 21 818,98 €, CA 99,50 € | « La valeur du stock a baissé de 99,50 €, le montant de la vente. Les deux chiffres sont calculés en SQL. » |
| `0`, puis `python -m pytest` | `40 passed` | « 40 tests automatiques vérifient les règles, y compris les cas limites. » |

## Les questions : réponses courtes à savoir dire

### Les 8 que tout le monde doit connaître

1. **Pourquoi trois couches ?** Chaque fichier a un seul rôle. On peut changer l'affichage ou la base
   sans toucher aux règles de gestion, et on peut tester les règles sans menu.
2. **Pourquoi un seul `commit()` dans `enregistrer_vente` ?** Une vente, c'est deux écritures :
   ajouter la vente et baisser le stock. C'est une transaction : soit les deux sont gardées, soit
   aucune. En cas d'erreur, `rollback()` annule tout.
3. **Comment détectez-vous les doublons ?** Un `set` garde les références déjà importées. Si la
   référence y est déjà, ou déjà en base, la ligne est rejetée. En plus, `UNIQUE` en SQL bloque.
4. **Pourquoi des `?` dans les requêtes SQL ?** Ce sont des requêtes paramétrées. Elles empêchent
   l'injection SQL : une saisie ne peut jamais être exécutée comme du code SQL.
5. **Pourquoi stocker `prix_unitaire` dans la table `ventes` ?** RG10 : si le prix change demain,
   une vente passée doit garder le prix réellement payé.
6. **Pourquoi la recherche n'utilise pas `LIKE` ?** `LIKE` dans SQLite ne gère pas les majuscules
   accentuées : « écran » ne trouve pas « Écran ». On filtre en Python avec `casefold()`.
7. **Pourquoi `enumerate(..., start=2)` ?** La ligne 1 du fichier est l'en-tête. Le numéro écrit dans
   les rejets correspond à celui que le gérant voit dans son tableur.
8. **Qu'est-ce qu'une fixture pytest ?** Une préparation partagée par les tests. Ici, `connexion`
   crée une base vide en mémoire pour chaque test, sans jamais toucher `techstock.db`.

### Pierre : documentation et SQL

- **Quelle contrainte applique chaque règle ?** RG1 : `UNIQUE` sur `reference`. RG2 : `CHECK (prix >= 0)`
  et `CHECK (quantite >= 0)`. RG3 : `DEFAULT 5` sur le seuil. RG4 : `CHECK (quantite > 0)` sur les
  ventes. Le lien vente → produit : `REFERENCES produits(id)`.
- **Pourquoi vider les ventes avant les produits ?** Une vente pointe vers un produit (clé
  étrangère). Supprimer le produit d'abord laisserait une vente orpheline : SQLite refuse.
- **À quoi sert `PRAGMA foreign_keys = ON` ?** SQLite n'applique pas les clés étrangères par défaut.
  Cette ligne les active.
- **Que contient le backlog ?** 10 User Stories au format « En tant que…, je veux… afin de… », classées
  en Must, Should, Could, Won't.

### Josué : lecture et validation

- **Que renvoie `lire_csv` ?** Une liste de dictionnaires, un par ligne. `csv.DictReader` utilise
  l'en-tête comme clés.
- **Pourquoi `with open(...)` ?** Le fichier est fermé automatiquement, même en cas d'erreur.
- **Pourquoi `float("nan")` est un piège ?** Python l'accepte sans erreur, mais ce n'est pas un prix.
  On le refuse avec `math.isfinite`.
- **Comment acceptez-vous « 7,50 » ?** On remplace la virgule par un point avant `float()`.
- **Pourquoi `ErreurValidation` au lieu de laisser le `ValueError` ?** Pour avoir un seul type
  d'erreur métier avec un message lisible par le gérant.
- **Que fait `utf-8-sig` ?** Il ignore la marque invisible (BOM) qu'Excel ajoute au début des CSV.
  Sans lui, la première colonne s'appellerait `﻿reference`.

### Ange-Kevin : métier, menu, tests

- **Que vérifie `enregistrer_vente` avant d'écrire ?** Quantité entière > 0, produit existant, stock
  suffisant. Tout est vérifié avant la moindre écriture.
- **Comment le menu ne plante jamais ?** Chaque action est dans un `try`. Les `except` vont du plus
  précis au plus général, et `except Exception` est en dernier, comme filet de sécurité.
- **Comment `saisir_entier` gère « abc » ?** `int()` lève `ValueError`, on l'attrape et la boucle
  `while True` repose la question.
- **Pourquoi `if __name__ == "__main__"` ?** Le menu se lance seulement avec `python main.py`, pas
  quand les tests importent le fichier.
- **Que fait `pytest.approx` ?** Il compare des nombres à virgule en tolérant les erreurs d'arrondi
  (0.1 + 0.2 ne vaut pas exactement 0.3).

## Si le prof demande une modification en direct

| Demande probable | Où | Quoi changer |
|---|---|---|
| « Le seuil par défaut passe à 10 » | `config.py` | `SEUIL_ALERTE_DEFAUT = 10` |
| « Ajoute la catégorie Logiciel » | `config.py` | `"logiciel": "Logiciel"` dans `CATEGORIES` |
| « Alerte seulement si strictement sous le seuil » | `database.py`, `produits_en_alerte` | `<=` devient `<` (puis le test LIM-03 doit casser : c'est normal, il vérifie l'ancienne règle) |
| « Refuse une vente de plus de 50 articles » | `metier.py`, `enregistrer_vente` | Ajouter `if quantite > 50: raise ErreurMetier("...")` avec les autres vérifications, avant les écritures |

Relancer `python -m pytest` après chaque modification.

## La question de l'IA

Le journal de bord dit que le code a été généré par IA. Le prof le sait en lisant le journal.
Répondez la même chose à l'oral : ce que vous avez fait, c'est relire, tester, comprendre et
corriger l'affichage du menu. Une réponse qui contredit le journal fait plus de dégâts que le
journal lui-même.

## Plan pour l'heure de préparation de demain

| Temps | Quoi |
|---|---|
| 10 min | Chacun clone le dépôt, lance `python main.py` et `python -m pytest` sur son PC |
| 15 min | Deux répétitions complètes de la démo, chronomètre en main (objectif : 3 minutes pile) |
| 25 min | Questions croisées : chacun pose à un autre les questions de sa section, puis les 8 communes |
| 10 min | Une modification en direct chacun, tirée du tableau ci-dessus |
