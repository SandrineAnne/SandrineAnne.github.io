"""Déroule la fiche « Mettre à jour les deux outils », geste après geste : réponse d'une IA collée et signée dans la base, classeur, page du centre, fichier des mairies.
Le Grist est simulé, le reste est réel. Usage : python3 grist/tests/test_chaine.py [dossier des captures]"""
import json, pathlib, subprocess, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent; W = R.parent; P = W.parent; S = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/chaine'); S.mkdir(exist_ok=True, parents=True); D = json.loads((R / 'donnees_exemple.json').read_text(encoding='utf-8')); n = 0; ko = []
C = D['Consignes_IA']; N = len(C['id']); C['Derniere_fois'] = [None] * N; C['Prochaine_fois'] = [None] * N; C['Etat'] = ['Première fois' if t else 'À la demande' for t in C['Tous_les']]
def ok(v, m):
    global n; n += 1
    if not v: ko.append(m); print('  ✗', m)
def widget(b, nom, donnees):
    c = b.new_context(viewport=dict(width=1180, height=860), locale='fr-FR', timezone_id='Europe/Paris', accept_downloads=True); p = c.new_page(); p.err = []; p.on('pageerror', lambda e: p.err.append(str(e))); c.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://localhost')
    faux = (R / 'faux_grist.js').read_text(encoding='utf-8').replace('__DONNEES__', json.dumps(donnees, ensure_ascii=False)); html = (W / f'{nom}-widget.html').read_text(encoding='utf-8')
    c.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8') if r.request.url == 'http://localhost/w.html' else r.fulfill(body=faux, content_type='text/javascript; charset=utf-8') if r.request.url.endswith('/grist-plugin-api.js') else r.fulfill(body=(W / 'messages.json').read_text(encoding='utf-8'), content_type='application/json; charset=utf-8', headers={'access-control-allow-origin': '*'}) if r.request.url.endswith('/messages.json') else r.abort())
    p.add_init_script('window.open = () => null'); p.clock.install(time='2027-01-25T10:00:00+01:00'); p.goto('http://localhost/w.html'); p.wait_for_selector('h1:not(:empty)'); return p
TITRES = json.loads(subprocess.run(['node', '-e', "require('./src/coeur/situations2.js');require('./src/coeur/situations3.js');console.log(JSON.stringify(require('./src/coeur/maj.js').TITRES))"], cwd=P, capture_output=True, text=True).stdout)
L = {'Date d’effet': '01/03/2027', 'Ce qui change': 'Exemple inventé : une règle nouvelle', 'En bref': 'Avant, un délai de deux jours. Après, un délai de trois jours.', 'Ce que la mairie doit faire': 'Prévenir les agents', 'Situation concernée': 'Un agent est en arrêt maladie', 'Lien': 'https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000099999999', 'État': 'Valable', 'Remplace': 'Aucune'}
T = TITRES['change']; reponse = 'Voici ce que j’ai trouvé.\n\n| ' + ' | '.join(T) + ' |\n|' + '---|' * len(T) + '\n| ' + ' | '.join(L.get(t, '') for t in T) + ' |'
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = widget(b, 'veille', D); clic = lambda t: p.click(f'button:has-text("{t}") >> visible=true')
    # La base Grist. 1. Copier la consigne
    p.select_option('#qui', index=1); p.click('[data-c=veille]'); clic('Copier le message'); p.wait_for_timeout(80); ok('Légifrance' in p.evaluate('navigator.clipboard.readText()'), 'consigne copiée'); p.screenshot(path=S / '1-copier.png')
    # 3. Coller, comparer, enregistrer
    p.click('nav [data-page=coller]'); p.fill('#colle', reponse); clic('Comparer avec la base'); p.wait_for_selector('.prop'); clic('Copier la vérification'); p.wait_for_timeout(80); v = p.evaluate('navigator.clipboard.readText()'); ok('Pars de l’idée que chaque ligne contient une erreur' in v and 'Exemple inventé : une règle nouvelle' in v, 'vérification copiée, la réponse est dedans'); p.check('#contre'); p.screenshot(path=S / '3-coller.png', full_page=True); [p.locator('[data-rp]').nth(i).select_option('0') for i in range(p.locator('[data-rp]').count())]; ok(p.inner_text('#ajouter').startswith('Enregistrer'), 'bouton : ' + p.inner_text('#ajouter')); p.click('#ajouter'); p.wait_for_timeout(200)
    # 4. Lire et signer
    ok('attend une signature' in p.inner_text('h1').replace('\u00a0', ' '), 'une ligne attend : ' + p.inner_text('h1')); p.click('[data-ouvre]'); p.wait_for_timeout(80); ok('Adresse copiée' in p.inner_text('#mot'), 'adresse du texte copiée'); p.screenshot(path=S / '4-signer.png'); p.click('[data-signe]'); p.wait_for_timeout(200); ok('Rien n’attend' in p.inner_text('h1').replace('\u00a0', ' '), 'signée : ' + p.inner_text('h1')); etat = p.evaluate('T'); ok(not p.err, 'erreurs : ' + str(p.err[:2]))
    # L'outil des communes. 5. Fabriquer le classeur
    for t, c in D.items():
        if t not in etat: etat[t] = c
    p = widget(b, 'envoyer', etat); p.select_option('#qui', index=1); f = None
    with p.expect_download() as d: p.click('#fabriquer'); p.wait_for_timeout(300); (p.click('#fabriquer') if 'seconde fois' in p.inner_text('#faux') else None)
    d.value.save_as(S / 'classeur.xlsx'); p.wait_for_timeout(300); ok('journal' in p.inner_text('#mot') and d.value.suggested_filename.endswith('.xlsx'), 'classeur : ' + d.value.suggested_filename + ', ' + p.inner_text('#mot')); p.screenshot(path=S / '5-classeur.png')
    # 6. Le charger dans la page du centre
    c = b.new_context(viewport=dict(width=1280, height=900), locale='fr-FR', timezone_id='Europe/Paris', accept_downloads=True); g = c.new_page(); g.clock.install(time='2027-01-25T11:00:00+01:00'); g.goto((P / 'dist/RH-en-commune-page-du-centre-de-gestion.html').as_uri() + '#/centre/a-jour'); g.wait_for_selector('.gestes')
    with g.expect_file_chooser() as fc: g.click('text=Charger le classeur corrigé')
    fc.value.set_files(S / 'classeur.xlsx'); g.wait_for_selector('.apercu'); t = g.inner_text('.apercu').replace('\u00a0', ' '); ok('Exemple inventé : une règle nouvelle' in t, 'la règle signée est dans les différences'); print('   ', t[:130].replace('\n', ' | ')); g.screenshot(path=S / '6-charger.png'); g.click('[data-a=accepter-maj]')
    # 7. Contrôler, fabriquer
    g.wait_for_selector('.garde'); t = g.inner_text('.garde').replace('\u00a0', ' '); print('   ', t[:400].replace('\n', ' | ')); ok('Ne pas publier' not in t, 'le contrôle laisse publier'); g.locator('.garde').scroll_into_view_if_needed(); g.screenshot(path=S / '7-controler.png'); code = g.inner_text('.suite-p strong')
    with g.expect_download() as d: g.click('[data-a=fabriquer][data-v=mairie]')
    d.value.save_as(S / 'RH-en-commune.html'); ok(d.value.suggested_filename == 'RH-en-commune.html', 'nom du fichier : ' + d.value.suggested_filename)
    # 8. En mairie : la règle est là, le code est le même
    m = b.new_context(viewport=dict(width=1280, height=900), locale='fr-FR', timezone_id='Europe/Paris').new_page(); m.clock.install(time='2027-01-26T09:00:00+01:00'); m.goto((S / 'RH-en-commune.html').as_uri() + '#/mairie/45175'); m.wait_for_selector('#q'); ok(code and code in m.inner_text('body'), 'même code en mairie : ' + code); m.goto((S / 'RH-en-commune.html').as_uri() + '#/mairie/45175/nouveautes'); m.wait_for_timeout(400); ok('Exemple inventé : une règle nouvelle' in m.inner_text('body').replace('\u00a0', ' '), 'la mairie lit la règle nouvelle'); m.screenshot(path=S / '8-mairie.png'); b.close()
print(f'{n} contrôles, {len(ko)} défaut(s)'); sys.exit(1 if ko else 0)
