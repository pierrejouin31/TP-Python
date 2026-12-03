-- Couche STOCKAGE – script de création de la base TechStock.
-- Exécuté par database.initialiser_base() : la base se recrée toute seule.
-- Tables écrites à partir du dictionnaire de données (support, section 3.5).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS produits (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    reference    TEXT    NOT NULL UNIQUE,                              -- RG1
    nom          TEXT    NOT NULL,
    categorie    TEXT    NOT NULL,
    prix         REAL    NOT NULL CHECK (prix >= 0),                   -- RG2
    quantite     INTEGER NOT NULL CHECK (quantite >= 0),               -- RG2
    seuil_alerte INTEGER NOT NULL DEFAULT 5 CHECK (seuil_alerte >= 0), -- RG3
    fournisseur  TEXT                                                  -- facultatif
);

CREATE TABLE IF NOT EXISTS ventes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id    INTEGER NOT NULL REFERENCES produits(id),  -- une vente vise un produit existant
    date_vente    TEXT    NOT NULL,                          -- format AAAA-MM-JJ
    quantite      INTEGER NOT NULL CHECK (quantite > 0),     -- RG4
    prix_unitaire REAL    NOT NULL CHECK (prix_unitaire >= 0) -- RG10 : prix au moment de la vente
);
