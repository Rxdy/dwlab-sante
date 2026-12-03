"""Contrôles de qualité reproductibles -> data/controles_qualite.csv
Usage : python3 scripts/controles_qualite.py [AAAA-MM-JJ de la capture RPPS]   (nécessite duckdb, openpyxl)
Pour chaque contrôle : méthode, valeur attendue (journal de bord du 3 déc. 2026), valeur obtenue, fichier et SHA-256 lu dans manifest.csv."""
import sys, csv, os, hashlib, duckdb, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = f"{ROOT}/data"
date = sys.argv[1] if len(sys.argv) > 1 else "2026-12-03"
sha = {r["fichier"]: r["sha256"] for r in csv.DictReader(open(f"{D}/manifest.csv", encoding="utf-8"))}
fa, fs = f"archive_rpps/{date}/ps-libreacces-personne-activite.parquet", f"archive_rpps/{date}/ps-libreacces-savoirfaire.parquet"
a, s = f"{D}/{fa}", f"{D}/{fs}"
c = duckdb.connect(); out = []
def h(f):  # empreinte recalculée sur le fichier lu (et non recopiée du manifeste)
    m = hashlib.sha256()
    with open(f"{D}/{f}", "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): m.update(b)
    return m.hexdigest()
def add(nom, methode, attendu, obtenu, fichier): out.append(dict(controle=nom, methode=methode, attendu=attendu, obtenu=obtenu, conforme="oui" if str(attendu) == str(obtenu) else "NON", fichier=fichier, sha256=h(fichier.split(" + ")[0])))
for f in (fa, fs): add(f"Empreinte SHA-256 = manifeste : {f.split('/')[-1]}", "sha256 recalculé sur le fichier, comparé au manifeste", sha.get(f, "absent"), h(f), f)
q = lambda sql: c.sql(sql).fetchall()[0][0]
add("RPPS : lignes", "count(*)", 2321032, q(f"select count(*) from '{a}'"), fa)
add("RPPS : personnes distinctes", "count(distinct Identification nationale PP)", 1943053, q(f"""select count(distinct "Identification nationale PP") from '{a}'"""), fa)
add("RPPS : lignes en double", "count(*) - count(distinct toutes colonnes)", 0, q(f"select count(*) from '{a}'") - q(f"select count(*) from (select distinct * from '{a}')"), fa)
add("RPPS : département de structure vide", "lignes où Code Département (structure) est nul ou vide, sur 2 321 032", 2321032, q(f"""select count(*) from '{a}' where "Code Département (structure)" is null or trim("Code Département (structure)")=''"""), fa)
add("RPPS : lignes sans commune", "Code commune (coord. structure) nul", 585353, q(f"""select count(*) from '{a}' where "Code commune (coord. structure)" is null"""), fa)
cle = """concat_ws('|', "Identification nationale PP", coalesce("Identifiant technique de la structure",''), "Code profession", coalesce("Code rôle",''), coalesce("Code mode exercice",''), coalesce("Code genre activité",''), coalesce("Code section tableau pharmaciens",''), coalesce("Code savoir-faire",''), coalesce("Code type savoir-faire",''))"""
add("RPPS : lignes localisées (toutes professions)", "Code commune non nul", 1735679, q(f"""select count(*) from '{a}' where "Code commune (coord. structure)" is not null"""), fa)
add("RPPS : collisions de la clé d'activité (9 colonnes)", "count(*) - count(distinct clé) sur les lignes localisées", 0, q(f"""select count(*) - count(distinct {cle}) from '{a}' where "Code commune (coord. structure)" is not null"""), fa)
c.sql(f"""create view gen as select distinct "Identification nationale PP" pp from '{s}' where "Code profession"='10' and "Code type savoir-faire"='S' and "Code savoir-faire" in ('SM53','SM26','SM54')""")
add("Généralistes : personnes (profession 10, SM53/SM26/SM54)", "count(distinct PP)", 153244, q("select count(*) from gen"), fs)
add("Généralistes : lignes d'activité", "jointure personne-activité, lignes de profession 10", 193159, q(f"""select count(*) from '{a}' p join gen g on g.pp=p."Identification nationale PP" where p."Code profession"='10'"""), fa + " + " + fs)
add("Généralistes : lignes localisées", "avec code commune", 122361, q(f"""select count(*) from '{a}' p join gen g on g.pp=p."Identification nationale PP" where p."Code profession"='10' and p."Code commune (coord. structure)" is not null"""), fa)
wb = openpyxl.load_workbook(f"{D}/raw/drees_apl/APL_medecins_generalistes.xlsx", read_only=True)
for an, n in ((2022, 34964), (2023, 34954), (2024, 34890)):
    codes = [r[0] for r in wb[f"APL {an}"].iter_rows(min_row=11, values_only=True) if r[0] and isinstance(r[2], (int, float))]
    add(f"APL {an} : communes", "lignes avec APL numérique", n, len(codes), "raw/drees_apl/APL_medecins_generalistes.xlsx")
    add(f"APL {an} : codes commune en double", "len - len(set)", 0, len(codes) - len(set(codes)), "raw/drees_apl/APL_medecins_generalistes.xlsx")
with open(f"{D}/controles_qualite.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter=";"); w.writeheader(); w.writerows(out)
for r in out: print(r["conforme"], "|", r["controle"], "| attendu", r["attendu"], "| obtenu", r["obtenu"])
