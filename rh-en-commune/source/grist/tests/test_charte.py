"""La charte, page après page : le style réellement affiché doit être le même partout (bandeau, titre, police, boutons, étiquettes, cartes, champs), en clair et en sombre, et chaque texte doit rester lisible.
Usage : python3 grist/tests/test_charte.py"""
import re, sys
from playwright.sync_api import sync_playwright
from commun import W, donnees, servir
P = sorted(x.name[:-12] for x in W.glob('*-widget.html')); D = donnees(); n = 0; ko = []; BORDS = {}
def ok(v, m):
    global n; n += 1
    if not v: ko.append(m); print('  ✗', m)
STYLE = '''() => { const g = (e, ps) => { if (!e) return null; const c = getComputedStyle(e); return ps.map(p => c[p]).join(' | '); }, vis = s => [...document.querySelectorAll(s)].find(e => e.offsetParent && e.getBoundingClientRect().width > 0);
 const h = document.querySelector('body > header'); return {
 fond: g(document.body, ['backgroundColor', 'color', 'fontSize', 'fontFamily']), bandeau: g(h, ['backgroundImage', 'color']), nom: g(h.querySelector('strong'), ['fontSize', 'fontWeight', 'color']), role: g(vis('.pour'), ['fontSize', 'fontWeight', 'borderRadius', 'backgroundColor', 'color']), titre: g(vis('h1'), ['fontSize', 'fontWeight', 'letterSpacing']),
 bouton: g(vis('main .b:not(.l):not(:disabled):not(.m)'), ['fontWeight', 'backgroundColor', 'color', 'borderRadius', 'borderTopWidth']), contour: g(vis('main .b.l:not(:disabled)'), ['fontWeight', 'color', 'borderRadius', 'borderTopColor']), etiquette: g(vis('.et'), ['fontSize', 'fontWeight', 'paddingLeft']), carte: g(vis('.fic, .carte, .pave'), ['backgroundColor', 'borderRadius', 'boxShadow']) }; }'''
ARRONDIS = '''() => [...new Set([...document.querySelectorAll('body *')].filter(e => e.offsetParent && getComputedStyle(e).borderTopLeftRadius !== '0px' && (getComputedStyle(e).backgroundColor !== 'rgba(0, 0, 0, 0)' || getComputedStyle(e).borderTopWidth !== '0px')).map(e => getComputedStyle(e).borderTopLeftRadius))]'''
# contraste de chaque texte visible avec le premier fond plein derrière lui ; les fonds en dégradé prennent leur couleur la plus claire
CONTRASTE = '''() => { const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); }, lire = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length ? [m[0], m[1], m[2], m[3] === undefined ? 1 : m[3]] : null; }, sur = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
 const fond = e => { const pile = []; for (let x = e; x; x = x.parentElement) { const c = getComputedStyle(x), d = c.backgroundImage.match(/rgba?\\([^)]*\\)/g), k = lire(c.backgroundColor); if (d) { pile.push(d.map(lire).sort((a, b) => lum(b) - lum(a))[0]); break; } if (k && k[3]) { pile.push(k); if (k[3] === 1) break; } } let r = [255, 255, 255, 1]; for (const c of pile.reverse()) r = sur(c, r); return r; };
 const mal = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let t, nb = 0; while ((t = w.nextNode())) { const e = t.parentElement; if (!t.data.trim() || !e.offsetParent || e.closest('svg, script, style, [aria-hidden=true], option') || e.closest('[disabled]')) continue; const c = getComputedStyle(e); if (c.visibility === 'hidden' || +c.opacity < .3) continue; nb++; const b = fond(e), a = sur(lire(c.color), b), x = lum(a), y = lum(b), r = (Math.max(x, y) + .05) / (Math.min(x, y) + .05), g = parseFloat(c.fontSize) >= 24 || (parseFloat(c.fontSize) >= 18.6 && +c.fontWeight >= 700); if (r < (g ? 3 : 4.5)) mal.push(t.data.trim().slice(0, 30) + ' ' + r.toFixed(2)); } return [nb, [...new Set(mal)]]; }'''
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for sombre in (False, True):
        R = {}; m = ' (sombre)' if sombre else ''
        for x in P:
            p = b.new_page(viewport=dict(width=1000, height=900), locale='fr-FR', timezone_id='Europe/Paris', reduced_motion='reduce'); p.err = []; p.on('pageerror', lambda e: p.err.append(str(e))); servir(p, x, D); p.wait_for_timeout(250)
            if not sombre:
                for l in (1000, 1440, 1920): p.set_viewport_size(dict(width=l, height=900)); BORDS.setdefault(l, {})[x] = p.evaluate("() => { const e = document.querySelector('body > header strong'), r = document.createRange(); r.selectNodeContents(e); return Math.round(r.getBoundingClientRect().left); }")
                p.set_viewport_size(dict(width=1000, height=900))
            if sombre: p.evaluate("document.documentElement.setAttribute('data-grist-appearance', 'dark')"); p.wait_for_timeout(120)
            R[x] = p.evaluate(STYLE); a = [float(v[:-2]) for v in p.evaluate(ARRONDIS) if v.endswith('px') and ' ' not in v]; ok(not p.err, f'{x} : {p.err[:1]}'); ok(all(v in (4, 6, 10, 12, 16, 99) or v < 4 for v in a), f'{x} : arrondi hors charte {sorted(set(a))}'); nb, mal = p.evaluate(CONTRASTE); ok(nb and not mal, f'{x}{m} : texte peu lisible {mal[:6]}'); p.close()
        for k in next(iter(R.values())):
            G = {}
            for x, r in R.items():
                if r[k]: G.setdefault(r[k], []).append(x)
            ok(len(G) <= 1, f'{k}{m} : {len(G)} styles différents ' + ' / '.join(f'{v} <- {", ".join(l[:4])}' for v, l in sorted(G.items(), key=lambda z: len(z[1]))[:3])); ok(k not in ('role', 'nom', 'bandeau', 'titre') or all(r[k] for r in R.values()), f'{k}{m} : absent de ' + ', '.join(x for x, r in R.items() if not r[k]))
    for l, r in BORDS.items(): ok(max(r.values()) - min(r.values()) <= 1, f'bord gauche à {l} px : {r}')
    b.close()
print(f'charte : {len(P)} pages, {n} contrôles, {len(ko)} défaut(s)'); sys.exit(1 if ko else 0)
