"""Couche MÉTIER – règles de gestion RG1 à RG10 de la boutique TechStock.

Règles :
- jamais de print() ni d'input() ici : on RETOURNE un résultat ou on LÈVE ErreurMetier ;
- on utilise csv_service, validation et database, jamais l'inverse ;
- c'est ICI (et seulement ici) que l'on valide en base avec connexion.commit(),
  ou que l'on annule avec connexion.rollback() en cas d'erreur.
"""
import sqlite3
from datetime import date

import config
import csv_service
import database
from validation import (ErreurValidation, convertir_prix, nettoyer_texte, valider_produit,
                        valider_vente)


class ErreurMetier(Exception):
    """Levée quand une opération viole une règle de gestion."""


def _normaliser_reference(reference):
    """Petite aide interne : " ref001 " -> "REF001" (LIM-05)."""
    return nettoyer_texte(reference).upper()


def lire_csv_verifie(chemin, colonnes):
    """Lit un CSV (csv_service.lire_csv) et vérifie que toutes les `colonnes` attendues
    sont présentes dans l'en-tête. Sinon, lève ErreurMetier en nommant les colonnes
    manquantes. Retourne la liste des lignes.
    """
    lignes = csv_service.lire_csv(chemin)
    if not lignes:
        return []  # fichier avec l'en-tête seul : rien à importer, pas d'erreur (CSV-04)

    # Avec DictReader, les clés de chaque ligne sont les noms de colonnes de l'en-tête.
    entete = lignes[0].keys()
    manquantes = [colonne for colonne in colonnes if colonne not in entete]
    if manquantes:
        raise ErreurMetier(f"Colonne(s) manquante(s) dans {chemin} : {', '.join(manquantes)}")
    return lignes


def importer_produits(connexion, chemin=config.CSV_PRODUITS):
    """Importe produits.csv dans la base (RG1, RG8).

    Lecture avec lire_csv_verifie(chemin, config.COLONNES_PRODUITS). Pour chaque ligne :
    valider, refuser les références déjà vues (set), insérer. Un seul commit() à la fin.
    Le fichier config.EXPORT_DIR / "rejets_produits.csv" est TOUJOURS réécrit (même vide,
    avec son en-tête) : colonnes "ligne" (numéro dans le fichier) + colonnes d'origine + "erreur".
    Retourne (nombre_de_produits_importes, liste_des_rejets).
    """
    lignes = lire_csv_verifie(chemin, config.COLONNES_PRODUITS)
    references_vues = set()
    rejets = []
    nb_importes = 0

    try:
        # start=2 : la ligne 1 du fichier est l'en-tête, les données commencent ligne 2.
        for numero, ligne in enumerate(lignes, start=2):
            try:
                produit = valider_produit(ligne)
                reference = produit["reference"]
                # RG1 : doublon dans le fichier OU produit déjà présent en base.
                if reference in references_vues or database.trouver_par_reference(connexion, reference):
                    raise ErreurValidation(f"référence en double : {reference}")
                references_vues.add(reference)
                database.inserer_produit(connexion, produit)
                nb_importes += 1
            except ErreurValidation as erreur:
                # RG8 : la ligne n'est pas importée, on garde la raison.
                rejets.append({"ligne": numero, **ligne, "erreur": str(erreur)})

        csv_service.ecrire_csv(config.EXPORT_DIR / "rejets_produits.csv", rejets,
                               ["ligne"] + config.COLONNES_PRODUITS + ["erreur"])
        connexion.commit()  # un seul commit pour tout l'import
    except Exception:
        connexion.rollback()  # tout ou rien : on annule les insertions déjà faites
        raise

    return nb_importes, rejets


def reinitialiser_et_importer(connexion, chemin_produits=config.CSV_PRODUITS):
    """Vide la base puis réimporte produits.csv (choix 1 du menu).

    Lisez et vérifiez le CSV AVANT de vider les tables : si le fichier est absent ou mal
    formé, la base ne doit PAS être touchée. Vider + importer = une seule transaction.
    Retourne le même résultat que importer_produits.
    BONUS : ajoutez un paramètre chemin_ventes=config.CSV_VENTES et réimportez aussi
    l'historique des ventes dans la même transaction.
    """
    # 1) Vérification d'abord : lève FileNotFoundError ou ErreurMetier sans rien toucher.
    lire_csv_verifie(chemin_produits, config.COLONNES_PRODUITS)

    # 2) Vider puis importer. vider_tables ne fait pas de commit : c'est le commit de
    #    importer_produits qui valide les deux d'un coup, et son rollback annule les deux.
    try:
        database.vider_tables(connexion)
        return importer_produits(connexion, chemin_produits)
    except Exception:
        connexion.rollback()
        raise


def enregistrer_vente(connexion, reference, quantite):
    """Enregistre une vente du jour (RG4, RG5, RG6, RG10).

    Vérifications : quantité > 0, produit existant, stock suffisant.
    Insère la vente ET met à jour le stock, puis UN SEUL commit().
    En cas d'erreur SQLite entre les deux écritures : rollback() puis relancer l'erreur.
    Retourne (montant, nouveau_stock, alerte) où alerte est un booléen (RG6).
    Lève ErreurMetier avec un message clair en cas de refus.
    """
    # RG4 : quantité entière strictement positive
    if not isinstance(quantite, int) or quantite <= 0:
        raise ErreurMetier("La quantité vendue doit être un nombre entier supérieur à 0.")

    reference = _normaliser_reference(reference)
    produit = database.trouver_par_reference(connexion, reference)
    if produit is None:
        raise ErreurMetier(f"Produit introuvable : {reference}")

    # RG4 : pas plus que le stock disponible
    if quantite > produit["quantite"]:
        raise ErreurMetier(f"Stock insuffisant pour {reference} : {produit['quantite']} "
                           f"disponible(s), {quantite} demandé(s).")

    prix_unitaire = produit["prix"]            # RG10 : prix du moment, copié dans la vente
    nouveau_stock = produit["quantite"] - quantite  # RG5
    montant = round(quantite * prix_unitaire, 2)

    try:
        database.inserer_vente(connexion, produit["id"], date.today().isoformat(),
                               quantite, prix_unitaire)
        database.modifier_quantite(connexion, produit["id"], nouveau_stock)
        connexion.commit()  # les deux écritures sont validées ensemble
    except sqlite3.Error:
        connexion.rollback()  # ni la vente ni la baisse de stock ne sont gardées
        raise

    alerte = nouveau_stock <= produit["seuil_alerte"]  # RG6
    return montant, nouveau_stock, alerte


def statistiques(connexion):
    """Retourne un dictionnaire d'indicateurs.

    Socle : {"nb_produits", "valeur_stock", "ca_total", "alertes"}
    Bonus : ajouter "ca_par_categorie" et "top_produits".
    """
    return {
        "nb_produits": len(database.lister_produits(connexion)),
        "valeur_stock": database.valeur_stock(connexion),
        "ca_total": database.chiffre_affaires_total(connexion),
        "alertes": len(database.produits_en_alerte(connexion)),
        "ca_par_categorie": database.ca_par_categorie(connexion),
        "top_produits": database.top_produits(connexion),
    }


# ---------------------------------------------------------------- BONUS
def importer_ventes(connexion, chemin=config.CSV_VENTES):
    """BONUS – Importe l'historique des ventes (RG8, RG9 : le stock n'est PAS modifié).

    Lecture avec lire_csv_verifie(chemin, config.COLONNES_VENTES), un commit() à la fin,
    rejets dans exports/rejets_ventes.csv. Retourne (nombre_importees, rejets).
    """
    lignes = lire_csv_verifie(chemin, config.COLONNES_VENTES)
    rejets = []
    nb_importees = 0

    try:
        for numero, ligne in enumerate(lignes, start=2):
            try:
                vente = valider_vente(ligne)
                produit = database.trouver_par_reference(connexion, vente["reference"])
                if produit is None:
                    raise ErreurValidation(f"produit inconnu : {vente['reference']}")
                # RG9 : on enregistre la vente SANS appeler modifier_quantite.
                # Le prix historique n'est pas dans le fichier : on prend le prix actuel.
                database.inserer_vente(connexion, produit["id"], vente["date"],
                                       vente["quantite"], produit["prix"])
                nb_importees += 1
            except ErreurValidation as erreur:
                rejets.append({"ligne": numero, **ligne, "erreur": str(erreur)})

        csv_service.ecrire_csv(config.EXPORT_DIR / "rejets_ventes.csv", rejets,
                               ["ligne"] + config.COLONNES_VENTES + ["erreur"])
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise

    return nb_importees, rejets


def ajouter_produit(connexion, donnees):
    """BONUS – Ajoute un produit saisi au clavier (réutilise valider_produit, RG1), puis commit()."""
    try:
        produit = valider_produit(donnees)
    except ErreurValidation as erreur:
        raise ErreurMetier(f"Produit refusé : {erreur}") from erreur

    if database.trouver_par_reference(connexion, produit["reference"]) is not None:
        raise ErreurMetier(f"La référence {produit['reference']} existe déjà (RG1).")

    try:
        produit_id = database.inserer_produit(connexion, produit)
        connexion.commit()
    except sqlite3.Error:
        connexion.rollback()
        raise
    return produit_id


def changer_prix(connexion, reference, nouveau_prix):
    """BONUS – Modifie le prix d'un produit existant (RG2), puis commit()."""
    try:
        prix = convertir_prix(str(nouveau_prix))  # accepte "74,90", "74.9" ou 74.9
    except ErreurValidation as erreur:
        raise ErreurMetier(f"Prix refusé : {erreur}") from erreur

    reference = _normaliser_reference(reference)
    try:
        nb_modifies = database.modifier_prix(connexion, reference, prix)
        if nb_modifies == 0:
            raise ErreurMetier(f"Produit introuvable : {reference}")
        connexion.commit()
    except (sqlite3.Error, ErreurMetier):
        connexion.rollback()
        raise
    return prix


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit jamais vendu (RG7), puis commit()."""
    reference = _normaliser_reference(reference)
    produit = database.trouver_par_reference(connexion, reference)
    if produit is None:
        raise ErreurMetier(f"Produit introuvable : {reference}")

    # RG7 : on garde les produits qui ont un historique de ventes.
    if database.compter_ventes_produit(connexion, produit["id"]) > 0:
        raise ErreurMetier(f"Suppression impossible : {reference} a déjà été vendu (RG7).")

    try:
        database.supprimer_produit(connexion, reference)
        connexion.commit()
    except sqlite3.Error:
        connexion.rollback()
        raise


def exporter_rapports(connexion):
    """BONUS – Écrit alertes_stock.csv (et les autres rapports) dans config.EXPORT_DIR."""
    # sqlite3.Row se transforme en dictionnaire avec dict(), ce qu'attend ecrire_csv.
    alertes = [dict(p) for p in database.produits_en_alerte(connexion)]
    categories = [dict(c) for c in database.ca_par_categorie(connexion)]
    top = [dict(t) for t in database.top_produits(connexion)]

    fichiers = [
        (config.EXPORT_DIR / "alertes_stock.csv", alertes,
         ["reference", "nom", "categorie", "quantite", "seuil_alerte", "fournisseur"]),
        (config.EXPORT_DIR / "ca_par_categorie.csv", categories,
         ["categorie", "nb_articles", "ca"]),
        (config.EXPORT_DIR / "top_produits.csv", top,
         ["reference", "nom", "quantite_vendue"]),
    ]
    for chemin, lignes, colonnes in fichiers:
        csv_service.ecrire_csv(chemin, lignes, colonnes)

    return [chemin for chemin, _, _ in fichiers]
