"""KPI par département -> data/kpi_departements.csv
Usage : python3 -I scripts/kpi_departements.py [AAAA-MM-JJ de la capture RPPS]
APL départemental = moyenne des APL communaux pondérée par la population standardisée (consigne DREES).
Population et part des 60 ans et plus : INSEE TCRD_021 (estimations au 1er janvier 2026, provisoires).
Généralistes : champ APL (libéraux + centres de santé), personnes distinctes, département dérivé du code commune
(3 chiffres pour 971-976). Les lignes RPPS sans commune sont exclues (environ un quart des lignes)."""
import sys, csv, os, re, zipfile, html
import duckdb, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data"); date = sys.argv[1] if len(sys.argv) > 1 else "2026-12-03"
def dep_of(code):
    code = str(code); return code[:3] if code.startswith("97") else code[:2]
# APL
acc = {}
wb = openpyxl.load_workbook(f"{D}/raw/drees_apl/APL_medecins_generalistes.xlsx", read_only=True)
for an in (2022, 2024):
    for row in wb[f"APL {an}"].iter_rows(min_row=11, values_only=True):
        if not row[0] or not isinstance(row[2], (int, float)) or not isinstance(row[6], (int, float)) or not isinstance(row[3], (int, float)): continue
        d = acc.setdefault((dep_of(row[0]), an), [0.0, 0.0, 0.0]); d[0] += row[2]*row[6]; d[1] += row[3]*row[6]; d[2] += row[6]
# TCRD_021 (lecture du XML : openpyxl s'ouvre mal sur ce classeur)
z = zipfile.ZipFile(f"{D}/raw/insee/TCRD_021_estimations_pop_2026_dep_reg.xlsx")
ss = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
pop = {}
for r in re.findall(r"<row [^>]*>(.*?)</row>", z.read("xl/worksheets/sheet1.xml").decode(), re.S):
    v = [ss[int(x)] if 't="s"' in a else x for a, x in re.findall(r"<c r=\"[A-Z]+\d+\"([^>]*)>(?:<v>(.*?)</v>)?", r)]
    if len(v) >= 8 and re.fullmatch(r"\d[\dAB]|97\d", v[0]): pop[v[0]] = (v[1], float(v[2]), float(v[7]))
# RPPS
c = duckdb.connect(); a = f"{D}/archive_rpps/{date}/ps-libreacces-personne-activite.parquet"; s = f"{D}/archive_rpps/{date}/ps-libreacces-savoirfaire.parquet"
c.sql(f"""create view gen as select distinct "Identification nationale PP" pp from '{s}' where "Code profession"='10' and "Code type savoir-faire"='S' and "Code savoir-faire" in ('SM53','SM26','SM54')""")
rp = {d: (n, lib) for d, n, lib in c.sql(f"""select case when com like '97%' then substr(com,1,3) else substr(com,1,2) end d,
  count(distinct pp), count(distinct case when mode='Lib,indép,artis,com' then pp end) from (
  select p."Identification nationale PP" pp, p."Code commune (coord. structure)" com, p."Libellé mode exercice" mode
  from '{a}' p join gen g on g.pp=p."Identification nationale PP"
  where p."Code commune (coord. structure)" is not null and (p."Libellé mode exercice"='Lib,indép,artis,com' or p."Libellé secteur d'activité"='Centres de santé')) group by 1""").fetchall()}
rows = []
for d, (nom, p, p60) in sorted(pop.items()):
    if (d, 2024) not in acc: continue
    a24, a22 = acc[(d, 2024)], acc.get((d, 2022))
    n, lib = rp.get(d, (0, 0))
    rows.append(dict(departement=d, nom=nom, population_2026=round(p), part_60_ans_et_plus_pct=p60,
        apl_2024=round(a24[0]/a24[2], 3), apl_2022=round(a22[0]/a22[2], 3) if a22 else None,
        evolution_apl_2022_2024=round(a24[0]/a24[2]-a22[0]/a22[2], 3) if a22 else None,
        generalistes_champ_apl=n, generalistes_champ_apl_pour_10000_hab=round(10000*n/p, 1), part_liberaux_dans_champ_pct=round(100*lib/n, 1) if n else None))
with open(f"{D}/kpi_departements.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";"); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} départements ; sans APL : {sorted(set(pop)-{r['departement'] for r in rows})} ; généralistes (champ APL) : {sum(r['generalistes_champ_apl'] for r in rows)}")
