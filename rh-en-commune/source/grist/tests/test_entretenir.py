"""« Entretenir la base » : mettre à jour les écrans en un clic, effacer les exemples. Grist et dépôt simulés. Usage : python3 grist/tests/test_entretenir.py"""
import copy, hashlib, json, re, sys
from playwright.sync_api import sync_playwright
from commun import R, W, donnees
D0 = donnees(); n = 0; ko = []; ICI = (W / 'entretenir-widget.html').read_text(encoding='utf-8'); sha = lambda t: hashlib.sha256(t.encode()).hexdigest(); net = lambda s: s.replace('\u00a0', ' ').strip()
def ok(v, m):
    global n; n += 1
    if not v: ko.append(m); print('  ✗', m)
A, B, C = [f'<!DOCTYPE html><html><head><title>{t}</title></head><body>{x}</body></html>' for t, x in (('Séances', 'ancien'), ('Séances', 'neuf'), ('Services', 'pareil'))]; MODIF = A.replace('ancien', 'changé par le centre')
D0['_grist_Views_section'] = dict(id=[1, 2, 3, 4], parentKey=['creator', 'creator', 'record', 'creator'], options=[json.dumps(dict(html=A, customView='{"access":"full"}', garde=1)), json.dumps(dict(html=C)), '', 'pas du json'])
VER = dict(version='0.11.0', date='2027-01-01', dit=['Le calendrier s’imprime.'], ecrans=[dict(titre='Séances', fichier='dates.html', sha256=sha(B), anciens=[sha(A)]), dict(titre='Services', fichier='services.html', sha256=sha(C), anciens=[])], colonnes={'Equipe': ['Fonction']})
def ouvrir(b, D=D0, ver=VER, fichiers=None, statut=200):
    p = b.new_page(viewport=dict(width=1000, height=900), locale='fr-FR', timezone_id='Europe/Paris', reduced_motion='reduce'); p.err = []; p.on('pageerror', lambda e: p.err.append(str(e))); p.vus = []; faux = (R / 'faux_grist.js').read_text(encoding='utf-8').replace('__DONNEES__', json.dumps(D, ensure_ascii=False)); F = {'dates.html': B, 'services.html': C, **(fichiers or {})}
    def rep(r):
        u = r.request.url
        if u.endswith('w.html'): r.fulfill(body=ICI, content_type='text/html; charset=utf-8')
        elif u.endswith('plugin-api.js'): r.fulfill(body=faux, content_type='text/javascript; charset=utf-8')
        elif 'versions.json' in u: p.vus.append(u); r.fulfill(status=statut, body=ver if isinstance(ver, str) else json.dumps(ver), headers={'access-control-allow-origin': '*'})
        elif u.rsplit('/', 1)[-1] in F: p.vus.append(u); r.fulfill(body=F[u.rsplit('/', 1)[-1]], headers={'access-control-allow-origin': '*', 'content-type': 'text/html; charset=utf-8'})
        else: r.abort()
    p.route('**/*', rep); p.clock.install(time='2026-12-26T10:00:00+01:00'); p.goto('http://localhost/w.html'); p.wait_for_timeout(500); return p
T = lambda p, t: p.evaluate('t => JSON.parse(JSON.stringify(T[t]))', t); dit = lambda p: net(p.inner_text('#ecrans')); cherche = lambda p: (p.click('[data-chercher]'), p.wait_for_timeout(400))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    p = ouvrir(b); ok(not p.vus, 'rien n’est demandé au dépôt sans un clic'); ok('jamais toute seule' in dit(p), 'la page le dit'); cherche(p); t = dit(p); ok(p.vus and p.vus[0].startswith('https://sandrineanne.github.io/rh-en-commune/ecrans/versions.json'), 'adresse d’origine'); ok('Version 0.11.0, du 1er janvier 2027' in t and 'Le calendrier s’imprime' in t and 'Séances' in t and 'Services' not in t, 'ce qui change est dit'); ok('Mettre à jour 1 écran' in t, 'le bouton compte')
    av = T(p, '_grist_Views_section'); p.click('[data-poser]'); p.wait_for_timeout(600); ap = T(p, '_grist_Views_section'); o = json.loads(ap['options'][0]); ok(o['html'] == B and o['customView'] == '{"access":"full"}' and o['garde'] == 1, 'l’écran est remplacé, ses réglages restent'); ok(ap['options'][1:] == av['options'][1:], 'les autres n’ont pas bougé'); ok('À jour' in dit(p) and 'Annuler' in net(p.inner_text('#mot')), 'à jour, et la marche arrière est dite'); ok(p.evaluate("ACTES.every(a => a[1] === '_grist_Views_section')"), 'aucune donnée touchée'); ok(not p.err, str(p.err[:1])); p.close()
    D = copy.deepcopy(D0); D['_grist_Views_section']['options'][0] = json.dumps(dict(html=MODIF)); p = ouvrir(b, D); cherche(p); ok('Modifié ici' in dit(p) and not p.is_checked('[data-e="1"]') and p.is_disabled('[data-poser]'), 'un écran modifié par le centre n’est jamais remplacé sans le cocher'); p.check('[data-e="1"]'); p.click('[data-poser]'); p.wait_for_timeout(500); ok(json.loads(T(p, '_grist_Views_section')['options'][0])['html'] == B, 'coché, il l’est'); p.close()
    p = ouvrir(b, fichiers={'dates.html': B + ' '}); cherche(p); p.click('[data-poser]'); p.wait_for_timeout(500); ok('abîmé' in dit(p) and not p.evaluate('ACTES.length'), 'un fichier qui ne correspond pas à son empreinte est refusé'); p.close()
    p = ouvrir(b, ver={**VER, 'colonnes': {'Equipe': ['Bureau']}}); cherche(p); ok('demande une colonne' in dit(p) and '« Bureau » de « Equipe »' in dit(p) and not p.query_selector('[data-poser]'), 'colonne manquante : rien n’est proposé'); p.close()
    for v, s, m in (('<html>', 200, 'page à la place'), ('{}', 200, 'fichier vide'), (json.dumps({**VER, 'ecrans': [dict(titre='Séances', fichier='../x.html', sha256=sha(B))]}), 200, 'nom de fichier piégé'), ('', 404, 'absent')): p = ouvrir(b, ver=v, statut=s); cherche(p); t = dit(p); ok(('n’est pas une mise à jour' in t or 'Aucune mise à jour trouvée' in t) and not p.err and not p.query_selector('[data-poser]'), m + ' : expliqué ' + t[150:300]); p.close()
    p = ouvrir(b); cherche(p); p.evaluate('REFUS = true'); p.click('[data-poser]'); p.wait_for_timeout(500); ok('seule la personne qui tient la base' in dit(p), 'refus expliqué'); p.evaluate('REFUS = false'); p.click('#ecrans details summary'); p.fill('[data-adresse-maj]', 'http://pas-sur'); p.click('[data-garder]'); ok('commence par https' in dit(p), 'adresse sans https refusée'); p.fill('[data-adresse-maj]', 'https://gitlab.centre.fr/pages/base'); p.click('[data-garder]'); p.wait_for_timeout(100); cherche(p); ok(p.vus[-1].startswith('https://gitlab.centre.fr/pages/base/versions.json'), 'l’adresse du centre sert ' + p.vus[-1]); p.click('[data-origine]'); p.wait_for_timeout(100); cherche(p); ok('sandrineanne' in p.vus[-1], 'retour à l’origine'); p.close()
    X = '"><img src=x onerror="window.PIRATE=1">'; p = ouvrir(b, ver={**VER, 'dit': [X], 'ecrans': [{**VER['ecrans'][0], 'titre': 'Séances'}]}); cherche(p); ok(not p.evaluate('window.PIRATE'), 'code piégé dans les nouveautés'); p.close()
    # la page se redessine quand la base change : la recherche en cours reste
    p = ouvrir(b); cherche(p); p.evaluate("grist.docApi.applyUserActions([['UpdateRecord', 'Entretien', T.Entretien.id[0], { Fait_le: 1798243200 }]])"); p.wait_for_timeout(300); ok('Version 0.11.0' in dit(p), 'la recherche reste affichée quand la base change'); p.close()
    # effacer les exemples
    p = ouvrir(b); C0 = T(p, 'Communes'); ok(p.query_selector('[data-exemples]'), 'le bouton existe tant qu’il reste des exemples')
    if p.query_selector('[data-exemples]'):
        p.click('[data-exemples]'); ok(not p.evaluate('ACTES.length') and 'Cliquer encore' in net(p.inner_text('[data-exemples]')), 'un clic ne supprime rien'); p.click('[data-exemples]'); p.wait_for_timeout(300); d, c, s = T(p, 'Demandes'), T(p, 'Communes'), T(p, 'Situations'); ok(not any(d['Exemple']), 'plus de question inventée'); ok(len(c['id']) == 325 and all(re.fullmatch(r'\d{5}', x) for x in c['Code_Insee']), 'les 325 vraies communes restent'); ok(len(s['id']) == 35 and not any((x or '').startswith('Exemple') for x in s['Precision_du_centre']), 'les 35 fiches restent, sans phrase d’exemple'); ok(not any('Exemple' in (x or '') for x in T(p, 'Rendez_vous')['Quoi'] + T(p, 'Le_mot_du_centre')['Message']), 'plus de rendez-vous ni de message d’exemple'); ok(len(T(p, 'Jurisprudence')['id']) == 52 and len(T(p, 'Seances')['id']) == len(D0['Seances']['id']), 'décisions et séances intactes')
    for l in (320, 390, 800): p.set_viewport_size(dict(width=l, height=800)); p.wait_for_timeout(80); ok(p.evaluate('document.documentElement.scrollWidth - innerWidth') <= 0, f'déborde à {l}')
    b.close()
print(f'Entretenir la base : {n} contrôles, {len(ko)} défaut(s)'); sys.exit(1 if ko else 0)
