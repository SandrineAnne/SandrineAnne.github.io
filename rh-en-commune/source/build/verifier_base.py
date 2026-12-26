#!/usr/bin/env python3
"""La vérification complète d'une base téléchargée, en une commande. Ne modifie rien.

    python3 build/verifier_base.py base.grist

Compare la base à ce que dit le dépôt : fichier sain, liens, menu, un seul écran par page, code des écrans identique,
droits, contrôles, textes qui citent une page, tables sans écran, colonnes attendues par les écrans.
"""
import hashlib, json, re, sqlite3, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; G = R / 'grist'; f = sys.argv[1]; c = sqlite3.connect(f'file:{f}?mode=ro', uri=True); c.row_factory = sqlite3.Row; ko = []; n = 0
def ok(v, m, d=''):
    global n; n += 1; print(('  ✓ ' if v else '  ✗ ') + m + (f' : {d}' if d and not v else ''));
    if not v: ko.append(m)
q = lambda s, *a: [dict(x) for x in c.execute(s, a)]; mots = lambda s: re.sub(r'^\W+', '', s)
print('Le fichier et les liens'); ok(q('PRAGMA integrity_check')[0]['integrity_check'] == 'ok', 'le fichier est sain'); r = subprocess.run([sys.executable, str(R / 'build/verifier_liens.py'), f], capture_output=True, text=True); ok(r.returncode == 0, 'tous les liens entre tables tiennent', r.stdout[-600:])
print('Le menu'); M = json.loads((G / 'menu.json').read_text(encoding='utf-8'))['pages']; P = q('SELECT p.indentation i, v.id, v.name, v.layoutSpec FROM _grist_Pages p JOIN _grist_Views v ON v.id = p.viewRef ORDER BY p.pagePos'); ok([(p['name'], p['i']) for p in P] == [(m['nom'], m.get('dans', 0)) for m in M], 'mêmes pages, même ordre, mêmes familles', [p['name'] for p in P]); ok(all(re.match(r'\W', p['name']) for p in P), 'chaque page a une icône, jamais une lettre')
print('Les écrans'); S = q("SELECT id, parentId, parentKey, title, options FROM _grist_Views_section WHERE parentId > 0"); ok(len(S) == len(P) and all(s['parentKey'] == 'creator' for s in S), 'une page, un écran, aucun tableau', len(S))
for m, p in zip(M, P):
    s = [x for x in S if x['parentId'] == p['id']]; o = json.loads(s[0]['options']) if s else {}; h = (G / (m['ecran'] + '-widget.html')).read_text(encoding='utf-8')
    if not s or o.get('html') != h: ok(False, f"« {mots(p['name'])} » : le code n'est pas celui du dépôt")
    if json.loads(o.get('customView') or '{}').get('access') != 'full': ok(False, f"« {mots(p['name'])} » : accès")
    if json.loads(p['layoutSpec'] or '{}') != {'children': [{'leaf': s[0]['id']}]}: ok(False, f"« {mots(p['name'])} » : ne prend pas toute la page")
ok(not ko or not any('«' in k for k in ko), 'code identique au dépôt, accès complet, pleine page')
print('Les tables'); T = [t['tableId'] for t in q("SELECT tableId FROM _grist_Tables WHERE tableId NOT LIKE 'GristDoc%' AND summarySourceTable = 0")]; code = ''.join((G / (m['ecran'] + '-widget.html')).read_text(encoding='utf-8') for m in M); sans = [t for t in T if not re.search(r'\b' + t + r'\b', code)]; ok(not sans, 'chaque table sert à au moins un écran', sans); D = json.loads((G / 'schema.json').read_text(encoding='utf-8')); C = {(t['tableId'], x['colId']) for t in D for x in t['cols']}; A = {(x['t'], x['k']) for x in q('SELECT t.tableId t, k.colId k FROM _grist_Tables_column k JOIN _grist_Tables t ON t.id = k.parentId')}; ok(not C - A, 'aucune colonne attendue ne manque', sorted(C - A)[:5])
print('Les droits'); V = json.loads((G / 'verrous.json').read_text(encoding='utf-8')); a = {(x['t'], x['k'], x['f'], x['d'], x['m']) for x in q("SELECT r.tableId t, r.colIds k, l.aclFormula f, l.permissionsText d, l.memo m FROM _grist_ACLRules l JOIN _grist_ACLResources r ON r.id = l.resource WHERE l.aclFormula != ''")}; b = {(v['table'], v['colonnes'], v['si'], v['droits'], v['message']) for v in V}; ok(a == b, f'les {len(b)} verrous sont en place', sorted(a ^ b)[:3])
print('Les textes'); noms = {mots(p['name']).lower().replace('’', "'") for p in P} | {'données source'}; X = [(t, x['id'], x['v'] or '') for t, k in (('Controles', 'Que_faire'), ('Entretien', 'Comment'), ('GristDocTour', 'Body')) for x in q(f'SELECT id, "{k}" v FROM "{t}"')]; faux = [(t, i, y) for t, i, v in X for y in re.findall(r'[Pp]ages? «\s?([^»]+?)\s?»', v) if y.lower().replace('’', "'") not in noms]; ok(not faux, 'chaque page citée existe', faux); ok(not [x for x in X if 'tableau' in x[2].lower() or 'compléter la ligne' in x[2]], 'plus aucun texte ne parle d’un tableau', [x for x in X if 'tableau' in x[2].lower()][:3])
print('La santé'); K = q('SELECT Cle, Etat, Nombre, Defaut FROM Controles'); mal = [k['Defaut'] for k in K if k['Etat'] == 'À corriger']; ok(len(K) == 32 and not mal, f'{len(K)} contrôles, rien à corriger', mal); ok(len({k['Cle'] for k in K}) == len(K), 'chaque contrôle a sa clé')
print(f'\n{n} vérifications, {len(ko)} écart(s)'); sys.exit(1 if ko else 0)
