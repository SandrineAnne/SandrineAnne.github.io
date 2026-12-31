"""Fabrique ecrire/index.html : la carte postale, pour un retour sans compte. Les timbres viennent de ecrire.json. Appelé par construire.py.
La carte part dans une base Grist par son formulaire public : ce lien permet d'écrire une réponse, jamais de lire la base."""
import base64, hashlib, html, json, math, pathlib, re
from dessins import OBJETS, village
from triporteur import dans_la_rue, tour, triporteur
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent; D = json.loads((ICI / 'ecrire.json').read_text('utf-8')); T = D['timbres']
E = lambda t: html.escape(t, quote=True).replace(' :', '\u00a0:').replace(' ?', '\u00a0?').replace(' !', '\u00a0!').replace('« ', '«\u00a0').replace(' »', '\u00a0»')
SIMPLE = f'https://docs.getgrist.com/forms/{D["cle"]}/{D["formulaire"]}'
A_PART = {
    'bobine': '<path d="M86 30h140v26H86zM86 178h140v26H86z" fill="#a34f24"/><path d="M104 56h104v122H104z" fill="#e8503a"/><path d="M104 74l104-10M104 94l104-10M104 114l104-10M104 134l104-10M104 154l104-10M104 174l104-10" stroke="#b93522" stroke-width="5"/><path d="M208 160c40 0 20 44 58 40" fill="none" stroke="#e8503a" stroke-width="6" stroke-linecap="round"/><path d="M250 214l44-150" stroke="#1b1e55" stroke-width="7" stroke-linecap="round"/><path d="M288 84l3-10" stroke="#f7c9bd" stroke-width="3" stroke-linecap="round"/>',
    'triporteur': f'<g transform="translate(170 214) scale(.92)">{triporteur()}</g>',
    'manque': '<path d="M60 40h192a16 16 0 0 1 16 16v128a16 16 0 0 1-16 16H60a16 16 0 0 1-16-16V56a16 16 0 0 1 16-16z" fill="#fff" stroke="#7f9cc4" stroke-width="7" stroke-dasharray="18 13" stroke-linecap="round"/><text x="156" y="158" text-anchor="middle" style="font:400 118px \'Young Serif\',serif" fill="#c4412f">?</text>'}
dessin = lambda o: f'<svg class="objet" viewBox="0 -16 312 240" aria-hidden="true" focusable="false">{A_PART[o] if o in A_PART else OBJETS[o]()}</svg>'
SOMBRE = {'#6d779b', '#8a6fb8', '#3a4090'}


def timbre(t):
    marque = ' --marque:#fff;' if t['ciel'] in SOMBRE else ''
    return (f'<label class="pose"><input type="radio" name="outil" value="{t["id"]}" aria-label="{E(t["nom"])}"><span class="timbre" aria-hidden="true"><span class="art" style="--ciel:{t["ciel"]};{marque}">{dessin(t["objet"])}<b>0,00 €</b></span><span>{E(t["court"])}</span></span></label>')


def pot(valeur, couleur, coche=''):
    i = re.sub(r'\W', '', valeur).lower()
    return (f'<label class="pot" style="--c:{couleur}"><input type="radio" name="nature" value="{valeur}"{coche}><svg viewBox="0 0 44 46" aria-hidden="true"><clipPath id="p-{i}"><path d="M6 20h32l3 7v11a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6V27z"/></clipPath><g clip-path="url(#p-{i})"><path d="M0 16h44v30H0z" fill="#dfe8f6"/><rect class="niveau" y="22" width="44" height="24" fill="{couleur}"/></g>'
            f'<path d="M6 20h32l3 7v11a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6V27z" fill="none" stroke="#1b1e55" stroke-width="2.500"/><path d="M11 9h22v10H11z" fill="#1b1e55"/><path d="M9 32v6" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".75"/></svg>{valeur}</label>')


def style():
    p = (ICI / 'page.css').read_text('utf-8'); dessins = p[p.index('/* Le village */'):p.index('/* Les objets */')] + re.search(r'/\* Les objets \*/.*?(?=\n\n|\n/\*|\n@media)', p, re.S)[0]
    jambes = ''.join(tour(n, k, d) for n, k, d in (('cu1', 0, 0), ('ti1', 1, 0), ('cu2', 0, math.pi), ('ti2', 1, math.pi)))
    return (ICI / 'ecrire.css').read_text('utf-8') + dessins + jambes


def page():
    donnees = [{k: t[k] for k in ('id', 'ref', 'nom', 'court', 'carte', 'image', 'vide', 'depot', 'ciel') if k in t} for t in T]
    enveloppe = '<svg class="enveloppe" viewBox="0 0 74 52" aria-hidden="true"><path d="M2 2h70v48H2z" fill="#ffd95a"/><path d="M2 2l35 28L72 2" fill="none" stroke="#b98a00" stroke-width="2.500"/><path d="M58 6h10v11H58z" fill="#c4412f"/></svg>'
    script = f'const T={json.dumps(donnees, ensure_ascii=False)},ENVOI="https://docs.getgrist.com/api/s/{D["cle"]}/tables/Retours/records",SIMPLE="{SIMPLE}",ENVELOPPE={json.dumps(enveloppe)};\n' + (ICI / 'ecrire.js').read_text('utf-8').replace('</', '<\\/')
    empreinte = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; script-src 'sha256-{empreinte}'; connect-src https://docs.getgrist.com; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Un petit mot pour l’atelier</title>
<meta name="description" content="Un défaut, une idée, un bravo sur un outil : une carte postale à remplir, sans compte à créer.">
<meta property="og:title" content="Un petit mot pour l’atelier ?"><meta property="og:description" content="Un défaut, une idée, un bravo : une carte postale à remplir, sans compte, sans Cerfa."><meta property="og:type" content="website"><meta property="og:url" content="https://sandrineanne.github.io/ecrire/"><meta property="og:image" content="https://sandrineanne.github.io/images/carte-postale.png">
<link rel="icon" href="../images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>{style()}</style>
</head>
<body>
<a class="saut" href="#message">Aller au message</a>
<header class="haut dedans"><a class="retour" href="../">Tous les outils</a><h1 id="titre" tabindex="-1">Un petit mot pour l’atelier&nbsp;?</h1><p class="chapo" id="chapo">Un défaut, une idée, un bravo&nbsp;: tout tient sur une carte. Sans compte, sans Cerfa, et sans tampon en trois exemplaires.</p></header>
<main class="dedans">
<noscript><p>Cette carte a besoin de JavaScript. <a href="{SIMPLE}">Le formulaire tout simple</a> marche aussi.</p></noscript>
<form id="f" novalidate autocomplete="off"><div class="etabli">
<fieldset class="carnet"><legend>Choisir un timbre</legend><p>Un timbre, un outil. Il se clique, ou se glisse sur la carte. Un bravo peut partir sans.</p><div class="planche">{''.join(timbre(t) for t in T)}</div></fieldset>
<div><div class="scene"><div class="carte" id="carte">
<section class="face verso" id="verso" aria-label="Le message"><div class="fond"><div class="gauche"><label class="cher" for="message">Cher atelier,</label><div class="ecrit"><div class="dessous" aria-hidden="true"></div><textarea id="message" maxlength="2000" placeholder="j’ai voulu imprimer la fiche, et là…" aria-describedby="signe"></textarea></div><p class="signe" id="signe">Signé&nbsp;: quelqu’un de bien, qui reste anonyme.</p></div>
<div class="droite"><div class="coin"><svg class="cachet" viewBox="0 0 190 96" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.500"><circle cx="48" cy="48" r="44"/><circle cx="48" cy="48" r="29"/><path d="M98 22c14-9 26 9 40 0s26 9 40 0M98 39c14-9 26 9 40 0s26 9 40 0M98 56c14-9 26 9 40 0s26 9 40 0M98 73c14-9 26 9 40 0s26 9 40 0"/></g><path id="arc" d="M14 50a34 34 0 0 1 68 0" fill="none"/><text style="font-size:10px"><textPath href="#arc" startOffset="50%" text-anchor="middle">L’ATELIER</textPath></text><text id="jour" x="48" y="52" text-anchor="middle" style="font-size:8.500px"></text></svg><button type="button" class="emplacement" id="place" aria-label="Emplacement du timbre">Coller le timbre ici</button></div>
<p class="adresse">L’atelier de Sandrine<br>entre la mairie et le café<br>Loiret</p>
<label class="ligne" for="ou">Où ça se passe&nbsp;? <input id="ou" maxlength="200" placeholder="une page, un bouton (facultatif)"></label><button type="button" class="bt petit montrer" id="montrer" hidden>Montrer l’endroit sur la photo</button>
<label class="ligne" for="version">Version, si elle se voit <input id="version" maxlength="60" placeholder="facultatif"></label></div></div></section>
<section class="face recto" id="recto" aria-label="La photo de l’outil"><button type="button" class="vue" id="vue" hidden aria-label="Planter la punaise : cliquer, ou utiliser les flèches du clavier" aria-describedby="dit-punaise"><img id="photo" alt=""><svg class="punaise" id="punaise" viewBox="0 0 46 58" aria-hidden="true"><path d="M23 34v22" stroke="#6c7698" stroke-width="3.500" stroke-linecap="round"/><path d="M12 34h22l-4-9V12H16v13z" fill="#c4412f"/><ellipse cx="23" cy="10" rx="14" ry="7" fill="#e8604c"/><ellipse cx="19" cy="8" rx="5" ry="2.200" fill="#fff" opacity=".6"/></svg></button><div class="sans-vue" id="sans-vue"></div><div class="baisers"><p id="depuis"></p><p id="dit-punaise" aria-live="polite"></p></div></section>
</div></div>
<div class="gomme" id="gomme" hidden><svg viewBox="0 0 52 36" aria-hidden="true"><path d="M8 20L24 4h22L30 20z" fill="#f6bccb"/><path d="M8 20h22v12H8z" fill="#ee94ab"/><path d="M30 20L46 4v12L30 32z" fill="#d9718c"/><path d="M8 20h9v12H8z" fill="#8fb4e8"/></svg><p id="dit-gomme" role="status"></p><button type="button" class="bt petit" id="gommer">Gommer</button><button type="button" class="bt petit" id="laisser">Ce n’en est pas une</button></div>
<div class="pupitre"><fieldset class="encres"><legend>Choisir l’encre</legend><div class="pots">{pot('Ça coince', '#a92d1c')}{pot('Une idée', '#2338a8', ' checked')}{pot('Un bravo', '#17694f')}</div></fieldset>
<div class="boutons"><button type="button" class="bt" id="tourner" aria-pressed="false">Retourner la carte</button><button class="bt plein" id="poster">Poster la carte</button></div><p class="mot-encre" id="reste" aria-live="polite"></p>
<p class="notice">Le message sert à corriger les outils. Il part dans une base privée chez Grist, aux États-Unis, et il est effacé au bout d’un an. N’y mettre aucun nom. <a href="/mentions/#carte">Qui le lit, et comment l’effacer</a></p></div>
<div class="avis" id="avis" hidden><p class="erreur" id="err" role="alert"></p><div class="choix" id="choix"></div></div></div></div></form>
<section id="arrivee" hidden aria-label="La carte est arrivée"><ul class="casier">{''.join(f'<li><div class="trou"></div><b>{E(t["court"])}</b></li>' for t in T)}</ul>
<ol class="suite"><li><b>La carte est lue.</b>Le message d’origine ne sort pas du casier. Pas de réponse personnelle&nbsp;: la carte est anonyme, et le triporteur n’a rien vu.</li><li><b>S’il y a de quoi faire, un ticket s’ouvre.</b>Il est public, relu, et sans aucun nom. <a id="tickets" href="https://github.com/SandrineAnne">Voir les tickets</a>.</li><li><b>L’outil s’ajuste.</b>Sans délai garanti. Mais c’est déjà arrivé avant midi.</li></ol>
<p class="fin boutons"><button type="button" class="bt plein" id="encore">Écrire une autre carte</button><a class="bt" href="../">Revenir aux outils</a></p>
<div class="coulisses"><div><h2>Et derrière la carte, il y a une base Grist.</h2><p>Un tableur en ligne, libre, qui ne demandait qu’à sortir de ses cases. Avec une IA pour dessiner, il devient un casier de tri, des enveloppes et un coup de tampon. La carte, les timbres et la gomme viennent du même atelier.</p><p>L’IA a construit l’outil. Elle aide aussi parfois à corriger, à partir d’un message relu et sans aucun nom.</p><p class="boutons"><a class="bt plein" href="/Construire-base-Grist-avec-un-LLM/">Essayer des bases Grist</a><a class="bt" href="https://github.com/SandrineAnne/Construire-base-Grist-avec-un-LLM">Apprendre à en faire une</a></p></div>
<figure><img src="../images/casier-grist.webp" width="1200" height="800" loading="lazy" alt="Le casier dans Grist : une case par outil, des enveloppes à lire et des tickets ouverts, et la carte sélectionnée à droite."><figcaption>Le vrai casier, avec des cartes inventées.</figcaption></figure></div></section>
</main>
<div class="rue" id="rue">{village('jour')}{dans_la_rue()}</div>
<footer class="bas"><div class="dedans"><p>La carte part dans une base Grist privée, hébergée par Grist (docs.getgrist.com), sans nom ni adresse. Cette page ne dépose aucun cookie et ne compte pas les visites. <a href="/mentions/">Mentions légales et données personnelles</a>.</p><p><a href="{SIMPLE}">Le même formulaire, tout simple</a>. Avec un compte GitHub, <a href="https://github.com/SandrineAnne/SandrineAnne.github.io/issues">un ticket</a> marche aussi. <a href="https://github.com/SandrineAnne/SandrineAnne.github.io/blob/main/images/MAIRIES.md">Les mairies dessinées</a>.</p></div></footer>
<script>{script}</script>
</body>
</html>
'''


def fabriquer():
    (RACINE / 'ecrire').mkdir(exist_ok=True); p = page(); (RACINE / 'ecrire/index.html').write_text(p, 'utf-8'); print('ecrire/index.html', len(p) // 1024, 'Ko,', len(T), 'timbres')
