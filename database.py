"""Couche DONNÉES – accès à la base SQLite.

Règles :
- une fonction = une requête SQL (ou presque) ;
- requêtes TOUJOURS paramétrées avec ? (jamais de f-string dans du SQL) ;
- aucune règle métier ici (ce module ne décide pas si une vente est autorisée) ;
- AUCUNE fonction de ce module ne fait commit() : c'est metier.py qui décide quand une
  opération est terminée et la valide (commit) ou l'annule (rollback).
"""
import sqlite3

import config


def get_connexion(db_path=None):
    """Ouvre une connexion (config.DB_PATH par défaut, ":memory:" pour les tests).

    Active row_factory = sqlite3.Row et PRAGMA foreign_keys = ON. Retourne la connexion.
    """
    if db_path is None:
        db_path = config.DB_PATH
    connexion = sqlite3.connect(db_path)
    connexion.row_factory = sqlite3.Row          # accès aux colonnes par leur nom : p["nom"]
    connexion.execute("PRAGMA foreign_keys = ON")  # désactivé par défaut dans SQLite !
    return connexion


def initialiser_base(connexion):
    """Lit config.SCHEMA_PATH et exécute le script (executescript)."""
    script = config.SCHEMA_PATH.read_text(encoding="utf-8")
    connexion.executescript(script)


def vider_tables(connexion):
    """Supprime toutes les ventes puis tous les produits (pourquoi dans cet ordre ?). Pas de commit()."""
    # Les ventes d'abord : elles pointent vers les produits (clé étrangère).
    # Supprimer d'abord un produit encore vendu serait refusé par SQLite.
    connexion.execute("DELETE FROM ventes")
    connexion.execute("DELETE FROM produits")


def inserer_produit(connexion, produit):
    """Insère un produit (dict propre issu de valider_produit). Retourne l'id créé. Pas de commit()."""
    curseur = connexion.execute(
        """INSERT INTO produits (reference, nom, categorie, prix, quantite, seuil_alerte, fournisseur)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (produit["reference"], produit["nom"], produit["categorie"], produit["prix"],
         produit["quantite"], produit["seuil_alerte"], produit["fournisseur"]),
    )
    return curseur.lastrowid


def lister_produits(connexion):
    """Retourne tous les produits triés par référence."""
    return connexion.execute("SELECT * FROM produits ORDER BY reference").fetchall()


def trouver_par_reference(connexion, reference):
    """Retourne le produit (sqlite3.Row) ou None."""
    return connexion.execute(
        "SELECT * FROM produits WHERE reference = ?", (reference,)
    ).fetchone()


def rechercher_produits(connexion, mot_cle):
    """Produits dont le nom OU la catégorie contient mot_cle, triés par nom.

    La recherche doit ignorer la casse, y COMPRIS pour les lettres accentuées :
    "écran", "ÉCRAN" et "Écran" doivent trouver les mêmes produits.
    Piège : LIKE de SQLite n'ignore la casse que pour les lettres sans accent.
    Piste : récupérer les produits puis filtrer en Python avec .casefold().
    """
    cherche = mot_cle.strip().casefold()
    produits = connexion.execute("SELECT * FROM produits ORDER BY nom").fetchall()
    return [p for p in produits
            if cherche in p["nom"].casefold() or cherche in p["categorie"].casefold()]


def modifier_quantite(connexion, produit_id, quantite):
    """Met à jour le stock d'un produit. Pas de commit()."""
    connexion.execute("UPDATE produits SET quantite = ? WHERE id = ?", (quantite, produit_id))


def inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire):
    """Insère une vente. Pas de commit()."""
    connexion.execute(
        "INSERT INTO ventes (produit_id, date_vente, quantite, prix_unitaire) VALUES (?, ?, ?, ?)",
        (produit_id, date_vente, quantite, prix_unitaire),
    )


def produits_en_alerte(connexion):
    """Produits dont quantite <= seuil_alerte (RG6), du plus faible stock au plus élevé."""
    return connexion.execute(
        "SELECT * FROM produits WHERE quantite <= seuil_alerte ORDER BY quantite, reference"
    ).fetchall()


def chiffre_affaires_total(connexion):
    """Somme de quantite * prix_unitaire sur toutes les ventes (0 s'il n'y en a aucune)."""
    # SUM() renvoie NULL (None) sur une table vide : COALESCE le remplace par 0.
    return connexion.execute(
        "SELECT ROUND(COALESCE(SUM(quantite * prix_unitaire), 0), 2) FROM ventes"
    ).fetchone()[0]


def valeur_stock(connexion):
    """Somme de prix * quantite sur tous les produits."""
    return connexion.execute(
        "SELECT ROUND(COALESCE(SUM(prix * quantite), 0), 2) FROM produits"
    ).fetchone()[0]


# ---------------------------------------------------------------- BONUS
def modifier_prix(connexion, reference, prix):
    """BONUS – Modifie le prix. Retourne le nombre de lignes modifiées (rowcount). Pas de commit()."""
    curseur = connexion.execute("UPDATE produits SET prix = ? WHERE reference = ?", (prix, reference))
    return curseur.rowcount


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit. Retourne le nombre de lignes supprimées. Pas de commit()."""
    curseur = connexion.execute("DELETE FROM produits WHERE reference = ?", (reference,))
    return curseur.rowcount


def compter_ventes_produit(connexion, produit_id):
    """BONUS – Nombre de ventes d'un produit (utile pour RG7)."""
    return connexion.execute(
        "SELECT COUNT(*) FROM ventes WHERE produit_id = ?", (produit_id,)
    ).fetchone()[0]


def ca_par_categorie(connexion):
    """BONUS – CA et nombre d'articles par catégorie (JOIN + GROUP BY), CA décroissant."""
    return connexion.execute(
        """SELECT p.categorie,
                  SUM(v.quantite) AS nb_articles,
                  ROUND(SUM(v.quantite * v.prix_unitaire), 2) AS ca
           FROM ventes v
           JOIN produits p ON p.id = v.produit_id
           GROUP BY p.categorie
           ORDER BY ca DESC"""
    ).fetchall()


def top_produits(connexion, limite=5):
    """BONUS – Les produits les plus vendus en quantité."""
    return connexion.execute(
        """SELECT p.reference, p.nom, SUM(v.quantite) AS quantite_vendue
           FROM ventes v
           JOIN produits p ON p.id = v.produit_id
           GROUP BY p.id
           ORDER BY quantite_vendue DESC, p.reference
           LIMIT ?""",
        (limite,),
    ).fetchall()
