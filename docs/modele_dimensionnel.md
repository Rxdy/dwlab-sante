# Modèle dimensionnel en étoile — proposition pour la séance 03

Statut : **proposition de travail (3 déc. 2026), à valider par l'équipe le 10 déc.**
Base : PostgreSQL (conteneur Docker). Chaîne : sources → `stg_` (staging) → `dim_` / `fait_` (entrepôt) → `dm_` (Data Mart, lu par Power BI).

## 1. Schéma

```mermaid
erDiagram
    DIM_TERRITOIRE ||--o{ FAIT_APL : "territoire_key"
    DIM_ANNEE      ||--o{ FAIT_APL : "annee_key"
    DIM_TERRITOIRE ||--o{ FAIT_POPULATION : "territoire_key"
    DIM_ANNEE      ||--o{ FAIT_POPULATION : "annee_key"
    DIM_TERRITOIRE ||--o{ FAIT_OFFRE_ACTIVITE : "territoire_key"
    DIM_DATE       ||--o{ FAIT_OFFRE_ACTIVITE : "date_capture_key"
    DIM_ACTIVITE   ||--o{ FAIT_OFFRE_ACTIVITE : "activite_key"

    DIM_TERRITOIRE {
        int territoire_key PK
        string code_territoire "75101 à 75120, 75000 = Paris non ventilé"
        string libelle
        string code_departement
        string nom_departement
        string code_region
        string type "arrondissement | commune | departement"
    }
    DIM_ANNEE {
        smallint annee_key PK "AAAA, millésimes APL et INSEE"
    }
    DIM_DATE {
        int date_key PK
        date date_jour
        int annee
        int mois
    }
    DIM_ACTIVITE {
        int activite_key PK "clé de substitution"
        string cle_activite "clé métier : 9 colonnes"
        string identifiant_pp "personne distincte"
        string mode_exercice
        string secteur_activite
        string raison_sociale_site
        string hash_diff
        date date_debut
        date date_fin "NULL si courante"
        bool est_courante
    }
    FAIT_APL {
        int territoire_key FK
        int annee_key FK
        numeric apl
        numeric population_standardisee
        numeric apl_medecins_65_ans_ou_moins
    }
    FAIT_POPULATION {
        int territoire_key FK
        int annee_key FK
        int population
        int population_60_ans_et_plus
    }
    FAIT_OFFRE_ACTIVITE {
        int activite_key FK
        int territoire_key FK
        int date_capture_key FK
        int nb_activites "=1"
    }
```

Lecture : trois faits partagent les mêmes dimensions (`dim_territoire`, `dim_date`). C'est ce qui permet de rapprocher l'APL, la population et l'offre RPPS sur un même arrondissement et une même période.

## 2. Faits : grain et mesures

| Fait | Grain (une ligne = …) | Mesures | Source |
|---|---|---|---|
| `fait_apl` | une commune ou un arrondissement, une année (2022, 2023, 2024) | APL, population standardisée, part des médecins de 65 ans ou moins | DREES |
| `fait_population` | un territoire, un millésime | population, population de 60 ans et plus | INSEE |
| `fait_offre_activite` | une activité de généraliste présente dans une capture RPPS donnée | `nb_activites` = 1 (fait sans mesure propre) | RPPS |

Compter les généralistes = nombre de `identifiant_pp` **distincts** (jamais de lignes), comme le demande la règle de comptage du cahier.

## 3. Dimensions

| Dimension | Clé métier | Historisation | Remarque |
|---|---|---|---|
| `dim_territoire` | code commune (75101…75120) | aucune (type 1) | Étoile : arrondissement, département, région dans la même table. Membre `75000` pour les 416 généralistes « Paris non ventilé ». Le département est une colonne, donc le périmètre reste un paramètre. |
| `dim_date` | date | aucune | Jours de capture uniquement. |
| `dim_annee` | année | aucune | Millésimes de l'APL et de l'INSEE, séparés des jours pour éviter toute collision de clé. |
| `dim_activite` | clé d'activité (9 colonnes : personne PP, structure, profession, rôle, mode d'exercice, genre d'activité, section pharmaciens, savoir-faire, type de savoir-faire) | **SCD2** : `date_debut`, `date_fin`, `est_courante`, `hash_diff` | Même clé, empreinte différente = modification : on ferme la ligne et on en ouvre une. Clé seule d'un côté = création ou fin d'activité. |

Pas de noms, téléphones ni e-mails dans l'entrepôt (données personnelles inutiles ici).

## 4. Staging et Data Mart

- `stg_apl`, `stg_insee_population`, `stg_rpps_activite` : copie des sources, sans transformation, avec `date_capture`, nom du fichier, **empreinte de ligne** et clé d'activité. C'est là que commence la traçabilité.
- `dm_kpi_territoire` (vue lue par Power BI) : un territoire × une année, avec APL, tendance, généralistes pour 10 000 habitants, part des 60 ans et plus, score de priorité.

## 5. Traçabilité de la démonstration

Un généraliste du 12e : fichier Parquet du jour (manifeste, SHA-256) → ligne dans `stg_rpps_activite` (clé d'activité + date de capture) → règle code postal → arrondissement dans le job Talend → ligne de `dim_activite` et ligne de `fait_offre_activite` → comptage dans `dm_kpi_territoire` → visuel Power BI.

## 6. Points à trancher le 10 décembre

1. **Volume de `fait_offre_activite`.** Environ 122 000 activités × une ligne par jour de capture, soit quelques millions de lignes sur 35 jours : acceptable pour PostgreSQL. Alternative plus légère : ne stocker que les changements (SCD2 seul) et dériver la présence par intervalle de dates.
2. **Grain de la population.** Commune (2023) pour Paris et départements (2026, provisoire) : deux niveaux, donc une colonne de niveau dans `dim_territoire` ou deux faits.
3. **Score** : calculé dans le Data Mart (SQL) ou conservé dans le script Python (`score_arrondissements.py`) ? Pour la traçabilité, SQL est plus simple à montrer.
4. **Calcul de `hash_diff`** : dans Talend (job de chargement) ou dans le script de capture.
