"""Essaie « Questions complexes » dans un navigateur, avec un Grist simulé : le prompt est bien rempli, sans nom de commune ni de personne, et rien ne sort de la page.
Usage : python3 test_complexe.py [dossier des captures] [chromium|firefox]"""
import json, pathlib, re, subprocess, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent; W = R.parent; S = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/complexe'); S.mkdir(exist_ok=True, parents=True); NAV = sys.argv[2] if len(sys.argv) > 2 else 'chromium'
D = json.loads((R / 'donnees_exemple.json').read_text(encoding='utf-8')); PE = json.loads((W / 'prompts-experts.json').read_text(encoding='utf-8')); n = 0; ko = []
subprocess.run(['node', str(W.parent / 'build/connaissances.js'), str(S)], check=True, capture_output=True); K = (S / 'connaissances.json').read_text(encoding='utf-8')
def ok(v, m):
    global n; n += 1
    if not v: ko.append(m); print('  ✗', m)
def ouvrir(b, donnees=D, sombre=False, l=1280, h=900, vue='complexe', savoir=True, lent=0):
    c = b.new_context(viewport=dict(width=l, height=h), locale='fr-FR', timezone_id='Europe/Paris'); p = c.new_page(); p.err = []; p.sorties = []
    p.on('pageerror', lambda e: p.err.append(str(e))); p.on('console', lambda m: p.err.append(m.text) if m.type == 'error' and 'Failed to load' not in m.text and 'Cross-Origin' not in m.text else None)
    faux = (R / 'faux_grist.js').read_text(encoding='utf-8').replace('__DONNEES__', json.dumps(donnees, ensure_ascii=False)).replace('async fetchTable(t) {', 'async fetchTable(t) { await new Promise(r => setTimeout(r, ' + str(lent) + '));'); html = (W / f'{vue}-widget.html').read_text(encoding='utf-8')
    if sombre: html = html.replace('<html lang="fr">', '<html lang="fr" data-grist-appearance="dark">')
    def route(r):
        u = r.request.url
        if u == 'http://grist.test/w.html': r.fulfill(body=html, content_type='text/html; charset=utf-8')
        elif u.endswith('/connaissances.json') and savoir: r.fulfill(body=K, content_type='application/json; charset=utf-8', headers={'access-control-allow-origin': '*'})
        elif u.endswith('/grist-plugin-api.js'): r.fulfill(body=faux, content_type='text/javascript; charset=utf-8')
        else:
            if not u.endswith('/connaissances.json'): p.sorties.append(u)
            r.abort()
    p.route('**/*', route); p.clock.install(time='2026-12-26T10:00:00+01:00'); p.add_init_script("window.COPIES = []; Object.defineProperty(navigator, 'clipboard', { value: { writeText: async t => { COPIES.push(t); } } });"); p.goto('http://grist.test/w.html'); p.wait_for_selector('main h1'); p.wait_for_timeout(300); return p
# Les textes de la base
ok(PE['Cle'] == ['regles', 'analyse', 'securiser', 'juges', 'recours', 'controler', 'repondre'], 'sept lignes, dans l’ordre'); ok(D['Prompts_experts'] == PE, 'les essais portent sur les prompts de la base')
for k, t, q in zip(PE['Cle'], PE['Texte'], PE['Quand']):
    ok(not re.search(r"['—–]", t + q), k + ' : apostrophe droite ou tiret long'); ok(set(re.findall(r'\{(\w+)\}', t)) <= {'question', 'commune', 'fiche', 'textes', 'decisions', 'regles', 'date'}, k + ' : mot entre accolades inconnu')
    if k != 'regles': ok('{question}' in t and '{date}' in t and 'LA RÉPONSE, dans cet ordre' in t or k == 'repondre', k + ' : question, date et plan de réponse')
    if k not in ('regles', 'repondre'): ok('{regles}' in t, k + ' : porte les règles')
G = PE['Texte'][0]
for m in ('Ne réponds jamais de mémoire', 'Légifrance', 'JusticeLibre', 'arrête-toi', 'ancien numéro', 'en entier', 'contraire', 'mot pour mot', '🟢', '🟠', '🔴', 'Aucun nom', 'jamais un ordre'): ok(m in G, 'règle présente : ' + m)
with sync_playwright() as pw:
    b = getattr(pw, NAV).launch(); p = ouvrir(b); net = lambda s: s.replace('\u00a0', ' ').strip(); T = lambda: net(p.inner_text('main')); faux = lambda: net(p.inner_text('#faux')); copies = lambda: p.evaluate('COPIES'); pas = lambda k: (p.click(f'nav [data-pas={k}]'), p.wait_for_timeout(30)); sujet = lambda: p.eval_on_selector('#situation', 'x => x.selectedOptions[0].text')
    def prompt(): pas('copier'); x = p.evaluate("document.querySelector('.prompt').textContent"); pas('decrire'); return x
    # Le départ : cinq gestes, quatre besoins, un essai
    ok(net(p.inner_text('h1')) == 'Préparer la réponse à une question juridique difficile' and p.inner_text('header strong') == 'Questions complexes' and not p.is_visible('#qui'), 'titre'); ok(p.locator('.chaine li').count() == 5 and p.locator('[data-prompt]').count() == 4 and p.locator('nav button').count() == 6, 'cinq gestes, quatre besoins'); p.screenshot(path=S / 'depart.png', full_page=True)
    p.click('[data-prompt] >> nth=0'); ok(net(p.inner_text('h1')) == 'Décrire la question', 'étape 1'); p.click('#suivant'); ok('Écrire d’abord la question' in faux(), 'pas d’étape 2 sans question'); pas('copier'); p.click('#copier'); ok('Écrire d’abord la question' in faux() and not copies(), 'rien à copier sans question'); pas('decrire')
    # La question trouve son sujet, le message se remplit
    p.fill('#question', 'Un contrat de trois ans arrive à sa fin, faut-il un entretien avant de ne pas le renouveler ?'); ok(sujet() == 'Un contrat arrive à sa fin', 'sujet reconnu : ' + sujet()); d = net(p.inner_text('#dedans')); ok('textes de loi' in d and 'décisions de justice' in d and 'La taille' not in d, 'ce que la page a trouvé : ' + d); x = prompt()
    ok('faut-il un entretien' in x and 'Fiche « Un contrat arrive à sa fin »' in x and 'Recevoir l’agent en entretien' in x and 'CGFP R. 332-29' in x and 'n° 374157' in x and 'https://www.legifrance.gouv.fr/ceta/id/' in x and '26 décembre 2026' in x, 'message rempli : ' + x[:400]); ok('{' not in x and 'undefined' not in x and 'NaN' not in x and G in x, 'aucun trou, règles comprises'); ok('Taille non précisée' in x, 'commune absente : c’est dit'); ok('[2 ans et plus' in x, 'chaque étape dit pour quel cas elle vaut')
    p.fill('#commune', 'ladon'); p.keyboard.press('Enter'); ok('La taille de la commune' in net(p.inner_text('#dedans')), 'taille ajoutée'); x = prompt(); ok('1 392 habitants' in x and 'Ladon' not in x, 'la taille, jamais le nom'); p.fill('#question', 'La mairie de Ladon veut arrêter un contrat qui se termine : comment faire ?'); x = prompt(); ok('Ladon' not in x and 'La mairie de la commune' in x, 'le nom de la commune est retiré de la question')
    p.click('#suivant'); p.click('#copier'); p.wait_for_timeout(80); ok(copies() == [x] and 'copié' in p.inner_text('#mot') and net(p.inner_text('h1')) == 'Demander à l’IA' and p.locator('.gestes li').count() == 4, 'copié tel quel, l’étape suivante s’ouvre'); pas('decrire')
    p.fill('#question', 'M. Durand veut contester la fin de son contrat, que risque la commune ?'); p.click('#suivant'); ok('Un nom semble écrit' in faux() and net(p.inner_text('h1')) == 'Décrire la question', 'un nom est refusé'); pas('copier'); p.click('#copier'); ok('Un nom semble écrit' in faux() and len(copies()) == 1, 'refusé aussi à la copie'); pas('decrire'); p.fill('#commune', ''); ok('Taille non précisée' in prompt(), 'commune retirée')
    # Chaque message
    p.fill('#question', 'Un agent conteste le refus de renouveler son contrat, que risque la commune ?')
    for i, k in enumerate(PE['Cle'][1:5]):
        t = PE['Texte'][i + 1]; pas('depart'); p.click(f'[data-prompt] >> nth={i}'); ok(p.is_visible('#projet') == ('[COLLER' in t), k + ' : texte à relire demandé'); x = prompt(); ok(PE['Prompt'][i + 1] in T() and x.startswith(t[:40]) and not re.search(r'\{\w+\}', x) and 'Un agent conteste le refus' in x and 3000 < len(x) < 9000, f'{k} : {len(x)}')
        if '[COLLER' in t: pas('copier'); ok('n’est pas collé' in T(), 'texte à relire absent : c’est dit'); pas('decrire'); p.fill('#projet', 'Arrêté portant fin de contrat. Article 1.'); x = prompt(); ok('Arrêté portant fin de contrat' in x and '[COLLER' not in x, 'le texte à relire part tout seul'); p.fill('#projet', 'Mme Martin est licenciée.'); p.click('#suivant'); ok('Un nom semble écrit' in faux(), 'un nom dans le texte à relire est refusé'); p.fill('#projet', '')
    # Le contrôle et la réponse : l'analyse est mise à sa place
    A = 'Analyse d’essai : la commune peut répondre. Lien https://www.legifrance.gouv.fr/x. $& $1'; pas('controler'); p.click('#verif'); ok('Coller d’abord l’analyse' in faux(), 'contrôle sans analyse'); pas('decider'); p.click('#repondre'); ok('L’analyse manque' in faux(), 'réponse sans analyse'); pas('controler'); p.fill('#analyse', A); k = len(copies()); p.click('#verif'); p.wait_for_timeout(40); x = copies()[-1]; ok(len(copies()) == k + 1 and A in x and '[COLLER' not in x and x.startswith(PE['Texte'][5][:40]), 'contrôle : l’analyse est dedans, mot pour mot'); p.screenshot(path=S / 'controler.png')
    p.click('main [data-pas=decider]'); ok(p.locator('.niveaux li').count() == 3, 'les trois niveaux'); p.click('#repondre'); p.wait_for_timeout(40); x = copies()[-1]; ok(A in x and '[COLLER' not in x and x.startswith(PE['Texte'][6][:40]), 'courriel : l’analyse est dedans'); p.screenshot(path=S / 'decider.png')
    # Sujet choisi à la main : il reste
    pas('decrire'); p.select_option('#situation', label='Un agent part à la retraite'); p.fill('#question', 'Un agent en arrêt maladie veut partir à la retraite, quelles dates tenir ?'); ok(sujet() == 'Un agent part à la retraite', 'le sujet choisi à la main reste'); pas('depart'); p.click('[data-prompt] >> nth=0'); ok('Fiche « Un agent part à la retraite »' in prompt(), 'fiche du sujet choisi')
    # Une question en cours
    p.select_option('#encours', index=1); q = p.input_value('#question'); com = p.input_value('#commune').split(' (')[0]; x = prompt(); ok(len(q) > 10 and com and q in x and com not in x, 'question reprise du suivi, sans le nom de la commune : ' + q); pas('decider'); ok('Suivi des demandes' in T(), 'la réponse se garde dans le suivi'); p.click('#fini'); ok(net(p.inner_text('h1')).startswith('Préparer la réponse') and p.click('[data-prompt] >> nth=0') is None and p.input_value('#question') == '', 'autre question : tout est effacé')
    # L'essai, du début à la fin
    pas('depart'); p.click('#exemple'); ok('sept mois' in p.input_value('#question') and sujet() == 'Un contrat arrive à sa fin' and 'Essai' in T(), 'essai'); p.click('#suivant'); p.click('#copier'); p.wait_for_timeout(60); ok('une analyse inventée est prête' in T(), 'pas besoin d’IA'); p.click('main [data-pas=controler]'); ok('EXEMPLE INVENTÉ' in p.input_value('#analyse'), 'analyse déjà là'); p.click('main [data-pas=decider]'); p.click('#fini'); ok('Essai.' not in T() and net(p.inner_text('h1')).startswith('Préparer'), 'essai fini')
    ok(not p.evaluate('ACTES.length'), 'rien n’est écrit dans la base'); ok(not p.err and not p.sorties, 'erreurs ou sorties : ' + str(p.err[:3]) + str(p.sorties[:3])); p.context.close()
    # La base répond après le fichier des fiches (cas réel) : rien ne casse, tout se remplit
    for v in ('complexe', 'atelier'):
        p = ouvrir(b, vue=v, lent=700); p.wait_for_selector('[data-prompt]' if v == 'complexe' else '#appel'); v == 'complexe' and p.click('[data-prompt] >> nth=0'); p.fill('#question' if v == 'complexe' else '#appel', 'arret maladie'); ok(not p.err, 'base lente, ' + v + ' : ' + str(p.err[:2])); ok('90\u00a0% du traitement' in p.inner_text('.fiche') if v == 'atelier' else '90 % du traitement' in prompt(), 'fiche remplie : ' + v); p.context.close()
    # Sans les fiches, table vide, base vide, valeurs piégées
    p = ouvrir(b, savoir=False); p.click('[data-prompt] >> nth=0'); p.fill('#question', 'Un contrat de trois ans arrive à sa fin, que faire ?'); ok('Fiche « Un contrat arrive à sa fin »' in prompt(), 'le sujet est reconnu même sans les fiches'); ok(not p.err, 'sans connexion : ' + str(p.err[:3])); p.context.close()
    X = json.loads(json.dumps(D)); X['Prompts_experts'] = {k: [] for k in PE}; p = ouvrir(b, X); ok('Aucun prompt' in p.inner_text('main') and not p.err, 'table vide'); [pas(k) for k in ('decrire', 'copier', 'ia', 'controler', 'decider')]; ok(not p.err and 'Préparer la réponse' in net(p.inner_text('h1')), 'table vide : on reste au départ'); p.context.close(); X = {t: {k: [] for k in c} for t, c in D.items()}; p = ouvrir(b, X); ok(not p.err, 'base vide : ' + str(p.err[:3])); p.context.close()
    X = json.loads(json.dumps(D)); piege = '<img src=x onerror="window.PIEGE=1">'
    for t in X.values():
        for k, L in t.items():
            for i, v in enumerate(L):
                if isinstance(v, str) and k not in ('Code_Insee', 'Etat', 'Famille', 'Cle'): L[i] = piege + v[:60]
    p = ouvrir(b, X); p.click('[data-prompt] >> nth=0'); p.fill('#question', 'maladie et contrat, une question assez longue'); p.fill('#commune', 'a'); pas('copier'); p.click('summary'); p.wait_for_timeout(60); ok(not p.evaluate('window.PIEGE') and not p.query_selector('main img') and not p.err, 'aucune valeur n’est exécutée'); p.context.close()
    X = json.loads(json.dumps(D)); i = X['Prompts_experts']['Cle'].index('analyse'); X['Prompts_experts']['Texte'][i] = 'Texte du centre. {question} {autre} $& {decisions}'; p = ouvrir(b, X); p.click('[data-prompt] >> nth=0'); p.fill('#question', 'Combien coûte $1 et $& pour la commune ?'); x = prompt(); ok(x.startswith('Texte du centre. Combien coûte $1 et $& pour la commune ? {autre} $& '), 'un prompt réécrit par le centre : ' + x[:120]); p.context.close()
    # Le même prompt depuis l'atelier : accueil, noter, répondre
    p = ouvrir(b, vue='atelier'); p.fill('#appel', 'arret maladie'); p.click('[data-expert]'); p.wait_for_timeout(60); x = copies()[-1]; ok('[ÉCRIRE LA QUESTION ICI' in x and 'Un agent est en arrêt maladie' in x and 'copié' in p.inner_text('#mot'), 'depuis la fiche, la question reste à écrire'); p.fill('#appel', 'ladon arret maladie'); p.click('[data-expert]'); p.wait_for_timeout(60); ok('1 392 habitants' in copies()[-1] and 'Ladon' not in copies()[-1], 'avec la taille de la commune')
    p.click('nav [data-page=repondre]'); q = p.inner_text('.demande h2'); p.click('[data-expert]'); p.wait_for_timeout(60); ok(q.replace('\u00a0', ' ') in copies()[-1] and '[ÉCRIRE' not in copies()[-1], 'depuis une question à traiter, elle est déjà dedans : ' + q); ok(not p.err, 'atelier : ' + str(p.err[:3])); p.context.close()
    # Téléphone, tablette, sombre
    for l, s in ((390, False), (820, False), (1280, True)):
        p = ouvrir(b, D, s, l); large = lambda q: ok(p.evaluate('document.documentElement.scrollWidth - innerWidth') <= 0, f'déborde à {l} : {q}'); large('départ'); p.click('#exemple'); large('décrire'); pas('copier'); p.click('summary')
        for q in ('copier', 'ia', 'controler', 'decider'): q == 'copier' or pas(q); p.wait_for_timeout(40); large(q); p.screenshot(path=S / f'{q}-{l}{"-sombre" if s else ""}.png', full_page=True)
        p.context.close()
    # Au clavier
    p = ouvrir(b); p.click('[data-prompt] >> nth=0'); p.focus('#question'); p.keyboard.type('Un agent veut un second emploi, est-ce possible ?'); p.keyboard.press('Tab'); ok(p.evaluate('document.activeElement.id') == 'encours', 'ordre du clavier'); ok(all(p.evaluate("[...document.querySelectorAll('main textarea, main select, main input:not([type=radio])')].map(x => !!(x.labels.length || x.getAttribute('aria-label')))")), 'chaque champ a son nom'); p.context.close(); b.close()
print(f'{n} contrôles, {len(ko)} défaut(s)'); sys.exit(1 if ko else 0)
