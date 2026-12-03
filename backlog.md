# Backlog produit TechStock

Équipe : Ange-Kevin, Josué, Pierre. Priorisation MoSCoW (Must, Should, Could, Won't).
Cochez au fur et à mesure.

| # | User Story | Priorité | Critères d'acceptation | État |
|---|---|---|---|---|
| US1 | En tant que gérant, je veux importer le fichier produits.csv afin de remplir la base sans ressaisie. | Must | 24 produits importés, 8 lignes rejetées, base vidée puis réimportée à chaque import | [ ] |
| US2 | En tant que gérant, je veux connaître les lignes refusées et leur raison afin de corriger mon tableur. | Must | `exports/rejets_produits.csv` toujours écrit, avec numéro de ligne et message d'erreur (RG8) | [ ] |
| US3 | En tant que vendeur, je veux lister et rechercher les produits afin de renseigner un client. | Must | Liste triée par référence ; recherche insensible à la casse et aux accents ("écran" = "ÉCRAN") | [ ] |
| US4 | En tant que vendeur, je veux enregistrer une vente afin de mettre le stock à jour immédiatement. | Must | 5 × REF001 = 99,50 € et stock 45 → 40 ; vente refusée si quantité ≤ 0 ou > stock (RG4, RG5) | [ ] |
| US5 | En tant que gérant, je veux voir les produits en alerte afin de recommander à temps. | Must | Alerte quand quantité ≤ seuil (RG6), du plus petit stock au plus grand | [ ] |
| US6 | En tant que gérant, je veux voir le CA total et la valeur du stock afin de suivre mon activité. | Must | Valeur du stock après import : 21 918,48 € ; CA = somme quantité × prix de vente | [ ] |
| US7 | En tant qu'utilisateur, je veux un menu qui ne plante jamais afin de travailler sans formation. | Must | Saisies "abc", choix 9, référence inconnue : message d'erreur, pas de plantage | [ ] |
| US8 | En tant que gérant, je veux importer l'historique ventes.csv afin d'avoir un CA complet. | Should | Stock non modifié par l'historique (RG9), rejets exportés | [ ] |
| US9 | En tant que gérant, je veux modifier un prix ou supprimer un produit afin de tenir mon catalogue à jour. | Could | Suppression refusée si le produit a déjà été vendu (RG7) | [ ] |
| US10 | En tant que gérant, je veux le CA par catégorie et le top 5 afin de savoir ce qui se vend. | Could | JOIN + GROUP BY, tri décroissant | [ ] |
| - | Interface graphique ou web | Won't | Hors périmètre : application en ligne de commande | - |
