-- v0 PROVISOIRE (3 déc. 2026) : modèle en étoile de docs/modele_dimensionnel.md, à valider et ajuster à la séance 03 (10 déc.). Aucune donnée chargée à ce stade.
-- Staging = copie des sources SANS transformation (les règles, dont code postal -> arrondissement, sont dans le job Talend).

-- ===== STAGING =====
CREATE TABLE stg.stg_apl (
    code_commune text NOT NULL, annee smallint NOT NULL, libelle_commune text,
    apl numeric, apl_medecins_65_ans_ou_moins numeric,      -- valeur brute du classeur (consultations), pas une part
    population_standardisee numeric, population_totale numeric,
    nom_fichier text NOT NULL, date_chargement timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE stg.stg_insee_population (
    code_territoire text NOT NULL, niveau text NOT NULL, millesime smallint NOT NULL,
    population numeric,                       -- décimaux (estimations pondérées)
    population_60_ans_et_plus numeric,        -- commune : somme des âges Y60 et plus
    part_60_ans_et_plus_pct numeric(4,1),     -- département (TCRD_021) : seule la part est fournie
    nom_fichier text NOT NULL, date_chargement timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE stg.stg_rpps_activite (
    date_capture date NOT NULL, nom_fichier text NOT NULL,
    cle_activite text NOT NULL,               -- concaténation des 9 colonnes ci-dessous
    hash_ligne char(64) NOT NULL,             -- empreinte SHA-256 des autres colonnes utiles
    identifiant_pp text NOT NULL, identifiant_structure text, code_profession text, code_role text,
    code_mode_exercice text, code_genre_activite text, code_section_pharmaciens text,
    code_savoir_faire text, code_type_savoir_faire text,            -- les 9 colonnes de la clé d'activité
    mode_exercice text, secteur_activite text, raison_sociale_site text,
    code_commune text, code_postal text,
    date_chargement timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON stg.stg_rpps_activite (date_capture, cle_activite);
CREATE TABLE stg.stg_rpps_savoirfaire (       -- sert à définir le « médecin généraliste » (SM53, SM26, SM54)
    date_capture date NOT NULL, nom_fichier text NOT NULL,
    identifiant_pp text NOT NULL, code_profession text, code_type_savoir_faire text, code_savoir_faire text,
    date_chargement timestamptz NOT NULL DEFAULT now()
);

-- ===== DIMENSIONS =====
CREATE TABLE dwh.dim_date (                   -- jours de capture uniquement
    date_key integer PRIMARY KEY,             -- AAAAMMJJ
    date_jour date NOT NULL UNIQUE, annee smallint NOT NULL, mois smallint NOT NULL
);
CREATE TABLE dwh.dim_annee (                  -- millésimes annuels (APL, INSEE), séparés des jours pour éviter toute collision
    annee_key smallint PRIMARY KEY            -- AAAA
);
CREATE TABLE dwh.dim_territoire (
    territoire_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code_territoire text NOT NULL UNIQUE,     -- commune/arrondissement (75101 à 75120 ; 75000 = Paris non ventilé) ou département (75)
    libelle text NOT NULL, code_departement text NOT NULL, nom_departement text,
    code_region text, type_territoire text NOT NULL CHECK (type_territoire IN ('arrondissement','commune','departement'))
);
CREATE TABLE dwh.dim_activite (               -- SCD2
    activite_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cle_activite text NOT NULL,               -- concaténation des 9 colonnes de la clé (détail dans stg_rpps_activite)
    identifiant_pp text NOT NULL,
    mode_exercice text, secteur_activite text, raison_sociale_site text,
    hash_diff char(64) NOT NULL,
    date_debut date NOT NULL, date_fin date, est_courante boolean NOT NULL DEFAULT true,
    CHECK (date_fin IS NULL OR date_fin >= date_debut),
    CHECK (est_courante = (date_fin IS NULL)),
    UNIQUE (cle_activite, date_debut)
);
CREATE UNIQUE INDEX ON dwh.dim_activite (cle_activite) WHERE est_courante;   -- une seule version courante par activité

-- ===== FAITS =====
CREATE TABLE dwh.fait_apl (                   -- grain : territoire x année
    territoire_key integer NOT NULL REFERENCES dwh.dim_territoire,
    annee_key smallint NOT NULL REFERENCES dwh.dim_annee,
    apl numeric, apl_medecins_65_ans_ou_moins numeric, population_standardisee numeric,
    PRIMARY KEY (territoire_key, annee_key)
);
CREATE TABLE dwh.fait_population (            -- grain : territoire x millésime
    territoire_key integer NOT NULL REFERENCES dwh.dim_territoire,
    annee_key smallint NOT NULL REFERENCES dwh.dim_annee,
    population numeric, population_60_ans_et_plus numeric,   -- renseignés au niveau commune
    part_60_ans_et_plus_pct numeric(4,1),                    -- seule donnée disponible au niveau département
    PRIMARY KEY (territoire_key, annee_key)
);
CREATE TABLE dwh.fait_offre_activite (        -- grain : activité x capture
    activite_key bigint NOT NULL REFERENCES dwh.dim_activite,
    territoire_key integer NOT NULL REFERENCES dwh.dim_territoire,
    date_capture_key integer NOT NULL REFERENCES dwh.dim_date,
    source_arrondissement text CHECK (source_arrondissement IN ('code_commune','code_postal','non_resolu')),
    nb_activites smallint NOT NULL DEFAULT 1 CHECK (nb_activites = 1),
    PRIMARY KEY (activite_key, date_capture_key)
);
CREATE INDEX ON dwh.fait_offre_activite (territoire_key, date_capture_key);

-- ===== DATA MART =====
-- Vue lue par Power BI. Le KPI croise l'APL de chaque année avec la population du millésime de référence 2023 (choix explicite).
-- La densité (généralistes pour 10 000 hab.) sera ajoutée après le chargement du RPPS.
CREATE VIEW dm.dm_kpi_territoire AS
SELECT t.code_territoire, t.libelle, t.type_territoire, fa.annee_key AS annee, fa.apl,
       fp.population, fp.population_60_ans_et_plus,
       COALESCE(fp.part_60_ans_et_plus_pct,
                round(100.0 * fp.population_60_ans_et_plus / NULLIF(fp.population, 0), 1)) AS part_60_ans_et_plus_pct
FROM dwh.fait_apl fa
JOIN dwh.dim_territoire t USING (territoire_key)
LEFT JOIN dwh.fait_population fp ON fp.territoire_key = fa.territoire_key AND fp.annee_key = 2023;
