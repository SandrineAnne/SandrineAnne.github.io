"""Ce que partagent les essais : le faux Grist, ses données inventées, la structure de la base (tables, colonnes, colonnes affichées)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent; W = R.parent
def meta():
    """Les tables internes de Grist que les écrans lisent pour trouver les colonnes ajoutées par le centre."""
    S = json.loads((W / 'schema.json').read_text(encoding='utf-8')); A = dict(id=[], tableId=[]); C = {k: [] for k in ('id', 'colId', 'parentId', 'label', 'type', 'isFormula', 'formula', 'description', 'widgetOptions', 'visibleCol')}; n = 0; ref = {}
    for i, t in enumerate(S, 1):
        A['id'].append(i); A['tableId'].append(t['tableId'])
        for c in t['cols']:
            n += 1; ref[t['tableId'], c['colId']] = n
            for k, v in dict(id=n, colId=c['colId'], parentId=i, label=c['label'], type=c['type'], isFormula=c['isFormula'], formula=c['formula'], description=c.get('description', ''), widgetOptions=c['widgetOptions'], visibleCol=c['visible'] or 0).items(): C[k].append(v)
    for i, v in enumerate(C['visibleCol']):
        if v: C['visibleCol'][i] = ref.get((C['type'][i].split(':')[1], v), 0)
    return {'_grist_Tables': A, '_grist_Tables_column': C}
def donnees(): D = json.loads((R / 'donnees_exemple.json').read_text(encoding='utf-8')); D.update(meta()); return D
def servir(p, page, D):
    """Ouvre une page de la base dans un navigateur, reliée au faux Grist. Aucune autre adresse ne répond."""
    faux = (R / 'faux_grist.js').read_text(encoding='utf-8').replace('__DONNEES__', json.dumps(D, ensure_ascii=False)); h = (W / (page + '-widget.html')).read_text(encoding='utf-8'); p.dehors = []
    def repond(r):
        u = r.request.url
        if u.endswith('w.html'): r.fulfill(body=h, content_type='text/html; charset=utf-8')
        elif u.endswith('plugin-api.js'): r.fulfill(body=faux, content_type='text/javascript; charset=utf-8')
        else: p.dehors.append(u); r.abort()
    p.route('**/*', repond); p.clock.install(time='2026-12-26T10:00:00+01:00'); p.goto('http://localhost/w.html'); p.wait_for_timeout(450)
