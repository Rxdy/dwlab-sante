"""KPI par arrondissement de Paris -> data/kpi_arrondissements.csv
Usage : python3 -I scripts/kpi_arrondissements.py [AAAA-MM-JJ de la capture RPPS]
Nécessite duckdb et openpyxl (libstdc++ accessible pour duckdb).
Règles : voir docs/journal_de_bord.md (généralistes, rattachement code postal -> arrondissement, personnes distinctes)."""
import sys, csv, os
import duckdb, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data"); date = sys.argv[1] if len(sys.argv) > 1 else "2026-12-03"
ARR = [f"751{i:02d}" for i in range(1, 21)]
c = duckdb.connect()

# APL (DREES) : colonnes 0 = code commune, 2 = APL, 3 = APL des médecins de 65 ans ou moins
apl = {}
wb = openpyxl.load_workbook(f"{D}/raw/drees_apl/APL_medecins_generalistes.xlsx", read_only=True)
for an in (2022, 2023, 2024):
    for row in wb[f"APL {an}"].iter_rows(min_row=11, values_only=True):
        if row[0] in ARR: apl[(row[0], an)] = (row[2], row[3])

# Population INSEE 2023 (arrondissements = GEO_OBJECT ARM)
f = f"{D}/raw/insee/commune_2023_tableau_detaille_agesex/DS_RP_TD_POPULATION_AGESEX_PRINC_2023_data.csv"
pop = {g: (t, a) for g, t, a in c.sql(f"""
  select GEO, sum(case when AGE='_T' then OBS_VALUE::double end),
         sum(case when AGE not in ('_T') and (AGE='Y_GE100' or try_cast(substr(AGE,2) as int)>=60) then OBS_VALUE::double end)
  from read_csv('{f}', delim=';', all_varchar=true)
  where GEO_OBJECT='ARM' and GEO like '751__' and SEX='_T' group by GEO""").fetchall()}

# RPPS : généralistes (profession 10, savoir-faire SM53/SM26/SM54), arrondissement par code commune puis code postal
a = f"{D}/archive_rpps/{date}/ps-libreacces-personne-activite.parquet"; s = f"{D}/archive_rpps/{date}/ps-libreacces-savoirfaire.parquet"
c.sql(f"""create view gen as select distinct "Identification nationale PP" pp from '{s}'
  where "Code profession"='10' and "Code type savoir-faire"='S' and "Code savoir-faire" in ('SM53','SM26','SM54')""")
c.sql(f"""create view l as select p."Identification nationale PP" pp, p."Code commune (coord. structure)" com, p."Code postal (coord. structure)" cp,
  p."Libellé mode exercice" mode, p."Libellé secteur d'activité" secteur from '{a}' p join gen g on g.pp=p."Identification nationale PP"
  where p."Code commune (coord. structure)" like '751%' or p."Code commune (coord. structure)"='75056'""")
c.sql("""create view r as select pp, mode, secteur, case when com<>'75056' then com when cp='75116' then '75116'
  when cp like '750__' and cp<>'75000' then '751'||substr(cp,4,2) else 'NON_VENTILE' end arr from l""")
# Champ aligné sur l'APL : libéraux + salariés de centres de santé (exclut téléconsultation, SSA, hôpitaux, administrations)
off = {g: (n, lib, tous) for g, n, lib, tous in c.sql("""select arr,
  count(distinct case when mode='Lib,indép,artis,com' or secteur='Centres de santé' then pp end),
  count(distinct case when mode='Lib,indép,artis,com' then pp end), count(distinct pp) from r group by 1""").fetchall()}
tot_paris = c.sql("select count(distinct pp) from r").fetchall()[0][0]

rows = []
for g in ARR:
    n, lib, tous = off.get(g, (0, 0, 0)); t, p60 = pop[g]
    a22, a23, a24 = (apl[(g, y)] for y in (2022, 2023, 2024))
    rows.append(dict(arrondissement=g, population_2023=round(t), part_60_ans_et_plus_pct=round(100*p60/t, 1),
        apl_2022=a22[0], apl_2023=a23[0], apl_2024=a24[0], evolution_apl_2022_2024=round(a24[0]-a22[0], 3),
        part_apl_medecins_65_ans_ou_moins_pct=round(100*a24[1]/a24[0], 1),
        generalistes_champ_apl=n, generalistes_tous_modes=tous, generalistes_champ_apl_pour_10000_hab=round(10000*n/t, 1),
        part_liberaux_dans_champ_pct=round(100*lib/n, 1) if n else None))
out = f"{D}/kpi_arrondissements.csv"
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";"); w.writeheader(); w.writerows(rows)
nv = off.get("NON_VENTILE", (0, 0, 0))[2]
print(f"écrit {out} ; généralistes à Paris (personnes distinctes) : {tot_paris} ; non ventilés : {nv}")
