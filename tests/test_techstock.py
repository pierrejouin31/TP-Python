"""Tests automatisés (étape 9). Lancer : python -m pytest -v

Les identifiants (CSV-01, MET-01, LIM-03…) renvoient au plan de tests du support (partie 7).
"""
import pytest

import config
import csv_service
import database
import metier
from metier import ErreurMetier
from validation import (ErreurValidation, convertir_entier, convertir_prix, nettoyer_texte,
                        normaliser_categorie, valider_produit)


# ============================================================ Exemples fournis
def test_prix_avec_virgule():
    assert convertir_prix("7,50") == 7.5


def test_prix_vide_refuse():
    with pytest.raises(ErreurValidation):
        convertir_prix("")


def test_import_produits(connexion):
    nb, rejets = metier.importer_produits(connexion)
    assert nb == 24
    assert len(rejets) == 8


# ============================================================ Fixture utilitaire
@pytest.fixture
def base_importee(connexion):
    """Base en mémoire contenant les 24 produits valides de produits.csv."""
    metier.importer_produits(connexion)
    return connexion


# ============================================================ Fichiers CSV
def test_lecture_des_deux_csv():
    """CSV-01 et CSV-02 : nombre de lignes de données lues."""
    assert len(csv_service.lire_csv(config.CSV_PRODUITS)) == 32
    assert len(csv_service.lire_csv(config.CSV_VENTES)) == 28


def test_fichier_absent():
    """CSV-03 : un fichier absent lève FileNotFoundError avec un message clair."""
    with pytest.raises(FileNotFoundError, match="introuvable"):
        csv_service.lire_csv(config.DATA_DIR / "absent.csv")


def test_fichier_avec_entete_seul(connexion, tmp_path):
    """CSV-04 : en-tête seul -> 0 produit, 0 rejet, pas d'erreur."""
    chemin = tmp_path / "vide.csv"
    chemin.write_text(";".join(config.COLONNES_PRODUITS) + "\n", encoding="utf-8")
    assert metier.importer_produits(connexion, chemin) == (0, [])


def test_fichier_rejets_ecrit(base_importee, exports_temporaires):
    """CSV-06 : rejets_produits.csv contient 8 lignes, chacune avec numéro et raison."""
    rejets = csv_service.lire_csv(exports_temporaires / "rejets_produits.csv")
    assert len(rejets) == 8
    assert all(r["ligne"] and r["erreur"] for r in rejets)


def test_colonne_manquante(connexion, tmp_path):
    """CSV-08 : une colonne absente de l'en-tête -> ErreurMetier qui la nomme."""
    chemin = tmp_path / "sans_prix.csv"
    chemin.write_text("reference;nom;categorie;quantite;seuil_alerte;fournisseur\n"
                      "REF001;Souris;Audio;3;2;X\n", encoding="utf-8")
    with pytest.raises(ErreurMetier, match="prix"):
        metier.importer_produits(connexion, chemin)


# ============================================================ Validation
def test_nettoyer_texte_none():
    """FON-02 : None devient une chaîne vide."""
    assert nettoyer_texte(None) == ""


@pytest.mark.parametrize("valeur", ["abc", "-3", "nan", "inf"])
def test_prix_invalides_refuses(valeur):
    """RG2 : texte, négatif, nan et inf ne sont pas des prix."""
    with pytest.raises(ErreurValidation):
        convertir_prix(valeur)


def test_prix_zero_accepte():
    """LIM-04 : un prix de 0 € est accepté (RG2 : >= 0)."""
    assert convertir_prix("0") == 0


def test_seuil_absent_vaut_defaut():
    """RG3 : un seuil vide prend la valeur par défaut."""
    assert convertir_entier("", "seuil_alerte", defaut=5) == 5


def test_categorie_normalisee():
    assert normaliser_categorie("  ecran ") == "Écran"
    with pytest.raises(ErreurValidation):
        normaliser_categorie("Jardin")


def test_ligne_incomplete_refusee():
    """Une ligne trop courte contient des None : elle doit être rejetée, pas planter."""
    ligne = {"reference": "REF031", "nom": "Écran", "categorie": "ecran", "prix": "399.00",
             "quantite": None, "seuil_alerte": None, "fournisseur": None}
    with pytest.raises(ErreurValidation):
        valider_produit(ligne)


# ============================================================ Import (RG1, RG3, RG8)
def test_valeurs_par_defaut_apres_import(base_importee):
    """RG3 : REF028 sans seuil -> 5 ; REF030 sans fournisseur -> "Inconnu"."""
    assert database.trouver_par_reference(base_importee, "REF028")["seuil_alerte"] == 5
    assert database.trouver_par_reference(base_importee, "REF030")["fournisseur"] == "Inconnu"


def test_doublon_rejete(base_importee):
    """RG1 : REF005 apparaît deux fois, un seul exemplaire est en base."""
    assert len([p for p in database.lister_produits(base_importee)
                if p["reference"] == "REF005"]) == 1


def test_reimport_sans_doublon(base_importee):
    """Choix 1 du menu rejoué : la base est vidée puis réimportée (toujours 24)."""
    nb, _ = metier.reinitialiser_et_importer(base_importee)
    assert nb == 24
    assert len(database.lister_produits(base_importee)) == 24


def test_reimport_fichier_absent_ne_touche_pas_la_base(base_importee):
    """Si le CSV est absent, la base garde ses 24 produits."""
    with pytest.raises(FileNotFoundError):
        metier.reinitialiser_et_importer(base_importee, config.DATA_DIR / "absent.csv")
    assert len(database.lister_produits(base_importee)) == 24


def test_accents_conserves(base_importee):
    """CSV-05 : les accents sont intacts en base."""
    assert database.trouver_par_reference(base_importee, "REF018")["nom"] == "Processeur 8 cœurs"


# ============================================================ Ventes (RG4, RG5, RG6, RG10)
def test_vente_decremente_stock(base_importee):
    """MET-01 : 5 x REF001 = 99,50 € et stock 45 -> 40, vérifié EN BASE."""
    montant, stock, alerte = metier.enregistrer_vente(base_importee, "REF001", 5)
    assert montant == 99.5
    assert stock == 40
    assert alerte is False
    assert database.trouver_par_reference(base_importee, "REF001")["quantite"] == 40


def test_vente_superieure_au_stock(base_importee):
    """MET-02 : 1 x REF011 (stock 0) est refusée et la base ne change pas."""
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(base_importee, "REF011", 1)
    assert database.trouver_par_reference(base_importee, "REF011")["quantite"] == 0
    assert database.chiffre_affaires_total(base_importee) == 0


def test_vente_du_stock_exact(base_importee):
    """MET-03 : 2 x REF004 (stock 2) acceptée, stock 0, alerte."""
    _, stock, alerte = metier.enregistrer_vente(base_importee, "REF004", 2)
    assert stock == 0
    assert alerte is True


@pytest.mark.parametrize("quantite", [0, -2])
def test_vente_quantite_nulle_ou_negative(base_importee, quantite):
    """LIM-01 et LIM-02 : quantité 0 ou négative refusée."""
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(base_importee, "REF001", quantite)


def test_vente_reference_minuscules(base_importee):
    """LIM-05 : "ref001" est trouvée (normalisée en majuscules)."""
    _, stock, _ = metier.enregistrer_vente(base_importee, "ref001", 1)
    assert stock == 44


def test_vente_produit_inconnu(base_importee):
    with pytest.raises(ErreurMetier, match="introuvable"):
        metier.enregistrer_vente(base_importee, "REF999", 1)


def test_prix_de_vente_fige(base_importee):
    """MET-05 / RG10 : changer le prix après une vente ne modifie pas le CA."""
    metier.enregistrer_vente(base_importee, "REF001", 5)
    metier.changer_prix(base_importee, "REF001", "1,00")
    assert database.chiffre_affaires_total(base_importee) == 99.5


# ============================================================ Alertes et statistiques
def test_alertes_apres_import(base_importee):
    """MET-10 : 3 produits en alerte, du plus faible stock au plus élevé."""
    refs = [p["reference"] for p in database.produits_en_alerte(base_importee)]
    assert refs == ["REF011", "REF004", "REF022"]


def test_alerte_quantite_egale_seuil(connexion):
    """LIM-03 : quantité 5 et seuil 5 -> en alerte (<=)."""
    database.inserer_produit(connexion, {
        "reference": "T1", "nom": "Test", "categorie": "Audio", "prix": 1.0,
        "quantite": 5, "seuil_alerte": 5, "fournisseur": "X"})
    assert [p["reference"] for p in database.produits_en_alerte(connexion)] == ["T1"]


def test_recherche_avec_accents(base_importee):
    """FON-05 : "écran", "ÉCRAN" et "Écran" trouvent les mêmes produits."""
    resultats = [[p["reference"] for p in database.rechercher_produits(base_importee, mot)]
                 for mot in ("écran", "ÉCRAN", "Écran")]
    assert resultats[0] == resultats[1] == resultats[2]
    assert "REF003" in resultats[0]


def test_valeur_du_stock(base_importee):
    """MET-14 : valeur du stock après import = 21 918,48 €."""
    assert database.valeur_stock(base_importee) == pytest.approx(21918.48)


def test_statistiques_sans_vente(connexion):
    """LIM-07 : base vide -> CA = 0 (et pas None)."""
    stats = metier.statistiques(connexion)
    assert stats["ca_total"] == 0
    assert stats["nb_produits"] == 0


# ============================================================ Bonus
def test_import_ventes_ne_change_pas_le_stock(base_importee):
    """MET-12 / RG9 : CA historique 2 916,39 € et stock de REF001 inchangé."""
    nb, rejets = metier.importer_ventes(base_importee)
    assert (nb, len(rejets)) == (23, 5)
    assert database.chiffre_affaires_total(base_importee) == pytest.approx(2916.39)
    assert database.trouver_par_reference(base_importee, "REF001")["quantite"] == 45


def test_suppression_produit_vendu_interdite(base_importee):
    """MET-08 / RG7 : un produit déjà vendu ne peut pas être supprimé."""
    metier.enregistrer_vente(base_importee, "REF001", 1)
    with pytest.raises(ErreurMetier):
        metier.supprimer_produit(base_importee, "REF001")
    assert database.trouver_par_reference(base_importee, "REF001") is not None


def test_suppression_produit_jamais_vendu(base_importee):
    """MET-09 : REF030 (jamais vendu) est supprimé."""
    metier.supprimer_produit(base_importee, "REF030")
    assert database.trouver_par_reference(base_importee, "REF030") is None


def test_ajout_doublon_refuse(base_importee):
    """MET-06 / RG1 : ajouter REF001 une seconde fois est refusé."""
    with pytest.raises(ErreurMetier):
        metier.ajouter_produit(base_importee, {
            "reference": "REF001", "nom": "Copie", "categorie": "Audio", "prix": "1",
            "quantite": "1", "seuil_alerte": "", "fournisseur": ""})


def test_ca_par_categorie_coherent(base_importee):
    """MET-13 : la somme des CA par catégorie = CA total."""
    metier.importer_ventes(base_importee)
    stats = metier.statistiques(base_importee)
    assert sum(c["ca"] for c in stats["ca_par_categorie"]) == pytest.approx(stats["ca_total"])
