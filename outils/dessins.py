"""Les dessins de la page : le village, le matin puis la nuit, et un objet par moment de la journée.
Tout est dessiné ici, sans image extérieure. Les couleurs viennent des variables CSS --mur, --toit, --vitre…"""
from mairies import rue


def tuiles(haut, bas, l0, l1, pas=13):
    """Des rangs de tuiles en demi-cercles sur un toit en trapèze : demi-largeur l0 en haut, l1 en bas."""
    s, y, j = '', haut + 6, 0
    while y < bas - 7:
        demi = l0 + (l1 - l0) * (y - haut) / (bas - haut) - 4; n = int((2 * demi - (pas / 2 if j % 2 else 0)) / pas); x = -n * pas / 2
        s += '<path d="' + ''.join(f'M{x + i * pas:.1f} {y:.1f}a{pas / 2:.1f} {pas / 2:.1f} 0 0 0 {pas} 0' for i in range(n)) + '" class="rang"/>'; y += 8; j += 1
    return s


def arbre(x, sol, t, n):
    return f'<path class="tronc" d="M{x - 3} {sol}v-{t * .5:.0f}h6v{t * .5:.0f}z"/><ellipse class="feuille f{n % 2}" cx="{x}" cy="{sol - t * .78:.0f}" rx="{t * .33:.0f}" ry="{t * .42:.0f}"/><ellipse class="feuille f2" cx="{x - t * .08:.0f}" cy="{sol - t * .9:.0f}" rx="{t * .18:.0f}" ry="{t * .22:.0f}"/>'


def mairie(x, sol, e=1):
    v = lambda a, b, c=0: f'<path class="vitre v{c}" d="M{a} {b}h16v30h-16z"/><path class="croise" d="M{a + 8} {b}v30M{a} {b + 13}h16"/>'
    return (f'<g transform="translate({x} {sol}) scale({e})"><path class="mur m0" d="M-105-96H105V0H-105z"/><path class="ombre" d="M88-96h17V0H88z"/>'
            '<path class="toit t1" d="M-114-92-92-134H92l22 42z"/><path class="mur m1" d="M-34-134H34V0h-68z"/><path class="toit t1" d="M-42-130 0-164l42 34z"/>'
            '<circle class="cadran" cy="-114" r="12"/><path class="aiguille" d="M0-114v-8M0-114h6"/><path class="hampe" d="M0-164v-46"/><path class="bleu" d="M0-210h11v22H0z"/><path class="blanc" d="M11-210h11v22H11z"/><path class="rouge" d="M22-210h11v22H22z"/>'
            '<path class="plaque" d="M-27-92h54v13h-54z"/><text class="mot" x="0" y="-82" text-anchor="middle">MAIRIE</text><path class="porte" d="M-13 0v-46a13 13 0 0 1 26 0V0z"/>'
            + v(-90, -74, 0) + v(-62, -74, 1) + v(46, -74, 0) + v(72, -74, 2) + '</g>')


def ecole(x, sol, e=1):
    v = lambda a, c: f'<path class="vitre v{c}" d="M{a} -50h14v26H{a}z"/><path class="croise" d="M{a + 7} -50v26M{a} -38h14"/>'
    return (f'<g transform="translate({x} {sol}) scale({e})"><path class="mur m2" d="M-120-62H120V0H-120z"/><path class="ombre" d="M102-62h18V0h-18z"/><path class="toit t0" d="M-132-58-108-104H108l24 46z"/><g class="fin">' + tuiles(-104, -58, 108, 132)
            + '</g><path class="mur m1" d="M-34 0v-86L0-116l34 30V0z"/><path class="toit t0" d="M-42-82 0-120l42 38-7 6L0-107l-35 31z"/><circle class="cadran" cy="-84" r="9"/><path class="aiguille" d="M0-84v-6M0-84h4"/><path class="plaque" d="M-23-68h46v12h-46z"/><text class="mot" x="0" y="-59" text-anchor="middle">ÉCOLE</text><path class="porte" d="M-11 0v-34a11 11 0 0 1 22 0V0z"/>'
            + ''.join(v(a, c) for a, c in ((-104, 0), (-82, 1), (-60, 0), (46, 2), (68, 0), (90, 1))) + '</g>')


def village(classe):
    """1600 × 330 : collines, église au loin, la rue des sept vraies mairies, arbres."""
    sol = 372
    s = '<path class="colline c1" d="M0 250C200 190 380 240 560 214S980 150 1180 200s300 40 420 8V420H0z"/><path class="colline c2" d="M0 300c180-50 340-10 520-30s360-60 560-24 340 20 520-6V420H0z"/>'
    s += '<g class="loin" transform="translate(-216 -4)"><path class="mur m2" d="M1212 196h30v104h-30z"/><path class="toit t2" d="M1206 198l21-74 21 74z"/><path class="mur m2" d="M1242 228h70v72h-70z"/><path class="toit t2" d="M1238 230l10-26h58l10 26z"/></g>'
    facades, trous = rue(sol, 18, 38.4, 33)
    for i, a in enumerate((6, *trous, 1594)):
        s += arbre(a, sol + 2, (84, 74, 104, 92, 112, 88, 98, 90)[i], i)
    s += facades + '<path class="sol" d="M0 370H1600V420H0z"/><path class="trottoir" d="M0 370H1600v8H0z"/>'
    return f'<svg class="village {classe}" viewBox="0 90 1600 330" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">{s}</svg>'


OBJETS = {
 'ecole': lambda: '<circle class="soleil" cx="236" cy="62" r="40"/><g class="rayons"><path d="M236 4v-14M236 120v14M178 62h-14M294 62h14M195 21l-10-10M277 21l10-10M195 103l-10 10M277 103l10 10"/></g>' + ecole(150, 214, 1.12),
 'mairie': lambda: mairie(150, 214, 1.02) + '<g class="bulle"><path d="M206 8h84a12 12 0 0 1 12 12v40a12 12 0 0 1-12 12h-56l-22 20v-20h-6a12 12 0 0 1-12-12V20a12 12 0 0 1 12-12z"/><path class="coche" d="M228 41l14 14 28-32"/></g>',
 'agenda': lambda: '<ellipse class="ombre-objet" cx="156" cy="218" rx="140" ry="8"/><g transform="rotate(-5 120 110)"><rect x="36" y="30" width="168" height="170" rx="14" fill="#fff"/><path d="M36 74V44a14 14 0 0 1 14-14h140a14 14 0 0 1 14 14v30z" fill="#c4412f"/><path d="M76 18v26M120 18v26M164 18v26" stroke="#1b1e55" stroke-width="9" stroke-linecap="round"/>'
    + ''.join(f'<rect x="{54 + 28 * i}" y="{90 + 27 * j}" width="19" height="17" rx="4" fill="{'#ffd95a' if (i, j) == (3, 1) else '#cfe3da'}"/>' for i in range(5) for j in range(4)) + '<circle cx="147" cy="125" r="21" fill="none" stroke="#c4412f" stroke-width="6"/></g>'
    '<g transform="translate(168 124) rotate(8)"><rect width="126" height="82" rx="9" fill="#ffd95a"/><path d="M4 7l59 44 59-44" fill="none" stroke="#1b1e55" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/><circle cx="108" cy="72" r="20" fill="#1d7a63"/><path d="M99 72l7 7 12-14" fill="none" stroke="#fff" stroke-width="5.500" stroke-linecap="round" stroke-linejoin="round"/></g>',
 'visage': lambda: '<ellipse class="ombre-objet" cx="156" cy="222" rx="126" ry="8"/><g transform="rotate(-5 156 116)"><rect x="46" y="18" width="220" height="190" rx="16" fill="#fff"/><path d="M46 56V34a16 16 0 0 1 16-16h188a16 16 0 0 1 16 16v22z" fill="#0b2f3a"/><path d="M46 92h220M46 128h220M46 164h220M101 56v152M156 56v152M211 56v152" stroke="#cfdde2" stroke-width="4"/>'
    '<rect x="103" y="94" width="51" height="32" rx="4" fill="#0b2f3a"/><rect x="158" y="94" width="51" height="32" rx="4" fill="#0b2f3a"/><circle cx="141" cy="104" r="6" fill="#fff"/><circle cx="196" cy="104" r="6" fill="#fff"/><path d="M112 156c16 28 72 28 88 0" fill="none" stroke="#e4472e" stroke-width="13" stroke-linecap="round"/><circle cx="76" cy="146" r="13" fill="#ffb39f"/><circle cx="238" cy="146" r="13" fill="#ffb39f"/><path d="M66 38h46M128 38h30M174 38h40" stroke="#5fd0de" stroke-width="8" stroke-linecap="round"/></g>',
 'pile': lambda: '<ellipse class="ombre-objet" cx="150" cy="222" rx="138" ry="8"/>'
    + ''.join(f'<g transform="translate({x} {y}) rotate({a})"><rect width="104" height="136" rx="6" fill="{c}"/><path d="M16 34h72M16 52h60M16 70h72M16 88h48" stroke="#b9b2de" stroke-width="7" stroke-linecap="round"/></g>' for x, y, a, c in ((14, 72, -15, '#f6f3ff'), (172, 50, 14, '#f6f3ff'), (34, 48, -6, '#fff')))
    + '<g transform="translate(98 22) rotate(3)"><rect width="118" height="158" rx="7" fill="#fff"/><path d="M0 7a7 7 0 0 1 7-7h104a7 7 0 0 1 7 7v26H0z" fill="#1f0f4d"/><text x="59" y="23" text-anchor="middle" style="font:800 17px Figtree, sans-serif" fill="#ffe14a">V3 def</text>'
    '<path d="M16 54h84M16 74h64M16 124h84M16 142h50" stroke="#b9b2de" stroke-width="7" stroke-linecap="round"/><path d="M10 88h98v24H10z" fill="#ffe14a"/><path d="M18 100h80" stroke="#1f0f4d" stroke-width="8" stroke-linecap="round"/></g>'
    '<g transform="translate(212 158) scale(.88)"><path d="M30 30l40 40" stroke="#8a1c4a" stroke-width="19" stroke-linecap="round"/><circle r="40" fill="#fff" stroke="#1f0f4d" stroke-width="11"/><path d="M-19 1l13 13 25-28" fill="none" stroke="#1d7a63" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></g>',
 'trajet': lambda: '<ellipse class="ombre-objet" cx="150" cy="222" rx="138" ry="8"/><path d="M18 66l84-22 96 22 86-22v150l-86 22-96-22-84 22z" fill="#fff"/><path d="M102 44l96 22v150l-96-22z" fill="#e6ecf9"/>'
    + ''.join(f'<path d="M{x} {y}h{l}v{h}h-{l}z" fill="{c}"/>' for x, y, l, h, c in ((32, 78, 24, 22, '#8fcf86'), (64, 72, 24, 22, '#8fcf86'), (32, 158, 24, 22, '#8fcf86'), (118, 162, 26, 22, '#ff9d3c'), (152, 170, 26, 22, '#ff9d3c'), (216, 172, 24, 22, '#8b3fd0'), (248, 164, 24, 22, '#c3cbdc')))
    + '<path d="M46 134c34-14 58 12 96 4s54-26 100-20" fill="none" stroke="#2558e0" stroke-width="12" stroke-linecap="round"/><circle cx="46" cy="134" r="12" fill="#fff" stroke="#2558e0" stroke-width="8"/>'
    '<g transform="translate(150 134)"><path d="M0 0c-10-20-32-32-32-58a32 32 0 0 1 64 0c0 26-22 38-32 58z" fill="#ff9d3c" stroke="#fff" stroke-width="5"/><text y="-48" text-anchor="middle" style="font:800 30px Figtree, sans-serif" fill="#1b1e55">3</text></g>'
    '<g transform="translate(246 116)"><path d="M0 0c-9-18-28-28-28-50a28 28 0 0 1 56 0C28-28 9-18 0 0z" fill="#23307f" stroke="#fff" stroke-width="5"/><path d="M-12-50l9 9 16-18" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>',
 'montgolfiere': lambda: '<path d="M8 150a17 17 0 0 1 3-34 24 24 0 0 1 45-8 19 19 0 0 1 31 11 16 16 0 0 1 2 31zM214 92a15 15 0 0 1 3-30 21 21 0 0 1 40-7 17 17 0 0 1 27 10 14 14 0 0 1 2 27z" fill="#fff"/>'
    '<g transform="translate(150 78)"><path d="M0-90C46-90 78-58 78-18 78 22 40 52 22 82H-22C-40 52-78 22-78-18-78-58-46-90 0-90z" fill="#fff"/><path d="M0-90C-46-90-78-58-78-18c0 40 38 70 56 100h9C-26 50-52 22-52-18-52-58-30-86 0-90zM0-90C46-90 78-58 78-18c0 40-38 70-56 100h-9C26 50 52 22 52-18 52-58 30-86 0-90zM0-90c-15 6-24 40-24 72 0 38 12 70 18 100H6c6-30 18-62 18-100 0-32-9-66-24-72z" fill="#d8322f"/>'
    '<path d="M-22 82h44v9h-44z" fill="#1b1e55"/><path d="M-19 91l5 22M19 91l-5 22" stroke="#1b1e55" stroke-width="4"/><path d="M-19 112h38l-4 26a5 5 0 0 1-5 4h-20a5 5 0 0 1-5-4z" fill="#8a4a34"/><path d="M-19 112h38v7h-38z" fill="#6b3a2c"/></g>'
    '<g transform="translate(262 150)"><path d="M0-34c18 0 30 12 30 28 0 15-14 26-21 38H-9C-16 20-30 9-30-6c0-16 12-28 30-28z" fill="#ffcf3f"/><path d="M0-21l4.500 9.500 10.500 1.300-7.700 7.200 2 10.400L0 2.300l-9.300 5.100 2-10.400-7.700-7.200 10.500-1.300z" fill="#fff"/><path d="M-9 32H9v4H-9z" fill="#1b1e55"/><path d="M-7 42H7l-2 12H-5z" fill="#8a4a34"/><path d="M-7 36v7M7 36v7" stroke="#1b1e55" stroke-width="2.500"/></g>',
 'fichiers': lambda: ''.join(
    f'<g transform="translate({x} {y}) rotate({a})"><path class="f-papier" d="M0 0h148v104H0z"/><path class="f-tete" d="M0 0h148v24H0z"/><text class="f-mot" x="9" y="17">{nom}</text>'
    + ''.join(f'<path class="{c}" d="M{37 * i} {24 + 20 * j}h37v20h-37z"/>' for i, j, c in cases) + '<path class="f-grille" d="M0 44h148M0 64h148M0 84h148M37 24v80M74 24v80M111 24v80"/></g>'
    for x, y, a, nom, cases in ((14, 34, -9, 'planning_v2', ((1, 0, 'f-rouge'), (2, 0, 'f-rouge'), (3, 1, 'f-mauve'), (1, 2, 'f-vert'))), (142, 18, 8, 'planning_final', ((1, 0, 'f-mauve'), (2, 0, 'f-rouge'), (3, 0, 'f-rouge'), (3, 2, 'f-vert'))), (76, 96, -3, 'planning_bon', ((1, 0, 'f-rouge'), (2, 1, 'f-mauve'), (3, 1, 'f-mauve'), (1, 2, 'f-jaune'), (2, 2, 'f-vert')))))
    + '<g transform="translate(226 128) rotate(7)"><path class="f-note" d="M0 0h66v66H0z"/><text class="f-quoi" x="33" y="49" text-anchor="middle">?</text></g>',
 'vitrine': lambda: '<ellipse class="ombre-objet" cx="150" cy="222" rx="138" ry="8"/><path d="M10 22c60 30 220 30 280 0" fill="none" stroke="#17203f" stroke-width="4" stroke-linecap="round"/><path d="M22 26h20l-10 19z" fill="#e2382d"/><path d="M60 36h20l-10 19z" fill="#ffd12b"/><path d="M100 42h20l-10 19z" fill="#2547b8"/><path d="M140 44h20l-10 19z" fill="#e2382d"/><path d="M180 42h20l-10 19z" fill="#ffd12b"/><path d="M220 36h20l-10 19z" fill="#2547b8"/><path d="M258 26h20l-10 19z" fill="#e2382d"/>'
    '<path d="M52 92l22-34h152l22 34z" fill="#8e1b26"/><path d="M60 90h180v130H60z" fill="#ffe9b8"/><path d="M74 120h152v62H74z" fill="#fffdf4"/><path d="M74 182h152v8H74z" fill="#d9a066"/>'
    '<path d="M104 136h28v46h-28z" fill="#17203f" opacity=".0"/><path d="M138 134h24v14h14v22h-14v12h-24v-12h-14v-22h14z" fill="#2c8a5b"/><path d="M66 92h28v22a14 14 0 0 1-28 0z" fill="#e2382d"/><path d="M94 92h28v22a14 14 0 0 1-28 0z" fill="#fff"/><path d="M122 92h28v22a14 14 0 0 1-28 0z" fill="#e2382d"/><path d="M150 92h28v22a14 14 0 0 1-28 0z" fill="#fff"/><path d="M178 92h28v22a14 14 0 0 1-28 0z" fill="#e2382d"/><path d="M206 92h28v22a14 14 0 0 1-28 0z" fill="#fff"/>'
    '<g transform="translate(34 176)"><circle cy="-22" r="9" fill="#8a5a3c"/><path d="M-10-12h20l6 36h-32z" fill="#2547b8"/><path d="M-9-8l-12-20M9-8l12-20" stroke="#8a5a3c" stroke-width="5" stroke-linecap="round"/><path d="M-6 24v20M6 24v20" stroke="#17203f" stroke-width="5" stroke-linecap="round"/></g>'
    '<g transform="translate(266 184)"><circle cy="-20" r="8" fill="#f2b98f"/><path d="M-9-11h18l5 31h-28z" fill="#e2382d"/><path d="M-8-7l-11-17M8-7l11-17" stroke="#f2b98f" stroke-width="5" stroke-linecap="round"/><path d="M-5 20v16M5 20v16" stroke="#17203f" stroke-width="5" stroke-linecap="round"/></g>',
 'bouee': lambda: '<ellipse class="ombre-objet" cx="156" cy="216" rx="146" ry="8"/><circle class="bou-anneau" cx="136" cy="98" r="62"/><g transform="rotate(20 136 98)"><circle class="bou-rouge" cx="136" cy="98" r="62" stroke-dasharray="48.69 48.69"/></g>'
    '<circle class="bou-corde" cx="136" cy="98" r="88" stroke-dasharray="86 52.23" transform="rotate(37 136 98)"/><path class="bou-eau" d="M10 150c24-20 48-20 72 0s48 20 72 0 48-20 72 0 48 20 72 0v38a26 26 0 0 1-26 26H36a26 26 0 0 1-26-26z"/><path class="bou-vague" d="M10 150c24-20 48-20 72 0s48 20 72 0 48-20 72 0 48 20 72 0v12c-24 20-48 20-72 0s-48-20-72 0-48 20-72 0-48-20-72 0z"/>'
    '<g transform="translate(232 128) rotate(-14)"><path class="bou-corde" d="M-8-22C-30-60 44-70 40-24"/><path class="bou-sifflet" d="M0-26h62v20H38a26 26 0 1 1-38-20z"/><circle class="bou-trou" cx="14" cy="-2" r="9"/><path class="bou-trou" d="M34-26h12v9H34z"/></g>',
 'rideau': lambda: '<ellipse class="ombre-objet" cx="152" cy="219" rx="148" ry="8"/><path class="rid-fond" d="M14 30h276v186H14z"/><path class="rid-lampe" opacity=".2" d="M152 30 226 216H78z"/>'
    '<path class="rid" d="M14 30h92c0 62-18 104-52 130l14 56H14z"/><path class="rid-pli" d="M36 48c0 60-6 90-12 164M62 48c0 52-10 80-26 106M86 48c-2 40-14 70-34 92M44 172l8 40"/><path class="rid" d="M290 30h-92c0 62 18 104 52 130l-14 56h54z"/><path class="rid-pli" d="M268 48c0 60 6 90 12 164M242 48c0 52 10 80 26 106M218 48c2 40 14 70 34 92M260 172l-8 40"/>'
    '<path class="rid-or" d="M30 160c10 8 20 8 28 0M274 160c-10 8-20 8-28 0"/><path class="rid-haut" d="M6 14h292v24c-14 22-34 22-48.6 0-14.600 22-34 22-48.600 0-14.600 22-34 22-48.700 0-14.600 22-34 22-48.700 0-14.600 22-34 22-48.700 0C82 60 62 60 48 38 36 58 18 56 6 38z"/>'
    '<path class="rid-fil" d="M6 10c50 22 96 22 146 0s96 22 146 0"/>' + ''.join(f'<circle class="rid-lampe" cx="{x}" cy="{y}" r="7"/>' for x, y in ((38, 21), (79, 26), (120, 21), (184, 21), (225, 26), (266, 21)))
    + '<g transform="rotate(8 152 70)"><circle class="cle-corps" cx="152" cy="98" r="22"/><path class="cle-corps" d="M152 121v76M152 196h24M152 172h18"/><path class="cle-lueur" d="M138 88a18 18 0 0 1 14-8M148 130v52"/></g>'
    '<path class="cle-fil" d="M164 114c14 6 22 12 30 24"/><g transform="translate(182 134) rotate(10)"><path class="f-papier" d="M0 10 14 0h84v44H14L0 34z"/><circle class="bou-trou" cx="14" cy="22" r="4"/><text class="cle-mot" x="25" y="28">12 juin</text></g>',
 'cafe': lambda: '<path class="ombre-objet" d="M30 206h250l-12 12H42z"/><path class="dossier d3" d="M36 178h236v28H36z"/><path class="dossier d2" d="M48 152h220v26H48z"/><path class="dossier d1" d="M40 126h228v26H40z"/><path class="tranche" d="M60 139h70M66 165h84M56 192h60"/><path class="anse" d="M196 74h16a18 18 0 0 1 0 36h-16"/><path class="tasse" d="M108 58h90v40a28 28 0 0 1-28 28h-34a28 28 0 0 1-28-28z"/><path class="cafe" d="M114 58h78v8h-78z"/><path class="vapeur" d="M132 44c-12-14 12-20 0-36M154 44c-12-14 12-20 0-36M176 44c-12-14 12-20 0-36"/>',
 'parapluie': lambda: '<g class="nuage"><path d="M66 74a30 30 0 0 1 8-59 42 42 0 0 1 78-8 34 34 0 0 1 58 14 27 27 0 0 1 4 53z"/></g><path class="goutte" d="M84 88l-8 22M118 88l-8 22M152 88l-8 22M186 88l-8 22"/><path class="hampe2" d="M150 118v88a14 14 0 0 1-28 0"/><path class="toile a" d="M42 176a108 84 0 0 1 216 0c-12-12-28-12-36 0-12-14-26-14-36 0-12-14-60-14-72 0-10-14-24-14-36 0-8-12-24-12-36 0z"/><path class="toile b" d="M114 176c0-40 14-70 36-84 22 14 36 44 36 84-12-14-60-14-72 0z"/><path class="pointe" d="M150 92v-14"/>',
 'gens': lambda: ('<ellipse class="ombre-objet" cx="156" cy="218" rx="146" ry="8"/>'
    # une aînée et sa canne
    '<path class="peau" d="M37 96a17 17 0 1 0 34 0 17 17 0 0 0-34 0z"/><path class="gris" d="M35 96a19 19 0 0 1 37-7c-10 4-22 2-28-2-1 6-4 9-9 9zM30 82a9 9 0 1 1 14-8z"/><path class="h1" d="M54 114c20 0 27 12 28 30l6 70H22l6-70c1-18 8-30 26-30z"/><path class="canne" d="M92 214v-58a8 8 0 0 1 16 0"/><path class="bras1" d="M74 134l20 24"/>'
    # un parent et un enfant
    '<path class="peau2" d="M140 58a19 19 0 1 0 38 0 19 19 0 0 0-38 0z"/><path class="brun" d="M138 58c-2-26 40-30 42-2-8-2-14-6-18-12-6 8-14 12-24 14z"/><path class="h2" d="M159 80c22 0 30 12 30 32v44h-10v58h-17v-52h-6v52h-17v-58h-10v-44c0-20 8-32 30-32z"/><path class="bras2" d="M184 106l16 44"/>'
    '<path class="peau2" d="M200 134a14 14 0 1 0 28 0 14 14 0 0 0-28 0z"/><path class="brun" d="M198 134c0-20 30-20 32 0-10 0-16-3-20-7-3 4-7 7-12 7z"/><path class="h3" d="M214 150c14 0 19 8 19 20v18h-6v26h-10v-22h-6v22h-10v-26h-6v-18c0-12 5-20 19-20z"/>'
    # une personne en fauteuil roulant
    '<path class="peau" d="M250 114a16 16 0 1 0 32 0 16 16 0 0 0-32 0z"/><path class="roux" d="M248 116c-4-24 34-26 36-4-10 0-18-2-22-7-3 6-8 9-14 11z"/><path class="h4" d="M264 132c14 0 18 8 18 20v18h20l8 34h-14l-5-20h-41v-32c0-12 2-20 14-20z"/><circle class="roue" cx="262" cy="190" r="24"/><circle class="moyeu" cx="262" cy="190" r="5"/><circle class="roue r2" cx="298" cy="207" r="7"/><path class="dossier-f" d="M240 142v46h40"/>'),
 'boussole': lambda: '<path class="ombre-objet" d="M14 206h286l-14 12H30z"/><path class="b-carte" d="M18 96l72-20 70 20 70-20 68 20v110l-68-20-70 20-70-20-72 20z"/><path class="b-pli" d="M90 76l70 20v110l-70-20zM230 76l68 20v110l-68-20z"/><path class="b-courbe" d="M30 180c20-34 36-52 52-30s24 26 44 6 34-20 48 4M34 194c22-26 38-36 52-22s34 20 54 6M206 176c18-30 34-40 48-18s22 20 32 6M210 190c16-20 30-24 44-12s20 12 30 6"/><path class="b-route" d="M44 118c26 14 44-6 62 10M214 104c20 16 40 0 66 18"/><g transform="translate(152 98)"><circle class="b-boitier" r="74"/><path class="b-anneau" d="M-14-74a14 14 0 1 1 28 0"/><circle class="b-cadran" r="58"/><path class="b-graduation" d="M0-54v12M0 42v12M-54 0h12M42 0h12M-38-38l7 7M31 31l7 7M38-38l-7 7M-31 31l-7 7"/><g transform="rotate(32)"><path class="b-nord" d="M0-46L11 0H-11z"/><path class="b-nord2" d="M0-46L11 0H0z"/><path class="b-sud" d="M0 46L11 0H-11z"/><path class="b-sud2" d="M0 46L11 0H0z"/></g><circle class="b-axe" r="6"/><path class="b-reflet" d="M-46-20a50 50 0 0 1 34-28"/></g>',
 'valise': lambda: '<path class="etoiles" d="M40 40l4 10 10 4-10 4-4 10-4-10-10-4 10-4zM250 14l5 12 12 5-12 5-5 12-5-12-12-5 12-5zM280 96l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><path class="poignee" d="M112 84V60a14 14 0 0 1 14-14h48a14 14 0 0 1 14 14v24"/><rect class="valise" x="50" y="82" width="200" height="132" rx="18"/><path class="sangle" d="M88 82h18v132H88zM194 82h18v132h-18z"/><path class="boucle" d="M86 138h22v18H86zM192 138h22v18h-22z"/><path class="etiquette" d="M130 112h42v34h-42z"/><path class="coeur" d="M151 138l-9-9a5.500 5.500 0 0 1 9-7 5.500 5.500 0 0 1 9 7z"/>',
}


def objet(nom):
    return f'<svg class="objet o-{nom}" viewBox="0 -16 312 240" aria-hidden="true" focusable="false">{OBJETS[nom]()}</svg>'
