"""La page « Offres d'emploi » de la base : chercher, filtrer, comparer, garder une copie. Grist et internet simulés. Usage : python3 grist/tests/test_offres.py [firefox]"""
import csv, io, json, pathlib, re, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parents[1]; NAV = sys.argv[1] if len(sys.argv) > 1 else 'chromium'
COLS = 'id Reference Commune Departement Code_Insee Habitants Longitude Latitude Metier Poste Temps Heures Contrat Ouvert_a Publiee_le Fin_de_publication Lien'.split()
F = json.loads((R.parent / 'src/postes/offres45.json').read_text()); html = (R / 'offres-widget.html').read_text(); faux = (R / 'tests/faux_grist.js').read_text(); n = rate = 0
def ok(c, quoi):
    global n, rate; n += 1
    if not c: rate += 1; print('  RATÉ :', quoi)
def net(t): return re.sub(r'[\s\u00a0\u202f]+', ' ', t).strip()
def vide(): return {'Offres': {c: [] for c in COLS}}
with sync_playwright() as pw:
    b = getattr(pw, NAV).launch(); err = []
    def ouvre(fichier=F, base=None, l=1270, h=900, sombre=False, refus=False):
        c = b.new_context(viewport=dict(width=l, height=h), locale='fr-FR', timezone_id='Europe/Paris', accept_downloads=True); p = c.new_page(); p.on('pageerror', lambda e: err.append(str(e)))
        f = faux.replace('__DONNEES__', json.dumps(vide() if base is None else base))
        if refus: f += "\n;grist.docApi.applyUserActions = async () => { throw new Error('Blocked by table update access rules'); };"
        def va(r):
            u = r.request.url
            if u.endswith('w.html'): r.fulfill(body=html, content_type='text/html; charset=utf-8')
            elif u.endswith('plugin-api.js'): r.fulfill(body=f, content_type='text/javascript; charset=utf-8')
            elif u.endswith('offres.json') and fichier: r.fulfill(body=json.dumps(fichier), content_type='application/json; charset=utf-8', headers={'access-control-allow-origin': '*'})
            else: r.abort()
        p.route('**/*', va); p.clock.install(time='2026-12-26T10:00:00+01:00'); p.goto('http://grist.test/w.html'); p.wait_for_function("!document.querySelector('h1').textContent.includes('chargent')"); sombre and p.evaluate("document.documentElement.dataset.gristAppearance = 'dark'"); return p
    def titre(p): return net(p.inner_text('h1'))
    def compte(p): return int(re.sub(r'\D', '', titre(p).split(' offre')[0]) or 0) if 'Aucune' not in titre(p) else 0
    O, C, fam = F['offres'], F['communes'], F['familles']; dep = F['dep']; ici = sum(C[o[0]][2] == dep for o in O); import math
    def km(a, b): k = math.cos((a[4] + b[4]) / 360 * math.pi) * 111.2; return math.hypot((a[3] - b[3]) * k, (a[4] - b[4]) * 111.2)
    # 1. la vue d'ouverture : même type de poste, à temps non complet ; tout est recalculé à part
    p = ouvre(); nombre = lambda: int(re.search(r'\d+', titre(p))[0]) if 'Aucune' not in titre(p) else 0
    def besoin(i, rayon, ou=None):
        K = {o[0] for o in O if o[1] == i and o[2] and (ou is None or ou(C[o[0]][2]))}; P = {(a, b) for a in K for b in K if a < b and km(C[a], C[b]) <= rayon}; return K, P, {x for y in P for x in y}
    ok(p.get_attribute('[data-vue=reunir]', 'aria-pressed') == 'true' and net(p.inner_text('#familles [aria-pressed=true]')).startswith('Secrétariat de mairie'), 'vue d’ouverture')
    for i, f in enumerate(fam):
        K, P, X = besoin(i, 15); b_ = p.locator(f'#familles button >> nth={i}'); lu = int(re.search(r'(\d+)$', net(b_.inner_text()))[1])
        if f == 'Autres métiers': ok(lu == 0 and b_.is_disabled(), 'autres métiers jamais rapprochés'); continue
        ok(lu == len(X), f'{f} : {lu} communes, attendu {len(X)}')
        if not X: ok(b_.is_disabled(), f + ' éteint'); continue
        if b_.get_attribute('aria-pressed') != 'true': b_.click()
        ok(nombre() == len(X) and p.locator('#p-liens line').count() == len(P) and p.locator('#p-pts circle').count() == len(K) and p.locator('#p-pts .seule').count() == len(K) - len(X), f'{f} : carte, {titre(p)}')
    p.click('#familles button >> nth=0'); p.select_option('#rayon', '30'); K, P, X = besoin(0, 30); ok(nombre() == len(X) and p.locator('#p-liens line').count() == len(P), 'à 30 km'); p.select_option('#rayon', '10'); K, P, X = besoin(0, 10); ok(nombre() == len(X) and p.locator('#p-liens line').count() == len(P), 'à 10 km'); p.select_option('#rayon', '15')
    p.select_option('#ou', 'Loiret'); K, P, X = besoin(0, 15, lambda d: d == dep); ok(nombre() == len(X) and p.locator('#p-liens .v').count() == 0, 'Loiret seulement'); p.select_option('#ou', '')
    p.click('#familles button >> nth=0'); ok(p.locator('#familles [aria-pressed=true]').count() == 0 and p.locator('#p-liens line').count() > 300 and p.locator('#p-liens .calme').count() == p.locator('#p-liens line').count(), 'tous les types à la fois ' + str(p.locator('#p-liens line').count())); p.click('#familles button >> nth=0')
    # une commune : ses voisines, dans la fiche et sur la carte
    J = next(i for i, c in enumerate(C) if c[1] == 'Juranville'); K, P, X = besoin(0, 15); V = sorted((km(C[J], C[k]), C[k][1]) for k in K if k != J and km(C[J], C[k]) <= 15)
    p.fill('#autour', 'Juranville'); p.wait_for_timeout(600); ok(titre(p) == f'Autour de Juranville, {len(V)} communes avec ce besoin', titre(p)); lus = [net(x) for x in p.locator('#com [data-c]').all_inner_texts()]; ok(lus == [v[1] for v in V][:6], f'voisines {lus}'); ok(p.locator('#p-liens .fort').count() == len(V), 'traits de la commune'); ok('23 oct.' in net(p.inner_text('#com li >> nth=0')) and all(re.search(r'à \d+ km, \d+', net(x)) for x in p.locator('#com li:has([data-c])').all_inner_texts()), 'annonce la plus récente et dates')
    p.click('#com [data-c] >> nth=0'); p.wait_for_timeout(600); ok(V[0][1] in titre(p) and p.input_value('#autour').startswith(V[0][1]), 'aller chez la voisine'); p.click('#recul'); p.wait_for_timeout(600); ok(not p.is_visible('#com') and nombre() == len(X), 'revoir la carte')
    p.locator('#plan').scroll_into_view_if_needed(); q = p.evaluate("(() => { const c = [...document.querySelectorAll('#p-pts circle')].at(-1).getBoundingClientRect(); return [c.x + c.width / 2, c.y + c.height / 2]; })()"); p.mouse.move(*q); ok(p.is_visible('#bulle') and 'avec le même besoin' in net(p.inner_text('#bulle')) or 'aucune voisine' in net(p.inner_text('#bulle')), 'bulle'); p.mouse.click(*q); p.wait_for_timeout(600); ok(p.is_visible('#com') and titre(p).startswith('Autour de'), 'clic sur la carte'); p.click('#tout'); ok(nombre() == len(X), 'retour')
    # 2. toutes les offres
    p.click('[data-vue=tout]')
    ok(titre(p) == f"{len(O):,}".replace(',', ' ') + ' offres, dont ' + str(len(O) - ici) + ' dans les départements voisins', 'titre ' + titre(p)); ok('Loiret et jusqu’à 20 km' in net(p.inner_text('#sous')) and '20 novembre 2026' in net(p.inner_text('#periode')), 'période'); ok(p.locator('#p-liens line').count() == 0 and p.locator('#p-pts circle').count() == len({o[0] for o in O}), 'carte de toutes les offres'); ok(p.locator('tbody tr').count() == 60, '60 lignes')
    p.click('#suite'); ok(p.locator('tbody tr').count() == 120, 'la suite')
    # chaque métier, chaque département, chaque case : les comptes recalculés à part
    for i, f in enumerate(fam):
        p.click(f'#familles button >> nth={i}'); ok(compte(p) == sum(o[1] == i for o in O), 'métier ' + f); p.click(f'#familles button >> nth={i}')
    for d, nom in F['deps'].items():
        v = sum(C[o[0]][2] == d for o in O)
        if v: p.select_option('#ou', nom); ok(compte(p) == v, 'département ' + nom)
    p.select_option('#ou', '*'); ok(compte(p) == len(O) - ici, 'voisins'); p.select_option('#ou', ''); p.check('#tnc'); ok(compte(p) == sum(o[2] for o in O), 'non complet')
    p.check('#vives'); ok(compte(p) == sum(o[2] and o[4] >= 359 for o in O), 'encore ouvertes'); p.click('#tout'); ok(compte(p) == len(O) and not p.is_checked('#tnc') and not p.is_checked('#vives'), 'tout afficher')
    ok(p.evaluate("document.activeElement.id") == 'mots', 'retour dans la recherche')
    # la recherche : accents, début de mot, Saint, plusieurs mots
    p.fill('#mots', 'secrétaire'); a = compte(p); p.fill('#mots', 'SECRETAIRE'); ok(a == compte(p) > 100, 'accents'); p.fill('#mots', 'cantine'); ok(compte(p) >= 100, 'cantine'); p.fill('#mots', 'zzz'); ok(titre(p) == 'Aucune offre avec ces choix' and not p.is_visible('table') and p.is_disabled('#csv'), 'rien'); p.fill('#mots', '')
    # autour d'une commune, même sans offre chez elle
    muettes = [c for i, c in enumerate(C) if c[2] == dep and not any(o[0] == i for o in O)]; ok(len(muettes) > 20 and len([c for c in C if c[2] == dep]) == 325, 'les 325 communes sont là')
    for q in ([c for c in C if c[1] == 'Ladon'][0], muettes[3], [c for c in C if c[1] == 'Orléans'][0]):
        for r in ('10', '30'):
            p.fill('#autour', q[1]); p.select_option('#rayon', r); ok(compte(p) == sum(km(q, C[o[0]]) <= int(r) for o in O), f'autour de {q[1]} à {r} km : {compte(p)}'); ok(p.input_value('#tri') == 'distance', 'tri par distance')
            D = [int(x) for x in re.findall(r'à (\d+) km', net(p.inner_text('tbody')))]; ok(D == sorted(D) and (not D or D[-1] <= int(r)), 'distances rangées')
    p.fill('#autour', ''); ok(compte(p) == len(O) and p.input_value('#tri') == 'recent' and not p.is_visible('#dist'), 'plus de commune')
    # les voisines qui cherchent le même métier
    p.select_option('#tri', 'voisines'); t = net(p.inner_text('tbody tr >> nth=0')); v = int(re.search(r'(\d+) voisines', t)[1]); com = p.locator('tbody th').first.evaluate('e => e.firstChild.textContent'); p.click('tbody tr >> nth=0 >> [data-v]'); m = titre(p); ok(m == f'Autour de {com}, {v} communes avec ce besoin', 'voisines : ' + m + ' / ' + str(v)); p.locator('#suite').is_visible() and p.click('#suite'); lignes = p.locator('tbody tr').count(); ok( p.input_value('#autour').startswith(com) and p.get_attribute('[data-vue=reunir]', 'aria-pressed') == 'true' and p.locator('#familles [aria-pressed=true]').count() == 1, 'les choix se voient')
    # la liste téléchargée
    with p.expect_download() as d: p.click('#csv')
    brut = pathlib.Path(d.value.path()).read_bytes().decode('utf-8'); L = list(csv.reader(io.StringIO(brut.lstrip('\ufeff')), delimiter=';')); ok(brut[0] == '\ufeff' and len(L) - 1 == lignes and all(com in l[11] or l[0] == com for l in L[1:]) and all(len(l) == 14 for l in L), 'liste téléchargée ' + str((len(L) - 1, lignes, L[:3], com))); ok(d.value.suggested_filename == 'Offres-emploi-communes-loiret.csv', 'nom du fichier')
    # l'adresse d'une offre : seulement si elle est encore ouverte
    p.click('[data-vue=tout]'); p.click('#tout'); ok(p.locator('[data-l]').count() == p.locator('.et.v').count() > 0, 'adresse des offres ouvertes')
    p.evaluate("Object.defineProperty(navigator, 'clipboard', { value: { writeText: async t => { window.copie = t; } } }) && 1"); p.locator('[data-l]').first.click(); p.wait_for_function("document.querySelector('#mot').textContent"); ok(re.fullmatch(r'https://choisirleservicepublic\.gouv\.fr/offre-emploi/O\d{15}/', p.evaluate('window.copie') or ''), 'adresse copiée')
    p.click('#voir-carte'); ok('/rh-en-commune/centre/#/centre/recrutements' in p.get_attribute('#carte iframe', 'src'), 'la carte'); p.keyboard.press('Escape'); ok(not p.is_visible('#carte'), 'Échap ferme')
    # garder une copie, puis relire la base sans internet
    ok('encore vide' in p.inner_text('#garder'), 'tableau vide'); p.click('#copie'); p.wait_for_function("document.querySelector('#mot').textContent.includes('copiées')"); ok('contient ces' in p.inner_text('#garder') and p.locator('#copie').count() == 0, 'copie faite')
    B = p.evaluate("grist.docApi.fetchTable('Offres')"); ok(len(B['id']) == len(O) and all(len(B[c]) == len(O) for c in COLS) and all(isinstance(x, (int, float)) for x in B['Publiee_le']), 'lignes écrites'); ok({B['Temps'][i] for i in range(len(O))} == {'Temps non complet', 'Temps complet'}, 'valeurs')
    q = ouvre(None, {'Offres': B}); ok(q.locator('#p-liens line').count() == len(besoin(0, 15)[1]) and q.locator('#p-pts circle').count() == len(besoin(0, 15)[0]), 'carte sans internet'); q.click('[data-vue=tout]'); ok(titre(q) == f"{len(O):,}".replace(',', ' ') + f' offres, dont {len(O) - ici} dans les départements voisins', 'sans internet : ' + titre(q)); ok('injoignable' in q.inner_text('#garder'), 'le dit'); q.context.close()
    vieux = {k: v[:5] for k, v in B.items()}; vieux['Publiee_le'] = [x - 86400 * 90 for x in vieux['Publiee_le']]; q = ouvre(F, {'Offres': vieux}); ok('plus récent' in q.inner_text('#garder'), 'relevé ancien'); q.click('#copie'); q.wait_for_function("document.querySelector('#mot').textContent.includes('copiées')"); ok(len(q.evaluate("grist.docApi.fetchTable('Offres')")['id']) == len(O), 'remplacé, pas ajouté'); q.context.close()
    q = ouvre(F, refus=True); q.click('#copie'); q.wait_for_function("document.querySelector('#mot').textContent"); ok('peut lire la base, pas la modifier' in q.inner_text('#mot') and q.is_enabled('#copie'), 'compte qui lit seulement'); q.context.close()
    q = ouvre(None); ok('pas pu être lues' in titre(q) and not q.is_visible('main'), 'rien à lire'); q.context.close()
    q = ouvre(F, {}); q.click('[data-vue=tout]'); ok('manque dans cette base' in q.inner_text('#garder') and compte(q) == len(O), 'table absente'); q.context.close()
    # valeurs piégées
    G = json.loads(json.dumps(F)); x = '"><img src=x onerror=window.pris=1>'; G['communes'][0][1] = x; G['offres'][0][0] = 0; G['offres'][0][7] = '=1+1' + x; G['offres'][0][9] = 'javascript:alert(1)'; G['offres'][0][4] = 900; q = ouvre(G); q.click('[data-vue=tout]'); q.fill('#autour', x + ' (Loiret)'); q.fill('#autour', x); q.wait_for_timeout(500); q.fill('#autour', ''); q.fill('#mots', 'onerror'); q.wait_for_timeout(150); ok(q.evaluate('window.pris') is None and q.locator('tbody img').count() == 0 and q.locator('tbody tr').count() >= 1 and 'javascript' not in q.content(), 'valeurs piégées')
    with q.expect_download() as d: q.click('#csv')
    ok("\"'=1+1" in pathlib.Path(d.value.path()).read_text('utf-8'), 'formule neutralisée'); q.context.close()
    # écrans, clavier, sombre
    for l, h in ((1270, 900), (1024, 700), (820, 1100), (390, 800), (320, 640)):
        for s in (False, True):
            q = ouvre(l=l, h=h, sombre=s); ok(q.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'déborde à {l}')
            if l in (390, 1270): q.screenshot(path=f"/tmp/menu/offres-{l}-{'n' if s else 'c'}.png")
            petits = q.evaluate("[...document.querySelectorAll('body *')].filter(e => e.offsetWidth && [...e.childNodes].some(c => c.nodeType === 3 && c.data.trim()) && parseFloat(getComputedStyle(e).fontSize) < 14).length"); ok(petits == 0, f'texte trop petit à {l}'); 
            C_ = q.evaluate("""() => { const lum = c => { const v = c.map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }, lit = s => (s.match(/[\\d.]+/g) || []).map(Number), T = [];
              for (const e of document.querySelectorAll('main *')) { if (!e.offsetWidth || e.disabled || e.closest(':disabled') || ![...e.childNodes].some(c => c.nodeType === 3 && c.data.trim())) continue; let f = null; for (let x = e; x; x = x.parentElement) { const c = lit(getComputedStyle(x).backgroundColor); if (c.length === 3 || c[3] > .9) { f = c; break; } } if (!f) continue; const a = lum(lit(getComputedStyle(e).color)), z = lum(f), r = (Math.max(a, z) + .05) / (Math.min(a, z) + .05); if (r < 4.5) T.push(e.textContent.trim().slice(0, 30) + ' ' + r.toFixed(2)); } return [...new Set(T)].slice(0, 5); }"""); ok(not C_, f'contraste {"sombre" if s else "clair"} {C_}'); q.context.close()
    sans = p.evaluate("[...document.querySelectorAll('input,select,button,iframe')].filter(e => !(e.labels && e.labels.length) && !e.textContent.trim() && !e.getAttribute('aria-label') && !e.title).map(e => e.id)"); ok(not sans, 'champs sans nom ' + str(sans))
    txt = p.inner_text('body'); ok('—' not in txt and not re.search(r"[a-zà-ü]'[a-zà-ü]", txt, re.I), 'typographie : ' + str(re.findall(r".{12}[a-zà-ü]'[a-zà-ü].{8}", txt, re.I)[:3])); ok(not err, 'erreurs ' + str(err[:3])); b.close()
print(f'{NAV} : {n} contrôles, {rate} raté(s)'); sys.exit(rate > 0)
