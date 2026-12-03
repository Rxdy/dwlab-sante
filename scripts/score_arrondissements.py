"""Score de priorité des arrondissements + test de sensibilité aux pondérations.
Entrée : data/kpi_arrondissements.csv ; sorties : data/score_arrondissements.csv
Méthode : chaque critère est converti en rang (1 = situation la plus préoccupante) puis en score 0-1 ;
score de priorité = somme pondérée. Pondérations de base proposées (à discuter) puis 5 000 tirages aléatoires de pondérations.
Usage : python3 -I scripts/score_arrondissements.py"""
import csv, os, random, statistics
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(f"{ROOT}/data/kpi_arrondissements.csv", encoding="utf-8"), delimiter=";"))
# (colonne, True si une valeur BASSE est préoccupante)
CRIT = [("apl_2024", True), ("evolution_apl_2022_2024", True), ("generalistes_champ_apl_pour_10000_hab", True), ("part_60_ans_et_plus_pct", False)]
BASE = [0.40, 0.20, 0.25, 0.15]
n = len(rows)
def scores(col, low_bad):
    vals = [float(r[col]) for r in rows]
    order = sorted(range(n), key=lambda i: vals[i], reverse=not low_bad)  # 0 = plus préoccupant
    sc = [0.0]*n
    for rank, i in enumerate(order): sc[i] = 1 - rank/(n-1)
    return sc
S = [scores(c, lb) for c, lb in CRIT]
def total(w): return [sum(w[k]*S[k][i] for k in range(len(w))) for i in range(n)]
def ranks(t):
    o = sorted(range(n), key=lambda i: -t[i]); r = [0]*n
    for pos, i in enumerate(o): r[i] = pos+1
    return r
base_rank = ranks(total(BASE)); base_score = total(BASE)
random.seed(42); ND = 5000; all_r = [[] for _ in range(n)]
for _ in range(ND):
    x = [random.expovariate(1) for _ in CRIT]; s = sum(x); r = ranks(total([v/s for v in x]))
    for i in range(n): all_r[i].append(r[i])
out = []
for i in range(n):
    rr = sorted(all_r[i])
    out.append(dict(arrondissement=rows[i]["arrondissement"], score_priorite=round(base_score[i], 3), rang_base=base_rank[i],
        rang_median_sensibilite=int(statistics.median(rr)), rang_5e_percentile=rr[int(0.05*ND)], rang_95e_percentile=rr[int(0.95*ND)],
        part_tirages_dans_le_top5_pct=round(100*sum(1 for v in rr if v <= 5)/ND, 1)))
out.sort(key=lambda d: d["rang_base"])
with open(f"{ROOT}/data/score_arrondissements.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter=";"); w.writeheader(); w.writerows(out)
print("pondérations de base :", dict(zip([c for c, _ in CRIT], BASE)))
for d in out: print(d)
