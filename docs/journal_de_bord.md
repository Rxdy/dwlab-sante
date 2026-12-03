# Journal de bord — DW Lab (choix du sujet et de la source)

> **Reprise (3 déc. 2026, après les vérifications)** : sujet validé par l'enseignant avec **périmètre réduit : médecins généralistes + périmètre géographique à choisir**. Sources vérifiées : RPPS (Parquet lisibles via DuckDB + libstdc++ de Nix), INSEE TCRD_021 (département, 2026), INSEE commune 2023, APL DREES médecins généralistes 2022-2024. Clé d'activité sans collision et empreinte de ligne : voir les sections en fin de journal. Fait : manifeste avec indicateur `modifie_vs_precedent`. Reste : choisir le périmètre géographique ; trancher l'identifiant d'activité (source à retrouver) ; installer la capture + cron **sur le Raspberry Pi** (7 Go libres) ; modèle dimensionnel ; reporter le formulaire (ligne « Contraintes techniques ») ; vérifier la licence INSEE 2023.

Document de travail, réutilisable pour la note de synthèse et le guide de lecture.
Chaque entrée indique ce qui est **établi** (lu dans un document ou sur une fiche) et ce qui reste **à vérifier**.

---

## 1. Contraintes issues des documents du dossier

Sources : `consignes/Consignes_soutenance_DW_Lab_v2.pdf`, `consignes/guide.pdf`.

### Échéances
| Date | Événement |
|---|---|
| 3 déc. 2026 | Séances 01 (cadrer la décision) et 02 (qualifier les données, définir les KPI) |
| 10 déc. 2026 | Séances 03 (modéliser l'entrepôt) et 04 (extraire avec Talend) |
| 7 janv. 2027 | Séances 05 (transformer et charger) et 06 (fiabiliser, recetter). **Dépôt du projet terminé au plus tard ce jour.** |
| 14 janv. 2027 | Séance 07 (Data Mart, Power BI, recommandation) puis soutenance l'après-midi : 18 min + 12 min de questions |

### Exigences techniques
- PostgreSQL, modèle dimensionnel (faits, dimensions, granularité), au moins 3 indicateurs, un tableau de bord Power BI, extraction et chargement avec Talend.
- Données accessibles et réutilisables. Si leur partage n'est pas autorisé, indiquer où les obtenir et comment les préparer. Aucun mot de passe ni clé d'accès dans le dossier.

### Exigences pour la soutenance
- Cadrer la décision : contexte, décideur, décision, options, question principale.
- Qualifier les données : sources, origine, période, périmètre, ce que représente une ligne ; contrôles (valeurs manquantes, doublons, cohérence, couverture) et leurs effets sur les analyses.
- Montrer la chaîne : préparation, chargement, entrepôt, restitution.
- **Démonstration de traçabilité** : suivre un enregistrement identifiable de la source jusqu'à un KPI ou un visuel Power BI (source, staging, transformation, entrepôt, Data Mart). Prévoir un identifiant de ligne stable et la date de récupération.
- Recommandation claire, avec limites, incertitudes et données complémentaires utiles.
- Chaque membre doit pouvoir expliquer les choix.

### Règles de choix du sujet
- Cinq projets proposés : Immobilier, Carburants, Énergie, Emploi, Tourisme. Un projet proposé ne peut être attribué qu'à **un seul groupe**.
- Un projet étudiant est possible, mais l'enseignant doit le valider ; la première séance s'ouvre après validation.

---

## 2. Critères de choix d'une source (dérivés de la section 1)

1. Licence ouverte et réutilisable.
2. Identifiant de ligne stable (pour la traçabilité).
3. Période et périmètre bornables.
4. Une temporalité exploitable, ou une historisation assumée.
5. Volume compatible avec PostgreSQL et Talend sur un poste étudiant.
6. Qualité contrôlable : manquants, doublons, cohérence, couverture.
7. Pas de difficulté de données personnelles non maîtrisée.
8. Une décision claire à éclairer, avec des options comparables.

---

## 3. Pistes examinées

### 3.1 Immobilier — DVF (Demandes de valeurs foncières)
- Source : data.gouv.fr, Licence Ouverte. **À vérifier** : URL, champs et couverture (de mémoire, hors Alsace-Moselle et Mayotte).
- Atouts : colle à l'exemple fictif des consignes ; identifiant de mutation ; contrôles qualité naturels (surface nulle, mutations multi-lignes, valeurs aberrantes).
- Risque : sujet probablement convoité, attribué à un seul groupe.
- Statut : **solution sûre**, recommandée au départ.

### 3.2 Carburants
- Source : prix des carburants en France (data.economie.gouv.fr), flux instantané ou archives annuelles XML. **À vérifier.**
- Atouts : identifiant de station, prix datés.
- Statut : solution de repli si Immobilier est déjà pris.

### 3.3 Annuaire Santé — RPPS (proposition de l'équipe)
Fiche lue via un sous-agent (pas encore vérifiée sur les fichiers) :
- Producteur : Agence du Numérique en Santé (ANS). Licence Ouverte 2.0. Mise à jour quotidienne ; dernière mise à jour affichée le 2 déc. 2026 ; jeu créé le 29 oct. 2025.
- Trois ressources au format txt : `ps-libreacces-personne-activite` (795 Mo : identité, exercice, structure), `ps-libreacces-dipl-autexerc` (267 Mo : diplômes, autorisations), `ps-libreacces-savoirfaire` (54 Mo : savoir-faire, spécialités).
- Champs annoncés : identifiant RPPS, profession, catégorie professionnelle, mode d'exercice (libéral, salarié, bénévole), qualifications, structure d'exercice (référentiels RPPS et FINESS).
- **Inconnues** : noms exacts des colonnes, encodage, séparateur, nombre de lignes, présence de champs de date, URL directes de téléchargement. Couverture temporelle non renseignée sur la fiche.

Analyse :
- Atouts : licence ouverte, identifiant stable, trois tables jointes (modèle dimensionnel naturel), originalité (faible risque de conflit avec un autre groupe).
- Faiblesses : sujet hors liste donc à faire valider ; données **nominatives** (noms et prénoms, conservés tels quels : voir section 4) ; pas d'historique intrinsèque ; une seconde source (population INSEE) est nécessaire pour parler de densité.
- Cadrage possible : décideur = ARS ou jeune médecin ; décision = où renforcer ou installer un type de professionnel ; KPI = professionnels pour 10 000 habitants, part de libéraux et de salariés, nombre de spécialités représentées ; grain du fait = une ligne par professionnel et par activité ou structure d'exercice.

### 3.4 Pistes avec temporalité native (hors liste, à vérifier)
- **Accidents corporels de la route (BAAC, ONISR)** : data.gouv.fr, Licence Ouverte ; quatre tables liées par `Num_Acc` ; fichiers annuels depuis 2005 ; données anonymisées. Réserve : formats variables selon les années.
- **Base Sirene (INSEE)** : un établissement par SIRET, dates de création et de fermeture.
- **Régularité des trains (SNCF Open Data)** : données mensuelles par liaison.

---

## 4. Raisonnement sur la temporalité de RPPS

Constat : le fichier est un **instantané** sans historique propre.

Idée retenue par l'équipe : le fichier source est mis à jour quotidiennement, donc on peut **construire l'historique par captures successives** (instantanés datés). Cette démarche est légitime : fait de type snapshot périodique, dimension en SCD type 2, chargement incrémental. Elle illustre bien les séances d'extraction, de transformation et de chargement.

Limites à assumer devant le jury :
- L'historique ne commence qu'à la première capture. Au mieux environ 35 instantanés entre le 3 déc. 2026 et le 7 janv. 2027 : aucune tendance pluriannuelle possible.
- Les écarts d'un jour à l'autre sont faibles : on observe des flux (arrivées, départs, changements de structure ou de mode d'exercice), pas des évolutions de fond.
- La conclusion de la recommandation doit s'appuyer sur l'instantané le plus récent (par exemple la densité par territoire) ; l'historisation démontre la chaîne technique.
- Prévoir une réponse sur les jours manquants ou les fichiers corrompus.

Mesures à prendre :
- Lancer la capture quotidienne le plus tôt possible, sinon des jours d'historique sont perdus. Conserver la date de récupération et une empreinte de chaque fichier.
- **Décision de l'équipe : pas de pseudonymisation**, les données étant publiques (publiées par l'ANS sous Licence Ouverte 2.0). Les champs sont chargés tels quels.
- Point à pouvoir défendre devant le jury : une donnée publique reste une donnée personnelle au sens du RGPD si elle concerne des personnes identifiables ; la licence autorise la réutilisation mais ne supprime pas l'exigence de ne traiter que ce qui est nécessaire. Réponse préparée : données conservées telles que publiées, aucun usage nominatif dans les KPI ni dans le tableau de bord (agrégats par territoire, profession, mode d'exercice).
- Option à garder en tête si on veut alléger sans rien pseudonymiser : ne pas charger dans l'entrepôt les champs qui ne servent à aucun KPI.

### Volumétrie : piste du format Parquet
- L'équipe indique l'existence d'une source **au format Parquet**, moins volumineuse que les fichiers txt (environ 1,1 Go par jour pour les trois fichiers txt, soit près de 40 Go sur 35 jours en brut).
- **À vérifier** : où elle est publiée, si elle est équivalente en contenu aux fichiers txt, sa licence, sa fréquence de mise à jour, son schéma, et comment la lire avec Talend (le format est peut-être à convertir ou à lire via un autre outil avant chargement dans PostgreSQL).
- Si elle est confirmée, elle réduit fortement le stockage des instantanés et accélère les chargements.

---

## 5. État des décisions

| Point | État |
|---|---|
| Sujet retenu | **Orientation : RPPS**, sujet hors liste, cadré sur l'offre de professionnels de santé par territoire (décision : où renforcer ou installer un type de professionnel). Repli : DVF puis Carburants. À faire valider par l'enseignant. |
| Validation de l'enseignant | À obtenir si sujet hors liste (RPPS, BAAC, etc.) |
| Source principale | RPPS en discussion ; format Parquet à vérifier |
| Sources complémentaires | INSEE : population par sexe et âge à la commune (dénominateur de la densité et proxy du besoin, ex. part des 65 ans et plus), à vérifier. Optionnelle : indicateur APL (DREES) ou zonages ARS, pour confronter nos KPI à une référence officielle. Rester à 2 ou 3 sources maximum. |
| Limites sur les sources | Âge = proxy du besoin, pas le besoin médical réel. Jointure par code commune (fusions, communes sans correspondance à contrôler). Millésimes différents entre RPPS (quotidien) et recensement INSEE. |
| Capture quotidienne | Non lancée |

## 6. Prochaines étapes
1. Vérifier la source Parquet : URL, contenu, licence, schéma, lisibilité avec Talend.
2. Télécharger un échantillon et lister colonnes, encodage, nombre de lignes, champs de date.
3. Décider du sujet et, si hors liste, rédiger la proposition (problème métier, décideur, décision, sources, indicateurs, périmètre, contraintes, livrable).
4. Mettre en place la capture quotidienne datée (sans pseudonymisation, décision de l'équipe).
5. Choisir le périmètre géographique et les KPI définitifs (séance 02).

---

## 7. Constats après examen d'un échantillon RPPS (3 déc. 2026)

Méthode : API data.gouv pour les URL ; téléchargement des premiers Mo de chaque fichier (3 Mo pour personne-activité, 1 Mo pour les deux autres) ; analyse en Python. **L'échantillon est biaisé** (premières lignes triées par identifiant) : les taux ci-dessous sont indicatifs et à refaire sur le fichier complet.

### Confirmé
- Jeu `69025e6c73d1f9b79ca3c365` : licence `lov2` (Licence Ouverte 2.0), fréquence `daily`, dernière mise à jour 2 déc. 2026.
- Tailles : personne-activité 833 874 071 octets, diplômes-autorisations 280 352 079, savoir-faire 56 608 585. Les noms de fichiers publiés contiennent l'horodatage (ex. `20261202-124606`), utile pour dater les captures.
- Format : texte UTF-8, séparateur `|`, ligne d'en-tête, sans guillemets repérés. Personne-activité : 56 colonnes ; diplômes-autorisations : 13 ; savoir-faire : 13.
- Clé de jointure : `Identifiant PP` (type 8) et `Identification nationale PP`, présents dans les 3 fichiers.
- **Parquet** : pas de ressource Parquet dans la fiche data.gouv, mais une conversion automatique existe (lien fourni par l'équipe) : `https://hydra.s3.rbx.io.cloud.ovh.net/parquet/fffda7e9-0ea2-4c35-bba0-4496f3af935d.parquet`. L'identifiant `fffda7e9-…` est celui de la ressource **personne-activité**. Vérifié : réponse HTTP 200, type `application/vnd.apache.parquet`, **142 835 018 octets** (contre 833 874 071 pour le txt, soit environ 6 fois moins), dernière modification 2 déc. 2026 14:57 GMT, lecture partielle possible (`Accept-Ranges: bytes`). Fichier téléchargé dans le dossier de travail temporaire. **Non vérifié** : schéma, types, nombre de lignes, équivalence exacte avec le txt (la lecture a échoué, voir ci-dessous). Seule la ressource personne-activité a été trouvée en Parquet ; pour diplômes-autorisations et savoir-faire, l'identifiant de ressource est à tester de la même façon (`…/parquet/<resource_id>.parquet`).
- Obstacle technique : sur ce poste, pyarrow et duckdb (installés dans un environnement isolé) échouent faute de la bibliothèque système `libstdc++.so.6`. Solution : installer le paquet système `libstdc++6` (droits administrateur) ou lire le Parquet avec Talend ou Power BI Desktop sur le poste de travail.

### Constat bloquant pour la temporalité
- **Aucune colonne de date** dans les trois fichiers (aucun motif de date trouvé dans l'échantillon personne-activité). Pas de date de début d'exercice, pas de date de mise à jour par ligne.
- Conséquence : toute dimension temps vient **uniquement de nos captures** (date de récupération). Aucune analyse de tendance ne repose sur les données elles-mêmes. Cela confirme la section 4.

### Grain
- Personne-activité : environ 8 156 lignes pour 7 942 identifiants distincts dans l'échantillon ; 1 à 6 lignes par professionnel (la grande majorité en a une seule). Aucune ligne strictement identique.
- Une ligne = un professionnel dans un lieu d'exercice (structure), avec un savoir-faire éventuel inclus dans la ligne. Un professionnel qui exerce dans trois structures apparaît trois fois (exemple observé : une sage-femme salariée sur trois sites en Essonne). Pour compter des **personnes**, il faut un `COUNT(DISTINCT Identifiant PP)` ; pour compter des **lieux d'exercice**, on compte les lignes. Règle à fixer et à documenter.
- Le fichier savoir-faire donne un grain différent (une ligne par professionnel et par savoir-faire) : liaison plusieurs-à-plusieurs avec la dimension spécialité.

### Géographie : qualité des champs
- Seuls la structure porte une adresse : `Code postal`, `Code commune`, `Libellé commune` (colonnes 35 à 37). Pas d'adresse du domicile.
- Dans l'échantillon, **environ 34 % des lignes n'ont pas de code commune** (même taux que le code postal et la raison sociale du site) ; le champ le plus renseigné pour les lignes avec structure est la commune. À mesurer sur le fichier complet : c'est un contrôle de couverture central.
- **Les colonnes `Code Département (structure)` et `Libellé Département (structure)` sont vides à 100 %** : le département doit être dérivé du code commune ou postal (attention à la Corse, aux DOM et aux communes nouvelles).
- Autres champs souvent vides : mode d'exercice (environ 29 %), SIRET (65 %), FINESS (62 %), savoir-faire dans le fichier personne-activité (59 %).

### Contenu de l'échantillon (biais)
- L'échantillon ne contient presque que quatre professions : médecins, chirurgiens-dentistes, pharmaciens, sages-femmes ; infirmiers très peu représentés (17 lignes). Le fichier complet contient très probablement plus de professions. À confirmer sur le fichier entier.
- Préfixes communes les plus fréquents : 75, 92, 78, 77, 91, 59, 97.

### Données personnelles
- Noms et prénoms d'exercice présents dans les trois fichiers ; adresses e-mail et téléphones dans les coordonnées des structures. Décision de l'équipe : pas de pseudonymisation (section 4). Les coordonnées de contact (téléphone, e-mail, télécopie) ne servent à aucun KPI : bons candidats à ne pas charger dans l'entrepôt.

### Source INSEE (population par âge) : piste identifiée, à télécharger et vérifier
- Page « Évolution et structure de la population en 2022 » : https://www.insee.fr/fr/statistiques/8581696 . D'après les résultats de recherche : fichier commune, France hors Mayotte, en csv (environ 46 Mo) ou xlsx (environ 101 Mo) ; colonnes de type `P22_POP`, `P22_POP0014`, `P22_POP90P` ; géographie des communes au 1er janvier 2025 ; fichier à part pour les collectivités d'outre-mer.
- Tableaux détaillés par sexe et âge (POP1A regroupé, POP1B détaillé) : base des tableaux détaillés, à vérifier.
- **Non vérifié** : licence exacte, séparateur, encodage, colonnes d'âge précises (par exemple 65 ans et plus), présence des arrondissements municipaux de Paris, Lyon et Marseille. La recherche data.gouv n'a pas retrouvé de fichier national INSEE (seulement des déclinaisons locales).

### Exigence de l'équipe : sources complémentaires **récentes**
Recherches du 3 déc. 2026 (résultats de recherche et API data.gouv, liens de téléchargement à contrôler sur place) :

- **INSEE, recensement : millésime 2023**, le plus récent annoncé. Pages repérées : « Évolution et structure de la population en 2023 » (https://www.insee.fr/fr/statistiques/9006084) et base des tableaux détaillés « Population en 2023 » (https://www.insee.fr/fr/statistiques/9006235), dont POP1 (population par sexe et âge). D'après les résultats, les tableaux détaillés pour les communes de France hors Mayotte sont proposés en **CSV et en Parquet**, avec une géographie au 1er janvier 2026 (ou 2025 selon les fichiers : à vérifier fichier par fichier). Les données 2023 sont diffusées au format harmonisé européen, d'où des codes ou noms de variables qui diffèrent des anciens millésimes. Populations de référence 2023 (totaux par commune) : https://www.insee.fr/fr/statistiques/8680726 ; chiffres au 1er janvier 2023 dans les limites communales au 1er janvier 2025.
  Ce millésime remplace la piste 2022 notée plus haut (8581696).
- **DREES, APL** (accessibilité potentielle localisée) : fiche data.gouv `62263314072c63d4d53e0c50`, producteur Ministère des Solidarités et de la Santé, licence `lov2`, fréquence annuelle, **fiche mise à jour le 22 juil. 2026**, couverture temporelle 2022-01-01 à 2023-12-31. Un fichier xlsx par profession (médecins généralistes, infirmiers, sages-femmes, chirurgiens-dentistes, kinésithérapeutes) daté du **21 juil. 2026** (anciens fichiers de 2024-2025 aussi présents), plus un « Lisez-moi » PDF du 21 juil. 2026. Les URL de téléchargement figurent dans l'API (`data.drees.solidarites-sante.gouv.fr/api/v2/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/...`). **Non vérifié** : quel millésime contient exactement les fichiers de juillet 2026 (probablement 2023, à confirmer dans le Lisez-moi), colonnes, et clé commune. Rôle : référence officielle pour comparer nos densités, pas source principale.
- **Question de l'équipe : existe-t-il un fichier INSEE plus récent ?** Par commune, non : le recensement est publié avec environ 3 ans de décalage, 2023 est le dernier millésime. **Plus récent par département** : estimations de population par sexe et âge au 1er janvier 2026 (https://www.insee.fr/fr/statistiques/2012692). D'après les résultats de recherche : population, part de femmes et d'hommes, tranches 0-24, 25-59, 60 ans et plus, part des 75 ans et plus, par département. Population par groupe d'âges quinquennaux : France entière seulement (https://www.insee.fr/fr/statistiques/2381474). Fichier téléchargeable par département et détail d'âge : **non vérifiés**.
- **Décision d'échelle (proposée, à valider)** : analyse principale par **département** avec les estimations 2026 (six mois d'écart avec RPPS) ; zoom facultatif par **commune** avec le recensement 2023 (trois ans d'écart, à écrire dans les limites). Avantages : KPI plus récents, moindre risque sur la jointure par code commune (fusions, communes sans correspondance, environ un tiers de lignes RPPS sans commune dans l'échantillon), projet toujours cohérent si le zoom est abandonné faute de temps. Le département RPPS se dérive du code commune ou postal (colonnes département vides).
- Contrainte de cohérence : RPPS est de décembre 2026, INSEE de 2023, APL de 2022-2023. L'écart de millésime (environ 3 ans pour la population) est une limite à écrire dans la recommandation.

### Archivage mis en place (3 déc. 2026)
- Arborescence `data/` créée (voir `data/README.md`) : `archive_rpps/AAAA-MM-JJ/` pour les captures quotidiennes, `raw/` pour les autres sources brutes, `manifest.csv` pour la traçabilité (empreintes SHA-256).
- Script `scripts/capture_rpps.sh` : prend le Parquet s'il existe, sinon le txt. **Non planifié** : cron à ajouter sur décision de l'équipe.
- **Vérifié : les trois fichiers RPPS existent en Parquet** (même modèle d'URL). Capture du 3 déc. 2026 : personne-activité 142 835 018 octets, diplômes-autorisations 42 781 950, savoir-faire 9 495 963 ; soit environ 195 Mo contre environ 1,17 Go en txt. Équivalence de contenu avec les txt : **non vérifiée**.
- Échantillons txt tronqués déplacés dans `data/raw/rpps/echantillons_tronques/` (ne pas les prendre pour des fichiers complets).
- Décision d'échelle confirmée par l'équipe : commune avec le fichier 2023, département avec le fichier 2026.

### Fichier INSEE 2026 par département fourni par l'équipe : `TCRD_021.xlsx`
- Fichier rangé dans `data/raw/insee/TCRD_021_estimations_pop_2026_dep_reg.xlsx`, inscrit au manifeste (SHA-256 `90da5604…f5aff5b7`). Le 3 déc. 2026, la copie restée à la racine (`TCRD_021.xlsx`) a été supprimée après contrôle : empreinte identique, il n'y a donc plus qu'un exemplaire, dans `data/raw/insee/`.
- Titre : « Estimations de population par sexe et âge au 1er janvier 2026 : comparaisons départementales / régionales ». Mention de source : « Insee, Estimations de population (données provisoires) ».
- Deux onglets : `DEP` (une ligne par département, code et nom, environ 101 lignes plus France) et `REG` (régions, 17 lignes plus France). Colonnes : population totale (« Ensemble »), part des femmes, part des hommes, part des 0-24 ans, des 25-59 ans, des 60 ans ou plus, dont part des 75 ans ou plus (en %, une décimale). Total France : 69 081 996 habitants.
- **Conséquences** : (1) les âges sont des **parts en %**, pas des effectifs : les effectifs de 60 ans et plus se déduisent par produit (population × part), avec une imprécision d'arrondi à 0,1 point ; (2) données **provisoires** ; (3) aucun détail d'âge plus fin et aucune commune ; (4) les titres et pieds de page sont dans les cellules du classeur : le chargement demande de sauter la ligne de titre et la ligne de source ; (5) le classeur s'ouvre mal avec openpyxl (référence à un dessin absent) : lecture par le XML ou par un autre outil.

### Fichier INSEE 2023 par commune : trouvé et inspecté (3 déc. 2026)
**Piège évité** : le lien `base_cc_evol_struct_pop_com_2023_csv.zip` (page 9006084) ne contient que **4 communes d'outre-mer** (97501, 97502, 97701, 97801 : Saint-Pierre-et-Miquelon, Saint-Barthélemy, Saint-Martin), 6 Ko, trois sous-archives. Ce n'est **pas** la base nationale. Conservé dans `data/raw/insee/commune_2023_base_cc_evol_struct_pop/` pour mémoire, à ne pas utiliser. Vérifié par comptage des codes GEO distincts.

**Fichier retenu** : `DS_RP_TD_POPULATION_AGESEX_PRINC_2023` (page « Population en 2023 », https://www.insee.fr/fr/statistiques/9006235), dans `data/raw/insee/commune_2023_tableau_detaille_agesex/` :
- Zip CSV : 73 058 169 octets, inscrit au manifeste (SHA-256). Décompressé : `..._data.csv` 648 520 965 octets, `..._metadata.csv` 2 112 818 octets (dictionnaire des modalités). Il existe aussi en Parquet sur la même page (non téléchargé, non lisible ici).
- Format : CSV, séparateur `;`, valeurs entre guillemets, UTF-8. Colonnes : `GEO`, `GEO_OBJECT`, `RP_MEASURE`, `AGE`, `SEX`, `FREQ`, `OBS_STATUS`, `TIME_PERIOD`, `OBS_VALUE`.
- **12 781 314 lignes**, une seule période (2023), une seule mesure (`POP`), statut `A` partout.
- `GEO_OBJECT` : COM (10 666 548 lignes), ARM (arrondissements municipaux), ARR, DEP (30 600 lignes), REG, EPCI, FRANCE, UU2020, AAV2020, BV2022, ZE2020. **Un seul fichier donne donc commune, département, région et intercommunalité** avec le même millésime.
- **34 858 communes distinctes**, 102 modalités d'âge : un âge par année `Y0` à `Y99`, `Y_GE100` et le total `_T` ; sexes `F`, `M`, `_T`.
- Somme de la population (âge `_T`, sexe `_T`) sur les communes : **68 094 280**. Le fichier 2026 donne 69 081 996 pour la France entière (Mayotte incluse).
- **Mayotte absente** (97611 non trouvé, 100 départements au lieu de 101) : le fichier 2026 (TCRD_021) contient le 976, pas celui de 2023. Écart de couverture à documenter.
- Paris, Lyon, Marseille : présents comme communes entières (75056 : 2 103 778 ; 13055 : 886 040 ; 69123 : 519 127) ; les arrondissements (75101…) sont sous `GEO_OBJECT = ARM`. **Piège de jointure** : il faut choisir l'un ou l'autre niveau, pas les deux, et vérifier à quel code les professionnels RPPS de Paris sont rattachés (code commune d'arrondissement ou 75056).
- Valeurs décimales (ex. 76884.58723) : estimations pondérées, pas des entiers. Pas de colonne « 60 ans ou plus » : se calcule en sommant `Y60` à `Y_GE100`.
- Licence : **non vérifiée** sur le fichier (INSEE publie normalement sous Licence Ouverte ; à confirmer sur la page).

**Conséquence** : le recensement 2023 donne tout ce qu'il faut pour la commune et peut aussi servir de **contrôle de cohérence** par département (population 2023 contre estimations 2026 de TCRD_021 : ordres de grandeur compatibles attendus, écart de croissance à expliquer).

### Outre-mer (décision de l'équipe : l'intégrer)
- **Fichier 2026 par département (TCRD_021)** : couvre 971, 972, 973, 974 et 976 (Mayotte). Pas les collectivités d'outre-mer (975, 977, 978, 986, 987, 988).
- **Recensement 2023 détaillé** : couvre 971 à 974 mais **pas Mayotte** ; les 4 communes de Saint-Pierre-et-Miquelon, Saint-Barthélemy et Saint-Martin (97501, 97502, 97701, 97801) sont dans le petit fichier `base_cc_evol_struct_pop_com_2023_csv.zip`, utilisable pour elles seules.
- **RPPS** : présence et codification des professionnels ultramarins dans le fichier complet **non mesurées** (l'échantillon contient des codes 97x, par exemple 97110 Pointe-à-Pitre). À mesurer : codes commune 97x/98x, COM, Mayotte, taux de lignes sans commune.
- Conséquences : le niveau département avec TCRD_021 couvre 5 départements d'outre-mer ; Mayotte n'a pas de population 2023 (zoom commune impossible pour elle) ; les COM ne figurent pas dans TCRD_021 (à exclure ou à traiter à part, à écrire dans le périmètre). Le département se dérive du code commune : en outre-mer, il faut les trois premiers chiffres (971…976), pas deux.

### Conséquences sur le projet
1. KPI faisables : professionnels (personnes distinctes) pour 10 000 habitants ; part de libéraux et de salariés ; nombre de spécialités par territoire ; comparaison avec la part des 65 ans et plus.
2. KPI non faisables à partir des fichiers seuls : toute évolution dans le temps hors de nos captures.
3. Le contrôle de couverture (lignes sans commune, environ un tiers dans l'échantillon) est à traiter dès le staging et à présenter au jury, avec son effet sur les taux de densité (une commune sous-estimée si des professionnels n'ont pas d'adresse exploitable).
4. Colonnes à écarter ou à ne pas charger : contacts, colonnes quasi vides (SIREN, département).

### À faire ensuite
1. Télécharger le fichier INSEE commune (csv) et vérifier licence, colonnes d'âge et clé commune.
2. Mesurer sur le fichier RPPS complet : nombre de lignes, taux de lignes sans code commune, répartition par profession, doublons.
3. Décider si l'on charge les trois fichiers ou seulement personne-activité et savoir-faire.
4. Mettre en place la capture quotidienne avec date et empreinte.
5. Rédiger la proposition de sujet pour l'enseignant.

## APL DREES : vérification du fichier (3 déc. 2026)

Fichiers téléchargés dans `data/raw/drees_apl/` (au manifeste) : `APL_Lisez-moi.pdf` et `APL_medecins_generalistes.xlsx` (7,3 Mo, modifié par la DREES le 21 juil. 2026). Les quatre autres professions (infirmiers, sages-femmes, dentistes, kinésithérapeutes) ne sont pas téléchargées : même structure attendue, à vérifier si on les utilise.

**Vérifié**
- Le fichier contient trois millésimes d'APL : **2022, 2023, 2024** (onglets « APL 2022/2023/2024 », plus un onglet « Paramètres »). L'hypothèse « 2022-2023 » du journal était fausse : le millésime le plus récent est 2024.
- Clé : `Code commune INSEE` (5 caractères, texte, zéro initial conservé, 2A/2B pour la Corse). Aucun doublon.
- Colonnes : APL tous médecins généralistes, APL des médecins de 65 / 62 / 60 ans ou moins, population standardisée, population totale. Unité : consultations ou visites accessibles par an et par habitant standardisé. Une ligne d'unités suit l'en-tête (à sauter à l'import).
- Nombre de communes : 34 964 (2022), 34 954 (2023), 34 890 (2024). Aucune valeur manquante dans les colonnes numériques.
- Outre-mer : 971 (32 communes), 972 (34), 973 (22), 974 (24). **Mayotte (976) absente** : exclue du champ par la DREES (le Lisez-moi le dit). La somme des populations totales vaut bien 67,2 M (2022), 67,4 M (2023), 67,8 M (2024), cohérente avec la France hors Mayotte.
- Recoupement avec l'INSEE 2023 (34 858 communes) : environ 34 840 codes communs. Écarts expliqués : l'APL détaille les arrondissements de Paris, Lyon et Marseille (45 codes) alors que l'INSEE donne la commune entière (75056, 69123, 13055) ; quelques fusions de communes de millésimes différents (par exemple 15031, 55039). La jointure par code commune est donc faisable, avec une règle à écrire pour ces cas.

**À retenir pour la recommandation**
- Les populations utilisées par l'APL ne portent pas l'année du millésime : APL 2022 utilise la population 2020, APL 2023 la population 2021, APL 2024 la population 2022. Le nom « APL 2024 » ne veut pas dire une situation en 2024.
- L'APL est un indicateur à la commune, mais le Lisez-moi autorise l'agrégation au département : moyenne des APL pondérée par la population standardisée (pas la moyenne simple). Pour compter la population sous un seuil, utiliser la population non standardisée.
- Le Lisez-moi prévient que comparer deux millésimes est délicat (vieillissement non neutralisé). Notre usage (référence de contrôle, un millésime) n'est pas touché.
- L'APL est calculé à partir de l'assurance maladie (SNIIR-AM), pas du RPPS : c'est bien une référence indépendante, mais le champ diffère (libéraux et centres de santé, activité réelle) du nôtre (professionnels inscrits au RPPS). Ne pas attendre une égalité, seulement une corrélation entre territoires.
- Licence : `lov2` (Licence Ouverte 2.0) d'après la fiche data.gouv notée plus haut ; non revérifiée sur la page DREES.

## Vérifications du 3 déc. 2026 (suite) : TCRD_021 et RPPS complet

**TCRD_021 (INSEE, estimations au 1er janv. 2026, provisoires)** : feuilles DEP (101 départements, dont 971-974 et 976, + ligne France) et REG. Colonnes : code, libellé, ensemble (effectif), part des femmes, part des hommes, part des 0-24 ans, part des 25-59 ans, part des 60 ans ou plus, dont part des 75 ans ou plus (tous en %, une décimale). Somme des 101 départements = 69 081 996 = ligne France. Les trois tranches font 100 % (à 0,25 près). Corrections : la part des 60 ans ou plus est fournie telle quelle (pas de somme à faire) ; il n'y a **pas de tranche 65+** ; les effectifs par tranche se déduisent (part × ensemble) avec une précision limitée à 0,1 point.

**RPPS complet (Parquet du 2026-12-03)** : lisible avec DuckDB en pointant `LD_LIBRARY_PATH` vers la libstdc++ de Nix (`/nix/store/…-gcc-16.2.0-lib/lib`), sans droits admin.
- 2 321 032 lignes (activités), 1 943 053 personnes distinctes, aucune ligne en double, 56 colonnes (même nombre que le txt ; noms et nombre de lignes du txt complet non comparés, l'extrait txt est tronqué).
- **Code Département (structure) est vide à 100 %** (Parquet et extrait txt). Le département doit être déduit du code commune (2 premiers caractères, 3 pour 97x/98x).
- **585 353 lignes (25 %) sans commune**, dont 578 294 sans aucune structure (ni SIRET, FINESS, ni identifiant structure) : inscrits sans activité localisée. 509 912 personnes n'ont aucune ligne avec commune. Médecins : 559 605 lignes dont 193 912 sans commune ; localisés : 365 693 lignes, 236 461 personnes.
- 29 codes profession. Premières : infirmier 688 983 lignes, médecin 559 605, masseur-kinésithérapeute 147 483, psychologue 142 671, pharmacien 87 006, chirurgien-dentiste 76 090, sage-femme 41 471.
- Une personne peut avoir jusqu'à 55 activités (moyenne 1,19) : compter des personnes distinctes, pas des lignes.
- Outre-mer présent (lignes) : 971 9 816 ; 972 8 839 ; 973 4 252 ; 974 21 285 ; 976 1 719 ; collectivités 975, 977, 978, 984, 986, 987, 988 en petit nombre.
- 17 258 codes commune distincts ; 504 absents de l'INSEE 2023 (dont 64 outre-mer/collectivités) et 462 absents de l'APL 2024. Parmi eux le code **00000** (valeur factice) et des codes de communes fusionnées : à traiter par une table de correspondance ou à exclure.

## Retour de l'enseignant et décisions (3 déc. 2026)

**Retour : sujet validé.** Remarque : « J'ai peur que cela fasse trop pour le temps imparti. Commencez par une profession, par exemple les médecins généralistes, et un périmètre géographique limité ou clairement justifié. Les autres professions pourront être ajoutées si le temps le permet. »
- **Périmètre réduit (à appliquer)** : une seule profession, **médecins généralistes**. Dans le RPPS, il faut la définir : code profession 10 (« Médecin ») ne suffit pas (559 605 lignes, spécialistes inclus) ; filtrer sur le savoir-faire « médecine générale » (fichier `savoirfaire`), à vérifier. L'APL téléchargé (médecins généralistes) correspond directement.
- **Périmètre géographique** : à choisir et justifier (ex. une région, ou quelques départements dont un d'outre-mer pour garder le cas des codes à 3 chiffres). Le choix n'est pas encore fait ; le reste (autres professions, France entière, collectivités) passe en « si le temps le permet ».
- Les sources déjà rassemblées restent valables : seule la profession filtrée change. Les mesures du RPPS complet servent de cadrage.

**Indicateur « le fichier a-t-il changé ? »** : c'est l'**empreinte (hash) SHA-256** du fichier, déjà dans le manifeste. Ajout : colonne `modifie_vs_precedent` (`oui`, `non`, `premiere_capture`, `sans_objet` pour les sources fixes), calculée par `scripts/capture_rpps.sh` en comparant l'empreinte à la capture précédente du même fichier. Complément possible : la date `last_modified_source` (déjà notée), plus fragile que l'empreinte.

**Identifiant d'activité** : l'équipe indique que d'autres sources en fournissent un. **Non vérifié** : les trois fichiers RPPS capturés n'en contiennent pas (colonnes de `personne-activite` : identifiants personne et structure seulement). À identifier avec la source exacte ; si elle existe, elle remplace la clé construite (personne + profession + structure + mode d'exercice) pour détecter les changements d'une capture à l'autre (SCD2).

**Décisions d'architecture (proposées)** : fichiers bruts journaliers conservés sur le Raspberry Pi ; chargement initial J0 dans PostgreSQL, puis delta quotidien historisé par dates de début et de fin (SCD2) ; tables de population INSEE (dimensions, sans historique) et table de faits APL annuelle (commune, millésime) dans la même base. Cron : accord de l'utilisateur, à installer **sur le Pi** (pas encore fait ; vérifier l'espace disque, environ 7 Go pour 35 jours).

## Médecins généralistes dans le RPPS et clé d'historisation (3 déc. 2026)

**Décision : empreinte de ligne (hash)** validée par l'équipe pour détecter les changements d'une capture à l'autre. Deux notions séparées : (1) la **clé d'activité** (qui est cette activité), stable ; (2) l'**empreinte** (SHA-256 de toutes les autres colonnes utiles, séparateur entre colonnes, `NULL` et vide traités pareil, colonnes sans intérêt exclues : téléphone, e-mail, noms). Même clé + empreinte différente = modification (SCD2) ; clé seule d'un côté = création ou fin d'activité.

**Définition « médecin généraliste » (mesurée sur la capture du 2026-12-03)** : code profession 10 et savoir-faire (fichier `savoirfaire`, type S) parmi `SM53` Spécialiste en Médecine Générale (90 988 lignes), `SM26` Qualifié en Médecine Générale (53 694), `SM54` Médecine Générale (8 809). Exclus : `SM05` chirurgie générale, `SM63` biologie médicale. Résultat : **153 244 personnes**. Une seule n'a aucune ligne dans `personne-activite`.
- Leurs activités : 193 159 lignes, dont **122 361 avec commune** (94 555 personnes). Le reste est sans structure (inscrits sans activité localisée).
- Localisés par mode d'exercice : libéral 68 406, salarié 53 649, bénévole 306. **Attention au champ de l'APL** : libéraux et centres de santé seulement ; comparer à la même sélection (libéral + salarié en centre de santé), pas à tous les salariés.
- Départements les plus fournis : 75, 59, 13, 69, 33, 92.

**Unicité de la clé (122 361 lignes localisées)**
- personne + structure : 122 177 clés distinctes (184 collisions, 0,15 %).
- + mode d'exercice : 122 291 (70 collisions).
- + genre d'activité + secteur + rôle : 122 361 (unique).
Choix à faire : une clé courte (personne + structure + rôle) évite de prendre un changement de mode pour une nouvelle activité ; les rares collisions restantes se départagent par le genre d'activité. À trancher avant de charger en base.

## Robustesse de la clé d'activité : test sur toutes les professions (3 déc. 2026)

Base : 1 735 679 lignes avec commune (toutes professions), capture du 2026-12-03. Exigence de l'équipe : **aucune collision**.

| Clé | Collisions |
|---|---|
| personne + structure | 13 041 (0,751 %) |
| + profession | 2 429 (0,140 %) |
| + profession + rôle | 588 (0,034 %) |
| + mode d'exercice | 549 |
| + genre d'activité (secteur n'apporte rien) | 525 |
| + savoir-faire (code et type) | 425 |
| E + section du tableau des pharmaciens | 100 |
| **E + section pharmaciens + code savoir-faire + type savoir-faire** | **0** |
| toutes les colonnes sauf bruit (téléphones, e-mail, noms) | 0 |

**Pourquoi les collisions restantes** : (1) les pharmaciens ont une ligne par **section du tableau** (425 groupes) ; (2) une personne a une ligne par **savoir-faire** (100 groupes, surtout infirmiers). La granularité de `personne-activite` est donc « une ligne par personne × structure × rôle × savoir-faire × section », pas une ligne par activité. Conséquence : compter des **personnes distinctes** pour les indicateurs, et la clé complète (7 colonnes ci-dessus + profession) pour l'historisation.

**Clé retenue (zéro collision sur toutes les professions)** : `Identification nationale PP`, `Identifiant technique de la structure`, `Code profession`, `Code rôle`, `Code mode exercice`, `Code genre activité`, `Code section tableau pharmaciens`, `Code savoir-faire`, `Code type savoir-faire`. Inconvénient : mode d'exercice et genre d'activité dans la clé font qu'un changement de ces valeurs apparaît comme fin d'activité + nouvelle activité (acceptable, à noter comme limite). Pour les médecins généralistes seuls, la clé sans section pharmaciens est déjà sans collision. Seulement les lignes avec commune ont été testées ; les lignes sans structure (585 353) restent à traiter à part (ne portent pas d'activité localisée). À re-tester quand plusieurs captures existeront (une clé unique un jour peut ne plus l'être le lendemain).

## Rôle des empreintes et de la clé (3 déc. 2026)

Trois niveaux, qu'il ne faut pas confondre. Chacun répond à une question différente.

| Niveau | Contenu | Question à laquelle il répond | Où |
|---|---|---|---|
| Empreinte de **fichier** | SHA-256 du fichier entier | « Le fichier du jour est-il différent de celui d'hier ? » Si non, on ne charge rien. | `data/manifest.csv`, colonne `modifie_vs_precedent` |
| **Clé d'activité** | 9 colonnes d'identification (personne PP, structure, profession, rôle, mode d'exercice, genre d'activité, section pharmaciens, savoir-faire, type de savoir-faire) | « De quelle activité parle-t-on ? » Elle identifie la ligne, elle ne change pas tant que l'activité est la même. | Table SCD2, clé métier |
| Empreinte de **ligne** (`hash_diff`) | Hash des autres colonnes utiles (hors clé, hors bruit : téléphone, e-mail, noms, dates techniques) | « Cette activité a-t-elle changé depuis hier ? » | Table SCD2, colonne `hash_diff` |

**Règle de delta** (comparaison entre la capture du jour et la version courante de la base) :
- clé présente des deux côtés, `hash_diff` identique : rien à faire ;
- clé présente des deux côtés, `hash_diff` différent : on ferme la version courante (date de fin) et on ouvre une nouvelle version ;
- clé seulement dans la capture : nouvelle activité (version ouverte) ;
- clé seulement dans la base : fin d'activité (date de fin posée).

**Précautions pour `hash_diff`** (à figer dans le script) :
1. liste et ordre des colonnes fixés ; vérifier à chaque capture que le schéma n'a pas bougé, sinon tout paraît modifié d'un coup ;
2. séparateur entre colonnes ; `NULL` et chaîne vide traités de la même façon (décision déjà prise), mais jamais confondus avec une vraie valeur ;
3. normaliser avant de hacher (espaces, casse, format de date) pour éviter les faux changements ;
4. exclure toute colonne qui change à chaque extraction (date d'extraction, de mise à jour) sauf si on veut qu'elle crée une version ;
5. MD5 ou SHA-256 : sans enjeu de sécurité, MD5 ou le `hash()` 64 bits de DuckDB suffisent ; SHA-256 reste retenu par cohérence avec le manifeste.

**Coût (estimation, non mesurée)** : le calcul est linéaire, de l'ordre de la seconde par million de lignes sous DuckDB ; sur les seuls généralistes (environ 122 000 lignes localisées) c'est négligeable, y compris sur le Raspberry Pi. Stockage : 32 octets par ligne pour l'empreinte. À mesurer lors de l'implémentation.

**Limites** : un changement de mode d'exercice ou de genre d'activité (colonnes de la clé) apparaît comme fin + création, pas comme modification. Le test de clé et la comparaison d'empreintes sont à refaire dès la deuxième capture.

## Décisions et installation du 3 déc. 2026 (après-midi)

**Livrable** : « Dossier de preuves », avec un **cahier décisionnel au format PDF** : contexte et situation étudiée ; décideur, décision à prendre et options à comparer ; question décisionnelle principale ; 5 à 10 questions métier ; critères de comparaison et première liste de KPI ; périmètre (territoire, période, données, limites) ; recommandation attendue.

**Décisions de l'équipe**
- **Décideur** : confirmé (proposition retenue : une autorité de santé territoriale, de type ARS ou collectivité, qui choisit où concentrer ses actions pour l'accès aux médecins généralistes). Libellé exact à fixer dans le cahier.
- **Périmètre géographique de départ : Paris (75)**. Objectif de l'équipe : étendre à la métropole puis à l'outre-mer si le temps le permet. Le modèle et les scripts ne doivent donc pas coder Paris en dur (le département doit être un paramètre ; en outre-mer, trois chiffres : 971 à 976).
- **Power BI** : lecture des Parquet confirmée par un collègue (non testé par moi). Talend : non vérifié. Les fichiers sont en ZSTD, types simples (entiers 64 bits, texte UTF-8).

**Installation sur le Raspberry Pi (`<hôte-pi>`, Tailscale SSH, validation demandée à chaque nouvelle session)**
- Espace : 11 Go libres sur 29 Go ; curl, python3, sha256sum, crontab, bash 5.2 présents.
- Script copié dans `~/dwlab/scripts/capture_rpps.sh` (empreinte identique à `scripts/capture_rpps.sh`).
- **Première capture faite sur le Pi** (2026-12-03, 10 h 21-22, fuseau Europe/Paris) : les 3 fichiers Parquet ont les mêmes empreintes SHA-256 que la capture du poste, donc la source n'avait pas changé entre les deux téléchargements.
- **Cron posé sur le Pi** : `0 17 * * *` (17 h, heure de Paris), journal dans `~/dwlab/data/capture.log`. Raison de 17 h : le fichier source est mis à jour vers 15 h 57 (heure de Paris) ; à 13 h on aurait la version de la veille. Heure de mise à jour **observée sur un seul jour** ; à re-vérifier sur plusieurs captures.
- Les autres tâches cron du Pi n'ont pas été modifiées.

**Rapatriement** : `scripts/sync_from_pi.sh` (rsync sans écrasement ni suppression des captures + ajout des lignes absentes au manifeste, clé date + fichier). Testé : rien à copier ni à ajouter pour l'instant. À lancer à la main : Tailscale SSH peut redemander une validation, donc pas de cron côté poste.

**Limites** : le poste et le Pi ont tous deux la capture du 3 déc. ; à partir du 4 déc. seul le Pi capture. Si le Pi est éteint à 17 h, la capture du jour est perdue (le script ne rattrape pas un jour passé, la source ne garde pas d'historique).

## Options retenues et vérification de la granularité « arrondissement » (3 déc. 2026)

**Décision de l'équipe** : les options du cahier décisionnel sont les **20 arrondissements de Paris**. Ensuite, comparaison des **départements** (métropole, puis outre-mer). Dernier objectif : niveau **commune** (« micro ») à l'intérieur d'un département choisi. Les « types d'actions » (aide à l'installation, centre de santé, etc.) ne sont pas retenus comme options : voir ci-dessous.

**Pourquoi pas les types d'actions comme options** : nos données décrivent l'offre et la population (RPPS, APL, INSEE). Aucune ne mesure l'effet d'une action ; on ne pourrait donc pas comparer des actions avec des preuves, seulement des opinions. Des territoires, en revanche, se comparent avec des chiffres. Les actions peuvent apparaître dans la recommandation, pas dans la comparaison.

**Vérification (capture du 2026-12-03, sources déjà dans `data/`)**
- **APL DREES** : les 20 arrondissements sont présents (codes 75101 à 75120), pour 2022, 2023 et 2024. Paris n'y figure pas comme commune unique. Champ : libéraux et salariés en centre de santé ; l'indicateur dépend d'une population 2022 et d'une consommation de soins 2022 (pas de recalcul possible à l'arrondissement avec nos données).
- **INSEE recensement 2023 (commune, âge × sexe)** : les 20 arrondissements sont présents (75101 à 75120), plus la commune entière 75056 et d'autres niveaux géographiques (codes à 3 et 4 chiffres : 751, 7510…) qu'il faut **exclure** à la lecture, sinon double comptage. À filtrer sur le type de géographie.
- **RPPS** : **point d'attention**. Les activités de Paris sont réparties entre les 20 arrondissements (75101 à 75120) **et 12 497 lignes codées 75056** (« Paris » sans arrondissement). Ces lignes ne sont pas rattachées à un arrondissement par le code commune. Piste : dériver l'arrondissement du **code postal** de la structure (750xx → 751xx, 75116 pour le 16e). Le code postal est renseigné sur toutes ces lignes (aucune ligne 75056 sans code postal) ; **règle non encore validée** (cas 75116 et codes postaux hors 750xx à contrôler). Sans cela, on sous-compte les généralistes par arrondissement.
- Population TCRD_021 : niveau département seulement (Paris = 75), utile au contrôle de cohérence, pas à l'arrondissement.

**À faire** : valider la règle code postal → arrondissement sur les généralistes de Paris ; mesurer la part de lignes 75056 parmi les généralistes localisés.

### Règle code postal → arrondissement : validée (3 déc. 2026, capture du 2026-12-03)

Généralistes (définition du journal : profession 10 + SM53/SM26/SM54) localisés à Paris : **13 284 lignes, 10 959 personnes** (communes 75101-75120 et 75056).
- **3 650 lignes (27 %)** sont codées 75056 (sans arrondissement), dont la colonne département est vide.
- **Test de la règle** (750xx → 751xx, 75116 → 75116) sur les lignes dont l'arrondissement est connu, toutes professions : **67 409 correctes sur 67 467 (99,91 %)**, 58 erreurs (codes postaux saisis à côté, par exemple 75017 pour le 14e). Fiable pour les codes postaux ordinaires.
- **Application aux lignes 75056 des généralistes** : 3 234 lignes (88,6 %) rattachables (2 734 personnes) ; **414 lignes (11,4 %) non rattachables**, codes CEDEX, dont **379 en 75986** (« Paris » sans arrondissement, probablement des établissements hospitaliers ; à confirmer). Ces 414 lignes représentent 3,1 % des 13 284 lignes parisiennes.
- **Conséquence** : chaque ligne reçoit un arrondissement et une colonne `source_arrondissement` (`code_commune`, `code_postal`, `non_resolu`). Les non résolus sont gardés dans une ligne « Paris non ventilé », jamais répartis au hasard, et la limite est écrite dans le cahier. Les CEDEX d'arrondissements connus (les 34 323 lignes toutes professions déjà codées 751xx) montrent que le code postal ne suffit pas pour eux : on garde le code commune quand il existe.
- Un code postal ordinaire peut correspondre à plusieurs arrondissements dans de rares cas (11 codes sur 59 observés) : la source de vérité reste le code commune quand il est en 751xx.

## Cahier décisionnel : première version (3 déc. 2026)
`docs/cahier_decisionnel.pdf` (5 pages, généré par script, version de travail) : contexte, décideur / décision / options (20 arrondissements), question principale (« Dans quels arrondissements de Paris faut-il concentrer en priorité l'effort pour améliorer l'accès aux médecins généralistes ? »), 8 questions métier, critères et 7 KPI envisagés (non calculés), périmètre et limites, recommandation attendue. Points à valider par l'équipe : libellé du décideur, pondérations, présence du critère « part des 60 ans et plus ». Les chiffres cités viennent des vérifications de ce journal.

## Premiers KPI par arrondissement (3 déc. 2026)
Script `scripts/kpi_arrondissements.py` → `data/kpi_arrondissements.csv` (20 lignes : population 2023, part des 60 ans et plus, APL 2022/2023/2024, évolution, part de l'APL fournie par les médecins de 65 ans ou moins, généralistes dans le champ APL et pour 10 000 habitants, part de libéraux). Reproductible (capture RPPS en paramètre).

**Problème trouvé et corrigé : le champ.** Premier calcul sur tous les généralistes à Paris : densités absurdes (jusqu'à 1 286 pour 10 000 habitants dans le 2e). Cause : le RPPS rattache à l'adresse du siège des **sociétés de téléconsultation** (4 404 généralistes salariés dans les 2e, 8e, 13e, 15e : Medadom, Qare, Tessan, etc.) et le **service de santé des armées** (1 238 dans le 15e). Correction : champ aligné sur l'APL = **libéraux + salariés de centres de santé** ; la colonne `generalistes_tous_modes` garde le total pour transparence. Après correction : 3 895 généralistes (lignes-arrondissement) pour 2,10 M d'habitants, densités de 9 à 55 pour 10 000.
**Réserve restante** : 2e (54,9) et 8e (53,5) restent hauts, probablement des « centres de santé » de téléconsultation (ex. Kry Paris Centre). À vérifier sur la raison sociale avant interprétation.
**Constats (aperçu non pondéré)** : APL 2024 le plus bas : 16e (4,32), 12e, 13e, 14e ; le plus haut : 4e, 1er, 2e. L'APL progresse partout entre 2022 et 2024 (+0,29 à +1,19), le moins dans les 12e et 13e. L'APL et la densité divergent (10e : APL 7,06 avec 14,3 généralistes pour 10 000). Le 4e a seulement 28 généralistes dans le champ.
**Caveats** : population 2023 / APL basé sur population 2022 / RPPS 2026 ; 416 généralistes avec une activité non ventilée (394 sans autre activité à Paris, exclus des lignes ; 22 comptés par leur autre activité). Le cahier PDF contient ces chiffres en annexe (aperçu, non classement final).

## Vérification 2e/8e, score pondéré, KPI départements (3 déc. 2026)
- **2e et 8e (densité haute)** : 2e : 59 des 109 généralistes du champ travaillent au « Centre de Santé Kry - Paris Centre » (activité à distance probable, **non confirmée par le fichier**) ; 8e : centres Ramsay Santé (Miromesnil, Saint-Lazare) et Ellasanté, 55 salariés. Le fichier compte des **personnes, pas des ETP** : le temps partiel gonfle la densité. Décision : on garde ces lignes, on signale la réserve, et le test de sensibilité montre que ces arrondissements ne sont jamais prioritaires.
- **Score de priorité** (`scripts/score_arrondissements.py` → `data/score_arrondissements.csv`) : rangs par critère (APL 2024, tendance APL, densité champ APL, part des 60 ans et plus), pondérations de base **40 / 20 / 25 / 15 (proposées, non validées)**, puis 5 000 tirages de pondérations (graine 42). Résultat : groupe de tête stable **12e, 16e, 14e** (top 5 dans plus de 93 % des tirages), puis 13e (68 %), 15e (74 %), 20e (33 %). 1er, 2e, 3e, 9e jamais dans le top 5 ; le 2e est 20e dans tous les tirages.
- **Départements** (`scripts/kpi_departements.py` → `data/kpi_departements.csv`) : 100 départements (Mayotte sans APL). APL départemental pondéré par la population standardisée ; population et part des 60 ans et plus : TCRD_021 (2026, provisoire) ; généralistes du champ APL avec commune (environ un quart des lignes RPPS sans commune exclues), 64 710 personnes. Extrêmes APL 2024 : Guyane 1,76 (4,8 généralistes / 10 000) ; Paris 5,50 (16,3). Pas encore de score départemental.
- Cahier PDF : 9 pages (annexes : aperçu chiffré, score et sensibilité, extension départements).

## État au moment du /clear
**Fait** : capture RPPS quotidienne sur le Pi (cron 17 h) ; sync vers le poste (`scripts/sync_from_pi.sh`) ; clé d'activité + empreinte ; règle code postal → arrondissement ; KPI et score par arrondissement ; KPI départements ; cahier décisionnel PDF (`docs/cahier_decisionnel.pdf`, généré par `scripts/generer_cahier.py`).
**Reste** : (1) validation du libellé du décideur et des pondérations : faite le 3 déc. (voir la décision de clôture) ; (2) vérifier la capture du 4 déc. 17 h sur le Pi puis lancer `sync_from_pi.sh` (première comparaison d'empreintes, test de clé sur 2 captures) ; (3) calcul `hash_diff` dans le script de capture/chargement ; (4) modèle dimensionnel et chargement PostgreSQL (SCD2) ; (5) score départemental ; (6) Talend : non testé (Power BI confirmé par un collègue) ; (7) licences à revérifier (INSEE 2023, APL `lov2`) ; (8) équivalence Parquet / txt non prouvée ; (9) confirmer la nature des « centres de santé » du 2e (Kry).
**Pour relancer les calculs** : environnement DuckDB dans le répertoire temporaire de la session (à recréer : `python3 -m venv`, `pip install duckdb openpyxl reportlab`), avec `LD_LIBRARY_PATH` pointant vers la libstdc++ de Nix (`/nix/store/…-gcc-*-lib/lib`).

## 3 déc. 2026 (suite) — score départemental, relecture du PDF, décisions

- **Score départemental fait** : `scripts/score_departements.py` (mêmes critères, mêmes pondérations de base, 5 000 tirages) → `data/score_departements.csv`. Résultat : pas de groupe de tête net (aucun département dans le top 5 à 90 % des tirages ; Lozère 75 %, Eure-et-Loir 66 %, Cher 55 %, Guyane 50 %). Paris dernier (rang 99-100). Annexe ajoutée au cahier (9 pages).
- **Correction** : les noms de départements contenaient `&apos;` (entité XML non décodée dans `kpi_departements.py`) ; corrigé avec `html.unescape`, chiffres inchangés.
- **Relecture visuelle du PDF** (toutes les pages) : le titre d'annexe isolé en bas de page 8 a disparu ; pages 1 et 5 (et 7) très vides car chaque section commence sur une nouvelle page. Égalité 12e / 16e (score 0,847 pour les deux) : le rang 1 / 2 est arbitraire.
- **Décision** : PostgreSQL dans un conteneur (Docker). Talend sert à l'extraction, la transformation et le chargement (jobs Talend exigés par les consignes de soutenance) ; non testé sur les Parquet ZSTD.
- **Décideurs (3 déc., précision)** : il peut y en avoir plusieurs et l'équipe n'est pas décideuse. Les institutions exactes restent une **hypothèse**, non vérifiée auprès d'elles (il faudrait se renseigner). Cahier mis à jour (partie 2).

## Nature des non ventilés et correction du comptage (3 déc. 2026, capture du 2026-12-03)

Question de l'enseignant : une part des généralistes n'a pas d'arrondissement. Mesures rejouées sur la capture, généralistes de Paris (10 959 personnes, 13 284 lignes) :
- **Source de l'arrondissement, en lignes** : code commune 9 634 (72,5 %), code postal 3 234 (24,3 %), non résolu 416 (3,1 %). **En personnes** (une personne classée à sa meilleure source) : 8 264 (75,4 %), 2 301 (21,0 %), 394 (3,6 %).
- **Correction du comptage** : 416 lignes non résolues correspondent à **416 personnes** (une ligne chacune). Parmi elles, **394 n'ont aucune autre activité à Paris** (elles sortent des KPI), et **22 ont aussi une activité rattachée à un arrondissement** (comptées par celle-ci). Le journal indiquait 414 lignes plus haut (écart de 2 lignes, cause non recherchée). Le cahier est corrigé en conséquence.
- **Nature des 416 lignes** : 387 « Organisme de Sécurité Sociale » (dont 379 à la Caisse nationale de l'assurance maladie, code postal CEDEX 75986), 17 libéraux en cabinet de groupe, 12 autres (industrie pharmaceutique, ministère, aviation civile, association). Les 387 sont probablement des médecins-conseils, hors offre de soins ; ce n'est pas confirmé par le fichier. 387 / 416 = 93 %.
- **Identifiants disponibles sur ces lignes** : SIRET du site 396 / 416, FINESS 0, libellé de voie 416 / 416, numéro de voie 414 / 416.
- **Dans le champ APL** (libéraux et centres de santé) : 3 338 personnes ; 1 071 (32,1 %) ont l'arrondissement par le code commune, 2 267 (67,9 %) par le code postal seulement. Aucune personne du champ n'est uniquement non résolue. **Point faible** : la règle code postal est validée à 99,91 % sur toutes professions à arrondissement connu, pas testée spécifiquement sur ces 2 267 généralistes.
- **Pistes non faites** : géocoder l'adresse (BAN) ou passer par le SIRET (INSEE SIRENE, codage par arrondissement non vérifié) pour les 17 libéraux ; refaire le classement avec les seules lignes à code commune (32 % du champ) ; plafond d'effet des non ventilés sur la densité.

## Décisions de l'équipe (3 déc. 2026, fin de journée)
- **Pondérations validées** : APL 40 %, tendance APL 20 %, densité 25 %, 60 ans et plus 15 %.
- **Décideurs** : plusieurs sont listés ; exercice pédagogique, pas un vrai appel d'offre. Les institutions exactes ne sont pas vérifiées.
- **Format de dépôt** : un PDF. Les deux PDF reproduisent désormais ce journal en annexe pour retrouver tout le contenu.
- **Capture du 4 décembre** : pas encore disponible (on est le 3), prévue le 4 à 17 h.
- **Talend** : l'édition gratuite est arrêtée depuis le 31 janvier 2024 ; l'enseignant fournira une ancienne version. Repli : conversion des Parquet en CSV avec DuckDB.
- **Carnet de bord** : rendu sur la plateforme (réponses Q1 à Q4 déjà envoyées).
- **Dépôt** : GitHub public, publié par Rudy (compte `Rxdy`).
