"""Assemble les pages de la base en fichiers à coller dans un widget Grist (Widget Creator) :
atelier-widget.html (« L'atelier »), complexe-widget.html (« Questions complexes »), envoyer-widget.html, entretenir-widget.html, suivi-widget.html (« Suivi des demandes »), offres-widget.html (« Offres d'emploi »), ecran-….html (les dix écrans de table), communes-widget.html (« Communes et conventions ») et veille-widget.html (« Mettre à jour les règles RH »).
La dernière reprend sans les changer les consignes de l'outil (src/coeur/consignes.js, par messages.js) : un seul texte à tenir."""
import hashlib, json, pathlib, re, subprocess
R = pathlib.Path(__file__).resolve().parent; S = R.parent / 'src' / 'coeur'; L = lambda p: p.read_text(encoding='utf-8'); V = L(R.parent / 'VERSION').strip()
def court(code):
    """Raccourcit le code (terser, version fixée) : Grist n'accepte que 64 Ko par page. Le code à lire et à corriger est celui de l'archive."""
    r = subprocess.run(['npx', '--yes', 'terser@5.44.0', '--compress', 'passes=3,ecma=2020', '--mangle', '--format', 'ascii_only=false'], input=code, capture_output=True, text=True); assert r.returncode == 0, 'terser : ' + r.stderr[-300:]
    return r.stdout.strip()
def articles(T):
    """Première ligne : les dates. Puis « début commun|numéro:rang de la date:identifiant en base 36;… ». Relu par veille.js, contrôlé par tests/test_veille.py."""
    G = {}; DA = sorted({x['depuis'] for k, x in T.items() if not k.startswith('CE ')}); b36 = lambda n: (b36(n // 36) if n > 35 else '') + '0123456789abcdefghijklmnopqrstuvwxyz'[n % 36]
    for k, x in T.items():
        if k.startswith('CE '): continue
        m = re.match(r'(.*?, art\. |(?:[A-Z][A-Za-z. ]*?)?[LRD]\. )(.+)', k); a, b = m.groups() if m else ('', k); u = re.match(r'(codes|loda|jorf)/article_(?:lc|jo)/(?:LEGI|JORF)ARTI0000(\d{8})(?:/[\d-]+)?$', x['url'].replace(P, '')); assert u, k
        G.setdefault(a, []).append(b + ':' + b36(DA.index(x['depuis'])) + ':' + u[1][0] + b36(int(u[2])))
    return ';'.join(d.replace('-', '') for d in DA) + '\n' + '\n'.join(a + '|' + ';'.join(l) for a, l in G.items())
def poser(nom, h):
    d = R / nom; d.write_text(h, encoding='utf-8'); b = d.read_bytes(); print(nom, len(b), 'octets', hashlib.sha256(b).hexdigest()); assert len(b) <= 64 * 1024, nom + ' : plus de 64 Ko, le connecteur le refuserait'
def serrer(c):
    """Enlève les commentaires et les blancs du style. Les espaces de calc() et des sélecteurs restent."""
    c = re.sub(r'/\*.*?\*/', '', c, flags=re.S); c = re.sub(r' --([a-z][a-z-]*): [^;{}]+;', lambda m: m[0] if 'var(--' + m[1] in c or '--' + m[1] + ':' not in CHARTE else '', c)  # une variable de la charte que la page n'emploie pas ne pèse rien
    c = re.sub(r'\s*([{};,])\s*', r'\1', c); c = re.sub(r':\s+', ':', c); return re.sub(r';}', '}', re.sub(r'\s+', ' ', c)).strip()
def alleger(h):
    """Pour tenir dans 64 Ko : variables de couleur raccourcies, fermetures que HTML rend facultatives retirées (li, option, td, th, tr). Rien ne change à l'écran."""
    noms = sorted(set(re.findall(r'(?<![\w-])--([a-z][a-z-]*)(?=:)', h)), key=lambda x: (-h.count('--' + x), x)); L = 'abcdefghijklmnopqrstuvwxyz'; court = {n: (L[i] if i < 26 else L[i // 26 - 1] + L[i % 26]) for i, n in enumerate(noms) if not n.startswith('grist')}
    h = re.sub(r'(?<![\w-])--([a-z][a-z-]*)(?![\w-])', lambda m: '--' + court.get(m[1], m[1]), h); return re.sub(r'</(?:li|option|td|th|tr)>', '', h)
sans_guillemets = lambda js: re.sub(r'\b(class|id|role|type|for|name|data-[\w-]+|aria-[\w-]+)="([\w-]+)"(?=[ >])', r'\1=\2', js)  # guillemets facultatifs en HTML ; jamais sur le classeur, dont le XML les exige
PAGE = 'https://sandrineanne.github.io/rh-en-commune/centre/'  # la page du centre, ouverte depuis l'atelier : mettre ici l'adresse du centre s'il héberge sa propre copie
CHARTE = L(R / 'charte.css'); css = CHARTE + L(R / 'atelier.css')  # la charte d'abord, puis la feuille de la page
AUTRES = {'res', 'ru', 'fiche', 'cas', 'faire', 'coms', 'aut', 'liste', 'choix', 'lignes', 'q', 'dit', 'garde', 'guide', 'ex', 'demande', 'rien', 'appel', 'urg', 'pile', 'trio', 'seg', 'sante'}
def utile(css, usage, AUTRES=frozenset(), balises=''):
    """Ne garde que les règles dont chaque classe et chaque identifiant servent dans cette page, y compris dans les @media."""
    def sert(x): x = x.strip(); return not AUTRES & set(re.findall(r'\.([a-zA-Z][\w-]*)', x)) and not (balises and re.match(balises, x)) and all(re.search(r'(?<![\w-])' + re.escape(n) + r'(?![\w-])', usage) for n in re.findall(r'[.#]([a-zA-Z][\w-]*)', re.sub(r'\[[^]]*\]', '', x)))
    def trier(l): return ' '.join(','.join(z) + '{' + c.strip() + '}' for q, c in re.findall(r'([^{}]+)\{([^{}]*)\}', l) if (z := [x.strip() for x in q.split(',') if sert(x)]))
    r = []
    for l in css.split('\n'):
        if not l.startswith('@media'): r.append(trier(l)); continue
        tete, corps = l.split('{', 1); corps = corps.rstrip()[:-1]; anim = re.findall(r'@keyframes (\w+) \{(?:[^{}]*\{[^{}]*\})+ *\}', corps); k = [m[0] for m in re.finditer(r'@keyframes \w+ \{(?:[^{}]*\{[^{}]*\})+ *\}', corps)]
        for m in k: corps = corps.replace(m, '')
        t = trier(corps); t += ''.join(m for m, n in zip(k, anim) if re.search(r'animation: ' + n, t)); r.append(tete + '{' + t + '}' if t.strip() else '')
    return '\n'.join(r)
PASVEILLE = r'(table|tr|th|td|dl|dd|#r[12]|h1 em|mark|#vite)\b|#vite|input\[type=search'; SITE = PAGE.removesuffix('centre/')
REGLE = '<dialog id="regle" aria-labelledby="regle-t"><header><h2 id="regle-t"></h2><button class="b l m">Fermer</button></header><p class="sec">La règle s’ouvre… Rien ne vient ? Vérifier l’accès à internet.</p><iframe title="La règle pour cette commune" allow="clipboard-write"></iframe></dialog>'
def page(js, nom):
    """Garde les passages de cette page, retire ceux des autres. Un repère mal fermé se voit tout de suite."""
    garde = {nom} | ({'savoir'} if nom in ('atelier', 'complexe') else set())
    for x in ('atelier', 'complexe', 'envoyer', 'entretenir', 'savoir'):
        assert js.count('/*<' + x + '*/') == js.count('/*' + x + '>*/') > 0, 'repères « ' + x + ' »'
        if x not in garde: js = re.sub(r'/\*<' + x + r'\*/.*?/\*' + x + r'>\*/', '', js, flags=re.S)
    return js
def API(code):
    """De la recherche, l'atelier ne prend que ce qui lui sert : le raccourcisseur retire le reste."""
    return re.sub(r'const api = \{ citees, lexique, corriger, ecouter, gens, ecart, son, simple, mots, situations, preparer, documents, communes \};', 'const api = { lexique, corriger, mots, situations, preparer, documents };', code)
for nom, fichier, titre, modules in (('atelier', 'atelier', 'Répondre aux mairies', ['recherche.js']), ('complexe', 'complexe', 'Questions complexes', ['recherche.js']), ('envoyer', 'envoyer', 'Envoyer aux mairies', ['archive.js', 'classeur.js']), ('entretenir', 'entretenir', 'Entretenir la base', ['maj.js'])):
    js = page(L(R / 'atelier.js'), nom).replace('__VERSION__', V).replace('__PAGE__', PAGE).replace('__VUE__', nom).replace('__SITE__', SITE); scripts = ''.join('<script>' + court(API(L((R if (R / m).exists() else S) / m))) + '</script>' for m in modules) + '<script>' + sans_guillemets(court(js)) + '</script>'
    poser(fichier + '-widget.html', alleger(L(R / 'gabarit.html').replace('__TITRE__', titre).replace('__REGLE__', REGLE if nom == 'atelier' else '').replace('/*CSS*/', serrer(utile(css + ('\n' + L(R / 'veille.css') + L(R / 'complexe.css') if nom == 'complexe' else '\n' + L(R / 'bandeau.css') if nom != 'atelier' else ''), js + ''.join(L(R / m) for m in modules if (R / m).exists()) + L(R / 'gabarit.html') + (REGLE if nom == 'atelier' else '')))).replace('__SCRIPTS__', scripts)))
T = json.loads(L(R.parent / 'src/donnees/textes.json'))['textes']; J = json.loads(L(R.parent / 'src/donnees/jurisprudence.json')); P = 'https://www.legifrance.gouv.fr/'
M = json.loads(subprocess.run(['node', 'messages.js'], cwd=R, capture_output=True, text=True, check=True).stdout)  # les messages pour l'IA, avec des repères
USAGE = L(R / 'veille.js') + L(R / 'gabarit-veille.html') + 'sujets'
(R / 'messages.json').write_text(json.dumps(dict(M['fichier'], articles=articles(T)), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')  # publié par build/publier.py
P_ = 'window.PAGE=' + json.dumps(dict(M['page'], ecartees=[x['n'] for x in J['ecartees']]), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
poser('veille-widget.html', alleger(L(R / 'gabarit-veille.html').replace('/*CSS*/', serrer(utile(css, USAGE, AUTRES, PASVEILLE)) + serrer(utile(L(R / 'veille.css'), USAGE, AUTRES, PASVEILLE))).replace('/*PAGE*/', P_).replace('/*TABLEAUX*/', court(L(S / 'tableaux.js'))).replace('/*VEILLE*/', sans_guillemets(court(L(R / 'veille.js').replace('__VERSION__', V).replace('__SITE__', SITE))))))

# Les communes : la carte des services, la liste, les fiches. Positions des communes, contour et rivières du Loiret, les mêmes que dans l'outil
O = json.loads(L(R.parent / 'src/postes/postes45.json')); X0, Y1 = 1.4, 48.4
GEO = dict(x0=X0, y1=Y1, communes=';'.join(f"{c[0][2:]},{round((c[2] - X0) * 1e4)},{round((Y1 - c[3]) * 1e4)}" for c in O['communes'] if c[0][:2] == '45'), contour=O['contour'], rivieres=[r[1] for r in O['rivieres']])
UC = L(R / 'communes.js') + L(R / 'gabarit-communes.html'); poser('communes-widget.html', (L(R / 'gabarit-communes.html').replace('/*CSS*/', serrer(utile((CHARTE + L(R / 'suivi.css')).split('/* Le ciel')[0] + L(R / 'offres.css') + L(R / 'communes.css'), UC))).replace('/*GEO*/', 'window.GEO=' + json.dumps(GEO, separators=(',', ':'))).replace('/*COMMUNES*/', court(L(R / 'communes.js')))))

# Les offres d'emploi, département et voisins : mêmes couleurs que le suivi
poser('offres-widget.html', L(R / 'gabarit-offres.html').replace('/*CSS*/', serrer((CHARTE + L(R / 'suivi.css')).split('/* Le ciel')[0] + L(R / 'offres.css'))).replace('/*OFFRES*/', court(L(R / 'offres.js').replace('__VERSION__', V).replace('__PAGE__', PAGE).replace('__SITE__', SITE))))
# Les écrans des tables : un seul moteur (ecran.js), un réglage par page (dossier ecrans). Le moteur connaît les colonnes livrées : une colonne ajoutée ensuite par le centre apparaît toute seule dans la fiche.
CON = {t['tableId']: [c['colId'] for c in t['cols']] for t in json.loads(L(R / 'schema.json'))}; MOTEUR = court(L(R / 'ecran.js')); BASE_E = (CHARTE + L(R / 'suivi.css')).split('/* Le tableau */')
for f in sorted((R / 'ecrans').glob('*.js')):
    q = L(f); tables = set(re.findall(r'^\s*\{? *table: \'(\w+)\'', q, re.M)) | set(re.findall(r"table: '(\w+)', (?:titre|ajouter|texte|grille|filtres)", q)); usage = L(R / 'ecran.js') + q + L(R / 'gabarit-ecran.html') + ' t-r t-j t-v t-b t-n avenir'
    c = court(q.replace('ECRAN({', 'ECRAN({ version: ' + json.dumps(V) + ', connues: ' + json.dumps({t: CON[t] for t in sorted(tables) if t in CON}) + ',', 1)); poser(f'ecran-{f.stem}-widget.html', L(R / 'gabarit-ecran.html').replace('__TITRE__', re.search(r"nom: '([^']+)'", q)[1]).replace('/*CSS*/', serrer(utile((CHARTE + L(R / 'suivi.css')) + '\n' + L(R / 'ecran.css'), usage))).replace('/*MOTEUR*/', MOTEUR).replace('/*PAGE*/', c))
# Le suivi des demandes : où en est chaque question, un fil par question
poser('suivi-widget.html', L(R / 'gabarit-suivi.html').replace('/*CSS*/', serrer((CHARTE + L(R / 'suivi.css')))).replace('/*SUIVI*/', court(L(R / 'suivi.js').replace('__VERSION__', V).replace('__PAGE__', PAGE))))
