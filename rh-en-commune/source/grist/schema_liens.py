"""Rend les liens entre les tables solides. Se relance sans risque : chaque changement n'est fait qu'une fois.
Écrit schema.json, tests/donnees_exemple.json et liens.json (les mêmes gestes, pour une base déjà en service).

1. « Remplace » : un vrai lien vers l'ancienne ligne, au lieu d'un titre recopié ; « Les deux restent » à la place du mot « Aucune ».
2. Équipe → Services. Une fonction qui disparaît se coche « Ne sert plus » : la supprimer effacerait ses signatures.
3. Offres → Communes, par le code Insee. Services → les sept conventions des communes, avec le nombre de communes adhérentes.
4. Une ligne ajoutée à la main reçoit son état et sa date.
5. Six contrôles de plus : noms uniques, signatures, fonctions, états, conventions, règles remplacées.
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent; S = json.loads((R / 'schema.json').read_text(encoding='utf-8')); T = {t['tableId']: t for t in S}; P = R / 'tests/donnees_exemple.json'; D = json.loads(P.read_text(encoding='utf-8'))
col = lambda t, c: next((x for x in T[t]['cols'] if x['colId'] == c), None)
CONV = {'Comité social': ('Comite_social', 'Comité social territorial du centre'), 'Médecine': ('Medecine', 'Médecine préventive'), 'Mutuelle et prévoyance': ('Mutuelle_prevoyance', 'Mutuelle et prévoyance des agents'), 'Assurance': ('Assurance', 'Assurance statutaire'), 'Inspection': ('Inspection', 'Inspection santé et sécurité'), 'Retraite': ('Retraite', 'Dossiers de retraite'), 'Paie': ('Paie', 'Paie')}
G = json.dumps(dict(choices=list(CONV)), ensure_ascii=False); COCHE = json.dumps(dict(widget='CheckBox'))
ADHERENTES = 'C = {' + ', '.join(f'"{k}": Communes.lookupRecords({c}=True)' for k, (c, _) in CONV.items()) + '}\nreturn len([c for c in C[$Convention] if not (c.Code_Insee or "").startswith("EX")]) if $Convention in C else None'  # sans les communes inventées, comme la carte
# table, colonne, type, libellé, formule, calculée ?, libellé affiché, aide, réglages d'affichage
COLS = [
    ('Equipe', 'Service', 'Ref:Services', 'Service', '', False, 'Service', 'Choisir le service dans la liste.', ''),
    ('Equipe', 'Ne_sert_plus', 'Bool', 'Ne sert plus', '', False, None, 'À cocher au lieu de supprimer la ligne : supprimer une fonction effacerait ses signatures.', COCHE),
    ('Services', 'Convention', 'Choice', 'Convention des communes', '', False, None, 'La case à cocher qui correspond, page « Communes et conventions ». Vide : service ouvert sans convention.', G),
    ('Services', 'Communes_adherentes', 'Int', 'Communes adhérentes', ADHERENTES, True, None, 'Compté tout seul, page « Communes et conventions ».', ''),
    ('Offres', 'Fiche_commune', 'Ref:Communes', 'Fiche de la commune', 'Communes.lookupOne(Code_Insee=$Code_Insee) if $Code_Insee else None', True, 'Commune', 'Trouvée toute seule par le code Insee. Vide pour une commune d’un autre département.', ''),
    ('Ce_qui_change', 'Remplace', 'Ref:Ce_qui_change', 'Remplace', '', False, 'Ce_qui_change', 'La règle qui ne vaut plus, à choisir dans la liste. Elle doit passer à « Retirée ».', ''),
    ('Ce_qui_change', 'Les_deux_restent', 'Bool', 'Les deux restent valables', '', False, None, 'À cocher quand une règle ancienne sur le même sujet reste vraie.', COCHE),
    ('Jurisprudence', 'Remplace', 'Ref:Jurisprudence', 'Remplace', '', False, 'Numero', 'La décision qui ne vaut plus, à choisir dans la liste. Elle doit passer à « Écartée ».', ''),
    ('Jurisprudence', 'Les_deux_restent', 'Bool', 'Les deux restent valables', '', False, None, 'À cocher quand une décision ancienne sur le même sujet reste vraie.', COCHE),
]
DEFAUTS = [('Demandes', 'Etat', '"À répondre"'), ('Demandes', 'Recue_le', 'TODAY()'), ('Ce_qui_change', 'Etat', '"Valable"'), ('Ce_qui_change', 'Origine', '"Écrite par le centre"'), ('Jurisprudence', 'Etat', '"Valable"'), ('Jurisprudence', 'Origine', '"Écrite par le centre"')]
CONTROLES = [
    ('cles', 'Chaque nom qui sert de lien est unique', 'Deux lignes portent le même nom', 'À corriger', 'Garder une seule ligne, ou changer un des deux noms. Sinon un lien peut mener à la mauvaise.'),
    ('signatures', 'Chaque signature garde son auteur', 'Des signatures ont perdu leur auteur', 'À corriger', 'Une fonction a sans doute été supprimée. Faire relire et signer de nouveau.'),
    ('equipe', 'Chaque travail est confié à une fonction en service', 'Un travail est confié à une fonction absente', 'À corriger', 'Choisir une autre fonction sur cette ligne.'),
    ('etats', 'Chaque ligne a un état connu', 'Des lignes ont un état vide ou inconnu', 'À corriger', 'Choisir un état dans la liste. Sinon la ligne n’est comptée nulle part.'),
    ('conventions', 'Chaque convention mène à un seul service', 'Une convention ne mène plus à son service', 'À corriger', 'Page « Services et modèles » : colonne « Convention des communes ».'),
    ('remplacees', 'Une règle remplacée est bien retirée', 'Une règle remplacée est encore visible', 'À corriger', 'Passer l’ancienne règle à « Retirée », ou l’ancienne décision à « Écartée ».'),
]
VOISINES = 'Page « Ce qui change » : choisir l’ancienne dans « Remplace » et la passer à « Retirée », ou cocher « Les deux restent valables ».'
PLUS = '''if k == "cles":
  r = []
  for nom, L in [("Commune", [x.Commune for x in Communes.all]), ("Fiche", [x.Situation for x in Situations.all]), ("Fiche", [x.Titre_outil for x in Situations.all]), ("Fonction", [x.Fonction for x in Equipe.all]), ("Service", [x.Service for x in Services.all]), ("Source", [x.Source for x in Relectures.all]), ("Modèle", [x.Titre for x in Modeles.all]), ("Réglage", [x.Cle for x in Reglages.all]), ("Message", [x.Cle for x in Consignes_IA.all]), ("Prompt", [x.Cle for x in Prompts_experts.all]), ("Contrôle", [x.Cle for x in Controles.all])]:
    vus = set()
    for t in L:
      n = " ".join((t or "").lower().split())
      if not n:
        r.append("%s sans nom" % nom)
      elif n in vus:
        r.append("%s en double : %s" % (nom, court(t)))
      vus.add(n)
  return r
if k == "signatures":
  return [court(t) for t, a, d in [(x.Situation, x.Relu_par, x.Relu_le) for x in Situations.all] + [(x.Ce_qui_change, x.Relu_par, x.Relu_le) for x in Ce_qui_change.all] + [("n° %s" % x.Numero, x.Relu_par, x.Relu_le) for x in Jurisprudence.all] + [("Envoi du %s" % x.Envoye_le, x.Fabrique_par, x.Envoye_le) for x in Envois.all] if d and not a] + [court(s.Situation) for s in Situations.all if s.Precision_du_centre and not s.Ecrite_par]
if k == "equipe":
  hors = lambda e: not e or e.Ne_sert_plus
  return ["Question : %s" % court(d.Question) for d in D if d.Etat != "Répondue" and d.Confiee_a and d.Confiee_a.Ne_sert_plus] + ["Geste : %s" % court(x.Geste) for x in Entretien.all if hors(x.Fonction) or hors(x.Suppleant) or x.Fonction == x.Suppleant] + ["Commune : %s" % x.Commune for x in Communes.all if x.Suivie_par and x.Suivie_par.Ne_sert_plus] + ["Message : %s" % court(x.Consigne) for x in Consignes_IA.all if x.Fonction and x.Fonction.Ne_sert_plus] + ["Fonction sans service : %s" % x.Fonction for x in Equipe.all if not x.Service and not x.Ne_sert_plus]
if k == "etats":
  return [court(d.Question) for d in D if d.Etat not in ("À répondre", "Attend la commune", "Répondue")] + [court(x.Ce_qui_change) for x in Ce_qui_change.all if x.Etat not in ("Valable", "Retirée")] + ["n° %s" % x.Numero for x in Jurisprudence.all if x.Etat not in ("Valable", "Écartée")] + [court(s.Situation) for s in Situations.all if (s.Etat or "Valable") not in ("Valable", "En révision")]
if k == "conventions":
  L = [x.Convention for x in Services.all if x.Convention]
  return ["%s : %d services" % (c, L.count(c)) for c in [CONVENTIONS] if L.count(c) != 1]
if k == "remplacees":
  return [court(x.Remplace.Ce_qui_change) for x in Ce_qui_change.all if x.Remplace and x.Etat != "Retirée" and (x.Remplace == x or (x.Circuit == "Prête" and x.Remplace.Etat != "Retirée"))] + ["n° %s" % x.Remplace.Numero for x in Jurisprudence.all if x.Remplace and x.Etat != "Écartée" and (x.Remplace == x or (x.Circuit == "Prête" and x.Remplace.Etat != "Écartée"))]
'''.replace('CONVENTIONS', ', '.join(f'"{k}"' for k in CONV))

for t, c, ty, l, f, calc, vis, aide, o in COLS:
    x = col(t, c); n = dict(id=0, colId=c, type=ty, label=l, isFormula=1 if calc else 0, formula=f, widgetOptions=o, visible=vis, declenche=False, description=aide)
    if x: x.update({k: v for k, v in n.items() if k != 'id'})
    else: T[t]['cols'].append(n)
for t, c, f in DEFAUTS: col(t, c).update(formula=f, isFormula=0, declenche=False, defaut=True)
k = col('Controles', 'Constat'); F = k['formula']
if 'if k == "cles":' in F: F = F[:F.index('if k == "cles":')] + F[F.index('return ["Contrôle inconnu'):]
F = F.replace('not (x.Remplace or "").strip()', 'not x.Remplace and not x.Les_deux_restent'); k['formula'] = F = F.replace('return ["Contrôle inconnu', PLUS + 'return ["Contrôle inconnu')

# le jeu d'essai suit la même structure
E, V = D['Equipe'], D['Services']; ids = dict(zip(V['Service'], V['id'])); E['Service'] = [ids.get(x, x) for x in E['Service']]; assert all(isinstance(x, int) for x in E['Service'])
E['Ne_sert_plus'] = [False] * len(E['id']); de = {s: k for k, (_, s) in CONV.items()}; V['Convention'] = [de.get(s, '') for s in V['Service']]; assert sum(map(bool, V['Convention'])) == 7
V['Communes_adherentes'] = [sum(bool(v) and not str(i).startswith('EX') for v, i in zip(D['Communes'][CONV[c][0]], D['Communes']['Code_Insee'])) if c else None for c in V['Convention']]
for t in ('Ce_qui_change', 'Jurisprudence'): n = len(D[t]['id']); D[t]['Remplace'] = [x if isinstance(x, int) else 0 for x in D[t].get('Remplace', [0] * n)]; D[t]['Les_deux_restent'] = [False] * n
K = D['Controles']
for cle, titre, defaut, g, quoi in CONTROLES:
    if cle not in K['Cle']:
        for c in K: K[c].append({'id': max(K['id']) + 1, 'Controle': titre, 'Defaut': defaut, 'Gravite': g, 'Que_faire': quoi, 'Cle': cle, 'Nombre': 0, 'Detail': '', 'Etat': 'Tout va bien', 'Constat': None}.get(c))
K['Que_faire'][K['Cle'].index('voisines')] = VOISINES
(R / 'schema.json').write_text(json.dumps(list(T.values()), ensure_ascii=False, indent=1), encoding='utf-8'); P.write_text(json.dumps(D, ensure_ascii=False), encoding='utf-8')
(R / 'liens.json').write_text(json.dumps(dict(colonnes=[dict(zip('table colonne type libelle formule calculee affiche aide reglages'.split(), x)) for x in COLS], defauts=DEFAUTS, controles=CONTROLES, voisines=VOISINES, constat=F, services={s: k for k, (_, s) in CONV.items()}), ensure_ascii=False, indent=1), encoding='utf-8')
print(len(T), 'tables,', len(K['Cle']), 'contrôles,', sum(x['type'].startswith('Ref') for t in S for x in t['cols']), 'liens')
