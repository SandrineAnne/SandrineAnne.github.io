"""Essaie de casser les liens de la base dans un vrai Grist, sur une copie, puis vérifie que la base le voit.
Usage : python3 grist/tests/essai_vrai_grist.py http://localhost:8484 <document> <session.json>. Jamais sur la base en service : l'essai supprime des lignes."""
import json, sys
from playwright.sync_api import sync_playwright
site, doc, etat = sys.argv[1:4]; assert 'localhost' in site, 'seulement sur une copie, sur cette machine'; ko = []; n = 0
def ok(v, m):
    global n; n += 1; print('  ✓' if v else '  ✗', m); v or ko.append(m)
with sync_playwright() as pw:
    c = pw.request.new_context(storage_state=etat, extra_http_headers={'X-Requested-With': 'XMLHttpRequest', 'Content-Type': 'application/json'}); U = f'{site}/api/docs/{doc}/'
    def lire(t): r = c.get(U + f'tables/{t}/records'); assert r.ok, r.text(); return {x['id']: x['fields'] for x in r.json()['records']}
    def faire(*a): r = c.post(U + 'apply', data=json.dumps(list(a))); assert r.ok, r.text()[:300]; return r.json()['retValues']
    def controle(k): return next(x for x in lire('Controles').values() if x['Cle'] == k)
    sain = lambda: [x['Cle'] for x in lire('Controles').values() if x['Gravite'] == 'À corriger' and x['Nombre']]
    ok(sain() == [], 'au départ, rien à corriger : ' + str(sain()))
    # une ligne ajoutée à la main, presque vide
    i = faire(['AddRecord', 'Demandes', None, {'Question': 'Ligne ajoutée à la main'}])[0]; d = lire('Demandes')[i]; ok(d['Etat'] == 'À répondre' and d['Recue_le'], 'une ligne ajoutée à la main a son état et sa date'); ok('Ligne ajoutée' in controle('orphelines')['Detail'], 'sans commune ni sujet : signalée'); faire(['RemoveRecord', 'Demandes', i])
    i = faire(['AddRecord', 'Ce_qui_change', None, {'Ce_qui_change': 'Règle à la main'}])[0]; d = lire('Ce_qui_change')[i]; ok(d['Etat'] == 'Valable' and d['Origine'] == 'Écrite par le centre' and d['Circuit'] == 'À relire', 'une règle ajoutée à la main : valable, écrite par le centre, à relire'); faire(['RemoveRecord', 'Ce_qui_change', i])
    # une question à l'état vidé
    q = next(k for k, v in lire('Demandes').items() if v['Etat'] == 'À répondre'); faire(['UpdateRecord', 'Demandes', q, {'Etat': ''}]); ok(controle('etats')['Nombre'] == 1, 'un état vidé : signalé'); faire(['UpdateRecord', 'Demandes', q, {'Etat': 'À répondre'}])
    # renommer : le lien suit
    s = next(iter(lire('Services'))); av = lire('Services')[s]['Service']; faire(['UpdateRecord', 'Services', s, {'Service': 'Conseil juridique, nouveau nom'}]); ok(any(e['Service'] == s for e in lire('Equipe').values()) and not controle('equipe')['Nombre'], 'un service renommé garde ses liens'); faire(['UpdateRecord', 'Services', s, {'Service': av}])
    # deux lignes du même nom
    cs = list(lire('Communes').items()); a, b = cs[0], cs[1]; faire(['UpdateRecord', 'Communes', b[0], {'Commune': a[1]['Commune'].upper() + ' '}]); ok('Commune en double' in controle('cles')['Detail'], 'deux communes du même nom, même écrites autrement : signalées'); faire(['UpdateRecord', 'Communes', b[0], {'Commune': b[1]['Commune']}])
    # une fonction qui ne sert plus, puis supprimée
    e = next(k for k, v in lire('Equipe').items() if any(x['Relu_par'] == k for x in lire('Situations').values())); faire(['UpdateRecord', 'Equipe', e, {'Ne_sert_plus': True}]); ok(controle('equipe')['Nombre'] > 0 and controle('signatures')['Nombre'] == 0, 'une fonction qui ne sert plus : ses travaux sont signalés, ses signatures restent'); faire(['UpdateRecord', 'Equipe', e, {'Ne_sert_plus': False}])
    av = {t: lire(t) for t in ('Equipe', 'Situations', 'Demandes', 'Entretien', 'Communes', 'Consignes_IA')}; faire(['RemoveRecord', 'Equipe', e]); ok(controle('signatures')['Nombre'] > 0 and controle('equipe')['Nombre'] > 0, 'une fonction supprimée : la signature perdue est signalée'); ok(all(x['Circuit'] != 'Prête' for x in lire('Situations').values() if not x['Relu_par']), 'une précision sans signature ne part plus aux mairies')
    calc = {'Equipe': [], 'Situations': ['Relu_par', 'Ecrite_par'], 'Demandes': ['Confiee_a'], 'Entretien': ['Fonction', 'Suppleant'], 'Communes': ['Suivie_par'], 'Consignes_IA': ['Fonction']}
    faire(['AddRecord', 'Equipe', e, {k: v for k, v in av['Equipe'][e].items()}], *[['UpdateRecord', t, i, {k: v[k] for k in K}] for t, K in calc.items() for i, v in av[t].items() if any(v[k] == e for k in K)])
    # supprimer une commune, une fiche
    k = next(v['Commune'] for v in lire('Demandes').values()); g = lire('Communes')[k]; L = [i for i, v in lire('Demandes').items() if v['Commune'] == k]; faire(['RemoveRecord', 'Communes', k]); ok(controle('orphelines')['Nombre'] == len(L), f'une commune supprimée : ses {len(L)} questions sont signalées')
    faire(['AddRecord', 'Communes', k, {x: y for x, y in g.items() if x not in ('Ligne_directe', 'Questions_12_mois', 'Derniere_question')}], *[['UpdateRecord', 'Demandes', i, {'Commune': k}] for i in L])
    # une règle qui en remplace une autre
    R = lire('Ce_qui_change'); v = next(iter(R)); w = faire(['AddRecord', 'Ce_qui_change', None, {'Ce_qui_change': 'Règle neuve', 'Situation_concernee': R[v]['Situation_concernee'], 'Remplace': v, 'Relu_par': e, 'Relu_le': 1798156800}])[0]; ok(R[v]['Ce_qui_change'][:30] in controle('remplacees')['Detail'], 'une règle remplacée mais encore visible : signalée')
    faire(['UpdateRecord', 'Ce_qui_change', v, {'Ce_qui_change': 'Titre corrigé'}]); ok(lire('Ce_qui_change')[w]['Remplace'] == v and 'Titre corrigé' in controle('remplacees')['Detail'], 'l’ancienne change de titre : le lien tient'); faire(['UpdateRecord', 'Ce_qui_change', v, {'Etat': 'Retirée'}]); ok(controle('remplacees')['Nombre'] == 0, 'retirée : le contrôle repasse au vert')
    faire(['UpdateRecord', 'Ce_qui_change', w, {'Remplace': w}]); ok(controle('remplacees')['Nombre'] == 1, 'une règle ne se remplace pas elle-même'); faire(['RemoveRecord', 'Ce_qui_change', w], ['UpdateRecord', 'Ce_qui_change', v, {'Etat': 'Valable', 'Ce_qui_change': R[v]['Ce_qui_change']}])
    # une convention sans service, puis deux
    z = next(k for k, v in lire('Services').items() if v['Convention'] == 'Paie'); faire(['UpdateRecord', 'Services', z, {'Convention': 'Médecine'}]); ok(controle('conventions')['Nombre'] == 2, 'une convention sans service et une autre avec deux : signalées'); faire(['UpdateRecord', 'Services', z, {'Convention': 'Paie'}])
    # une offre, reliée par le code Insee
    m = faire(['AddRecord', 'Offres', None, {'Commune': 'Ladon', 'Code_Insee': next(v['Code_Insee'] for v in lire('Communes').values() if v['Commune'] == 'Ladon')}], ['AddRecord', 'Offres', None, {'Commune': 'Ailleurs', 'Code_Insee': '18999'}]); O = lire('Offres'); ok(lire('Communes')[O[m[0]]['Fiche_commune']]['Commune'] == 'Ladon' and not O[m[1]]['Fiche_commune'], 'une offre trouve sa commune, une commune d’ailleurs reste sans fiche'); faire(['BulkRemoveRecord', 'Offres', m])
    ok(sain() == [], 'à la fin, tout est remis et rien à corriger : ' + str(sain()))
print(f'Liens, dans un vrai Grist : {n} essais, {len(ko)} défaut(s)'); sys.exit(1 if ko else 0)
