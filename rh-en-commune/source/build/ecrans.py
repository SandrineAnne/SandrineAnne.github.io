"""Publie les écrans de la base pour la mise à jour en un clic : chaque écran, et versions.json (version, date, ce qui change, empreintes, colonnes attendues).
Garde les empreintes des versions précédentes : c'est ainsi que la page « Entretenir la base » sait si un écran a été modifié sur place.
Usage : python3 build/ecrans.py <dossier du site>"""
import hashlib, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent; G = R / 'grist'; V = (R / 'VERSION').read_text(encoding='utf-8').strip(); AUTRES = {'Répondre aux mairies': ['L’atelier', 'L’atelier du centre de gestion'], 'Informer les mairies': ['Lu par les mairies', 'Ce que lisent les mairies']}
def publier(site):
    O = pathlib.Path(site) / 'ecrans'; O.mkdir(parents=True, exist_ok=True); f = O / 'versions.json'; avant = {e['titre']: e for e in json.loads(f.read_text(encoding='utf-8'))['ecrans']} if f.exists() else {}; N = json.loads((G / 'nouveautes.json').read_text(encoding='utf-8')); assert N[0]['version'] == V, 'grist/nouveautes.json : dire ce que change la version ' + V
    E = []
    for m in json.loads((G / 'menu.json').read_text(encoding='utf-8'))['pages']:
        h = (G / (m['ecran'] + '-widget.html')).read_bytes(); t = re.search(r'<title>([^<]*)</title>', h.decode())[1]; s = hashlib.sha256(h).hexdigest(); a = avant.get(t, {}); vieux = [x for x in dict.fromkeys(a.get('anciens', []) + ([a['sha256']] if a else [])) if x != s]; nom = m['ecran'].removeprefix('ecran-') + '.html'; (O / nom).write_bytes(h); E.append(dict(titre=t, **({'autres': AUTRES[t]} if t in AUTRES else {}), fichier=nom, sha256=s, octets=len(h), anciens=vieux[-40:]))
    assert len({e['titre'] for e in E}) == len(E) == len({e['fichier'] for e in E}); C = {t['tableId']: [c['colId'] for c in t['cols']] for t in json.loads((G / 'schema.json').read_text(encoding='utf-8')) if not t['tableId'].startswith('GristDoc')}
    f.write_text(json.dumps(dict(version=V, date=N[0]['date'], dit=N[0]['dit'], historique=N, ecrans=E, colonnes=C), ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); garde = {e['fichier'] for e in E} | {'versions.json', 'README.md'}
    for x in O.iterdir():
        if x.name not in garde: x.unlink()
    return len(E)
if __name__ == '__main__': print(publier(sys.argv[1]), 'écrans publiés, version', V)
