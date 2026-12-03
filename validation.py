"""Couche DONNÉES – nettoyage et validation des lignes lues dans les CSV.

Règle : aucune lecture de fichier, aucun accès à la base ici.
Chaque fonction reçoit des chaînes de caractères brutes et retourne une valeur propre,
ou lève ErreurValidation avec un message compréhensible par le gérant.
"""
import math
from datetime import datetime

import config


class ErreurValidation(Exception):
    """Levée quand une donnée ne respecte pas les règles de gestion."""


def nettoyer_texte(valeur):
    """Retourne la chaîne sans espaces superflus. None devient "" (chaîne vide)."""
    if valeur is None:
        return ""
    return str(valeur).strip()


def convertir_prix(valeur):
    """Convertit un prix texte en float arrondi au centime (RG2).

    "19.90" -> 19.9   |   "7,50" -> 7.5
    "" -> ErreurValidation("prix manquant")
    "abc" -> ErreurValidation   |   "-3" -> ErreurValidation
    Piège : float("nan") et float("inf") ne lèvent PAS d'erreur en Python, mais ce ne
    sont pas des prix (indice : math.isfinite).
    """
    texte = nettoyer_texte(valeur).replace(",", ".")
    if texte == "":
        raise ErreurValidation("prix manquant")

    try:
        prix = float(texte)
    except ValueError:
        raise ErreurValidation(f"prix invalide : '{texte}' n'est pas un nombre")

    if not math.isfinite(prix):
        raise ErreurValidation(f"prix invalide : '{texte}'")
    if prix < 0:
        raise ErreurValidation(f"prix négatif interdit : {texte}")
    return round(prix, 2)


def convertir_entier(valeur, champ, defaut=None, minimum=0):
    """Convertit un texte en entier >= minimum.

    champ  : nom du champ, utilisé dans les messages d'erreur ("quantite", "seuil_alerte"…)
    defaut : valeur retournée si le texte est vide ; si defaut est None, une valeur vide est une erreur.
    """
    texte = nettoyer_texte(valeur)
    if texte == "":
        if defaut is None:
            raise ErreurValidation(f"{champ} manquant(e)")
        return defaut

    try:
        nombre = int(texte)
    except ValueError:
        raise ErreurValidation(f"{champ} invalide : '{texte}' n'est pas un nombre entier")

    if nombre < minimum:
        raise ErreurValidation(f"{champ} invalide : {nombre} (minimum {minimum})")
    return nombre


def normaliser_categorie(valeur):
    """Retourne la forme officielle de la catégorie grâce à config.CATEGORIES.

    "  ecran " -> "Écran". Catégorie inconnue -> ErreurValidation.
    """
    texte = nettoyer_texte(valeur)
    if texte == "":
        raise ErreurValidation("catégorie manquante")

    cle = texte.lower()
    if cle not in config.CATEGORIES:
        raise ErreurValidation(f"catégorie inconnue : '{texte}'")
    return config.CATEGORIES[cle]


def valider_produit(ligne):
    """Transforme une ligne brute de produits.csv en NOUVEAU dictionnaire propre et typé.

    Clés retournées : reference (majuscules), nom, categorie, prix (float), quantite (int),
    seuil_alerte (int, défaut RG3), fournisseur (défaut RG3).
    Lève ErreurValidation au premier problème rencontré.
    Attention : une ligne incomplète contient des valeurs None (voir cours 2.4).
    """
    # .get() renvoie None si la clé n'existe pas : nettoyer_texte le transforme en "".
    reference = nettoyer_texte(ligne.get("reference")).upper()
    if reference == "":
        raise ErreurValidation("référence manquante")

    nom = nettoyer_texte(ligne.get("nom"))
    if nom == "":
        raise ErreurValidation("nom manquant")

    fournisseur = nettoyer_texte(ligne.get("fournisseur"))
    if fournisseur == "":
        fournisseur = config.FOURNISSEUR_DEFAUT  # RG3

    return {
        "reference": reference,
        "nom": nom,
        "categorie": normaliser_categorie(ligne.get("categorie")),
        "prix": convertir_prix(ligne.get("prix")),                      # RG2
        "quantite": convertir_entier(ligne.get("quantite"), "quantite"),  # RG2
        "seuil_alerte": convertir_entier(ligne.get("seuil_alerte"), "seuil_alerte",
                                         defaut=config.SEUIL_ALERTE_DEFAUT),  # RG3
        "fournisseur": fournisseur,
    }


# ---------------------------------------------------------------- BONUS (étape 6)
def valider_date(valeur):
    """BONUS – Vérifie le format AAAA-MM-JJ (datetime.strptime). Retourne la date (str)."""
    texte = nettoyer_texte(valeur)
    if texte == "":
        raise ErreurValidation("date manquante")
    try:
        datetime.strptime(texte, "%Y-%m-%d")
    except ValueError:
        raise ErreurValidation(f"date invalide : '{texte}' (format attendu AAAA-MM-JJ)")
    return texte


def valider_vente(ligne):
    """BONUS – Valide une ligne de ventes.csv -> {"date", "reference", "quantite" (int >= 1)}."""
    date = valider_date(ligne.get("date"))

    reference = nettoyer_texte(ligne.get("reference")).upper()
    if reference == "":
        raise ErreurValidation("référence manquante")

    quantite = convertir_entier(ligne.get("quantite"), "quantite", minimum=1)  # RG4
    return {"date": date, "reference": reference, "quantite": quantite}
