"""Le triporteur de Sandrine. Une seule source pour la page des outils (il roule dans la rue, voir journee.js) et pour les images du profil GitHub."""
import math, re

ENCRE, JAUNE, CORAIL, CIEL, VERT = '#1b1e55', '#ffd95a', '#e8503a', '#2d8fd5', '#1d7a63'

# Les jambes : hanche, genou, pédale. Les angles sont calculés pour un tour, puis joués en boucle pendant le trajet.
HANCHE, PEDALIER, MANIV, CUISSE, TIBIA = (-40, -96), (-14, -34), 14, 41, 42


def jambe(a):
    px, py = PEDALIER[0] + MANIV * math.cos(a), PEDALIER[1] + MANIV * math.sin(a); dx, dy = px - HANCHE[0], py - HANCHE[1]; d = min(math.hypot(dx, dy), CUISSE + TIBIA - .5)
    c = math.atan2(dy, dx) - math.acos((CUISSE ** 2 + d ** 2 - TIBIA ** 2) / (2 * CUISSE * d)); gx, gy = HANCHE[0] + CUISSE * math.cos(c), HANCHE[1] + CUISSE * math.sin(c)
    return math.degrees(c), math.degrees(math.atan2(py - gy, px - gx) - c)


def tour(nom, k, decal):
    return f'@keyframes {nom}{{' + ''.join(f'{i * 100 / 12:.4g}%{{transform:rotate({jambe(decal + i * math.pi / 6)[k]:.1f}deg)}}' for i in range(13)) + '}'


def une_jambe(n, decal, couleur, pied):
    c, t = jambe(decal)
    return (f'<g transform="translate({HANCHE[0]} {HANCHE[1]})"><g class="roule cu{n}" style="transform:rotate({c:.1f}deg)"><path d="M0 0H{CUISSE}" stroke="{couleur}" stroke-width="15" stroke-linecap="round"/>'
            f'<g transform="translate({CUISSE} 0)"><g class="roule ti{n}" style="transform:rotate({t:.1f}deg)"><path d="M0 0H{TIBIA - 6}" stroke="{couleur}" stroke-width="12" stroke-linecap="round"/><path d="M{TIBIA - 3} 4v-17" stroke="{pied}" stroke-width="11" stroke-linecap="round"/></g></g></g></g>')


def roue(x, r):
    rais = ''.join(f'<path d="M0 0L{(r - 3) * math.cos(a):.1f} {(r - 3) * math.sin(a):.1f}"/>' for a in [i * math.pi / 4 for i in range(8)])
    return f'<g transform="translate({x} {-r})"><g class="tourne" stroke="#c9cde0" stroke-width="2">{rais}</g><circle r="{r - 3}" fill="none" stroke="{ENCRE}" stroke-width="7"/><circle r="5" fill="{ENCRE}"/></g>'


def triporteur():
    s = une_jambe(2, math.pi, '#12143c', '#8f2c1c')
    s += roue(-84, 32)
    # la bobine, sur le porte-bagages
    s += f'<path d="M-120-74h54M-84-34l-14-38" stroke="{ENCRE}" stroke-width="6" stroke-linecap="round" fill="none"/><path d="M-120-84c-30 22-36 80-46 122" fill="none" stroke="{CORAIL}" stroke-width="5.500" stroke-linecap="round"/><g transform="translate(-96 -100)"><path d="M-24-22h48v44h-48z" fill="{CORAIL}"/><path d="M-24-12h48M-24-2h48M-24 8h48" stroke="#b93522" stroke-width="3"/><rect x="-31" y="-31" width="62" height="11" rx="4" fill="#fff3d6"/><rect x="-31" y="20" width="62" height="11" rx="4" fill="#fff3d6"/></g>'
    # le cadre
    s += f'<path d="M-84-32L-14-34-40-86M-14-34L36-60M-40-80L30-74" fill="none" stroke="{VERT}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><path d="M-56-90h30" stroke="{ENCRE}" stroke-width="10" stroke-linecap="round"/><circle cx="-14" cy="-34" r="8" fill="{ENCRE}"/>'
    # ce qui dépasse de la caisse : plan roulé, règle, clé, ciseaux, crayon
    s += ('<g class="saute"><g transform="rotate(-14 52 -100)"><rect x="44" y="-172" width="17" height="86" rx="8" fill="#fff"/><path d="M44-160h17M44-150h17" stroke="#8fb4cf" stroke-width="3"/></g>'
          f'<g transform="rotate(9 84 -100)"><rect x="74" y="-186" width="16" height="100" rx="3" fill="{VERT}"/><path d="M74-176h7M74-164h7M74-152h7M74-140h7M74-128h7" stroke="#fff" stroke-width="2.5"/></g>'
          f'<g transform="rotate(26 108 -100)" fill="none" stroke="{ENCRE}" stroke-width="7" stroke-linecap="round"><path d="M108-92v-34"/><circle cx="99" cy="-139" r="10"/><circle cx="118" cy="-139" r="10"/></g>'
          f'<g transform="rotate(-4 66 -100)"><path d="M64-90v-40" stroke="{CIEL}" stroke-width="13"/><path d="M57.500-130h13l-6.500-15z" fill="#f0c39c"/></g></g>')
    s += roue(82, 27)
    s += (f'<path d="M18-100h122l-12 62H34z" fill="{CORAIL}"/><path d="M18-100h122l-2.700 14H22z" fill="#b93522"/><path d="M80-46l-13-13a8 8 0 0 1 13-10 8 8 0 0 1 13 10z" fill="#fff"/>'
          f'<path d="M14-74l-6-44M-2-120h20" stroke="{ENCRE}" stroke-width="7" stroke-linecap="round"/>')
    s += une_jambe(1, 0, ENCRE, CORAIL)
    # la personne, penchée vers l'avant
    s += (f'<g class="corps"><path d="M-40-96L-12-148" stroke="{CIEL}" stroke-width="34" stroke-linecap="round"/><path d="M-55-112l31 16M-47-127l31 16M-38-142l31 16" stroke="#fff" stroke-width="5"/>'
          f'<path class="echarpe" d="M-8-164c-20-10-34 6-54-4s-30 2-44-6c6 14 2 16 6 24 14 4 26-6 44 2s34-6 48 2z" fill="{CORAIL}"/>'
          '<g class="cheveux"><path d="M-8-186c-14-8-24 2-36-4s-20 0-28-4c2 10 8 14 16 15-4 2-8 2-12 1 10 12 24 8 34 4 12-4 20 0 28-2z" fill="#5a2f22"/></g><circle cx="8" cy="-184" r="20" fill="#e3a981"/><path d="M-12-188c-2 10 0 18 6 23 4-6 5-14 4-22z" fill="#5a2f22"/>'
          '<path d="M12-176c5 5 11 3 13-2" fill="none" stroke="#7a3b22" stroke-width="3" stroke-linecap="round"/><circle cx="18" cy="-187" r="2.600" fill="#1b1e55"/>'
          f'<path d="M-14-184a22 22 0 0 1 43-7c-14 1-29 3-43 7z" fill="#fff"/><path d="M-8-196l30-8" stroke="{CORAIL}" stroke-width="5" stroke-linecap="round"/>'
          f'<path d="M-14-146L8-128 10-120" fill="none" stroke="{CIEL}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><circle cx="12" cy="-119" r="7" fill="#e3a981"/></g>')
    return s


# Pour la page : la lampe de nuit et le parapluie, que journee.js montre quand il fait nuit ou qu'il pleut.
PHARE = '<g class="phare"><path d="M138-89L272-72V4H204L137-79z" fill="url(#t-lueur)"/><circle cx="140" cy="-84" r="7" fill="#fff3cc"/></g><linearGradient id="t-lueur"><stop offset="0" stop-color="#ffe9a3" stop-opacity=".85"/><stop offset="1" stop-color="#ffe9a3" stop-opacity="0"/></linearGradient>'
PARAPLUIE = (f'<g class="parapluie"><path d="M-24-140L0-238" stroke="{ENCRE}" stroke-width="5" stroke-linecap="round"/><path d="M-88-214C-78-292 80-300 96-226c-14-12-34-10-46 2-14-14-36-13-48 0-14-12-34-10-46 3-10-9-28-7-44 7z" fill="{CORAIL}"/>'
             f'<path d="M4-272C-24-262-42-240-44-211c12-13 32-15 46-3 12-13 34-14 48 0C50-242 34-264 4-272z" fill="#fff" opacity=".28"/></g>')


def dans_la_rue():
    """Le triporteur de la page : des noms de classes à lui, pour ne rien prendre au style des autres dessins."""
    s = re.sub(r'class="([^"]+)"', lambda m: 'class="' + ' '.join('t-' + c for c in m[1].split()) + '"', triporteur())
    s = re.sub(r'<path d="M-120-84c-30[^>]*/>', '', s)  # le fil de la bobine : la page le tend jusqu'à la route
    return f'<i class="fil" aria-hidden="true"></i><svg class="trip" viewBox="-160 -215 320 222" aria-hidden="true">{PHARE}<path d="M-120-84c-26 20-34 60-38 86" fill="none" stroke="{CORAIL}" stroke-width="5.500" stroke-linecap="round"/>{s}{PARAPLUIE}</svg>'
