#!/usr/bin/env python3
"""Fabrique index.html à partir de outils.json. Pour ajouter un outil : une ligne dans outils.json, une image de 1200 × 750 dans images/, sa fiche dans reprendre.json, puis « python3 outils/construire.py »."""
import base64, hashlib, html, json, pathlib, re, sys
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent; sys.path.insert(0, str(ICI))
from dessins import objet, village
from triporteur import dans_la_rue
E = lambda t: html.escape(t, quote=True).replace(' :', '\u00a0:').replace(' ?', '\u00a0?').replace(' !', '\u00a0!').replace('« ', '«\u00a0').replace(' »', '\u00a0»').replace(' €', '\u00a0€')
CIEL = {'matin': '#ffd95a', 'eveil': '#d9cff7', 'clair': '#d3ecdf', 'envol': '#9fd3f5', 'midi': '#c3e1fa', 'zenith': '#ffc79b', 'bassin': '#7dd6d0', 'plein': '#2d3aa6', 'eclaircie': '#a8dc9c', 'orage': '#4b5478', 'doree': '#ffe3b3', 'soir': '#f8b69f', 'lagon': '#5fd0de', 'crepuscule': '#4d377f', 'nuit': '#12143c'}
CLASSE = {'plein': 'plein-jour'}
PLACE = {'matin': 0, 'eveil': .5, 'clair': 1, 'envol': 1.5, 'midi': 2, 'zenith': 2.25, 'bassin': 2.5, 'plein': 3, 'eclaircie': 3.4, 'orage': 4, 'doree': 4.6, 'soir': 5, 'lagon': 5.25, 'crepuscule': 5.5, 'nuit': 6}  # où chaque ciel tombe dans la journée dessinée par journee.js
VAGUES = ['M0 60C220 10 420 74 700 44S1180 6 1440 48V90H0z', 'M0 40c260 44 480-30 760 4s420 40 680-8V90H0z', 'M0 56C300 84 520 6 820 26s420 56 620 14V90H0z']
DEPOT = 'https://github.com/SandrineAnne/'
TOUS = json.loads((ICI / 'outils.json').read_text('utf-8'))
O = [o for o in TOUS if not o.get('toutLeJour')]  # un moment de la journée chacun
ASSISTANT = next(o for o in TOUS if o.get('toutLeJour'))  # l'assistant est généraliste : il est là toute la journée
DEMO = json.loads((ICI / 'assistant.json').read_text('utf-8'))
BAS = '<svg class="bas-fleche" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v15M5 13l7 7 7-7"/></svg>'
NBSP = chr(160)
DEPS = json.loads((ICI / 'departements.json').read_text('utf-8'))


def gestes(o):
    s = ''
    for i, (nom, u) in enumerate(o.get('liens') or [('Ouvrir l’outil', o['ouvrir'])]):
        cache = '' if o.get('liens') else f'<span class="cache"> {E(o["nom"])}</span>'
        s += f'<a class="bouton{"" if i else " plein"}" href="{u}">{E(nom)}{cache}</a>'
    if o.get('fichier'):
        d = f' download="{o["enregistrer"]}"' if o.get('enregistrer') else ''
        s += f'<a class="bouton" id="telecharger-{o["id"]}" href="{o["fichier"]}"{d}>{E(o.get("libelleFichier", "Télécharger"))}<span class="cache"> {E(o["nom"])}</span> <small>({E(o["poids"])})</small></a>'
    if o.get('film'):
        s += f'<a class="bouton" href="{o["film"]}">Voir le film<span class="cache"> {E(o["nom"])}</span> <small>({E(o["duree"])})</small></a>'
    if o.get('departements'):
        opts = ''.join(f'<option value="{f}">{E(n)}</option>' for f, n in DEPS)
        base = o['ouvrir'] + 'departements/'
        s += (f'<details class="choix" id="telecharger-{o["id"]}"><summary class="bouton">Télécharger<span class="cache"> {E(o["nom"])}</span></summary><div class="choix-dep"><label for="dep">Le fichier d’un département</label>'
              f'<select id="dep" data-base="{base}">{opts}</select><a class="bouton plein" id="dep-lien" href="{base}{DEPS[0][0]}" download>Télécharger ce département</a></div></details>')
    return s


def avec(o):
    """Avec ou sans IA : les mêmes étiquettes que sur le profil GitHub."""
    return '<ul class="avec">' + ''.join(f'<li><span aria-hidden="true">{s}</span> {E(t)}</li>' for s, t in o['ia']) + '</ul>'


DRAPEAU = '<i class="fr" aria-hidden="true"></i>'  # dessiné en CSS : Windows n'affiche pas l'emoji


def vedette(o):
    """L'affiche de l'IA choisie, avec son drapeau."""
    nom, dit = o['vedette']
    return f'<p class="vedette">{DRAPEAU}<span><span class="role">Guest star</span> <b>{E(nom)}</b> <span>{E(dit)}</span></span></p>'


def etat(o):
    """Où en est l'outil, et ce qui reste à savoir : les mêmes mots que dans son dépôt et sur le profil GitHub."""
    n, titre, reste = o['etat']
    return f'<p class="etat {n}"><b>{E(titre)}</b> {E(reste)}</p>'


def moment(i, o):
    suite = CIEL[O[i + 1]['ciel']] if i + 1 < len(O) else None
    detail = ''.join(f'<p class="detail">{E(o[k])}</p>' for k in ('sansFichier', 'note') if o.get(k))
    # La colline du moment suivant : elle reste en vue, collée au bas de l'écran, puis prend sa place.
    horizon = ''
    if suite:
        p = O[i + 1]; dit = re.match(r'.*?[.?!](?: »)?', p['moment']).group(0)
        horizon = (f'<a class="suite {CLASSE.get(p["ciel"], p["ciel"])}" href="#{p["id"]}"><svg viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="{VAGUES[i % 3]}"/></svg>'
                   f'<span class="suite-mots"><span class="ensuite">Ensuite, <b>{p["heure"].replace(" ", NBSP)}</b></span><strong>{E(p["court"])}</strong><span class="dit">{E(dit)}</span>{BAS}</span></a>')
    h, m = re.match(r'(\d+) h ?(\d*)', o['heure']).groups()
    return (f'<section class="moment {CLASSE.get(o["ciel"], o["ciel"])}" id="{o["id"]}" aria-labelledby="t-{o["id"]}"><div class="dedans"><div>'
            f'<p class="quand"><time datetime="{int(h):02d}:{m or "00"}">{o["heure"].replace(" ", chr(160))}</time> <span>{E(o["moment"])}</span></p><h2 id="t-{o["id"]}">{E(o["ressenti"])}</h2>'
            f'<div class="outil"><b>{E(o["nom"])}</b>{avec(o)}<p>{E(o["sert"])}</p>{etat(o)}</div><div class="gestes">{gestes(o)}</div>{detail}{reprendre(o)}</div>'
            f'<div class="scene"><div class="ecran"><img src="images/{o["image"]}" width="1200" height="750" alt="{E(o["alt"])}"{"" if i == 0 else " loading=" + chr(34) + "lazy" + chr(34)}></div>{objet(o["objet"])}</div></div>{horizon}</section>')


def assistant():
    """L'assistant de mairie, à part : quelques vraies questions, et ce qu'il en fait. Sans programme : des boutons radio et du CSS."""
    o = ASSISTANT; choix = reps = ''
    for i, d in enumerate(DEMO):
        choix += f'<input type="radio" name="question" id="q{i}"{" checked" if not i else ""}><label for="q{i}">{E(d["question"])}</label>'
        vue = f'<img src="images/assistant-exemple-{d["image"]}.webp" alt="" loading="lazy">' if d.get('image') else ''
        nom, u = d.get('document') or d['texte']
        reps += f'<div class="rep r{i}{"" if vue else " seule"}">{vue}<div><p class="dit">{E(d["reponse"])}</p><p><b>Le piège évité</b> {E(d["piege"])}</p><a href="{u}">{E(nom)}</a></div></div>'
    return (f'<section class="assistant" id="{o["id"]}" aria-labelledby="t-{o["id"]}"><div class="dedans"><div><p class="quand"><b>Toute la journée</b> <span>{E(o["moment"])}</span></p><h2 id="t-{o["id"]}">{E(o["ressenti"])}</h2>{vedette(o)}'
            f'<div class="outil"><b>{E(o["nom"])}</b>{avec(o)}<p>{E(o["sert"])}</p>{etat(o)}</div><div class="gestes"><a class="bouton plein" href="{o["ouvrir"]}">Trouver sa commune</a><a class="bouton" href="{o["film"]}">Voir le film<span class="cache"> {E(o["nom"])}</span> <small>({E(o["duree"])})</small></a></div>{reprendre(o)}</div>'
            f'<fieldset class="demo"><legend>Une question, pour voir ?</legend>{choix}{reps}<p class="mention">De vrais exemples, dans une commune inventée. Tout se relit avant d’envoyer.</p></fieldset></div></section>')


FICHES = {f['id'] for f in json.loads((ICI / 'mettre_a_jour.json').read_text('utf-8'))}
AILLEURS = {'assistant-mairie': '/Assistant-des-secretaires-de-mairies/#mettre-a-jour', 'grist-ia': '/mettre-a-jour/#autres', 'boussole': '/mettre-a-jour/#autres', 'donner-un-visage': '/mettre-a-jour/#autres'}


def reprendre(o):
    maj = f'/mettre-a-jour/#{o["id"]}' if o['id'] in FICHES else AILLEURS.get(o['id'])  # un site public, comme « Vivre dans », n'a rien à mettre à jour
    lien = f'<a href="{maj}">Déjà {"téléchargé" if o["id"] in FICHES else "installé"} ? Le mettre à jour<span class="cache"> : {E(o["nom"])}</span></a>' if maj else ''
    return f'<p class="reprendre">{lien}<a href="/reprendre/#{o["id"]}">L’installer ou le reproduire<span class="cache"> : {E(o["nom"])}</span></a><a href="#t-direct">Revenir à la liste</a></p>'


def direct():
    return f'<li class="tous"><a href="#{ASSISTANT["id"]}">{E(ASSISTANT["court"])}, avec {E(ASSISTANT["vedette"][0])} {DRAPEAU}</a></li>' + ''.join(f'<li><a href="{o.get("ouvrir") or o["liens"][0][1]}">{E(o["court"])}</a></li>' for o in O)


def jour():
    """Ce que journee.js raconte à chaque heure : minutes, heure écrite, phrase, adresse, nom, ciel."""
    L = []
    for o in O:
        h, m = re.match(r'(\d+) h ?(\d*)', o['heure']).groups()
        L.append([int(h) * 60 + int(m or 0), o['heure'].replace(' ', NBSP), html.unescape(E(o['moment'])), o.get('ouvrir') or o['liens'][0][1], o['court'], PLACE[o['ciel']]])
    return json.dumps(L, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


NUAGES = ''.join(f'<g class="nuage-c" data-x="{x}" data-v="{v}"><path transform="translate({x} {y}) scale({k})" d="M30 60a28 28 0 0 1 4-55 40 40 0 0 1 74-14 32 32 0 0 1 52 18 26 26 0 0 1 4 51z"/></g>' for x, y, k, v in ((560, 96, .9, 26), (1180, 60, .7, 40), (250, 300, .55, 18), (1420, 210, 1.05, 34)))
ARC = ''.join(f'<path d="M{800 - r} 900a{r} {r} 0 0 1 {2 * r} 0" style="stroke:{c}"/>' for r, c in ((640, '#e8604c'), (612, '#ff9d3c'), (584, '#ffd95a'), (556, '#5fb58a'), (528, '#4f8fd8'), (500, '#8d80c9')))
SCRIPT = "const d=document.getElementById('dep'),l=document.getElementById('dep-lien');if(d&&l){const m=()=>{l.href=d.dataset.base+d.value};d.addEventListener('change',m);m()}\n" + (ICI / 'journee.js').read_text('utf-8').replace('__JOUR__', jour())
css = (ICI / 'page.css').read_text('utf-8'); empreinte = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
page = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; script-src 'sha256-{empreinte}'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Sandrine">
<title>Des outils gratuits pour les communes</title>
<meta name="description" content="Une journée à la mairie, en plus tranquille. Des outils gratuits pour les communes et les intercommunalités : un clic les ouvre.">
<meta property="og:title" content="Une journée à la mairie, en plus tranquille"><meta property="og:description" content="Des outils gratuits pour les communes et les intercommunalités. Un clic les ouvre."><meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">
<meta property="og:url" content="https://sandrineanne.github.io/"><meta property="og:image" content="https://sandrineanne.github.io/images/partage.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>
{css}</style>
</head>
<body>
<a class="saut" href="#achat-juste">Aller aux outils</a>
<header class="ouverture" id="journee">
<svg class="arc-en-ciel" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{ARC}</svg>
<div class="soleil" aria-hidden="true"><i class="crateres"></i></div>
<svg class="nuages" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{NUAGES}</svg>
<svg class="gros-nuage" viewBox="-20 -60 240 130" aria-hidden="true"><path d="M30 60a28 28 0 0 1 4-55 40 40 0 0 1 74-14 32 32 0 0 1 52 18 26 26 0 0 1 4 51z"/></svg>
<div class="rue">{village('jour')}{village('nuitee')}{dans_la_rue()}</div>
<canvas class="ciel-vivant" aria-hidden="true"></canvas><div class="teinte"></div>
<input class="cache heure-jour" type="range" min="0" max="{len(O) - 1}" step="1" value="0" aria-label="L’heure de la journée" hidden>
<div class="heure" aria-hidden="true"><b>{O[0]["heure"].replace(" ", NBSP)}</b><span class="astuce" hidden>Faites glisser le soleil</span></div>
<div class="titre-jour dedans"><h1>Une journée à la mairie, en plus tranquille.</h1><p class="chapo">Des outils gratuits pour les communes et les intercommunalités.<span class="signe">Par <a href="{DEPOT[:-1]}">Sandrine</a>, fonctionnaire depuis 30 ans.</span></p><p class="vitrine"><a href="{DEPOT[:-1]}">Tous les outils en images</a> <a class="un-mot" href="/ecrire/"><svg width="24" height="28" viewBox="0 0 24 28" aria-hidden="true" focusable="false"><path d="M2 2h20v24H2z" fill="#fff" stroke="#8a93b5" stroke-width="2.400" stroke-dasharray="2 2"/><path d="M5 5h14v15H5z" fill="#ffd95a"/><path d="M12 17.500l-4.300-4.300a2.700 2.700 0 0 1 4.300-3.300 2.700 2.700 0 0 1 4.300 3.300z" fill="#c4412f"/></svg>Un mot<span> pour l’atelier</span>&nbsp;?</a></p></div>
<div class="recit"><div class="dedans"><p class="phrase">{E(O[0]["moment"])}</p><p class="gestes-jour"><a class="suivre" href="#{O[0]["id"]}">Suivre la journée{BAS}</a> <a class="ouvrir" href="{O[0]["ouvrir"]}">Ouvrir {E("« " + O[0]["court"] + " »")}</a></p></div></div>
<button class="lecture" type="button" hidden>Pause</button>
</header>
<nav class="direct" aria-labelledby="t-direct"><div class="dedans"><h2 id="t-direct">Ouvrir directement</h2><ul>{direct()}</ul></div></nav>
<main>
{assistant()}
{chr(10).join(moment(i, o) for i, o in enumerate(O))}
<section class="fin-journee" aria-labelledby="t-vrai"><div class="dedans vrai"><div><h2 id="t-vrai">Un retour du terrain, et l’outil s’ajuste.</h2>
<p>Un chiffre paraît faux, un mot n’est pas clair, il manque quelque chose ? <a class="bouton carte-postale" href="/ecrire/">Écrire une carte postale</a> <small>Sans compte. Avec un compte GitHub, <a href="{DEPOT}sandrineanne.github.io/issues">un ticket</a> marche aussi.</small></p>
<p>Le 17 novembre 2026, des défauts signalés le matin <a href="{DEPOT}fabriquer-et-maintenir-ses-outils/releases/tag/V0.1.1">étaient corrigés avant midi</a>. Sans délai garanti, mais sans devis ni contrat à attendre.</p>
<p id="ou-en-sont-les-outils">Chaque outil dit où il en est. « Utilisable dès maintenant » veut dire qu’il fonctionne et que ses limites sont écrites, pas qu’un juriste, un comptable public ou l’État l’a validé.</p>
<p>Ces outils sont construits avec l’IA et l’expérience de Sandrine, 30 ans en collectivité. Ils ne remplacent ni un expert, ni un juriste : tout se relit avant de s’en servir.</p>
<p><b>Avant de s’en servir au travail :</b> aucun nom ni information de santé dans une IA, l’avis du DPO et du RSSI avant d’installer un outil pour un service, et une personne qui décide, toujours. <a href="/mentions/#travail">Les trois règles, outil par outil</a>.</p></div>
<div class="plus"><h2>Pour aller plus loin</h2><ul>
<li><a href="/reprendre/">Installer ou reproduire les outils</a><span>Pour une DSI, une OPSN, une intercommunalité : tout sur son propre serveur, avec une commande.</span></li>
<li><a href="{DEPOT}fabriquer-et-maintenir-ses-outils">Fabriquer ses propres outils</a><span>Deux guides pour créer un outil avec l’IA, puis l’entretenir. La méthode sert chaque jour dans un département.</span></li>
<li><a href="/premiere-visite/">Première visite sur GitHub ?</a><span>Quoi regarder, quoi ignorer, où cliquer. Deux minutes, sans compte.</span></li>
<li><a href="/mettre-a-jour/">Mettre à jour un outil déjà téléchargé</a><span>Pas à pas, sans rien casser et sans perdre son travail.</span></li>
<li><a href="/fraicheur-des-outils/">Voir si les données des outils sont fraîches</a><span>Un robot relit les dates chaque jour.</span></li></ul></div></div>{village('nuitee')}</section>
</main>
<footer class="bas"><div class="dedans"><p>Logiciels libres et gratuits. <a href="{DEPOT[:-1]}">Les outils en images et leur code</a>. Cette page ne dépose aucun cookie et ne compte pas les visites. <a href="/mentions/">Mentions légales et données personnelles</a>.</p>
<p>Les mairies dessinées existent vraiment, dans le Loiret : elles sont redessinées d’après des photos (<a href="{DEPOT}SandrineAnne.github.io/blob/main/images/MAIRIES.md">lesquelles, auteurs et licences</a>) et n’ont pas de lien avec les outils.</p>
<p>Photos visibles dans les écrans : mairies, <a href="{DEPOT}Assistant-des-secretaires-de-mairies/blob/main/images/mairies/CREDITS.md">auteurs et licences</a> ; bateaux de Loire à Jargeau, Roulex_45, <a href="https://creativecommons.org/licenses/by-sa/3.0/deed.fr">CC BY-SA 3.0</a>.</p></div></footer>
<script>{SCRIPT}</script>
</body>
</html>
'''
(RACINE / 'index.html').write_text(page, 'utf-8'); print('index.html', len(page) // 1024, 'Ko')

# Une page par film : le film, ses boutons, et le même contenu en texte. Pour en ajouter un : films/<id>.mp4, films/<id>.webp et quelques lignes dans films.json.
milliers = lambda x: re.sub(r'(?<=\d) (?=\d{3})', NBSP, x)
css_film = (ICI / 'film.css').read_text('utf-8')
for f in json.loads((ICI / 'films.json').read_text('utf-8')):
    o = next(x for x in TOUS if x['id'] == f['outil']); mo = round((RACINE / f'films/{f["id"]}.mp4').stat().st_size / 1e6)
    boutons = ''.join(f'<a class="bouton{" plein" if i == 0 else ""}" href="{u}">{E(n)}</a>' for i, (n, u) in enumerate(o.get('liens') or [('Ouvrir l’outil', o['ouvrir'])]))
    if o.get('fichier') and not o.get('enregistrer'): boutons += f'<a class="bouton" href="{o["fichier"]}">{E(o.get("libelleFichier", "Télécharger"))}</a>'
    (RACINE / f'films/{f["id"]}.html').write_text(f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; media-src 'self'; font-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Le film : {E(f["titre"])}</title>
<meta name="description" content="{E(o["sert"])} Un film de {E(o["duree"])}.">
<meta property="og:title" content="{E(f["titre"])} : le film"><meta property="og:description" content="{E(o["sert"])}"><meta property="og:type" content="video.other"><meta property="og:url" content="https://sandrineanne.github.io/films/{f["id"]}.html"><meta property="og:image" content="https://sandrineanne.github.io/films/{f["id"]}.webp">
<link rel="icon" href="../images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>
{css_film}</style>
</head>
<body>
<main>
<a class="retour" href="../#{o["id"]}">Retour à la journée</a>
<h1>{E(f["titre"])}</h1>
<p class="duree">Le film, en {E(o["duree"])}. Tout se comprend aussi sans le son.</p>
<video controls preload="metadata" playsinline poster="{f["id"]}.webp" width="1280" height="720" aria-label="Le film : {E(f["titre"])}, {E(o["duree"])}"><source src="{f["id"]}.mp4" type="video/mp4"><a href="{f["id"]}.mp4">Télécharger le film</a></video>
<div class="gestes">{boutons}<a class="bouton" href="{f["id"]}.mp4" download>Télécharger le film&nbsp;<small>({mo} Mo)</small></a></div>
<details><summary>Lire le film en texte</summary><ol>
{"".join(f"<li><b>{E(a)}{'' if a[-1] in '?!…' else '.'}</b> {milliers(E(b))}</li>" for a, b in f["texte"])}
</ol></details>
<p class="duree"><a href="/mentions/">Mentions légales et données personnelles</a></p>
</main>
</body>
</html>
''', 'utf-8'); print(f'films/{f["id"]}.html')

# La page « Utiliser, installer, reproduire ».
import reprendre
reprendre.fabriquer()

import ecrire
ecrire.fabriquer()

# Qui publie, qui héberge, ce que deviennent les données, et les trois règles avant de s'en servir au travail.
import mentions
mentions.fabriquer()
import mettre_a_jour
mettre_a_jour.fabriquer()
import premiere_visite
premiere_visite.fabriquer()
