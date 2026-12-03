"""Paramètres de l'application TechStock (fichier fourni, aucune logique ici)."""
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
DB_PATH = BASE_DIR / "techstock.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

CSV_PRODUITS = DATA_DIR / "produits.csv"
CSV_VENTES = DATA_DIR / "ventes.csv"
SEPARATEUR = ";"

# Colonnes attendues dans l'en-tête de chaque fichier CSV
COLONNES_PRODUITS = ["reference", "nom", "categorie", "prix", "quantite", "seuil_alerte",
                     "fournisseur"]
COLONNES_VENTES = ["date", "reference", "quantite"]

SEUIL_ALERTE_DEFAUT = 5
FOURNISSEUR_DEFAUT = "Inconnu"

# Catégories autorisées.
# clé = catégorie écrite en minuscules, valeur = forme officielle.
# Chaque catégorie accentuée a aussi sa variante sans accent (ex. "cable" -> "Câble").
CATEGORIES = {
    "accessoire": "Accessoire",
    "audio": "Audio",
    "câble": "Câble",
    "cable": "Câble",
    "composant": "Composant",
    "écran": "Écran",
    "ecran": "Écran",
    "énergie": "Énergie",
    "energie": "Énergie",
    "impression": "Impression",
    "périphérique": "Périphérique",
    "peripherique": "Périphérique",
    "réseau": "Réseau",
    "reseau": "Réseau",
    "stockage": "Stockage",
}
