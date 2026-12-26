"""Pose les écrans et range le menu d'une copie de la base dans un vrai Grist, sur cette machine, d'après menu.json. Sert à tout essayer avant de toucher à la base en service.
Usage : python3 grist/poser_ecrans.py http://localhost:8484 <document> <session.json>"""
import json, pathlib, re, sys
from playwright.sync_api import sync_playwright
W = pathlib.Path(__file__).resolve().parent; site, doc, etat = sys.argv[1:4]; assert 'localhost' in site, 'seulement sur une copie, sur cette machine'; M = json.loads((W / 'menu.json').read_text(encoding='utf-8'))['pages']; mots = lambda s: re.sub(r'^\W+', '', s).lower()
with sync_playwright() as pw:
    c = pw.request.new_context(storage_state=etat, extra_http_headers={'X-Requested-With': 'XMLHttpRequest', 'Content-Type': 'application/json'}); U = f'{site}/api/docs/{doc}/'
    def lire(t): r = c.get(U + f'tables/{t}/records'); assert r.ok, r.text(); return {x['id']: x['fields'] for x in r.json()['records']}
    def faire(*a): r = c.post(U + 'apply', data=json.dumps(list(a))); assert r.ok, r.text()[:300]; return r.json()['retValues']
    V, S, P = lire('_grist_Views'), lire('_grist_Views_section'), lire('_grist_Pages')
    for k, m in enumerate(M):
        v = next(i for i, x in V.items() if mots(x['name']) == mots(m['nom'])); L = {i: x for i, x in S.items() if x['parentId'] == v}; e = next(i for i, x in L.items() if x['parentKey'] == 'creator'); o = json.loads(L[e]['options'] or '{}'); o['html'] = (W / (m['ecran'] + '-widget.html')).read_text(encoding='utf-8'); o.pop('access', None); o['customView'] = json.dumps({**json.loads(o.get('customView') or '{}'), 'access': 'full'})
        faire(['UpdateRecord', '_grist_Views_section', e, {'options': json.dumps(o, ensure_ascii=False), 'title': re.search('<title>([^<]*)', o['html'])[1]}], *[['RemoveViewSection', i] for i in L if i != e], ['UpdateRecord', '_grist_Views', v, {'name': m['nom'], 'layoutSpec': json.dumps({'children': [{'leaf': e}]})}])
        p = next(i for i, x in P.items() if x['viewRef'] == v); faire(['UpdateRecord', '_grist_Pages', p, {'indentation': m.get('dans', 0), 'pagePos': 1000 + k, 'options': json.dumps({'collapsed': True}) if m.get('replie') else ''}])
    print(len(M), 'pages posées ;', sum(1 for x in lire('_grist_Views_section').values() if x['parentId']), 'widgets')
