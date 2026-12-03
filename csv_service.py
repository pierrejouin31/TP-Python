"""Couche DONNÉES – lecture et écriture de fichiers CSV.

Règle : ce module ne connaît AUCUNE règle métier. Il lit et écrit, c'est tout.
"""
import csv
from pathlib import Path

import config

# "utf-8-sig" = de l'UTF-8 qui accepte (en lecture) et écrit (en écriture) la petite
# marque invisible "BOM" qu'Excel ajoute en début de fichier. Sans cela, la première
# colonne s'appellerait "﻿reference" au lieu de "reference" après un passage par Excel.
ENCODAGE = "utf-8-sig"


def lire_csv(chemin):
    """Lit un fichier CSV (séparateur config.SEPARATEUR, encodage UTF-8).

    Retourne une liste de dictionnaires (une entrée par ligne, clés = noms de colonnes).
    Lève FileNotFoundError avec un message clair si le fichier n'existe pas.
    """
    chemin = Path(chemin)
    if not chemin.exists():
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")

    # newline="" : recommandé par la documentation du module csv.
    with open(chemin, encoding=ENCODAGE, newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=config.SEPARATEUR)
        # Une ligne trop courte donne des valeurs None pour les colonnes absentes :
        # on les garde telles quelles, c'est validation.py qui décidera quoi en faire.
        return list(lecteur)


def ecrire_csv(chemin, lignes, colonnes):
    """Écrit une liste de dictionnaires dans un fichier CSV avec un en-tête.

    chemin  : Path du fichier à créer (le dossier parent est créé s'il n'existe pas)
    lignes  : liste de dictionnaires
    colonnes: liste des noms de colonnes, dans l'ordre souhaité
    Astuce : DictWriter(..., extrasaction="ignore") ignore les clés en trop.
    """
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with open(chemin, "w", encoding=ENCODAGE, newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=colonnes,
                                  delimiter=config.SEPARATEUR, extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
