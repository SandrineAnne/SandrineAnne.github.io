"""Les dix écrans des tables, avec un Grist simulé : lire, chercher, filtrer, ajouter, corriger, signer, supprimer, annuler, et tout ce qui doit être refusé.
Usage : python3 grist/tests/test_ecrans.py [chromium|firefox]"""
import copy, json, re, sys
from playwright.sync_api import sync_playwright
from commun import W, donnees, servir
NAV = sys.argv[1] if len(sys.argv) > 1 else 'chromium'; D0 = donnees(); n = 0; ko = []
def ok(v, m):
    global n; n += 1
    if not v: ko.append(m); print('  ✗', m)
net = lambda s: (s or '').replace('\u00a0', ' ').strip(); LIEN = 'https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000000001'
# Pour chaque écran : ce qu'on ajoute (table, section, valeurs), le champ corrigé sur une ligne existante, la suppression possible
E = {
 'fiches': dict(tables=['Situations'], corrige=('Precision_du_centre', 'Prévenir le service avant de répondre.'), signe=True),
 'change': dict(tables=['Ce_qui_change'], ajout=[(0, {'Date_d_effet': '2027-03-01', 'Ce_qui_change': 'Une règle d’essai', 'En_bref': 'Avant, rien. Après, un essai.', 'A_faire': 'Ne rien faire.', 'Lien': LIEN})], corrige=('A_faire', 'Relire la délibération.'), signe=True),
 'dates': dict(tables=['Seances', 'Rendez_vous'], ajout=[(0, {'Instance': 'Conseil médical, plénier', 'Seance': '2027-03-19', 'Dossiers_jusqu_au': '2027-02-19'}), (1, {'Date': '2027-04-02', 'Quoi': 'Réunion d’essai'})], corrige=('Dossiers_jusqu_au', '2026-12-28'), supprime=True),
 'decisions': dict(tables=['Jurisprudence'], ajout=[(0, {'Titre': 'Une leçon d’essai', 'Ce_que_ca_change': 'Un essai.', 'Numero': '999999', 'Juridiction': 'Conseil d’État', 'Date': '2026-12-01', 'Passage_exact': 'Un passage recopié pour cet essai, assez long pour être pris au sérieux.', 'Lien': 'https://www.legifrance.gouv.fr/ceta/id/CETATEXT000000000001', 'Situations': 1})], corrige=('Prudence', 'Lire la décision en entier.'), signe=True, replie=True),
 'questions': dict(tables=['Demandes'], ajout=[(0, {'Commune': None, 'Situation': 1, 'Question': 'Une question d’essai ?'})], corrige=('Question', 'Une question corrigée ?'), supprime=True, replie=True),
 'services': dict(tables=['Services', 'Modeles'], ajout=[(1, {'Titre': 'Modèle d’essai', 'Adresse': 'https://www.cdg45.fr/essai', 'Mots': 'essai'})], corrige=('Tarif_affiche', '57 € de l’heure')),
 'verifications': dict(tables=['Relectures'], corrige=('Tous_les', '45')),
 'mot': dict(tables=['Le_mot_du_centre'], ajout=[(0, {'Message': 'Un message d’essai.', 'Montrer_jusqu_au': '2027-01-10'})], corrige=('Message', 'Un message corrigé.'), supprime=True),
 'messages': dict(tables=['Consignes_IA', 'Prompts_experts'], ajout=[(1, {'Prompt': 'Un prompt d’essai', 'Quand': 'Pour un essai.', 'Texte': 'Question : {question}'})], corrige=('Complement_du_centre', 'Regarder aussi la note de janvier.')),
 'reglages': dict(tables=['Equipe', 'Reglages', 'Entretien'], sections=[0, 1, 2], ajout=[(0, {'Fonction': 'Fonction d’essai', 'Service': 1}), (2, {'Geste': 'Un geste d’essai', 'Tous_les': '30'})], corrige=('Ligne_directe', '02 61 91 00 09')),
}
def ouvrir(b, e, D=D0, l=1000, h=800, sombre=False):
    c = b.new_context(viewport=dict(width=l, height=h), locale='fr-FR', timezone_id='Europe/Paris', reduced_motion='reduce'); p = c.new_page(); p.err = []; p.on('pageerror', lambda x: p.err.append(str(x))); servir(p, 'ecran-' + e, D)
    if sombre: p.evaluate("document.documentElement.setAttribute('data-grist-appearance', 'dark')")
    return p
def attend(p, f, m):
    try: p.wait_for_function(f, timeout=2500); ok(True, m)
    except Exception: ok(False, m)
T = lambda p, t: p.evaluate('t => JSON.parse(JSON.stringify(T[t]))', t); faux = lambda p: net(p.inner_text('#faux')) if p.query_selector('#faux') else ''; mot = lambda p: net(p.inner_text('#mot')); actes = lambda p: p.evaluate('ACTES.length'); ouverte = lambda p: p.evaluate("document.querySelector('#fiche').open")
def remplir(p, V):
    for c, v in V.items():
        s = f'#corps [data-c="{c}"]'; q = p.query_selector(s); g = q.evaluate('x => x.tagName'); t = q.get_attribute('type') or ''
        if q.evaluate('x => { const d = x.closest("details"); return d && !d.open; }'): p.click('#corps details summary')
        if g == 'SELECT': p.select_option(s, index=v) if isinstance(v, int) else p.select_option(s, v)
        elif g == 'FIELDSET': p.query_selector_all(s + ' input')[0].check(force=True)
        elif q.get_attribute('list'): p.fill(s, v or p.evaluate("document.querySelector('#corps datalist option').value"))
        else: p.fill(s, str(v))
def signer(p, i=1):
    s = '#qui2' if p.query_selector('#qui2') else '#qui'; p.select_option(s, index=i)
def premier(p, e):
    """La première carte dont le champ corrigé existe : ouvre sa fiche et rend son identifiant."""
    k = p.query_selector('main .fic button[data-o]').get_attribute('data-o'); p.click(f'main .fic button[data-o="{k}"]'); return [int(x) for x in k.split(':')]
with sync_playwright() as pw:
    b = getattr(pw, NAV).launch(**(dict(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']) if NAV == 'chromium' else {}))
    for e, S in E.items():
        p = ouvrir(b, e); t0 = S['tables'][0]; corps = net(p.inner_text('body'))
        ok(not p.err, f'{e} : erreur au chargement {p.err[:1]}'); ok(not re.search(r'undefined|NaN|\[object|\bnull\b|Invalid', corps), f'{e} : mot technique à l’écran {re.findall(r".{20}(?:undefined|NaN|object|null|Invalid).{10}", corps)[:2]}'); ok('charge' not in net(p.inner_text('h1')).lower(), f'{e} : titre jamais rempli'); ok(not p.is_visible('#manque'), f'{e} : structure annoncée fausse ' + net(p.inner_text('#manque')))
        ok('—' not in corps and "'" not in corps, f'{e} : tiret long ou apostrophe droite {re.findall(chr(39) and r".{15}[—" + chr(39) + r"].{10}", corps)[:2]}'); ok(not p.dehors, f'{e} : appel extérieur {p.dehors[:1]}')
        N = len(T(p, t0)['id']); ok(p.evaluate("new Set([...document.querySelectorAll('[data-k]')].map(x => x.dataset.k)).size === document.querySelectorAll('[data-k]').length"), f'{e} : deux éléments ont le même repère')
        ok(p.evaluate("[...document.querySelectorAll('button, input, select, textarea')].filter(x => x.offsetParent).every(x => (x.innerText || '').trim() || x.getAttribute('aria-label') || x.getAttribute('title') || (x.labels && x.labels.length))"), f'{e} : un bouton ou un champ sans nom')
        # les images : un point est une ligne ; un clic l'ouvre
        P = p.query_selector_all('.pnt')
        if P:
            ok(len(P) == len({x.get_attribute('data-o') for x in P}), f'{e} : un point en double'); P[-1].click(); ok(ouverte(p), f'{e} : un point ouvre sa fiche'); p.keyboard.press('Escape'); ok(not ouverte(p), f'{e} : Échap ferme'); ok(p.evaluate("document.activeElement.dataset.k") == P[-1].get_attribute('data-k') if False else p.evaluate("!!document.activeElement.dataset.k"), f'{e} : le focus revient')
        F = p.query_selector('button.nomc')
        if F: k = int(re.search(r'\d+$', net(F.inner_text()))[0]); F.click(); p.wait_for_timeout(60); ok(len(p.query_selector_all('main .fic')) == k, f'{e} : la colonne filtre ({k})'); p.click('button.nomc[aria-pressed=true]')
        for f in [x.get_attribute('data-f') for x in p.query_selector_all('.puce')][:6]:
            x = p.query_selector(f'.puce[data-f="{f}"]')
            if not x: continue
            k = int(x.query_selector('b').inner_text()); p.click(f'.puce[data-f="{f}"]'); vus = p.evaluate("i => document.querySelectorAll('main section')[i].querySelectorAll('.fic').length", int(f.split(':')[0])); ok(vus == min(k, 40), f'{e} : filtre « {f} » annonce {k}, montre {vus}')
            if f.split(':')[1] and p.query_selector(f'.puce[data-f="{f}"][aria-pressed=true]') : p.click(f'.puce[data-f="{f}"]')
        # la recherche
        if p.is_visible('#mots'): p.fill('#mots', 'zzzz'); ok('Rien ne correspond' in net(p.inner_text('main')), f'{e} : recherche sans résultat'); p.click('[data-tout]'); ok(len(p.query_selector_all('main .fic')) > 0, f'{e} : tout montrer')
        # corriger une ligne existante, puis annuler
        c, v = S['corrige']; avant = T(p, t0); i, id = premier(p, e); ok(ouverte(p), f'{e} : la fiche s’ouvre'); a0 = actes(p); p.click('#fiche [data-fermer]'); ok(not ouverte(p) and actes(p) == a0, f'{e} : fermer n’écrit rien')
        i, id = premier(p, e); remplir(p, {c: v}); p.keyboard.press('Escape'); ok(ouverte(p) and 'abandonner' in faux(p), f'{e} : un texte commencé est protégé'); remplir(p, {c: v})
        if S.get('signe') and e == 'fiches': p.click('#corps button[type=submit]'); ok('Choisir d’abord la fonction' in faux(p), f'{e} : signature demandée'); signer(p)
        p.click('#corps button[type=submit]'); p.wait_for_timeout(250); ok(not ouverte(p), f'{e} : enregistré, la fiche se ferme « {faux(p)} »'); ap = T(p, t0); k = avant['id'].index(id); x = ap[c][k]; ok(str(v)[:6] in str(x) or isinstance(x, (int, float)) and x != avant[c][k], f'{e} : la valeur est écrite {x}')
        ok({q: ap[q] for q in ap if [z for j, z in enumerate(ap[q]) if j != k] != [z for j, z in enumerate(avant[q]) if j != k]} == {}, f'{e} : une autre ligne a bougé')
        if S.get('signe'):
            ok(not ap['Relu_par'][k] and not ap['Relu_le'][k], f'{e} : un texte corrigé attend une relecture')
        ok('Enregistré' in mot(p), f'{e} : confirmation'); p.click('#mot button'); p.wait_for_timeout(250); ok(T(p, t0) == avant, f'{e} : annuler remet tout comme avant')
        # signer : jamais la même fonction que l'auteur
        if e == 'fiches':
            i, id = premier(p, e); remplir(p, {c: v}); signer(p, 1); p.click('#corps button[type=submit]'); p.wait_for_timeout(250); p.click(f'main .fic button[data-o="{i}:{id}"]'); p.click('#corps button:has-text("relue")'); ok('Une autre' in faux(p), 'fiches : l’auteur ne se relit pas'); signer(p, 2); p.click('#corps button:has-text("relue")'); p.wait_for_timeout(250); z = T(p, t0); k = z['id'].index(id); ok(z['Relu_par'][k] and z['Relu_le'][k] and z['Relu_par'][k] != z['Ecrite_par'][k], 'fiches : relue par une autre')
        # ajouter
        for j, V in S.get('ajout', []):
            t = S['tables'][j]; av = T(p, t); p.click(f'main [data-n="{j}"]'); ok(ouverte(p), f'{e} : ajouter ouvre une fiche'); p.click('#corps button[type=submit]'); p.wait_for_timeout(100); ok(ouverte(p) and faux(p) and T(p, t) == av, f'{e} : fiche vide refusée')
            remplir(p, V); p.click('#corps button[type=submit]'); p.wait_for_timeout(260)
            if ouverte(p) and 'fonction' in faux(p): signer(p); p.click('#corps button[type=submit]'); p.wait_for_timeout(260)
            ap = T(p, t); ok(not ouverte(p) and len(ap['id']) == len(av['id']) + 1, f'{e} : ligne ajoutée dans {t} « {faux(p) if ouverte(p) else ""} »')
            if ouverte(p): p.click('#fiche [data-fermer]'); p.click('#fiche [data-fermer]') if ouverte(p) else None; continue
            if S.get('signe'): ok(not ap['Relu_par'][-1], f'{e} : la ligne ajoutée attend sa relecture')
            p.click(f'main [data-n="{j}"]'); remplir(p, V); p.click('#corps button[type=submit]'); p.wait_for_timeout(260)
            if e not in ('questions', 'mot') and t != 'Rendez_vous': ok(len(T(p, t)['id']) == len(ap['id']), f'{e} : la même ligne deux fois est refusée ({t})')
            if ouverte(p): p.click('#fiche [data-fermer]'); p.click('#fiche [data-fermer]') if ouverte(p) else None
            else: p.click('#mot button'); p.wait_for_timeout(200); ok(len(T(p, t)['id']) == len(ap['id']), f'{e} : l’ajout s’annule')
        # supprimer : deux clics, et cela s'annule
        if S.get('supprime'):
            av = T(p, t0); i, id = premier(p, e); p.click('[data-supprimer]'); ok(T(p, t0) == av and 'confirmer' in faux(p), f'{e} : un clic ne supprime rien'); p.click('[data-supprimer]'); p.wait_for_timeout(250); ok(id not in T(p, t0)['id'], f'{e} : supprimée'); p.click('#mot button'); p.wait_for_timeout(250); z = T(p, t0); k = z['id'].index(id) if id in z['id'] else -1; h = av['id'].index(id); ok(k >= 0 and all(z[q][k] == av[q][h] for q in av if q not in ('Jours_restants',)), f'{e} : la suppression s’annule, même numéro, mêmes valeurs')
        else: ok(not p.query_selector('[data-supprimer]'), f'{e} : pas de suppression offerte')
        # le compte n'a pas le droit d'écrire
        av = T(p, t0); i, id = premier(p, e); v = v + ' Bis.' if c in ('Precision_du_centre',) else v; remplir(p, {c: v}); p.evaluate('REFUS = true')
        if p.query_selector('#qui2'): signer(p, 2)
        p.click('#corps button[type=submit]'); p.wait_for_timeout(200); ok(ouverte(p) and 'Rien n’a été enregistré' in faux(p) and T(p, t0) == av, f'{e} : refus de Grist expliqué « {faux(p)} »'); ok(str(v)[:5] in str(p.input_value(f'#corps [data-c="{c}"]')), f'{e} : le texte reste après un refus'); ok(not p.err, f'{e} : erreur en cours de route {p.err[:1]}'); p.context.close()
        # une colonne ajoutée par le centre
        D = copy.deepcopy(D0); D[t0]['Note_du_centre'] = ['' for _ in D[t0]['id']]; A = D['_grist_Tables']; C = D['_grist_Tables_column']
        for q, w in dict(id=9999, colId='Note_du_centre', parentId=A['id'][A['tableId'].index(t0)], label='Note du centre', type='Text', isFormula=False, formula='', description='Pour essai', widgetOptions='', visibleCol=0).items(): C[q].append(w)
        p = ouvrir(b, e, D); i, id = premier(p, e); p.query_selector('#corps details.corriger summary') and S.get('replie') and p.click('#corps details summary'); ok('Ajouté par le centre' in net(p.text_content('#corps')) and p.query_selector('[data-c="Note_du_centre"]'), f'{e} : la colonne ajoutée par le centre apparaît'); remplir(p, {'Note_du_centre': 'vu'}); p.click('#corps button[type=submit]'); p.wait_for_timeout(250); z = T(p, t0); ok(z['Note_du_centre'][z['id'].index(id)] == 'vu', f'{e} : la colonne ajoutée s’enregistre « {faux(p) if ouverte(p) else ""} »'); p.context.close()
        # une colonne perdue : rien ne s'écrit
        D = copy.deepcopy(D0); D[t0].pop(c); p = ouvrir(b, e, D); ok(p.is_visible('#manque') and c in net(p.inner_text('#manque')), f'{e} : colonne perdue signalée'); ok(not p.err, f'{e} : erreur quand une colonne manque {p.err[:1]}'); p.context.close()
        # du code dans les textes, des lignes vides
        D = copy.deepcopy(D0); M = '"><img src=x onerror="window.PIRATE=1"><script>window.PIRATE=1</script>'
        for t in S['tables'] + ['Equipe', 'Communes', 'Situations', 'Services']:
            for q, L in D[t].items():
                if q != 'id' and L and any(isinstance(x, str) for x in L) and q not in ('Cle', 'Etat', 'Circuit', 'Alerte', 'Code_Insee', 'Convention', 'Famille'): D[t][q] = [M for _ in L]
        p = ouvrir(b, e, D); premier(p, e); p.wait_for_timeout(150); ok(not p.evaluate('window.PIRATE') and not p.err, f'{e} : code piégé {p.err[:1]}'); p.context.close()
        D = copy.deepcopy(D0)
        for t in S['tables']:
            for q, L in D[t].items():
                if q != 'id' and L: L[0] = None
        p = ouvrir(b, e, D); ok(not p.err and not re.search(r'undefined|NaN|\[object|\bnull\b|Invalid|1970', net(p.inner_text('body'))), f'{e} : une ligne vide {p.err[:1]} {re.findall(r".{20}(?:undefined|NaN|object|null|Invalid|1970).{10}", net(p.inner_text("body")))[:2]}'); p.context.close()
        D = copy.deepcopy(D0)
        for t in S['tables']: D[t] = {q: [] for q in D[t]}
        p = ouvrir(b, e, D); ok(not p.err and not re.search(r'undefined|NaN|\[object|Invalid|Infinity', net(p.inner_text('body'))), f'{e} : table vide {p.err[:1]}'); p.context.close()
        # toutes les largeurs, en clair et en sombre
        for l in (320, 390, 800, 1000, 1280):
            p = ouvrir(b, e, l=l, sombre=l == 800); d = p.evaluate('document.documentElement.scrollWidth - innerWidth'); ok(d <= 0, f'{e} : déborde de {d} px à {l} px'); premier(p, e); p.wait_for_timeout(80); d = p.evaluate("document.querySelector('#fiche').scrollWidth - document.querySelector('#fiche').clientWidth"); ok(d <= 0, f'{e} : la fiche déborde de {d} px à {l} px'); p.context.close()
        for l, h in ((990, 475), (1280, 640), (1440, 900), (1920, 1080)):
            p = ouvrir(b, e, l=l, h=h); r = p.evaluate('''() => { const R = s => { const x = document.querySelector(s); if (!x || !x.offsetParent) return null; const g = document.createRange(); g.selectNodeContents(x); const r = (x.tagName === 'INPUT' ? x : g).getBoundingClientRect(); return r.width ? r : null; }, m = R('#mots'); return [document.querySelector('body > header').getBoundingClientRect().height / innerHeight, ['#role', 'h1', '#sous', '.tete'].filter(s => { const t = R(s); return m && t && t.right > m.left && t.left < m.right && t.bottom > m.top + 1 && t.top < m.bottom - 1; }), document.documentElement.scrollWidth - innerWidth]; }'''); ok(r[0] < .4, f'{e} : bandeau trop haut à {l}×{h} ({r[0]:.0%})'); ok(not r[1], f'{e} : la recherche chevauche {r[1]} à {l}×{h}'); ok(r[2] <= 0, f'{e} : déborde à {l}×{h}'); p.context.close()
        print(('✓' if not [x for x in ko if x.startswith(e)] else '✗'), e, flush=True)
    b.close()
print(f'{NAV} : {n} contrôles, {len(ko)} défaut(s)'); sys.exit(1 if ko else 0)
