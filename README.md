# dwlab-sante

Projet DW Lab : aider des décideurs de santé (hypothèse, à confirmer) à cibler l'accès aux médecins généralistes, d'abord sur les 20 arrondissements de Paris, puis sur les départements.

## Livrables

| Fichier | Contenu |
|---|---|
| [docs/cahier_decisionnel.pdf](docs/cahier_decisionnel.pdf) | Cadrage, question métier, KPI, score (APL 40 %, tendance APL 20 %, densité 25 %, 60 ans et plus 15 %) |
| [docs/dossier_qualification_donnees_kpi.pdf](docs/dossier_qualification_donnees_kpi.pdf) | Sources, contrôles qualité, traçabilité |
| [docs/modele_dimensionnel.md](docs/modele_dimensionnel.md) | Modèle en étoile (faits APL, population, offre ; dimensions territoire, date, activité SCD2) |
| [docs/journal_de_bord.md](docs/journal_de_bord.md) | Journal daté : contrôles, chiffres, décisions |

## Carte des dossiers

- `docs/` : documents ci-dessus.
- `scripts/` : capture RPPS, KPI, scores, contrôles qualité, génération des PDF.
- `sql/` : DDL PostgreSQL (schémas `stg`, `dwh`, `dm` ; **v0 provisoire**, tables vides).
- `data/` : KPI, scores, manifeste des captures, contrôles (voir [data/README.md](data/README.md)). `data/raw/` et `data/archive_rpps/` ne sont pas publiés.
- `preuves/` : preuves d'environnement (PostgreSQL).
- `docker-compose.yml`, `.env.example` : PostgreSQL 16 en conteneur.

## Lancer PostgreSQL

```bash
cp .env.example .env        # puis choisir un mot de passe
docker compose up -d        # port local 5434
```

Les scripts de `sql/` ne s'exécutent qu'à la création du volume : pour les rejouer, `docker compose down -v`.

## Rejouer les calculs

Dépendances : `pip install duckdb openpyxl reportlab`. Les scripts `kpi_*` et `controles_qualite.py` lisent `data/raw/` et `data/archive_rpps/` (non publiés, à reconstituer) et prennent en argument la date de capture (défaut `2026-12-03`). Depuis un clone seul, `score_*` et `generer_*` tournent tels quels sur les CSV fournis.

```bash
python3 scripts/kpi_arrondissements.py && python3 scripts/score_arrondissements.py
python3 scripts/kpi_departements.py   && python3 scripts/score_departements.py
python3 scripts/controles_qualite.py   # écrit data/controles_qualite.csv
python3 scripts/generer_cahier.py && python3 scripts/generer_dossier_qualification.py   # reportlab requis
```

Les données brutes (RPPS, APL DREES, INSEE) sont à retélécharger : les URL de chaque fichier figurent dans `data/manifest.csv` (TCRD_021 de l'INSEE : fourni par l'équipe, sans URL directe). La capture quotidienne RPPS tourne sur un Raspberry Pi (`scripts/capture_rpps.sh`) ; `scripts/sync_from_pi.sh` demande `PI_HOST`.

## Limites connues

Talend (ancienne version fournie par l'enseignant) et le codec ZSTD non testés ; licences INSEE et APL à revérifier ; capture RPPS du 4 décembre à venir. Pondérations validées par l'équipe ; décideurs : exercice pédagogique, plusieurs listés, institutions non vérifiées.
