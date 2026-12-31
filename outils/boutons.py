"""Dessine les gros boutons posés en haut de chaque dépôt : images/boutons/*.png. À relancer seulement pour en changer un.
Il faut Playwright ; Chrome : variable CHROME, sinon celui de Playwright."""
import os, pathlib
from playwright.sync_api import sync_playwright
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent; S = RACINE / 'images/boutons'; S.mkdir(parents=True, exist_ok=True)
T = 'fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"'
B = {
    'ouvrir': ('Ouvrir', 'Sans compte, rien à installer', '#ffd95a', '#1b1e55', f'<path {T} d="M9 5h-3a2 2 0 0 0-2 2v19a2 2 0 0 0 2 2h19a2 2 0 0 0 2-2v-3M16 4h12v12M28 4 14 18"/>'),
    'commune': ('Trouver ma commune', 'Sans compte, rien à installer', '#ffd95a', '#1b1e55', f'<circle {T} cx="14" cy="14" r="9.500"/><path {T} d="m21.500 21.500 7 7"/>'),
    'telecharger': ('Télécharger', 'Pour s’en servir sans internet', '#1b1e55', '#ffffff', f'<path {T} d="M16 4v16M9 14l7 7 7-7M5 27h22"/>'),
    'mettre-a-jour': ('Mettre à jour', 'Pas à pas, rien à casser', '#1d7a63', '#ffffff', f'<path {T} d="M27 13A11.500 11.500 0 0 0 6.500 9.500L4 12M4 5v7h7M5 19a11.500 11.500 0 0 0 20.500 3.500L28 20M28 27v-7h-7"/>'),
    'aide': ('Poser une question', 'Une carte postale suffit', '#c4412f', '#ffffff', f'<path {T} d="M4 8h24v17H4zM4 9l12 9 12-9"/>'),
    'methode': ('Voir la méthode', 'Pas à pas, avec des exemples', '#ffd95a', '#1b1e55', f'<path {T} d="M16 8c-3-2.500-7-3-11-3v19c4 0 8 .500 11 3 3-2.500 7-3 11-3V5c-4 0-8 .500-11 3zM16 8v19"/>')}
with sync_playwright() as p:
    b = p.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    g = b.new_context(viewport={'width': 400, 'height': 200}, device_scale_factor=2).new_page()
    for n, (t, s, f, e, i) in B.items():
        (ICI / '.b.html').write_text(f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:Figtree;src:url("../polices/figtree.woff2");font-weight:300 900}}*{{margin:0;box-sizing:border-box}}body{{background:transparent}}
#b{{width:270px;height:78px;border-radius:16px;background:{f};color:{e};display:flex;align-items:center;gap:14px;padding:0 16px;font-family:Figtree}}svg{{flex:none;width:32px;height:32px}}b{{display:block;font-size:{20 if len(t) < 16 else 18.5}px;line-height:1.15;font-weight:800;white-space:nowrap}}span{{font-size:13.5px;line-height:1.25;font-weight:550;white-space:nowrap}}</style><div id="b"><svg viewBox="0 0 32 32">{i}</svg><div><b>{t}</b><span>{s}</span></div></div>''', 'utf-8')
        g.goto((ICI / '.b.html').as_uri()); g.wait_for_timeout(250); g.locator('#b').screenshot(path=str(S / f'{n}.png'), omit_background=True)
    b.close(); (ICI / '.b.html').unlink()
