"""Ajoute au schéma de la base ce qui la rend durable : Réglages, Contrôles, Entretien, Envois, visite guidée, dates de modification, verrous.
Écrit schema.json (structure), tests/donnees_exemple.json (données) et verrous.json (règles d'accès)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent; S = json.loads((R / 'schema.json').read_text(encoding='utf-8')); T = {t['tableId']: t for t in S}; D = json.loads((R / 'tests/donnees_exemple.json').read_text(encoding='utf-8'))
DATE = json.dumps(dict(dateFormat='DD/MM/YYYY', isCustomDateFormat=True)); LONG = json.dumps(dict(wrap=True)); HEURE = json.dumps(dict(dateFormat='DD/MM/YYYY', isCustomDateFormat=True, timeFormat='HH:mm'))
ST = {'v': dict(fillColor='#D9F1F4', textColor='#17324D'), 'j': dict(fillColor='#FDE9C0', textColor='#4A3200'), 'r': dict(fillColor='#F9D3D2', textColor='#5A1213'), 'n': dict(fillColor='#EEF0F4', textColor='#4A5568')}
def ch(**k): return json.dumps(dict(choices=[x.replace('_', ' ') for x in k], choiceOptions={x.replace('_', ' '): ST[v] for x, v in k.items()}), ensure_ascii=False)
def col(i, l, t='Text', o='', f='', visible=None, trig=False, desc=''): return dict(id=0, colId=i, type=t, label=l, isFormula=1 if f and not trig else 0, formula=f, widgetOptions=o, visible=visible, declenche=trig, description=desc)
def table(n, cols, lignes):
    T.pop(n, None); T[n] = dict(tableId=n, cols=cols); c = [x['colId'] for x in cols if not x['isFormula'] and not x['declenche']]
    D[n] = dict(id=list(range(1, len(lignes) + 1)), **{k: [l[i] if i < len(l) else None for l in lignes] for i, k in enumerate(c)})
def ajoute(n, c, v=None):
    T[n]['cols'] = [x for x in T[n]['cols'] if x['colId'] != c['colId']] + [c]
    if v is not None: D[n][c['colId']] = v
MODIF = lambda: col('Modifie_le', 'Modifié le', 'DateTime:Europe/Paris', HEURE, 'NOW()', trig=True, desc='Rempli par la base à chaque changement.')

table('Reglages', [col('Reglage', 'Réglage'), col('Valeur', 'Valeur', 'Int'), col('Unite', 'Unité'), col('A_quoi_ca_sert', 'À quoi ça sert', o=LONG), col('Cle', 'Clé (ne pas changer)')], [
    ['Questions avant de proposer une précision', 3, 'questions en douze mois', 'À partir de ce nombre, la fiche passe à « À écrire ».', 'seuil'],
    ['Attendre la commune avant de la relancer', 5, 'jours ouvrés', 'Au-delà, sa question remonte à l’accueil avec le message de relance prêt.', 'relance'],
    ['Délai de réponse proposé', 3, 'jours ouvrés', 'La date « Répondre avant le » d’une question nouvelle.', 'delai'],
    ['Prévenir avant une échéance', 10, 'jours', 'Une source ou un geste d’entretien passe à « Bientôt ».', 'alerte'],
    ['Écart au plus entre deux envois aux mairies', 35, 'jours', 'Au-delà, un contrôle le signale.', 'envoi'],
    ['Durée de vie d’une relecture', 365, 'jours', 'Au-delà, la précision est à relire.', 'relecture'],
    ['Conservation d’une question répondue', 24, 'mois', 'Au-delà, elle est à effacer. Durée à décider avec le délégué à la protection des données.', 'garde'],
    ['Nombre de communes attendu', 325, 'communes', 'Un contrôle signale une commune perdue ou en double.', 'communes'],
])
ajoute('Situations', col('Titre_outil', 'Titre dans l’outil des mairies', desc='Sert à reconnaître la fiche. Le titre affiché peut changer, pas celui-ci.'), list(D['Situations']['Situation']))
for n in ('Demandes', 'Situations', 'Ce_qui_change'): ajoute(n, MODIF())
for t, c, f in (('Situations', 'Circuit', None), ('Relectures', 'Alerte', None)):
    x = [y for y in T[t]['cols'] if y['colId'] == c][0]
    if t == 'Situations': x['formula'] = 'if $Precision_du_centre:\n  return "Prête" if $Relu_par and $Relu_le else "À relire"\nseuil = Reglages.lookupOne(Cle="seuil").Valeur or 3\nreturn "À écrire" if $Se_note and $Questions_12_mois >= seuil else "Rien à préciser"'
    else: x['formula'] = 'if not $A_revoir_avant:\n  return "À revoir"\nn = ($A_revoir_avant - TODAY()).days\nreturn "À revoir" if n < 0 else "Bientôt" if n <= (Reglages.lookupOne(Cle="alerte").Valeur or 10) else "À jour"'
G = lambda *l: list(l)
table('Entretien', [col('Geste', 'Geste', o=LONG), col('Pourquoi', 'Pourquoi', o=LONG), col('Comment', 'Comment', o=LONG), col('Tous_les', 'Tous les (jours)', 'Int', desc='0 : à la demande.'), col('Fonction', 'Fonction', 'Ref:Equipe', visible='Fonction'), col('Suppleant', 'Suppléant', 'Ref:Equipe', visible='Fonction'), col('Fait_le', 'Fait le', 'Date', DATE),
    col('Prochaine_fois', 'Prochaine fois', 'Date', DATE, 'DATEADD($Fait_le, days=$Tous_les) if $Fait_le and $Tous_les else None'),
    col('Etat', 'État', 'Choice', ch(En_retard='r', Bientôt='j', À_jour='v', Première_fois='j', À_la_demande='n'), 'if not $Tous_les:\n  return "À la demande"\nif not $Fait_le:\n  return "Première fois"\nn = ($Prochaine_fois - TODAY()).days\nreturn "En retard" if n < 0 else "Bientôt" if n <= (Reglages.lookupOne(Cle="alerte").Valeur or 10) else "À jour"')], [
    G('Lire les contrôles et corriger', 'Une erreur vue le lendemain se corrige en une minute.', 'Page « Entretenir » de l’atelier. Commencer par « À corriger ».', 7, 1, 2, None),
    G('Garder une copie de la base', 'Une erreur, une suppression ou une panne arrive un jour.', 'Bouton « Partager » en haut, « Télécharger ». Ranger la copie ailleurs que sur le serveur de Grist.', 30, 1, 2, None),
    G('Rouvrir une copie pour l’essayer', 'Une copie jamais rouverte n’est pas une sauvegarde.', 'Dans Grist, « Ajouter », « Importer un document », choisir la copie, ouvrir « L’atelier », puis supprimer cet essai.', 180, 2, 1, None),
    G('Chercher ce qui change dans les règles', 'Une règle périmée trompe toutes les mairies d’un coup.', 'Page « Mettre à jour les règles RH » : lancer « Ce qui change dans les règles », faire contre-vérifier, coller, relire, signer. En complément, dans la page du centre de gestion, « Mises à jour » : charger l’archive officielle.', 31, 1, 2, None),
    G('Relire les précisions et les règles nouvelles', 'Rien ne part sans une seconde lecture.', 'Page « Préciser les fiches ». La personne qui relit n’est pas celle qui a écrit.', 31, 2, 1, None),
    G('Envoyer la mise à jour aux mairies', 'L’outil des mairies vit de ces envois.', 'Page « Envoyer aux mairies » : fabriquer le classeur, le charger dans la page du centre de gestion, envoyer la nouvelle version.', 31, 1, 2, None),
    G('Revoir les conventions et les communes suivies', 'Une convention signée change la réponse donnée.', 'Page « Communes et conventions ». Cocher les services, choisir la fonction qui suit.', 92, 6, 1, None),
    G('Vérifier les téléphones et les tarifs', 'Les tarifs changent souvent en janvier.', 'Page « Services et modèles », puis « Vérifiée aujourd’hui » dans l’atelier.', 184, 6, 5, None),
    G('Saisir le calendrier des instances', 'Sans date à venir, les mairies ratent un dossier.', 'Page « Séances et rendez-vous », dès que le calendrier suivant est voté.', 184, 4, 1, None),
    G('Effacer les questions anciennes', 'On garde ce qui sert, pas plus longtemps.', 'Le contrôle « conservation » donne la liste. La personne qui tient la base les supprime.', 92, 1, 2, None),
    G('Revoir qui a accès', 'Des personnes changent de poste.', 'Bouton « Partager », « Gérer les accès ». Une personne tient la base, une autre peut la remplacer.', 184, 1, 2, None),
    G('Vérifier la version de Grist', 'Une faille de sécurité se corrige par une mise à jour.', 'Demander au service informatique la version en service et la date de la dernière mise à jour. Lui demander aussi si les copies automatiques sont actives.', 92, 2, 1, None),
    G('Faire faire un envoi complet par le suppléant', 'La base doit vivre sans la personne qui la tient.', 'Le suppléant fait seul un envoi, avec ces notes. Corriger les notes là où il a hésité.', 365, 2, 1, None),
    G('Changer la structure de la base', 'Une colonne supprimée ne revient pas toute seule.', 'Garder une copie, essayer le changement sur « Dupliquer le document » sans les données, puis le refaire ici.', 0, 1, 2, None),
])
table('Envois', [col('Fabrique_le', 'Fabriqué le', 'Date', DATE), col('Fabrique_par', 'Fabriqué par', 'Ref:Equipe', visible='Fonction'), col('Precisions', 'Précisions relues', 'Int'), col('Regles', 'Règles relues', 'Int'), col('Empreinte', 'Empreinte', desc='Deux classeurs identiques ont la même empreinte.'), col('Envoye_le', 'Envoyé aux mairies le', 'Date', DATE), col('Note', 'Note', o=LONG)], [])
C = [
    ('communes', 'Toutes les communes sont là, une seule fois', 'À corriger', 'Retrouver la commune perdue ou retirer le double. Une copie de la base aide.'),
    ('insee', 'Chaque commune a un code Insee de cinq chiffres', 'À corriger', 'Corriger le code : c’est lui qui relie la commune à l’outil des mairies.'),
    ('titres', 'Les 35 fiches se retrouvent dans l’outil des mairies', 'À corriger', 'Remettre le « Titre dans l’outil des mairies » de la fiche.'),
    ('orphelines', 'Chaque question a une commune et un sujet', 'À corriger', 'Page « Questions des communes » : compléter la ligne.'),
    ('reponses', 'Chaque question répondue a sa réponse et sa date', 'À corriger', 'Page « Questions des communes » : compléter la ligne.'),
    ('noms', 'Aucun nom de personne dans les textes', 'À corriger', 'Remplacer le nom par « un agent ».'),
    ('delicat', 'Aucun appel délicat n’est noté', 'À corriger', 'Supprimer la ligne : ces appels ne laissent pas de trace ici.'),
    ('signature', 'Une précision est relue par une autre fonction', 'À corriger', 'Effacer « Relu par », puis faire relire par une autre fonction.'),
    ('liens', 'Les liens commencent par https://', 'À corriger', 'Recopier l’adresse entière depuis le navigateur.'),
    ('telephones', 'Les numéros de téléphone ont dix chiffres', 'À corriger', 'Corriger le numéro, ou laisser la case vide.'),
    ('dates', 'Une date limite précède sa séance', 'À corriger', 'Page « Séances et rendez-vous » : vérifier l’année.'),
    ('retards', 'Aucune question n’est en retard', 'À suivre', 'Page « Répondre » : répondre, ou changer la date.'),
    ('confiees', 'Chaque question ouverte est confiée à une fonction', 'À suivre', 'Page « Questions des communes » : choisir la fonction.'),
    ('conservation', 'Aucune question n’est gardée trop longtemps', 'À suivre', 'Supprimer ces lignes. La durée est dans les réglages.'),
    ('perimees', 'Les précisions ont été relues dans l’année', 'À suivre', 'Page « Préciser les fiches » : relire et marquer comme relue.'),
    ('sources', 'Les sources sont vérifiées à temps', 'À suivre', 'Page « Envoyer aux mairies » : vérifier la source, puis la marquer.'),
    ('seances', 'Chaque instance a une séance à venir', 'À suivre', 'Page « Séances et rendez-vous » : saisir la suite du calendrier.'),
    ('envoi', 'Les mairies ont reçu une mise à jour récente', 'À suivre', 'Page « Envoyer aux mairies ».'),
    ('entretien', 'Les gestes d’entretien sont faits à temps', 'À suivre', 'Faire le geste, puis le noter.'),
    ('decisions', 'Chaque décision a un numéro, une date, un sujet, un passage et un lien officiel', 'À corriger', 'Page « Décisions de justice » : compléter la ligne, ou choisir « Écartée ».'),
    ('doubles', 'Aucune règle, aucune décision n’est en double', 'À corriger', 'Garder une ligne. Sur l’autre, choisir « Retirée » ou « Écartée ».'),
    ('ia', 'Ce qu’une IA a préparé est relu sous quinze jours', 'À suivre', 'Page « Mettre à jour les règles RH », puis « Relire et signer ».'),
    ('voisines', 'Aucune règle nouvelle ne fait doublon avec une ancienne', 'À corriger', 'Page « Ce qui change » : écrire le titre de l’ancienne dans « Remplace » et la passer à « Retirée », ou écrire « Aucune » si les deux restent.'),
    ('anciennes', 'Une nouveauté de plus de dix-huit mois est retirée', 'À suivre', 'Page « Ce qui change » : ce n’est plus une nouveauté. Choisir « Retirée », puis signer.'),
    ('revision', 'Aucune fiche ne reste « En révision » plus de deux mois', 'À suivre', 'Consigne « Corriger une règle dans l’outil lui-même », puis remettre la fiche sur « Valable ».'),
    ('exemples', 'Il ne reste aucun exemple inventé', 'À suivre', 'Avant l’usage réel : supprimer les questions et les communes d’exemple.'),
]
CONSTAT = '''k = $Cle
R = lambda c, d: Reglages.lookupOne(Cle=c).Valeur or d
age = lambda d: (TODAY() - d).days if d else 99999
court = lambda t, n=70: (t or "Sans texte")[:n]
D = Demandes.all
vraies = [c for c in Communes.all if not (c.Code_Insee or "").startswith("EX")]
if k == "communes":
  vus, doubles = set(), []
  for c in vraies:
    if c.Code_Insee in vus:
      doubles.append("En double : %s" % c.Commune)
    vus.add(c.Code_Insee)
  n = R("communes", 325)
  return doubles + ([] if len(vus) == n else ["%d communes au lieu de %d" % (len(vus), n)])
if k == "insee":
  return [c.Commune or "Commune sans nom" for c in vraies if not (len(c.Code_Insee or "") == 5 and (c.Code_Insee or "").isdigit())]
if k == "titres":
  t = [s.Titre_outil for s in Situations.all]
  return ["Sans titre d'outil : %s" % court(s.Situation) for s in Situations.all if not s.Titre_outil] + ([] if len(set(t)) == 35 else ["%d fiches au lieu de 35" % len(set(t))])
if k == "orphelines":
  return [court(d.Question) for d in D if not d.Commune or not d.Situation]
if k == "reponses":
  return [court(d.Question) for d in D if d.Etat == "Répondue" and not (d.Reponse and d.Repondue_le)]
if k == "noms":
  import re
  m = re.compile(r"(^|[\\s,(«])(M\\.|Mr|Mme|Mlle|Monsieur|Madame)\\s+[A-ZÉÈÀ]")
  return [court(d.Question) for d in D if m.search((d.Question or "") + " " + (d.Reponse or ""))] + [court(s.Situation) for s in Situations.all if m.search(s.Precision_du_centre or "")] + [court(x.Ce_qui_change) for x in Ce_qui_change.all if m.search((x.En_bref or "") + " " + (x.A_faire or ""))] + ["n° %s" % x.Numero for x in Jurisprudence.all if m.search((x.Titre or "") + " " + (x.Ce_que_ca_change or ""))]
if k == "delicat":
  return ["Ligne %d" % d.id for d in D if d.Situation and not d.Situation.Se_note]
if k == "signature":
  return [court(s.Situation) for s in Situations.all if s.Precision_du_centre and s.Relu_par and s.Relu_par == s.Ecrite_par]
if k == "liens":
  L = [(x.Ce_qui_change, x.Lien) for x in Ce_qui_change.all] + [(x.Service, x.Page) for x in Services.all] + [(x.Titre, x.Adresse) for x in Modeles.all]
  return [court(t) for t, u in L if u and (not u.startswith("https://") or " " in u)]
if k == "telephones":
  L = [(x.Commune, x.Telephone) for x in Communes.all] + [(x.Service, x.Telephone) for x in Services.all] + [(x.Fonction, x.Ligne_directe) for x in Equipe.all]
  return [court(t) for t, u in L if u and len([z for z in u if z.isdigit()]) != 10]
if k == "dates":
  return ["%s, %s" % (x.Instance, x.Seance.strftime("%d/%m/%Y")) for x in Seances.all if x.Seance and x.Dossiers_jusqu_au and x.Dossiers_jusqu_au >= x.Seance]
if k == "retards":
  return [court(d.Question) for d in D if d.Alerte == "En retard" and d.Etat == "À répondre"]
if k == "confiees":
  return [court(d.Question) for d in D if d.Etat != "Répondue" and not d.Confiee_a]
if k == "conservation":
  return [court(d.Question) for d in D if d.Etat == "Répondue" and d.Repondue_le and DATEADD(d.Repondue_le, months=R("garde", 24)) < TODAY()]
if k == "perimees":
  return [court(s.Situation) for s in Situations.all if s.Precision_du_centre and s.Relu_le and age(s.Relu_le) > R("relecture", 365)]
if k == "sources":
  return [x.Source for x in Relectures.all if x.Alerte == "À revoir"]
if k == "seances":
  return [i for i in ["Comité social territorial", "Commissions paritaires", "Conseil médical, restreint", "Conseil médical, plénier"] if not [x for x in Seances.all if x.Instance == i and x.Seance and x.Seance >= TODAY()]]
if k == "envoi":
  L = [x.Envoye_le for x in Envois.all if x.Envoye_le]
  return ["Aucun envoi noté"] if not L else [] if age(max(L)) <= R("envoi", 35) else ["Dernier envoi il y a %d jours" % age(max(L))]
if k == "entretien":
  return [x.Geste for x in Entretien.all if x.Etat in ("En retard", "Première fois")]
if k == "decisions":
  ok = lambda u: (u or "").startswith(("https://www.legifrance.gouv.fr/", "https://www.conseil-etat.fr/"))
  return [court(x.Numero or x.Titre) for x in Jurisprudence.all if x.Etat != "Écartée" and not (x.Numero and x.Date and x.Situations and x.Titre and len(x.Passage_exact or "") >= 30 and ok(x.Lien))]
if k == "doubles":
  L, vus, r = [(x.Numero, "n° %s" % x.Numero) for x in Jurisprudence.all if x.Etat != "Écartée"] + [(x.Ce_qui_change, court(x.Ce_qui_change)) for x in Ce_qui_change.all if x.Etat != "Retirée"], set(), []
  for a, t in L:
    if a in vus:
      r.append(t)
    vus.add(a)
  return r
if k == "ia":
  return [court(t) for t, o, c, m in [(x.Ce_qui_change, x.Origine, x.Circuit, x.Modifie_le) for x in Ce_qui_change.all] + [(x.Titre, x.Origine, x.Circuit, x.Modifie_le) for x in Jurisprudence.all] if o == "Préparée avec une IA" and c == "À relire" and m and (TODAY() - m.date()).days > 15]
if k == "voisines":
  L = [x for x in Ce_qui_change.all if x.Etat != "Retirée" and x.Situation_concernee]
  return [court(x.Ce_qui_change) for x in L if x.Origine != "Livrée avec l’outil" and not (x.Remplace or "").strip() and [y for y in L if y.id != x.id and y.Situation_concernee == x.Situation_concernee]]
if k == "anciennes":
  return [court(x.Ce_qui_change) for x in Ce_qui_change.all if x.Etat != "Retirée" and x.Date_d_effet and age(x.Date_d_effet) > R("nouveaute", 548)]
if k == "revision":
  return [court(s.Situation) for s in Situations.all if s.Etat == "En révision" and s.Modifie_le and age(s.Modifie_le.date()) > 60]
if k == "exemples":
  n, c = len([d for d in D if d.Exemple]), len(Communes.all) - len(vraies)
  return (["%d questions inventées" % n] if n else []) + (["%d communes inventées" % c] if c else [])
return ["Contrôle inconnu : %s" % k]'''
DEFAUT = {'communes': 'Des communes manquent ou sont en double', 'insee': 'Des codes Insee sont faux', 'titres': 'Des fiches ne se retrouvent plus dans l’outil des mairies', 'orphelines': 'Des questions n’ont pas de commune ou pas de sujet', 'reponses': 'Des questions répondues n’ont pas de réponse ou pas de date', 'noms': 'Un nom de personne est écrit', 'delicat': 'Un appel délicat a été noté', 'signature': 'Une précision est relue par la fonction qui l’a écrite', 'liens': 'Des liens ne marcheront pas', 'telephones': 'Des numéros de téléphone sont incomplets', 'dates': 'Une date limite tombe après sa séance', 'retards': 'Des questions sont en retard', 'confiees': 'Des questions ne sont confiées à personne', 'conservation': 'Des questions sont gardées trop longtemps', 'perimees': 'Des précisions n’ont pas été relues depuis un an', 'sources': 'Des sources sont à revérifier', 'seances': 'Une instance n’a plus de séance à venir', 'envoi': 'Les mairies attendent une mise à jour', 'entretien': 'Des gestes d’entretien sont à faire', 'exemples': 'Il reste des exemples inventés', 'decisions': 'Des décisions sont incomplètes', 'doubles': 'Des lignes sont en double', 'ia': 'Des lignes préparées par une IA attendent une relecture', 'voisines': 'Une règle nouvelle fait peut-être doublon avec une ancienne', 'anciennes': 'Des nouveautés ne sont plus nouvelles', 'revision': 'Des fiches restent « En révision »'}
table('Controles', [col('Controle', 'Ce qui doit être vrai', o=LONG), col('Defaut', 'Ce qu’on lit sinon', o=LONG), col('Gravite', 'Si ce n’est pas le cas', 'Choice', ch(À_corriger='r', À_suivre='j')), col('Que_faire', 'Que faire', o=LONG), col('Cle', 'Clé (ne pas changer)'), col('Constat', 'Constat', 'Any', '', CONSTAT), col('Nombre', 'Nombre', 'Int', '', 'len($Constat or [])'),
    col('Detail', 'Où regarder', 'Text', LONG, 'L = list($Constat or [])\nreturn "\\n".join(L[:6]) + ("\\n… et %d autres" % (len(L) - 6) if len(L) > 6 else "")'), col('Etat', 'État', 'Choice', ch(Tout_va_bien='v', À_suivre='j', À_corriger='r'), '$Gravite if $Nombre else "Tout va bien"')], [[l, DEFAUT[k], g, q, k] for k, l, g, q in C])
table('GristDocTour', [col('Title', 'Title'), col('Body', 'Body', o=LONG), col('Placement', 'Placement'), col('Location', 'Location', 'Text', '', '""')], [
    ['Bienvenue dans l’atelier du centre', 'Tout se fait depuis la première page, « L’atelier ». Les autres pages montrent les mêmes informations en tableau.', 'auto'],
    ['Une commune appelle', 'Écrire le début de son nom. Sa fiche s’ouvre, avec ses services et les réponses déjà données.', 'auto'],
    ['Une question revient souvent', 'La page « Préciser les fiches » la signale. Une personne écrit la précision, une autre la relit.', 'auto'],
    ['Les mairies reçoivent la mise à jour', 'La page « Envoyer aux mairies » fabrique le classeur. Les questions des communes n’en font pas partie.', 'auto'],
    ['L’IA prépare, une personne signe', 'La page « Mettre à jour les règles RH » donne la consigne à copier, relit la réponse et demande une signature ligne par ligne.', 'auto'],
    ['La base se surveille toute seule', 'La page « Entretenir » montre ce qui est à corriger et ce qui est à faire ce mois-ci.', 'auto'],
])
# ---------- La veille avec une IA : ce qui se prépare, se relit et se note ----------
ETATC = lambda autre: ch(**{'Valable': 'v', autre: 'n'}); ORIG = ch(**{'Livrée avec l’outil': 'n', 'Préparée avec une IA': 'j', 'Écrite par le centre': 'v'})
NVL = json.loads(__import__('subprocess').run(['node', '-e', "const B=require('./src/coeur/situations.js');require('./src/coeur/situations2.js');require('./src/coeur/situations3.js');console.log(JSON.stringify(require('./src/coeur/nouveautes.js').L.map(x=>[x.d,x.t,x.x,x.f,(B.S.find(s=>s.id===x.v)||{}).titre||'',x.u||''])))"], cwd=R.parent, capture_output=True, text=True, check=True).stdout)
JU = json.loads((R.parent / 'src/donnees/jurisprudence.json').read_text(encoding='utf-8')); TIT = {t: i for i, t in zip(D['Situations']['id'], D['Situations']['Titre_outil'])}
IDS = json.loads(__import__('subprocess').run(['node', '-e', "const B=require('./src/coeur/situations.js');require('./src/coeur/situations2.js');require('./src/coeur/situations3.js');console.log(JSON.stringify(Object.fromEntries(B.S.map(s=>[s.id,s.titre]))))"], cwd=R.parent, capture_output=True, text=True, check=True).stdout)
sec = lambda i: __import__('calendar').timegm(__import__('datetime').date.fromisoformat(i).timetuple()) if i else None
deja = list(D['Ce_qui_change']['Ce_qui_change']); C0 = D['Ce_qui_change']
for d, t, x, f, v, u in NVL:
    if t in deja: continue
    n = max(C0['id']) + 1; ligne = dict(id=n, Date_d_effet=sec(d), Ce_qui_change=t, En_bref=x, A_faire=f, Situation_concernee=TIT.get(v, 0), Lien=u, Relu_par=0, Relu_le=None)
    for k in C0: C0[k].append(ligne.get(k))
ajoute('Ce_qui_change', col('Etat', 'État', 'Choice', ETATC('Retirée'), desc='Pour retirer une ligne, choisir « Retirée ». Ne pas l’effacer.'), ['Valable'] * len(C0['id']))
ajoute('Ce_qui_change', col('Origine', 'Origine', 'Choice', ORIG), ['Livrée avec l’outil'] * len(C0['id']))
ajoute('Ce_qui_change', col('Avant', 'Version d’avant', desc='Rempli par la page « Mettre à jour les règles RH », pour pouvoir revenir en arrière avant la signature.'), [''] * len(C0['id']))
REMPLACE = lambda quoi: col('Remplace', 'Remplace', desc='Écrire ' + quoi + ' que cette ligne fait sortir, ou « Aucune ». Vide sur une ligne nouvelle : à trancher.')
ajoute('Ce_qui_change', REMPLACE('le titre exact de l’ancienne règle'), [''] * len(C0['id']))
[y for y in T['Ce_qui_change']['cols'] if y['colId'] == 'Circuit'][0].update(formula='if $Etat == "Retirée":\n  return "Retirée"\nreturn "Prête" if $Relu_par and $Relu_le else "À relire"', widgetOptions=ch(À_relire='j', Prête='v', Retirée='n'))
table('Jurisprudence', [col('Numero', 'Numéro'), col('Juridiction', 'Juridiction'), col('Date', 'Date', 'Date', DATE), col('Situations', 'Situations', 'RefList:Situations', LONG, visible='Situation'), col('Titre', 'La leçon, en une phrase', o=LONG), col('Ce_que_ca_change', 'Ce que ça change', o=LONG), col('Passage_exact', 'Passage exact du juge', o=LONG), col('Regle_d_aujourd_hui', 'Règle d’aujourd’hui'), col('Prudence', 'Prudence', o=LONG), col('Lien', 'Lien'), col('Etat', 'État', 'Choice', ETATC('Écartée'), desc='Pour retirer une décision, choisir « Écartée » et dire pourquoi dans « Prudence ».'), col('Origine', 'Origine', 'Choice', ORIG), col('Relu_par', 'Relu par', 'Ref:Equipe', visible='Fonction'), col('Relu_le', 'Relu le', 'Date', DATE), col('Avant', 'Version d’avant', desc='Rempli par la page « Mettre à jour les règles RH », pour pouvoir revenir en arrière avant la signature.'), REMPLACE('le numéro de l’ancienne décision'),
    col('Circuit', 'Circuit', 'Choice', ch(À_relire='j', Prête='v', Écartée='n'), 'if $Etat == "Écartée":\n  return "Écartée"\nreturn "Prête" if $Relu_par and $Relu_le else "À relire"'), MODIF()],
    [[x['n'], x['j'], sec(x['d']), ['L'] + [TIT[IDS[k]] for k in x['s']], x['titre'], x['dit'], x['passage'], (x['regle'] or {}).get('r', ''), x['prudence'], x['u'], 'Valable', 'Livrée avec l’outil', 0, None, '', ''] for x in JU['decisions']])
CONSIGNES = [('veille', 'Ce qui change dans les règles', 31), ('textes', 'Les articles cités sont-ils toujours les mêmes ?', 31), ('contre', 'Contre-vérifier avant de signer', 0), ('precision', 'Écrire une précision du centre', 0), ('centre', 'Les services, les tarifs et les séances du centre', 184), ('envoi', 'Dernière lecture avant l’envoi aux mairies', 31), ('juris', 'Les décisions de justice nouvelles', 92), ('jurisvalide', 'Les décisions déjà citées valent-elles encore ?', 365), ('questions', 'Ce que disent les questions des mairies', 184), ('moteur', 'Corriger une règle dans l’outil lui-même', 0), ('donnees', 'Refaire les données des communes', 365), ('projet', 'Consigne de départ, pour un projet partagé', 0)]
TEXTES = json.loads(__import__('subprocess').run(['node', '-e', "require('./src/coeur/situations2.js');require('./src/coeur/situations3.js');const s=require('fs').readFileSync('src/coeur/consignes.js','utf8').split('/*<fixe*/')[1].split('/*fixe>*/')[0],B=require('./src/coeur/situations.js').S,i=new Set([...s.matchAll(/\\{ id: '([a-z]+)'/g)].map(x=>x[1]));B.length=0;B.push({titre:'[[TITRES]]'});console.log(JSON.stringify(Object.fromEntries(require('./src/coeur/consignes.js').tout({textes:{}},{jour:'[[JOUR]]'},0).filter(x=>i.has(x.id)).map(x=>[x.id,[x.quand,x.outil,x.texte.replace(require('./src/coeur/consignes.js').REGLES,'[[REGLES]]')].join('\\n')]))))"], cwd=R.parent, capture_output=True, text=True, check=True).stdout)
table('Consignes_IA', [col('Consigne', 'Consigne'), col('Tous_les', 'Tous les (jours)', 'Int', desc='0 : à la demande.'), col('Fonction', 'Fonction', 'Ref:Equipe', visible='Fonction'), col('Complement_du_centre', 'Complément du centre', o=LONG, desc='Ajouté à la fin de la consigne copiée. Exemple : « Regarder aussi la page du CNFPT. »'), col('Cle', 'Clé (ne pas changer)'), col('Texte', 'Texte (ne pas changer)', o=LONG, desc='Pour les consignes qui ne dépendent pas de la base : quand, avec quelle IA, puis le texte à copier.'),
    col('Derniere_fois', 'Dernière fois', 'Date', DATE, 'max([v.Faite_le for v in Veilles.lookupRecords(Consigne=$id) if v.Faite_le], default=None)'), col('Prochaine_fois', 'Prochaine fois', 'Date', DATE, 'DATEADD($Derniere_fois, days=$Tous_les) if $Derniere_fois and $Tous_les else None'),
    col('Etat', 'État', 'Choice', ch(En_retard='r', Bientôt='j', À_jour='v', Première_fois='j', À_la_demande='n'), 'if not $Tous_les:\n  return "À la demande"\nif not $Derniere_fois:\n  return "Première fois"\nn = ($Prochaine_fois - TODAY()).days\nreturn "En retard" if n < 0 else "Bientôt" if n <= (Reglages.lookupOne(Cle="alerte").Valeur or 10) else "À jour"')],
    [[t, n, 0, '', k, TEXTES.get(k, '')] for k, t, n in CONSIGNES])
table('Veilles', [col('Faite_le', 'Faite le', 'Date', DATE), col('Consigne', 'Consigne', 'Ref:Consignes_IA', visible='Consigne'), col('Par', 'Par', 'Ref:Equipe', visible='Fonction'), col('Lignes_ajoutees', 'Lignes ajoutées', 'Int'), col('Lignes_refusees', 'Lignes refusées', 'Int'), col('Contre_verifiee', 'Contre-vérifiée', 'Bool'), col('Remarque', 'Remarque', o=LONG)], [])
R0 = D['Relectures']
if 'Décisions de justice' not in R0['Source']:
    ligne = dict(id=max(R0['id']) + 1, Source='Décisions de justice', Verifiee_le=sec(JU['lu']), Relu_par=0, Tous_les=92)
    for k in R0: R0[k].append(ligne.get(k))
V = "user.Access != OWNER"
VERROUS = [('*', '*', '-S', 'Seule la personne qui tient la base change sa structure.'), ('Situations', 'Situation,Titre_outil,Se_note', '-U', 'Ce titre relie la fiche à l’outil des mairies.'), ('Situations', '*', '-CD', 'Les 35 fiches viennent de l’outil des mairies.'), ('Communes', 'Code_Insee,Commune', '-U', 'Le code Insee relie la commune à l’outil des mairies.'), ('Communes', '*', '-CD', 'La liste des communes est fixe.'),
    ('Services', 'Service', '-U', 'Ce nom relie le service à l’outil des mairies.'), ('Services', '*', '-CD', 'La liste des services est fixe.'), ('Relectures', 'Source', '-U', 'Ce nom relie la source à l’outil des mairies.'), ('Relectures', '*', '-CD', 'La liste des sources est fixe.'), ('Demandes', '*', '-D', 'Seule la personne qui tient la base efface une question.'), ('Envois', '*', '-D', 'Le journal des envois ne s’efface pas.'),
    ('Ce_qui_change', '*', '-D', 'Une règle ne s’efface pas : choisir « Retirée ».'), ('Jurisprudence', '*', '-D', 'Une décision ne s’efface pas : choisir « Écartée ».'), ('Consignes_IA', 'Consigne,Cle,Texte', '-U', 'La clé relie la ligne au texte de la consigne.'), ('Consignes_IA', '*', '-CD', 'La liste des consignes est fixe.'), ('Veilles', '*', '-D', 'Le journal ne s’efface pas.'), ('Entretien', '*', '-CD', 'La liste des gestes est tenue par la personne qui tient la base.'), ('Reglages', '*', '-CUD', 'Les réglages sont tenus par la personne qui tient la base.'), ('Controles', '*', '-CUD', 'Les contrôles se calculent tout seuls.'), ('GristDocTour', '*', '-CUD', 'La visite guidée est tenue par la personne qui tient la base.')]
(R / 'schema.json').write_text(json.dumps(list(T.values()), ensure_ascii=False, indent=1), encoding='utf-8'); (R / 'tests/donnees_exemple.json').write_text(json.dumps(D, ensure_ascii=False), encoding='utf-8')
(R / 'verrous.json').write_text(json.dumps([dict(table=t, colonnes=c, si=V, droits=p, message=m) for t, c, p, m in VERROUS], ensure_ascii=False, indent=1), encoding='utf-8'); print(len(T), 'tables,', len(C), 'contrôles,', len(D['Entretien']['id']), 'gestes,', len(VERROUS), 'verrous')
