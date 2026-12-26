"""Les offres d'emploi, relues chaque nuit : si le ministère a publié un relevé plus récent, la carte des offres est refaite.
Usage : python3 automatique/offres.py <offres.json publié>. Rend 0 si tout va bien (rien de neuf compris), 1 si le relevé est refusé : l'ancien reste en ligne.
Source : « Les offres diffusées sur Choisir le Service Public », data.gouv.fr, licence ouverte."""
import datetime, io, json, os, pathlib, re, sys, tempfile, urllib.request
ICI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ICI)); from lecture_offres import FAM, national, plat, ranger
JEU = os.environ.get('OFFRES_JEU', 'https://www.data.gouv.fr/api/1/datasets/6322e99e12175f7eb26ff465/'); F = pathlib.Path(sys.argv[1])
def ouvrir(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'RH-en-commune'}), timeout=300)
def main():
    P = json.loads(F.read_text(encoding='utf-8')); jusqu = datetime.date.fromisoformat(P['jusqu']); AN = datetime.date.fromisoformat(P.get('depuis', '2026-01-01'))
    R = [(m[1], r['url']) for r in json.load(ouvrir(JEU))['resources'] for m in [re.fullmatch(r'offres-datagouv-(\d{8})\.csv', r['title'])] if m and m[1][:4] == str(AN.year)]
    if not R: print('Aucun relevé pour', AN.year, ': rien à faire.'); return 0
    quand, url = max(R); print('Dernier relevé publié :', quand, '| affiché : offres jusqu’au', jusqu)
    if json.loads(os.environ.get('OFFRES_VU', 'null')) == quand or P.get('releve') == quand: print('Déjà pris. Rien à faire.'); return 0
    deps = list(P['deps']); dep = P['dep']; brutes = json.loads((ICI / 'communes-offres.json').read_text(encoding='utf-8')); COM = {c[0]: dict(c=c[0], n=c[1], d=c[2], lon=c[3], lat=c[4], p=c[5]) for c in P['communes']}
    with ouvrir(url) as r: L = national(io.TextIOWrapper(r, encoding='utf-8-sig', newline=''), deps)
    TOUT, _, compte, dernier = ranger(dep, [d for d in deps if d != dep], brutes, COM, L, AN)
    # Un relevé incomplet ou mal formé ne remplace jamais le précédent.
    refus = [t for v, t in [(dernier < jusqu, f'il s’arrête au {dernier}, avant celui en ligne'), (len(TOUT) < .9 * len(P['offres']), f'{len(TOUT)} offres contre {len(P["offres"])} en ligne'), (any(not L[d] for d in deps), 'un département est vide'), (dernier > datetime.date.today(), 'une date est à venir')] if v]
    if refus: print('REFUSÉ :', ' ; '.join(refus), '. L’ancien relevé reste en ligne.'); return 1
    CB = sorted({o[0] for o in TOUT}, key=lambda k: (COM[k]['d'] != dep, plat(COM[k]['n']))); rb = {k: i for i, k in enumerate(CB)}; CB += sorted((k for k in COM if k not in rb), key=lambda k: plat(COM[k]['n'])); TOUT.sort(key=lambda o: (-o[3], rb[o[0]], o[1]))
    N = dict(P, jusqu=dernier.isoformat(), depuis=AN.isoformat(), releve=quand, communes=[[k, COM[k]['n'], COM[k]['d'], COM[k]['lon'], COM[k]['lat'], COM[k]['p']] for k in CB], offres=[[rb[o[0]], *o[1:]] for o in TOUT])
    F.write_text(json.dumps(N, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print(f'{len(TOUT)} offres, dont {sum(COM[o[0]]["d"] == dep for o in TOUT)} dans le département, jusqu’au {dernier}. Avant : {len(P["offres"])}, jusqu’au {jusqu}.'); return 0
if __name__ == '__main__': sys.exit(main())
