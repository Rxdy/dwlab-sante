# Génère cahier_decisionnel.pdf (nécessite reportlab)
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ss = getSampleStyleSheet()
B = ParagraphStyle('B', parent=ss['Normal'], fontName='Helvetica', fontSize=10, leading=14.5, spaceAfter=6)
H1 = ParagraphStyle('H1', parent=ss['Heading1'], fontName='Helvetica-Bold', fontSize=15, leading=19, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor('#1f3a5f'))
H2 = ParagraphStyle('H2', parent=ss['Heading2'], fontName='Helvetica-Bold', fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor('#1f3a5f'))
T = ParagraphStyle('T', parent=B, fontSize=9, leading=12, spaceAfter=0)
TH = ParagraphStyle('TH', parent=T, fontName='Helvetica-Bold', textColor=colors.white)
Q = ParagraphStyle('Q', parent=B, fontSize=12, leading=17, leftIndent=10, rightIndent=10, borderPadding=8, backColor=colors.HexColor('#eef3f9'), borderColor=colors.HexColor('#1f3a5f'), borderWidth=0.8, spaceBefore=6, spaceAfter=12)
TITLE = ParagraphStyle('TITLE', parent=ss['Title'], fontName='Helvetica-Bold', fontSize=24, leading=30, textColor=colors.HexColor('#1f3a5f'), alignment=0)
SUB = ParagraphStyle('SUB', parent=B, fontSize=12, leading=17, textColor=colors.HexColor('#444444'))

def p(t, s=B): return Paragraph(t, s)
def bullets(items): return [Paragraph(i, B, bulletText='•') for i in items]
def table(rows, widths, head=True):
    data = [[Paragraph(c, TH if (head and i == 0) else T) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#b8c2cf')), ('VALIGN', (0,0), (-1,-1), 'TOP'),
          ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5), ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4)]
    if head: st.append(('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1f3a5f')))
    for i in range(1, len(data)):
        if i % 2 == 0: st.append(('BACKGROUND', (0,i), (-1,i), colors.HexColor('#f4f6f9')))
    t.setStyle(TableStyle(st)); return t

def footer(c, d):
    c.saveState(); c.setFont('Helvetica', 8); c.setFillColor(colors.HexColor('#666666'))
    c.drawString(2*cm, 1.2*cm, "DW Lab - Cahier décisionnel - version de travail du 3 décembre 2026")
    c.drawRightString(A4[0]-2*cm, 1.2*cm, "Page %d" % d.page); c.restoreState()

doc = SimpleDocTemplate(os.path.join(ROOT, "docs", "cahier_decisionnel.pdf"), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm,
                        title="Cahier décisionnel - Accès aux médecins généralistes à Paris", author="Équipe DW Lab")
W = A4[0] - 4*cm
s = []
s += [Spacer(1, 3*cm), p("Cahier décisionnel", TITLE),
      p("Où concentrer l'effort pour améliorer l'accès aux médecins généralistes à Paris ?", SUB), Spacer(1, 0.6*cm),
      p("Dossier de preuves - DW Lab<br/>Périmètre de départ : Paris, 20 arrondissements<br/>Version de travail du 3 décembre 2026"),
      Spacer(1, 0.8*cm),
      table([["Ce que contient ce cahier"],
             ["1. Contexte et situation étudiée<br/>2. Décideur, décision à prendre et options à comparer<br/>3. Question décisionnelle principale<br/>4. Questions métier<br/>5. Critères de comparaison et première liste de KPI<br/>6. Périmètre : territoire, période, données et limites<br/>7. Recommandation attendue"]], [W]),
      Spacer(1, 0.6*cm),
      p("<b>Statut du document.</b> Les indicateurs de la partie 5 sont des indicateurs <i>envisagés</i>. Un <b>premier aperçu chiffré</b> et un <b>score de priorité avec test de sensibilité</b> figurent en annexe ; les pondérations ont été retenues par l'équipe le 3 décembre 2026 et ont été validées par l'équipe. Les chiffres cités proviennent des données réelles et sont datés. Ce qui n'a pas été vérifié est indiqué comme tel.", T),
      PageBreak()]

s += [p("1. Contexte et situation étudiée", H1),
      p("L'accès à un médecin généraliste est un enjeu de santé publique : le généraliste est le premier recours de soins. Cet accès varie fortement d'un territoire à l'autre, y compris à l'intérieur d'une même ville. À Paris, la densité de population, la structure des âges et la répartition des cabinets, des centres de santé et des structures hospitalières font que l'offre n'est pas la même d'un arrondissement à l'autre."),
      p("Le projet suit dans le temps l'offre de médecins généralistes à partir de l'annuaire santé (RPPS, mis à jour chaque jour ouvré), et la relie à un indicateur officiel d'accessibilité (APL, DREES) et à la population (INSEE). L'objectif est de passer d'un constat statique à un suivi qui permet de dire <b>où</b> la situation se dégrade ou s'améliore."),
      p("<b>Situation étudiée.</b> Un décideur public doit répartir un effort limité (temps, budget, attention) entre les territoires. Il a besoin d'une comparaison chiffrée, reproductible et à jour, pas d'une impression."),
      p("2. Décideur, décision à prendre et options à comparer", H1),
      table([["Élément", "Contenu"],
             ["Décideurs", "Les décideurs sont des autorités de santé territoriales responsables de l'accès aux soins de premier recours à Paris. Il peut y en avoir plusieurs (par exemple une agence régionale de santé et une collectivité, qui n'ont pas forcément les mêmes priorités). <b>Hypothèse de travail :</b> exercice pédagogique, sans commanditaire réel ; plusieurs décideurs possibles sont listés, leurs institutions exactes n'ont pas été vérifiées auprès d'elles ; l'équipe analyse et éclaire, elle ne décide pas."],
             ["Décision à prendre", "Choisir les arrondissements où concentrer en priorité l'effort pour améliorer l'accès aux médecins généralistes."],
             ["Options à comparer", "Les <b>20 arrondissements de Paris</b> (codes 75101 à 75120). Chaque arrondissement est une option ; la comparaison produit un classement et des groupes de priorité."],
             ["Ce qui n'est pas comparé", "Les types d'action (aide à l'installation, centre de santé, maison de santé...). Nos données décrivent l'offre et la population ; aucune ne mesure l'effet d'une action. Les leviers peuvent figurer dans la recommandation, pas dans la comparaison."],
             ["Extensions prévues", "Dans l'ordre : comparaison des départements (métropole, puis outre-mer), puis niveau commune à l'intérieur d'un département choisi. L'extension n'est pas acquise : elle dépend du temps disponible."]],
            [4*cm, W-4*cm]),
      Spacer(1, 6),
      p("3. Question décisionnelle principale", H1),
      p("<b>Dans quels arrondissements de Paris faut-il concentrer en priorité l'effort pour améliorer l'accès aux médecins généralistes ?</b>", Q),
      PageBreak()]

qs = [("Quel est le niveau d'accessibilité actuel (APL) de chaque arrondissement, et comment se classent-ils ?", "APL 2024"),
      ("Quels arrondissements ont vu leur accessibilité se dégrader ou s'améliorer entre 2022 et 2024 ?", "APL 2022 à 2024"),
      ("Combien de médecins généralistes (personnes distinctes) exercent dans chaque arrondissement, rapporté à sa population ?", "RPPS, INSEE 2023"),
      ("Quelle part des généralistes exerce en libéral, et quelle part en centre de santé ou en salariat ?", "RPPS"),
      ("Le nombre de généralistes d'un arrondissement évolue-t-il (installations, arrêts d'activité) depuis le début du suivi ?", "RPPS, captures quotidiennes"),
      ("Quels arrondissements ont une population plus âgée, donc des besoins de soins plus élevés ?", "INSEE 2023, âge par sexe"),
      ("Les arrondissements mal classés par l'APL le sont-ils aussi avec la densité de généralistes, ou les deux mesures divergent-elles ?", "APL et RPPS"),
      ("Quelle est la fiabilité de chaque classement (part des données non rattachées à un arrondissement, écarts de dates entre sources) ?", "Contrôles qualité")]
s += [p("4. Questions métier liées à la question principale", H1),
      p("Chaque question se traduit par un ou plusieurs indicateurs et trouve sa réponse dans une source identifiée."),
      table([["N°", "Question métier", "Source"]] + [[str(i+1), q, src] for i, (q, src) in enumerate(qs)], [1*cm, W-5.2*cm, 4.2*cm]),
      Spacer(1, 10)]

s += [p("5. Critères de comparaison et première liste de KPI", H1),
      p("Les critères servent à classer les 20 arrondissements. Les pondérations retenues par l'équipe (annexe) ont été validées par l'équipe et sont testées (un classement qui change selon la pondération sera signalé comme fragile)."),
      table([["Critère", "KPI envisagé", "Source", "Sens"],
             ["Accessibilité", "APL 2024 (consultations accessibles par an et par habitant)", "DREES", "Plus bas = plus prioritaire"],
             ["Tendance", "Évolution de l'APL entre 2022 et 2024", "DREES", "Baisse = plus prioritaire"],
             ["Densité d'offre", "Généralistes (personnes distinctes) pour 10 000 habitants", "RPPS, INSEE", "Plus bas = plus prioritaire"],
             ["Mode d'exercice", "Part des généralistes en libéral", "RPPS", "À interpréter avec l'APL"],
             ["Dynamique de l'offre", "Variation du nombre de généralistes depuis le début du suivi", "RPPS", "Baisse = plus prioritaire (période courte au départ)"],
             ["Besoin", "Part des 60 ans et plus dans la population", "INSEE 2023", "Plus haut = plus prioritaire"],
             ["Fiabilité", "Part des lignes RPPS non rattachées à un arrondissement", "RPPS", "Contrôle, pas un critère de priorité"]],
            [2.8*cm, 6.2*cm, 2.6*cm, W-11.6*cm]),
      Spacer(1, 6),
      p("<b>Règle de comptage.</b> Les indicateurs d'offre comptent des personnes distinctes, jamais des lignes : une même personne peut avoir plusieurs lignes d'activité dans le fichier. Un généraliste qui exerce dans deux arrondissements compte dans chacun, sans être additionné au total de Paris."),
      PageBreak()]

s += [p("6. Périmètre du projet", H1),
      table([["Dimension", "Retenu"],
             ["Territoire", "Paris, 20 arrondissements (75101 à 75120). Le code département reste un paramètre pour pouvoir étendre à d'autres départements."],
             ["Profession", "Médecins généralistes : code profession 10 avec savoir-faire SM53 (spécialiste en médecine générale), SM26 (qualifié) ou SM54. Mesure du 3 déc. 2026 : 153 244 personnes en France, dont environ 10 959 avec une activité localisée à Paris (13 284 lignes)."],
             ["Période", "APL : 2022, 2023, 2024. Population : recensement 2023 ; estimations 2026 au niveau département. RPPS : suivi quotidien à partir du 3 décembre 2026."],
             ["Données", "RPPS (annuaire santé, Parquet, capturé chaque jour à 17 h sur un Raspberry Pi) ; APL (DREES) ; population par âge et sexe (INSEE, recensement 2023 par commune et arrondissement) ; estimations de population 2026 (INSEE, département, provisoires)."]],
            [3*cm, W-3*cm]),
      Spacer(1, 6),
      p("Limites connues", H2)]
s += bullets([
 "<b>Historique court.</b> Le suivi RPPS commence le 3 décembre 2026 : la source ne conserve pas d'historique. La dynamique de l'offre sera peu informative au début ; l'APL 2022-2024 porte la tendance.",
 "<b>Arrondissement dans le RPPS.</b> 3 650 des 13 284 lignes parisiennes de généralistes sont codées « Paris » (75056) sans arrondissement. Le code postal permet d'en rattacher 3 234 (88,6 %) ; la règle est exacte dans 99,91 % des cas testés (67 409 lignes sur 67 467, toutes professions). Restent 414 lignes (3,1 % des lignes parisiennes), surtout des codes CEDEX, gardées dans un groupe « Paris non ventilé » et non réparties.",
 "<b>Champs différents.</b> L'APL couvre les libéraux et les centres de santé ; le RPPS contient aussi d'autres modes d'exercice. Les comparaisons doivent se faire sur la même sélection, et l'APL repose sur des populations et consommations de soins de 2022.",
 "<b>Population par âge.</b> Le recensement 2023 donne les âges à l'arrondissement ; l'estimation 2026 (département) ne donne que des parts en pourcentage et des données provisoires.",
 "<b>Décalages de dates.</b> APL (2024), recensement (2023) et RPPS (2026) ne datent pas de la même année. Les comparaisons sont des ordres de grandeur, pas des mesures simultanées.",
 "<b>Identifiant d'activité.</b> Le fichier n'en fournit pas ; l'historisation repose sur une clé construite (9 colonnes, sans collision sur la capture du 3 décembre) et sur une empreinte des autres colonnes pour détecter les changements. Un changement de mode d'exercice apparaît comme une fin d'activité suivie d'une création.",
 "<b>Pas de lien causal.</b> Les données décrivent l'offre et la population ; elles ne mesurent pas l'effet d'une action.",
 "<b>Non vérifié à ce jour.</b> Équivalence entre les Parquet et les fichiers texte officiels (lignes et colonnes) ; licence d'utilisation de certaines sources."])

s += [p("7. Recommandation attendue", H1),
      p("À l'issue du projet, le cahier doit permettre au décideur d'obtenir :")]
s += bullets([
 "un <b>classement des 20 arrondissements</b> selon les critères de la partie 5, avec le détail par indicateur ;",
 "un <b>regroupement en niveaux de priorité</b> (par exemple prioritaire, à surveiller, non prioritaire), avec un test de sensibilité : les arrondissements dont le niveau change quand on modifie les pondérations sont signalés ;",
 "une <b>mention de fiabilité</b> par arrondissement (part de données non rattachées, cohérence entre APL et densité) ;",
 "des <b>pistes de leviers à étudier</b> pour les arrondissements prioritaires, présentées comme des hypothèses à instruire et non comme des résultats ;",
 "un <b>tableau de bord</b> actualisé par les captures quotidiennes, pour suivre l'évolution après la décision."])
s += [p("La recommandation sera une aide à la décision : elle désigne où regarder en premier et avec quel degré de confiance, elle ne remplace pas l'analyse de terrain.")]

import csv
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "kpi_arrondissements.csv"), encoding="utf-8"), delimiter=";"))
rows.sort(key=lambda r: float(r["apl_2024"]))
def fr(x, n=1): return ("%.*f" % (n, float(x))).replace(".", ",")
head = ["Arr.", "APL 2024", "Évol. APL 2022-24", "Généralistes pour 10 000 hab. (champ APL)", "Part 60 ans et +", "Généralistes (champ APL)"]
data = [head] + [[str(int(r["arrondissement"])-75100) + ("er" if r["arrondissement"]=="75101" else "e"), fr(r["apl_2024"],2), "+"+fr(r["evolution_apl_2022_2024"],2), fr(r["generalistes_champ_apl_pour_10000_hab"]), fr(r["part_60_ans_et_plus_pct"])+" %", r["generalistes_champ_apl"]] for r in rows]
s += [PageBreak(), p("Annexe - Premier aperçu chiffré des 20 arrondissements", H1),
      p("Trié par APL 2024 croissant (les moins bien dotés d'abord). <b>Aperçu non pondéré : ce n'est pas le classement final.</b> Sources : DREES (APL), INSEE recensement 2023, RPPS capture du 3 décembre 2026. Calcul reproductible : <i>scripts/kpi_arrondissements.py</i>."),
      table(data, [1.6*cm, 2.2*cm, 2.8*cm, 4.2*cm, 2.6*cm, W-13.4*cm]), Spacer(1, 6),
      p("Lectures et réserves", H2)]
s += bullets([
 "<b>Champ de la densité.</b> Elle compte les généralistes libéraux et ceux des centres de santé, comme l'APL. Sans ce filtre, le RPPS place, dans les seuls 2e, 8e, 13e et 15e arrondissements, 4 404 généralistes salariés de sociétés de téléconsultation et 1 238 du service de santé des armées (15e) : ils faussaient totalement la densité (jusqu'à 1 286 pour 10 000 habitants dans le 2e).",
 "<b>Réserve : la densité du 2e et du 8e est suspecte (vérifié en partie).</b> Ces deux arrondissements ont environ 54 généralistes pour 10 000 habitants, trois fois la médiane des 20 (18). Trois raisons de s'en méfier. (1) <i>Un seul établissement pèse lourd :</i> dans le 2e, 59 des 109 généralistes du champ sont rattachés au « Centre de Santé Kry - Paris Centre » ; dans le 8e, 55 le sont à trois centres (deux Ramsay Santé, un Ellasanté). Sans ces centres, la densité tombe à 25 pour le 2e et 38 pour le 8e. (2) <i>Le fichier compte des personnes, pas des équivalents temps plein ni des consultations :</i> des salariés à temps partiel ou en téléconsultation gonflent le chiffre ; que Kry exerce en partie à distance reste une hypothèse non confirmée par le fichier. (3) <i>Le dénominateur ne compte que les habitants :</i> le 2e (19 847 hab.) et le 8e (35 317 hab.) sont des quartiers d'affaires et de bureaux dont les médecins servent aussi les salariés et les visiteurs ; ramener l'offre aux seuls résidents surestime donc l'offre réelle pour eux. Ce troisième point joue même sans aucune erreur de données. <b>Effet sur la conclusion : faible</b> : l'APL, qui tient compte des déplacements, place ces arrondissements dans la moyenne (7,21 et 6,26), et le score les classe 20e et 15e, sans aucun tirage dans le top 5. Le doute porterait sur leur rang exact, pas sur les arrondissements à cibler.",
 "<b>L'APL et la densité divergent.</b> Le 16e a la densité habituelle d'un arrondissement périphérique et l'APL le plus bas des 20 ; le 10e a un APL élevé (7,06) avec l'une des densités les plus basses (14,3). L'APL tient compte des déplacements et de l'âge : la divergence est un résultat à analyser, pas une erreur.",
 "<b>Tendance.</b> L'APL progresse partout entre 2022 et 2024 (de +0,29 à +1,19). Les arrondissements du sud (12e, 13e) progressent le moins ; la lecture porte donc sur l'écart relatif.",
 "<b>Non ventilés.</b> 416 généralistes parisiens (toutes modalités d'exercice) ont une activité sans arrondissement ; 394 n'ont aucune autre activité à Paris et ne figurent dans aucune ligne, les 22 autres sont comptés par leur autre activité. Ce sont presque tous des salariés d'organismes de Sécurité sociale (387 sur 416, dont 379 à la Caisse nationale de l'assurance maladie), donc hors offre de soins. Les comparaisons de population et d'APL sont à des dates différentes (2022-2023)."])

sc = list(csv.DictReader(open(os.path.join(ROOT, "data", "score_arrondissements.csv"), encoding="utf-8"), delimiter=";"))
d2 = [["Rang", "Arr.", "Score (0-1)", "Rang médian (5 000 tirages)", "Plage de rang (5e-95e centile)", "Part des tirages dans le top 5"]] + [
    [r["rang_base"], str(int(r["arrondissement"])-75100) + ("er" if r["arrondissement"]=="75101" else "e"), fr(r["score_priorite"],2), r["rang_median_sensibilite"], r["rang_5e_percentile"]+" à "+r["rang_95e_percentile"], fr(r["part_tirages_dans_le_top5_pct"])+" %"] for r in sc]
s += [PageBreak(), p("Annexe - Indicateurs retenus et pondérations", H1),
      p("Le score de priorité combine quatre indicateurs de la partie 5. Une <b>pondération</b> est l'importance donnée à un indicateur dans la somme : à 40 %, l'APL pèse deux fois plus que la tendance (20 %). Ces poids sont un <b>choix de décision</b>, pas un résultat tiré des données ; c'est pourquoi ils sont testés (annexe suivante)."),
      table([["Indicateur", "Ce qu'il mesure", "Sens", "Poids", "Raison du poids"],
             ["APL 2024", "Consultations accessibles par an et par habitant, en tenant compte de l'âge et des déplacements (DREES)", "Bas = prioritaire", "40 %", "Indicateur officiel d'accessibilité, le plus proche de la question posée"],
             ["Tendance de l'APL", "APL 2024 moins APL 2022", "Faible ou négatif = prioritaire", "20 %", "Distingue un arrondissement qui s'améliore d'un autre qui décroche"],
             ["Densité", "Généralistes (personnes distinctes) pour 10 000 habitants", "Bas = prioritaire", "25 %", "Mesure l'offre, mais rapportée aux seuls habitants (voir la réserve sur le 2e et le 8e)"],
             ["60 ans et plus", "Part de la population de 60 ans et plus", "Haut = prioritaire", "15 %", "Besoin de soins ; poids le plus faible car l'APL en tient déjà compte"]],
            [2.4*cm, 5.0*cm, 2.6*cm, 1.3*cm, W-11.3*cm]),
      Spacer(1, 6),
      p("<b>Du chiffre au score.</b> Chaque indicateur est converti en rang (1 = situation la plus préoccupante) puis en note de 0 à 1 ; le score est la somme pondérée des quatre notes. Le score ne mesure rien en soi : il sert à ordonner. Exemple : le 12e (APL 4,42, le 2e plus bas) obtient 0,85 ; le 2e (APL 7,21, densité élevée) obtient 0,07."),
      p("<b>Pourquoi l'APL domine, et pourquoi les autres indicateurs restent.</b> L'APL est la mesure officielle (DREES) et la plus fiable : elle tient compte du temps de travail des médecins, de l'âge des habitants et des déplacements entre communes. Elle porte donc le poids principal (40 %). Elle n'est pourtant pas parfaite : c'est une photographie annuelle (2024), qui varie peu entre arrondissements parisiens (4,3 à 7,3). Les autres indicateurs la complètent : la tendance dit si l'accès s'améliore ou décroche, la densité donne une lecture directe de l'offre, la part des 60 ans et plus rappelle le besoin. Les cinq arrondissements au plus bas APL sont aussi le top 5 du score : les compléments précisent l'ordre au-delà de ce groupe et signalent les écarts (2e, 8e) plutôt qu'ils ne le bouleversent. Le RPPS, mis à jour chaque jour, est ce qui permet de suivre l'évolution après une décision, ce qu'un fichier APL annuel ne permet pas."),
      p("<b>Limites du choix des indicateurs.</b> L'APL intègre déjà l'âge et l'offre : la densité et la part des 60 ans et plus la recomptent en partie, ce qui renforce le poids réel de ces deux dimensions. La conversion en rangs ignore l'ampleur des écarts. Ces deux points sont à confirmer avec les décideurs.")]

s += [PageBreak(), p("Annexe - Score de priorité et test de sensibilité", H1),
      p("Chaque critère est transformé en rang (1 = situation la plus préoccupante) puis combiné par pondération. <b>Pondérations de base retenues par l'équipe</b> : APL 2024 40 %, tendance de l'APL 20 %, densité de généralistes 25 %, part des 60 ans et plus 15 %. Pour tester la solidité du classement, les pondérations sont ensuite tirées au hasard 5 000 fois (calcul reproductible : <i>scripts/score_arrondissements.py</i>)."),
      table(d2, [1.3*cm, 1.4*cm, 2.2*cm, 3.6*cm, 4.2*cm, W-12.7*cm]), Spacer(1, 6),
      p("Lecture", H2)]
s += bullets([
 "<b>Un groupe de tête stable :</b> les 12e, 16e et 14e sont dans le top 5 dans plus de 93 % des tirages ; les 13e et 15e viennent ensuite (68 % et 74 %), puis le 20e (33 %). Le classement des autres arrondissements dépend davantage des pondérations.",
 "<b>Les arrondissements du centre</b> (1er, 2e, 3e, 9e) ne sont jamais dans le top 5 ; le 2e est dernier dans tous les tirages.",
 "<b>Limite.</b> Le score est un outil d'aide à la décision, pas une mesure : le choix des critères, des pondérations et la transformation en rangs sont des décisions de l'équipe, validées le 3 décembre 2026."])
kd = {r["departement"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "kpi_departements.csv"), encoding="utf-8"), delimiter=";")}
sd = list(csv.DictReader(open(os.path.join(ROOT, "data", "score_departements.csv"), encoding="utf-8"), delimiter=";"))
sel = sd[:12] + [r for r in sd if r["departement"] == "75"]
d3 = [["Rang", "Département", "APL 2024", "Évol. APL", "Généralistes / 10 000 hab.", "60 ans et +", "Score", "Rang médian", "Part dans le top 5"]] + [
    [r["rang_base"], r["departement"] + " " + r["nom"], fr(kd[r["departement"]]["apl_2024"],2), fr(kd[r["departement"]]["evolution_apl_2022_2024"],2), fr(kd[r["departement"]]["generalistes_champ_apl_pour_10000_hab"]),
     fr(kd[r["departement"]]["part_60_ans_et_plus_pct"])+" %", fr(r["score_priorite"],2), r["rang_median_sensibilite"], fr(r["part_tirages_dans_le_top5_pct"])+" %"] for r in sel]
s += [PageBreak(), p("Annexe - Score de priorité des départements", H1),
      p("Même méthode et mêmes pondérations de base que pour les arrondissements (APL 40 %, tendance 20 %, densité 25 %, 60 ans et plus 15 % ; 5 000 tirages ; calcul reproductible : <i>scripts/score_departements.py</i>). 100 départements, Mayotte exclue faute d'APL. APL départemental = moyenne des APL communaux pondérée par la population standardisée (consigne de la DREES) ; population et part des 60 ans et plus : estimations INSEE 2026 (provisoires) ; généralistes : champ APL, lignes RPPS avec commune seulement.  Extrait : 12 premiers et Paris."),
      table(d3, [1.3*cm, 3.7*cm, 1.6*cm, 1.5*cm, 2.3*cm, 1.7*cm, 1.4*cm, 1.6*cm, W-15.1*cm]), Spacer(1, 6),
      p("Lecture", H2)]
s += bullets([
 "<b>Pas de groupe de tête aussi net qu'à Paris.</b> Aucun département n'est dans le top 5 dans 90 % des tirages ; les plus constants sont la Lozère (75 %), l'Eure-et-Loir (66 %), le Cher (55 %) et la Guyane (50 %). Au-delà du 5e rang, le classement dépend beaucoup des pondérations.",
 "<b>Deux profils.</b> APL bas, baisse de l'APL et faible densité (Eure-et-Loir, Cher, Seine-et-Marne, Essonne) ; la Guyane, APL le plus bas du pays (1,76) mais très jeune (11,9 % de 60 ans et plus), très sensible aux pondérations (rang de 1 à 73 entre le 5e et le 95e centile).",
 "<b>L'APL baisse presque partout.</b> Contrairement à Paris, l'APL recule entre 2022 et 2024 dans 81 départements sur 100.",
 "<b>Paris est dernier</b> (rang 99 ou 100 dans 95 % des tirages) : APL 5,50 et 16,3 généralistes pour 10 000 habitants, contre 3,55 et 9,1 en médiane des départements. Ce rang masque les écarts internes (12e, 16e, 14e).",
 "<b>Réserves.</b> Années différentes (population 2026, APL 2024) ; un quart des lignes RPPS sans commune est exclu de la densité ; pondérations validées par l'équipe."])

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from annexe_journal import journal_flowables
H3 = ParagraphStyle('H3J', parent=H2, fontSize=10, leading=13)
s += [PageBreak(), p("Annexe - Journal de bord complet", H1),
      p("Reproduction intégrale de <i>docs/journal_de_bord.md</i> (version du 3 décembre 2026) : sources, contrôles, chiffres et décisions, dans l'ordre où le projet s'est construit.")]
s += journal_flowables(os.path.join(ROOT, "docs", "journal_de_bord.md"), B, H2, H3, T, TH, W)

doc.build(s, onFirstPage=footer, onLaterPages=footer)
