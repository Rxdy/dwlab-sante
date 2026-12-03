# Génère dossier_qualification_donnees_kpi.pdf (nécessite reportlab).
# Tous les chiffres viennent du journal de bord, des CSV de data/ et de preuves/postgresql_environnement.txt.
import csv, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, KeepTogether

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ss = getSampleStyleSheet(); NAVY = colors.HexColor('#1f3a5f')
B = ParagraphStyle('B', parent=ss['Normal'], fontName='Helvetica', fontSize=10, leading=14.5, spaceAfter=6)
H1 = ParagraphStyle('H1', parent=ss['Heading1'], fontName='Helvetica-Bold', fontSize=15, leading=19, spaceBefore=6, spaceAfter=8, textColor=NAVY)
H2 = ParagraphStyle('H2', parent=ss['Heading2'], fontName='Helvetica-Bold', fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4, textColor=NAVY)
T = ParagraphStyle('T', parent=B, fontSize=8.5, leading=11, spaceAfter=0)
TH = ParagraphStyle('TH', parent=T, fontName='Helvetica-Bold', textColor=colors.white)
TITLE = ParagraphStyle('TITLE', parent=ss['Title'], fontName='Helvetica-Bold', fontSize=24, leading=30, textColor=NAVY, alignment=0)
SUB = ParagraphStyle('SUB', parent=B, fontSize=12, leading=17, textColor=colors.HexColor('#444444'))
MONO = ParagraphStyle('MONO', fontName='Courier', fontSize=7.2, leading=8.6)
W = A4[0] - 4*cm

def p(t, s=B): return Paragraph(t, s)
def bullets(items): return [Paragraph(i, B, bulletText='•') for i in items]
def table(rows, widths):
    data = [[Paragraph(c, TH if i == 0 else T) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#b8c2cf')), ('VALIGN', (0,0), (-1,-1), 'TOP'), ('BACKGROUND', (0,0), (-1,0), NAVY),
          ('LEFTPADDING', (0,0), (-1,-1), 4), ('RIGHTPADDING', (0,0), (-1,-1), 4), ('TOPPADDING', (0,0), (-1,-1), 3), ('BOTTOMPADDING', (0,0), (-1,-1), 3)]
    for i in range(2, len(data), 2): st.append(('BACKGROUND', (0,i), (-1,i), colors.HexColor('#f4f6f9')))
    t.setStyle(TableStyle(st)); return t
def footer(c, d):
    c.saveState(); c.setFont('Helvetica', 8); c.setFillColor(colors.HexColor('#666666'))
    c.drawString(2*cm, 1.2*cm, "DW Lab - Dossier de qualification des données et des KPI - version du 3 décembre 2026"); c.drawRightString(A4[0]-2*cm, 1.2*cm, "Page %d" % d.page); c.restoreState()

doc = SimpleDocTemplate(os.path.join(ROOT, "docs", "dossier_qualification_donnees_kpi.pdf"), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm,
                        title="Dossier de qualification des données et des KPI", author="DW Lab")
s = []

# ---------- couverture ----------
s += [Spacer(1, 3*cm), p("Dossier de qualification des données et des KPI", TITLE),
      p("Accès aux médecins généralistes : où concentrer l'effort ? Périmètre de départ : Paris, 20 arrondissements", SUB), Spacer(1, 6),
      p("Dossier de preuves - DW Lab<br/>Version de travail du 3 décembre 2026", B), Spacer(1, 16),
      table([["Ce que contient ce dossier"],
             ["1. Sources étudiées : origine, contenu, périmètre<br/>2. Contrôles de qualité : méthodes, résultats, preuves<br/>3. Catalogue de 5 KPI<br/>4. Préparation de l'environnement PostgreSQL et de ses schémas<br/>5. Synthèse : choix, difficultés, points restant à vérifier<br/>Annexe - Fichiers de preuve"]], [W]),
      Spacer(1, 12),
      p("<b>Statut.</b> Les chiffres proviennent des données réelles, capture RPPS du 3 décembre 2026, et sont reproductibles par les scripts du dossier. Ce qui n'a pas été vérifié est indiqué comme tel. Aucune donnée n'est encore chargée dans PostgreSQL : le chargement se fera avec Talend (séances suivantes).", B),
      PageBreak()]

# ---------- 1. sources ----------
s += [p("1. Sources étudiées", H1),
      p("Trois sources publiques. RPPS et APL sont annoncés en Licence Ouverte 2.0 sur data.gouv.fr (non revérifiée sur les pages des producteurs) ; les fichiers INSEE sont pris sur insee.fr et <b>leur licence n'a pas été vérifiée</b>. Aucune donnée personnelle n'est utilisée pour les indicateurs : ils portent sur des agrégats par territoire."),
      table([["", "RPPS (annuaire des professionnels de santé)", "APL (DREES)", "Population (INSEE)"],
             ["Origine", "Agence du Numérique en Santé, data.gouv.fr ; mise à jour quotidienne (dernière observée : 2 déc. 2026)", "Ministère des Solidarités et de la Santé (DREES), fiche data.gouv, fichier xlsx daté du 21 juil. 2026 ; annuel", "INSEE : recensement 2023 (fichier commune) et estimations 2026 par département (TCRD_021, provisoires)"],
             ["Contenu", "Trois fichiers Parquet : personne-activité, savoir-faire, diplômes-autorisations. 56 colonnes pour personne-activité", "Accessibilité potentielle localisée aux généralistes : consultations accessibles par an et par habitant standardisé ; onglets APL 2022, 2023, 2024", "Population par commune, âge et sexe (102 modalités d'âge) ; part des 60 ans et plus par département"],
             ["<b>Une ligne =</b>", "Un professionnel dans un lieu d'exercice (personne × structure × rôle × savoir-faire). Une personne a de 1 à 55 lignes", "Une commune (ou un arrondissement) pour une année", "Une commune, un âge, un sexe (fichier commune) ; un département (TCRD_021)"],
             ["Période", "Captures quotidiennes depuis le 3 déc. 2026 (source du 2 déc.) ; pas d'historique avant", "2022, 2023, 2024. Les populations sous-jacentes datent de 2020, 2021 et 2022", "Recensement 2023 ; estimations au 1er janv. 2026"],
             ["Périmètre", "France entière, toutes professions : 2 321 032 lignes, 1 943 053 personnes. Retenu : médecins généralistes, 153 244 personnes", "France hors Mayotte : environ 34 900 communes", "34 858 communes en 2023 ; 100 départements (Mayotte absente du fichier 2023)"],
             ["Volume", "Environ 195 Mo par jour en Parquet (contre 1,17 Go en txt)", "Un classeur xlsx", "12 781 314 lignes (csv de 649 Mo) ; un classeur xlsx"]],
            [2.0*cm, 5.4*cm, 4.8*cm, W-12.2*cm]),
      Spacer(1, 6),
      p("<b>Définition de « médecin généraliste » dans le RPPS.</b> Code profession 10 (médecin) et savoir-faire de type S parmi SM53 (spécialiste en médecine générale), SM26 (qualifié en médecine générale) et SM54 (médecine générale). Cela exclut la chirurgie générale (SM05) et la biologie médicale (SM63). Le seul code profession 10 compterait aussi les spécialistes (559 605 lignes)."),
      p("<b>Données utiles au projet.</b> RPPS : identifiant de personne, mode d'exercice, secteur d'activité, structure, commune et code postal du lieu. APL : l'APL, la population standardisée, l'APL fournie par les médecins de 65 ans ou moins. INSEE : population totale et population de 60 ans et plus. L'APL est calculée à partir de l'assurance maladie et non du RPPS : c'est une référence indépendante, dont on attend une corrélation avec notre densité, pas une égalité."),
      PageBreak()]

# ---------- 2. contrôles ----------
s += [p("2. Contrôles de qualité", H1),
      p("Méthode : requêtes DuckDB sur les Parquet complets, lecture des classeurs avec Python. <b>Les contrôles chiffrés sont rejouables</b> : <i>scripts/controles_qualite.py</i> écrit <i>data/controles_qualite.csv</i> (méthode, valeur attendue, valeur obtenue, fichier et SHA-256 du manifeste) ; les 16 contrôles rejoués le 3 décembre 2026 sont conformes. Les contrôles de cohérence entre sources sont détaillés dans <i>docs/journal_de_bord.md</i>."),
      table([["Contrôle", "Résultat", "Effet sur l'analyse", "Preuve"],
             ["Doublons RPPS", "Aucune ligne en double sur 2 321 032 lignes", "Aucun dédoublonnage nécessaire", "journal, section RPPS complet"],
             ["Unicité de la clé d'activité (9 colonnes)", "0 collision sur 1 735 679 lignes localisées, toutes professions. Avec moins de colonnes : 184 collisions (0,15 %) sur 122 361 lignes de généralistes", "Sur la seule capture du 3 déc. et les lignes localisées, la clé identifie chaque ligne sans ambiguïté ; à retester quand il y aura plusieurs captures. Base de la traçabilité et du suivi SCD2", "journal, section robustesse de la clé"],
             ["Lignes sans commune (RPPS)", "585 353 lignes (25 %), dont 578 294 sans aucune structure. Généralistes : 122 361 lignes localisées sur 193 159", "Ces professionnels ne sont dans aucune densité territoriale. Le taux est présenté avec chaque KPI", "journal ; scripts de KPI"],
             ["Département RPPS", "Colonne « Code Département (structure) » vide à 100 %", "Département déduit du code commune (2 premiers caractères, 3 pour 97x)", "journal"],
             ["Paris : lignes « 75056 »", "3 650 des 13 284 lignes de généralistes sont codées Paris sans arrondissement. Règle code postal vers arrondissement : 67 409 lignes correctes sur 67 467 (99,91 %). 88,6 % rattachées ; 414 lignes (3,1 %) non rattachables, dont 379 en CEDEX 75986", "Les non rattachés restent dans « Paris non ventilé », jamais répartis au hasard", "journal, contrôle 75056"],
             ["Cohérence du champ", "Densité absurde au premier calcul (jusqu'à 1 286 pour 10 000 habitants dans le 2e) : 4 404 généralistes salariés de sociétés de téléconsultation (2e, 8e, 13e, 15e) et 1 238 du service de santé des armées (15e) rattachés au siège", "Champ restreint aux libéraux et centres de santé, comme l'APL. Réserve restante sur le 2e et le 8e", "journal ; cahier décisionnel, annexe"],
             ["APL : couverture", "34 964 (2022), 34 954 (2023), 34 890 (2024) communes ; aucun doublon sur le code commune ; aucune valeur manquante dans les colonnes numériques", "Utilisable tel quel. Mayotte exclue du champ par la DREES", "journal, section APL"],
             ["INSEE : couverture", "12 781 314 lignes, une seule période (2023), 34 858 communes ; somme de la population des communes 68 094 280 contre 69 081 996 pour la France entière en 2026", "Écart expliqué par Mayotte absente et par les deux millésimes", "journal, section INSEE commune"],
             ["Jointure APL et INSEE", "Environ 34 840 codes communs. Écarts : l'APL détaille les arrondissements de Paris, Lyon, Marseille (45 codes), l'INSEE donne la commune entière ; quelques fusions", "À Paris on joint au niveau arrondissement (ARM de l'INSEE). Règle à écrire pour les fusions", "journal"],
             ["Traçabilité des fichiers", "Manifeste avec date, taille, empreinte SHA-256 et URL de chaque capture ; première capture du Raspberry Pi identique à celle du poste", "Détection des changements d'un jour à l'autre", "data/manifest.csv ; data/README.md"]],
            [3.0*cm, 5.9*cm, 4.6*cm, W-13.5*cm]),
      PageBreak()]

# ---------- 3. KPI ----------
sc = {r["arrondissement"]: r for r in csv.DictReader(open(f"{ROOT}/data/score_arrondissements.csv", encoding="utf-8"), delimiter=";")}
kp = {r["arrondissement"]: r for r in csv.DictReader(open(f"{ROOT}/data/kpi_arrondissements.csv", encoding="utf-8"), delimiter=";")}
def fr(x, n=1): return ("%.*f" % (n, float(x))).replace(".", ",")
apl_min = min(kp.values(), key=lambda r: float(r["apl_2024"])); apl_max = max(kp.values(), key=lambda r: float(r["apl_2024"]))
s += [p("3. Catalogue des KPI", H1),
      p("Cinq KPI calculés sur les 20 arrondissements (fichier <i>data/kpi_arrondissements.csv</i>, script <i>scripts/kpi_arrondissements.py</i>). Chaque KPI répond à une question métier du cahier décisionnel."),
      table([["KPI", "Question métier", "Définition et règle de calcul", "Données", "Limites"],
             ["APL 2024", "Quel est le niveau d'accessibilité de chaque arrondissement ?", "Valeur DREES de l'arrondissement. Plus bas = plus prioritaire. Paris : de %s (%s) à %s (%s)" % (fr(apl_min["apl_2024"],2), "%de" % (int(apl_min["arrondissement"])-75100), fr(apl_max["apl_2024"],2), "%de" % (int(apl_max["arrondissement"])-75100)), "APL (DREES)", "Population sous-jacente de 2022 ; photo annuelle ; varie peu entre arrondissements"],
             ["Tendance de l'APL", "L'accessibilité se dégrade-t-elle ou s'améliore-t-elle ?", "APL 2024 moins APL 2022. Faible ou négatif = plus prioritaire", "APL (DREES)", "La DREES prévient que la comparaison de millésimes est délicate (vieillissement non neutralisé) ; à Paris l'APL progresse partout, la lecture porte sur l'écart relatif"],
             ["Généralistes pour 10 000 habitants", "Quelle est l'offre rapportée à la population ?", "Personnes distinctes (champ APL : libéraux et centres de santé, avec commune) ÷ population 2023 × 10 000. Plus bas = plus prioritaire", "RPPS (capture du 3 déc.), INSEE 2023", "Compte des personnes, pas du temps de travail ; dénominateur limité aux habitants ; 416 généralistes non ventilés ; 2e et 8e suspects"],
             ["Part des 60 ans et plus", "Quels arrondissements ont le plus de besoins de soins ?", "Population de 60 ans et plus ÷ population totale (INSEE 2023). Plus haut = plus prioritaire", "INSEE 2023", "L'APL tient déjà compte de l'âge : en partie un double comptage"],
             ["Score de priorité", "Dans quels arrondissements concentrer l'effort en priorité ?", "Chaque KPI converti en rang (note de 0 à 1), puis somme pondérée : APL 40 %, tendance 20 %, densité 25 %, 60 ans et plus 15 %. Testé sur 5 000 jeux de poids tirés au hasard", "Les quatre KPI ci-dessus", "Outil d'aide à la décision, pas une mesure ; poids choisis par l'équipe, à confirmer avec les décideurs ; les rangs ignorent l'ampleur des écarts"]],
            [2.4*cm, 3.1*cm, 4.7*cm, 2.4*cm, W-12.6*cm]),
      Spacer(1, 6),
      p("<b>Résultat de contrôle du score.</b> Les 12e, 16e et 14e sont dans le top 5 dans plus de 93 % des tirages de pondérations ; les cinq arrondissements au plus bas APL sont aussi les cinq premiers du score. Le 2e et le 8e sont classés 20e et 15e."),
      p("<b>Lien avec le cahier décisionnel.</b> Le cahier envisage 7 critères. Quatre sont calculés ici et alimentent le score. La part de généralistes en libéral est calculée (<i>kpi_arrondissements.csv</i>) mais n'entre pas dans le score. La dynamique de l'offre n'est pas encore calculable (ci-dessous). La part de lignes non rattachées est un contrôle de fiabilité, présenté en partie 2. Le 12e et le 16e sont ex aequo (score 0,847) : leur rang 1 et 2 est arbitraire."),
      p("KPI non encore calculables", H2)]
s += bullets([
 "<b>Évolution du nombre de généralistes depuis le début du suivi</b> (question 5 du cahier) : une seule capture comparable à ce jour. Il faut plusieurs jours de captures ; elle sera possible dès les premières captures suivantes et se calculera sur la dimension historisée.",
 "<b>Densité en équivalents temps plein</b> : le RPPS ne donne pas le temps de travail. Donnée complémentaire utile : activité réelle de l'assurance maladie (déjà utilisée par la DREES pour l'APL).",
 "<b>Population de jour</b> (salariés, visiteurs) : utile pour corriger le dénominateur dans les quartiers d'affaires (2e, 8e). Source non identifiée à ce jour.",
 "<b>APL 2025</b> : millésime non publié."])
s += [PageBreak()]

# ---------- 4. PostgreSQL ----------
proof = open(f"{ROOT}/preuves/postgresql_environnement.txt", encoding="utf-8").read().splitlines()
def extract(start, stop=None):
    out, on = [], False
    for l in proof:
        if l.startswith(start): on = True
        elif on and stop and l.startswith(stop): break
        if on: out.append(l)
    return "\n".join(out)
s += [p("4. Préparation de l'environnement PostgreSQL", H1),
      p("PostgreSQL 16 tourne dans un conteneur Docker (<i>docker-compose.yml</i>), avec un volume persistant et le port 5434 en local uniquement (127.0.0.1). Le mot de passe n'est pas dans le dossier : il est lu dans un fichier <i>.env</i> non remis ; un modèle <i>.env.example</i> est fourni. Les scripts <i>sql/01_schemas.sql</i> et <i>sql/02_tables.sql</i> s'exécutent automatiquement à la création de la base."),
      p("Trois zones, chacune dans son schéma", H2)]
s += bullets(["<b>stg</b> (staging) : <i>stg_apl</i>, <i>stg_insee_population</i>, <i>stg_rpps_activite</i>, <i>stg_rpps_savoirfaire</i>. Copie des sources avec date de capture, nom de fichier, clé d'activité et empreinte de ligne.",
              "<b>dwh</b> (entrepôt, modèle en étoile) : dimensions <i>dim_date</i>, <i>dim_annee</i>, <i>dim_territoire</i>, <i>dim_activite</i> (SCD2 : dates de début et de fin, version courante, hash_diff) ; faits <i>fait_apl</i> (territoire × année), <i>fait_population</i> (territoire × millésime), <i>fait_offre_activite</i> (activité × capture). Clés primaires, clés étrangères et contraintes de contrôle sont créées.",
              "<b>dm</b> (Data Mart) : vue <i>dm_kpi_territoire</i>, lue par Power BI. La densité y sera ajoutée après le chargement du RPPS."])
s += [p("Preuve : sortie réelle de PostgreSQL (3 décembre 2026)", H2),
      Preformatted(extract("$ docker compose ps", "$ SELECT version") + "\n" + extract("$ \\dn", "$ \\dt"), MONO), Spacer(1, 4),
      Preformatted(extract("$ \\dt", "$ \\dv"), MONO), Spacer(1, 4),
      Preformatted(extract("$ SELECT count(*)"), MONO), Spacer(1, 6),
      p("Les scripts SQL sont une version provisoire (v0), à ajuster à la séance de modélisation. Les tables sont vides : aucune donnée n'est chargée à ce stade. Le fichier complet de la preuve (dont les contraintes de <i>fait_offre_activite</i>) est <i>preuves/postgresql_environnement.txt</i>."),
      PageBreak()]

# ---------- 5. synthèse ----------
s += [p("5. Synthèse des choix, difficultés et points à vérifier", H1), p("Choix retenus", H2)]
s += bullets([
 "<b>Sujet et périmètre.</b> Médecins généralistes, Paris (20 arrondissements) pour commencer ; extension prévue aux départements (score déjà calculé) puis aux communes.",
 "<b>APL comme indicateur de référence</b> (poids 40 %), complété par la tendance, la densité et la part des 60 ans et plus pour combler ses limites. Le RPPS, quotidien, permet le suivi dans le temps qu'un fichier annuel ne permet pas.",
 "<b>Compter des personnes distinctes</b>, jamais des lignes ; clé d'activité sur 9 colonnes (0 collision sur la capture du 3 déc., lignes localisées) ; empreinte de ligne pour détecter les modifications.",
 "<b>Capture quotidienne sur un Raspberry Pi</b> (cron à 17 h, la source se mettant à jour vers 16 h), fichiers bruts jamais modifiés, manifeste SHA-256.",
 "<b>Modèle en étoile</b> avec trois faits et trois dimensions partagées (proposition à valider le 10 déc.). PostgreSQL en conteneur."])
s += [p("Difficultés rencontrées", H2)]
s += bullets([
 "Bibliothèque système manquante pour lire les Parquet : contournée avec une bibliothèque Nix, sans droits administrateur.",
 "Colonne département vide, et 25 % de lignes sans commune : département déduit du code commune ; limite écrite avec chaque KPI.",
 "Lignes de Paris sans arrondissement : règle code postal vers arrondissement validée à 99,91 %, reste « Paris non ventilé ».",
 "Densités absurdes à cause de sociétés de téléconsultation rattachées au siège : champ restreint, comme l'APL.",
 "Années de sources différentes (APL 2024 sur population 2022, recensement 2023, RPPS 2026) : à signaler dans chaque restitution."])
s += [p("Points restant à vérifier", H2)]
s += bullets([
 "<b>Talend</b> : version fournie par l'enseignant ; lecture des Parquet compressés en ZSTD non testée. Repli : conversion en CSV ou en Snappy avec DuckDB. Power BI : lecture confirmée par un collègue, non testée par nous.",
 "<b>Équivalence Parquet / txt</b> non prouvée (schéma et nombre de lignes du txt complet non comparés).",
 "<b>Licence INSEE</b> (fichier commune 2023) et licence APL : à revérifier sur les pages des producteurs.",
 "<b>2e et 8e arrondissements</b> : densité probablement gonflée (centres de santé à distance, quartiers d'affaires), non confirmé par le fichier.",
 "<b>CEDEX 75986</b> (379 lignes) : probablement hospitalier, à confirmer.",
 "<b>Heure de mise à jour de la source</b> : observée un seul jour (2 déc.).",
 "<b>Décideurs</b> : exercice pédagogique, sans commanditaire réel ; plusieurs sont listés, leurs institutions exactes ne sont pas vérifiées.",
 "<b>Test de la clé d'activité</b> : fait sur une seule capture ; à refaire avec plusieurs jours de captures.",
 "<b>Capture du 4 décembre à 17 h</b> sur le Raspberry Pi : première vraie comparaison d'empreintes entre deux jours, prévue le 4 décembre."])
s += [PageBreak(), p("Annexe - Fichiers de preuve", H1),
      table([["Fichier", "Contenu"],
             ["scripts/controles_qualite.py, data/controles_qualite.csv", "Contrôles rejouables : attendu, obtenu, SHA-256 du fichier"],
             ["docs/cahier_decisionnel.pdf", "Premier livrable : cadrage, question, KPI, score et annexes"],
             ["docs/journal_de_bord.md", "Journal daté : contrôles, chiffres, décisions"],
             ["data/manifest.csv, data/README.md", "Manifeste des captures (SHA-256, URL) et description des dossiers"],
             ["data/kpi_arrondissements.csv, data/kpi_departements.csv", "KPI calculés"],
             ["data/score_arrondissements.csv, data/score_departements.csv", "Scores et test de sensibilité"],
             ["scripts/", "Capture, KPI, scores, génération des PDF"],
             ["docker-compose.yml, sql/01_schemas.sql, sql/02_tables.sql", "Environnement PostgreSQL et schémas"],
             ["preuves/postgresql_environnement.txt", "Sortie réelle de PostgreSQL"],
             ["docs/modele_dimensionnel.md", "Modèle en étoile : schéma, grains, dimensions"]], [W*0.45, W*0.55])]

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from annexe_journal import journal_flowables
H3 = ParagraphStyle('H3J', parent=H2, fontSize=10, leading=13)
s += [PageBreak(), p("Annexe - Journal de bord complet", H1),
      p("Reproduction intégrale de <i>docs/journal_de_bord.md</i> (version du 3 décembre 2026) : sources, contrôles, chiffres et décisions, dans l'ordre où le projet s'est construit.")]
s += journal_flowables(os.path.join(ROOT, "docs", "journal_de_bord.md"), B, H2, H3, T, TH, W)

doc.build(s, onFirstPage=footer, onLaterPages=footer)
