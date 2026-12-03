"""Couche PRÉSENTATION – menu en ligne de commande.

Règles : pas de SQL ici, pas de règle de gestion. On appelle metier (et les lectures de
database), on affiche, et on attrape les erreurs. Une fois le code écrit, AUCUNE saisie
ne doit faire planter l'application.
"""
import sqlite3

import config
import database
import metier
from metier import ErreurMetier


def afficher_produits(produits):
    """Affiche une liste de produits sous forme de tableau aligné (f-strings)."""
    if not produits:
        print("Aucun produit.")
        return

    print(f"{'Réf.':<8}{'Nom':<30}{'Catégorie':<14}{'Prix':>9}{'Stock':>7}{'Seuil':>7}  Fournisseur")
    print("-" * 90)
    for p in produits:
        # "!" en fin de ligne signale un produit en alerte (RG6)
        alerte = " !" if p["quantite"] <= p["seuil_alerte"] else ""
        print(f"{p['reference']:<8}{p['nom'][:29]:<30}{p['categorie']:<14}{p['prix']:>9.2f}"
              f"{p['quantite']:>7}{p['seuil_alerte']:>7}  {p['fournisseur'] or ''}{alerte}")
    print(f"{len(produits)} produit(s).")


def saisir_entier(message):
    """Redemande la saisie tant que l'utilisateur ne tape pas un nombre entier."""
    while True:
        try:
            return int(input(message).strip())
        except ValueError:
            print("Veuillez saisir un nombre entier (ex. 3).")


def menu():
    print("""
===== TechStock =====
1. Importer le CSV des produits (réinitialise la base)
2. Lister les produits
3. Rechercher un produit
4. Enregistrer une vente
5. Alertes de stock
6. Statistiques
7. Importer l'historique des ventes (bonus)
8. Ajouter un produit (bonus)
9. Modifier le prix d'un produit (bonus)
10. Supprimer un produit (bonus)
11. Exporter les rapports CSV (bonus)
0. Quitter""")
    return input("Votre choix : ").strip()


def main():
    try:
        connexion = database.get_connexion()
        database.initialiser_base(connexion)
    except (sqlite3.Error, OSError) as e:
        print(f"Impossible d'ouvrir la base de données : {e}")
        return

    while True:
        try:
            choix = menu()
            if choix == "1":
                nb, rejets = metier.reinitialiser_et_importer(connexion)
                print(f"Produits : {nb} importés, {len(rejets)} rejetés. "
                      f"-> détail dans exports/rejets_produits.csv")
            elif choix == "2":
                afficher_produits(database.lister_produits(connexion))
            elif choix == "3":
                mot_cle = input("Mot-clé (nom ou catégorie) : ")
                afficher_produits(database.rechercher_produits(connexion, mot_cle))
            elif choix == "4":
                reference = input("Référence : ")
                quantite = saisir_entier("Quantité : ")
                montant, stock, alerte = metier.enregistrer_vente(connexion, reference, quantite)
                print(f"Vente OK : {montant:.2f} €. Stock restant : {stock}.")
                if alerte:
                    print("ATTENTION : stock sous le seuil d'alerte !")
            elif choix == "5":
                afficher_produits(database.produits_en_alerte(connexion))
            elif choix == "6":
                stats = metier.statistiques(connexion)
                print(f"Produits : {stats['nb_produits']} | Valeur du stock : "
                      f"{stats['valeur_stock']:.2f} € | CA : {stats['ca_total']:.2f} € | "
                      f"Alertes : {stats['alertes']}")
                if stats["ca_par_categorie"]:
                    print("\nCA par catégorie :")
                    for c in stats["ca_par_categorie"]:
                        print(f"  {c['categorie']:<14}{c['nb_articles']:>5} article(s){c['ca']:>11.2f} €")
                    print("\nTop 5 des produits les plus vendus :")
                    for t in stats["top_produits"]:
                        print(f"  {t['reference']:<8}{t['nom'][:29]:<30}{t['quantite_vendue']:>5}")
            elif choix == "7":
                nb, rejets = metier.importer_ventes(connexion)
                print(f"Ventes : {nb} importées, {len(rejets)} rejetées. "
                      f"-> détail dans exports/rejets_ventes.csv")
            elif choix == "8":
                # On saisit tout en texte : la validation est faite par metier/validation.
                donnees = {colonne: input(f"{colonne} : ") for colonne in config.COLONNES_PRODUITS}
                metier.ajouter_produit(connexion, donnees)
                print("Produit ajouté.")
            elif choix == "9":
                reference = input("Référence : ")
                prix = metier.changer_prix(connexion, reference, input("Nouveau prix : "))
                print(f"Prix modifié : {prix:.2f} €.")
            elif choix == "10":
                reference = input("Référence : ")
                if input(f"Supprimer {reference.strip().upper()} ? (o/n) : ").strip().lower() == "o":
                    metier.supprimer_produit(connexion, reference)
                    print("Produit supprimé.")
                else:
                    print("Suppression annulée.")
            elif choix == "11":
                for chemin in metier.exporter_rapports(connexion):
                    print(f"Rapport écrit : exports/{chemin.name}")
            elif choix == "0":
                break
            else:
                print("Choix invalide.")
        except (ErreurMetier, FileNotFoundError) as e:
            print(f"Erreur : {e}")
        except UnicodeDecodeError:
            print("Erreur : un fichier CSV n'est pas encodé en UTF-8.")
        except sqlite3.Error as e:
            connexion.rollback()
            print(f"Erreur de base de données : {e}")
        except OSError as e:
            # ex. PermissionError : rejets_produits.csv est ouvert dans Excel
            print(f"Erreur de fichier : {e}")
        except (KeyboardInterrupt, EOFError):
            # Ctrl+C ou fin de saisie : on quitte proprement au lieu de planter
            print()
            break
        except Exception as e:
            # Filet de sécurité : le menu ne doit jamais planter.
            connexion.rollback()
            print(f"Erreur inattendue : {e}")
        # Pause après chaque action, réussie ou non : sans elle, le menu se réaffiche
        # aussitôt et cache le résultat ou le message d'erreur.
        try:
            input("\nAppuyez sur Entrée pour revenir au menu...")
        except (KeyboardInterrupt, EOFError):
            break
    connexion.close()
    print("Au revoir !")


if __name__ == "__main__":
    main()
