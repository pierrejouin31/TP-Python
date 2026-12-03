# Journal de bord IA – Équipe Ange-Kevin, Josué, Pierre

> À remplir **au fil de l'eau**, après chaque interaction importante avec un agent. Ce journal alimente directement la partie 7 de votre rapport. 3 minutes par entrée suffisent.

| Heure | Étape | Agent | Prompt envoyé (résumé) | Réponse retenue | Ce que nous avons modifié / rejeté et pourquoi |
|---|---|---|---|---|---|
| 03/12 11h | 1 et 2 | Claude (chat) | Rédaction du backlog produit (user stories, priorisation MoSCoW) et du document de conception (architecture en couches, tableau RG → fonction, tables) | `backlog.md` et `conception.md`, rédigés par Claude (chat) | Aucune modification : documents gardés tels quels |
| 03/12 | 3 à 9 | Claude Code (Opus 5.5), hors des 4 agents du kit | « Complète tous les squelettes (csv_service, config, validation, schema.sql, database, metier, main) en respectant RG1 à RG10, puis écris au moins 8 tests pytest. » | Tout le code des fichiers .py, schema.sql et 40 tests, bonus compris, générés en une seule séance | Rien modifié à ce stade. Non retenu par l'IA elle-même : le paramètre bonus `chemin_ventes` de `reinitialiser_et_importer` (consigne : ne pas changer les signatures). Choix hors guide à savoir justifier : encodage `utf-8-sig`, filet `except Exception` dans le menu. |
| 03/12 16h | 8 et 10 | Claude (chat) | « Le choix 1 du menu semble tourner en boucle » ; finalisation README, backlog, préparation de la soutenance | Ce n'était pas un bug : le menu se réaffichait et cachait le résultat. Ajout d'une pause « Appuyez sur Entrée » dans `main.py`. README complété, backlog coché après vérification, fiche `SOUTENANCE.md` | Gardé tel quel |
| | | | | | |
| | | | | | |

## Part du code écrite par l'équipe (auto-évaluation honnête)

| Fichier | Écrit par nous sans aide | Écrit avec indices de l'IA | Extrait fourni par l'IA puis adapté |
|---|---|---|---|
| config.py | 0 % | 0 % | 100 % (seul le dictionnaire CATEGORIES était à écrire) |
| csv_service.py | 0 % | 0 % | 100 % |
| validation.py | 0 % | 0 % | 100 % |
| database.py | 0 % | 0 % | 100 % |
| metier.py | 0 % | 0 % | 100 % |
| main.py | 0 % | 0 % | 100 % |
| schema.sql | 0 % | 0 % | 100 % |
| tests/ | 0 % | 0 % | 100 % |

> Le code a été généré par Claude Code en une seule séance, le 03/12, et n'a pas encore été adapté par l'équipe. Ce tableau sera mis à jour si nous réécrivons ou modifions des parties.
