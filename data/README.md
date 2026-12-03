# data/ — sources brutes et archive RPPS

Rien ici n'est modifié après dépôt : les fichiers bruts sont conservés tels que récupérés.
Le manifeste `manifest.csv` dit, pour chaque capture : date, fichier, format, taille, empreinte SHA-256, URL source, date de modification côté source.

```
data/
├── manifest.csv              une ligne par fichier capturé
├── archive_rpps/             une capture RPPS par jour
│   └── AAAA-MM-JJ/           ps-libreacces-personne-activite / dipl-autexerc / savoirfaire (.parquet)
├── raw/
│   ├── rpps/echantillons_tronques/   extraits de 1 à 3 Mo (txt) utilisés pour l'analyse de colonnes, PAS des fichiers complets
│   ├── insee/                population par commune (recensement 2023) et par département (estimations 2026) — médecins généralistes 2022-2024 + Lisez-moi, vérifiés le 2026-12-03 (voir journal)
│   └── drees_apl/            indicateur APL (référence de comparaison) — médecins généralistes 2022-2024 + Lisez-moi, vérifiés le 2026-12-03 (voir journal)
```

## Capture quotidienne RPPS
`scripts/capture_rpps.sh [AAAA-MM-JJ]` : télécharge les 3 fichiers du jour, ajoute les lignes au manifeste, ignore ce qui est déjà capturé.
Le script ne se planifie pas seul. En production il tourne **sur le Raspberry Pi** (`<hôte-pi>`, cron à 17 h heure de Paris, la source étant mise à jour vers 16 h) :
`0 17 * * * /home/<utilisateur>/dwlab/scripts/capture_rpps.sh >> /home/<utilisateur>/dwlab/data/capture.log 2>&1`
`scripts/sync_from_pi.sh` rapatrie les captures et le manifeste vers ce dépôt (à lancer à la main, Tailscale SSH).

Volume : environ 195 Mo par jour en Parquet (contre environ 1,17 Go en txt), soit environ 7 Go sur 35 jours.

## Fichier TCRD_021 (INSEE, estimations de population 2026)
Un seul exemplaire : `raw/insee/TCRD_021_estimations_pop_2026_dep_reg.xlsx` (onglets DEP et REG, données provisoires). L'ancienne copie à la racine du projet a été supprimée le 2026-12-03 après contrôle de l'empreinte.

## Limites connues
- Les Parquet ne sont pas encore prouvés équivalents aux txt (schéma et nombre de lignes à comparer).
- Premier instantané : 2026-12-03 (source mise à jour le 2026-12-02). L'historique ne commence pas avant.
- Pour la remise : les fichiers volumineux ne seront pas tous joints ; le manifeste et ce README indiquent où les obtenir.
