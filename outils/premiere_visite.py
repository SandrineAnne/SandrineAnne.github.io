"""Fabrique premiere-visite/index.html : GitHub expliqué à qui n'y est jamais venu. Chaque dépôt y renvoie, en haut. Appelé par construire.py."""
import html, pathlib
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent
E = lambda t: html.escape(t, quote=True).replace(' :', '\u00a0:').replace(' ?', '\u00a0?').replace(' !', '\u00a0!').replace('« ', '«\u00a0').replace(' »', '\u00a0»')
REPERES = [('Le nom de l’outil', 'On est sur la page d’un outil. Une page, un outil.'),
           ('La liste des fichiers', 'Ce sont les pièces de l’outil. Pour l’utiliser, on peut l’ignorer.'),
           ('Le bouton vert « Code »', 'Il sert aux informaticiens. Nos boutons sont plus bas, en grand.'),
           ('Le texte, plus bas', 'C’est là que tout s’explique, avec des images. Il suffit de descendre.'),
           ('L’adresse de l’outil', 'Souvent là, à droite, sur un ordinateur. Un clic, et l’outil s’ouvre.'),
           ('« Issues »', 'Les remarques de tout le monde, et les réponses. On peut lire sans compte.')]
MOTS = [('Un dépôt', 'Le dossier d’un outil, ouvert à tous.'), ('Un README', 'Le mode d’emploi : le texte qui s’affiche sous les fichiers.'), ('Du code', 'La recette de l’outil. Personne n’est obligé de la lire.'),
        ('Un commit', 'Une modification, avec sa date et sa raison.'), ('Une version', 'L’outil tel qu’il était un jour donné. Le plus grand numéro est le plus récent.'), ('Une licence libre', 'Le droit de s’en servir, de le copier et de l’adapter, gratuitement.'),
        ('Un fork', 'Une copie à soi, pour l’adapter sans toucher à l’original.'), ('Une issue, ou ticket', 'Une remarque écrite en public.')]
# Une page de dépôt simplifiée, dessinée ici : ni logo ni capture.
DESSIN = '''<svg viewBox="0 0 760 520" role="img" aria-label="Une page de dépôt simplifiée, avec six repères numérotés, expliqués à côté.">
<rect x="2" y="2" width="756" height="516" rx="18" fill="#fff" stroke="#1b1e55" stroke-width="4"/><path d="M2 58V20A18 18 0 0 1 20 2h720a18 18 0 0 1 18 18v38z" fill="#1b1e55"/>
<rect x="28" y="22" width="190" height="16" rx="8" fill="#ffd95a"/><g fill="#cfd4ee"><rect x="28" y="80" width="62" height="12" rx="6"/><rect x="112" y="80" width="62" height="12" rx="6"/><rect x="196" y="80" width="62" height="12" rx="6"/></g><path d="M112 102h62" stroke="#e8503a" stroke-width="4" stroke-linecap="round"/>
<rect x="28" y="124" width="500" height="128" rx="10" fill="#f3f5fb" stroke="#cfd4ee" stroke-width="2"/><g fill="#b9c0e2"><rect x="60" y="142" width="110" height="10" rx="5"/><rect x="60" y="168" width="150" height="10" rx="5"/><rect x="60" y="194" width="90" height="10" rx="5"/><rect x="60" y="220" width="130" height="10" rx="5"/></g><g fill="#8aa0d8"><rect x="42" y="142" width="11" height="10" rx="2"/><rect x="42" y="168" width="11" height="10" rx="2"/><rect x="42" y="194" width="11" height="10" rx="2"/><rect x="42" y="220" width="11" height="10" rx="2"/></g>
<rect x="436" y="134" width="80" height="28" rx="7" fill="#2f8f5b"/><rect x="452" y="143" width="48" height="10" rx="5" fill="#fff"/>
<rect x="28" y="274" width="500" height="222" rx="10" fill="#fff" stroke="#1d7a63" stroke-width="4"/><rect x="50" y="296" width="240" height="20" rx="6" fill="#1b1e55"/><g><rect x="50" y="332" width="106" height="32" rx="8" fill="#ffd95a"/><rect x="164" y="332" width="106" height="32" rx="8" fill="#1b1e55"/><rect x="278" y="332" width="106" height="32" rx="8" fill="#1d7a63"/><rect x="392" y="332" width="106" height="32" rx="8" fill="#c4412f"/></g><g fill="#cfd4ee"><rect x="50" y="382" width="440" height="10" rx="5"/><rect x="50" y="402" width="400" height="10" rx="5"/><rect x="50" y="422" width="430" height="10" rx="5"/></g><rect x="50" y="444" width="200" height="40" rx="8" fill="#d3ecdf"/><rect x="262" y="444" width="200" height="40" rx="8" fill="#d9cff7"/>
<g fill="#cfd4ee"><rect x="556" y="130" width="170" height="10" rx="5"/><rect x="556" y="150" width="140" height="10" rx="5"/></g><rect x="556" y="178" width="170" height="12" rx="6" fill="#2d3aa6"/>
''' + ''.join(f'<g transform="translate({x} {y})"><circle r="19" fill="#e8503a" stroke="#fff" stroke-width="4"/><text y="7" text-anchor="middle" font-family="Figtree,sans-serif" font-size="20" font-weight="800" fill="#fff">{n}</text></g>' for n, x, y in ((1, 246, 30), (2, 300, 188), (3, 536, 134), (4, 536, 300), (5, 736, 206), (6, 143, 128))) + '</svg>'


def page():
    css = (ICI / 'reprendre.css').read_text('utf-8')
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Première visite sur GitHub ?</title>
<meta name="description" content="GitHub en deux minutes, pour qui n’y est jamais venu : quoi regarder, quoi ignorer, où cliquer.">
<meta property="og:title" content="Première visite sur GitHub ?"><meta property="og:description" content="Quoi regarder, quoi ignorer, où cliquer. Deux minutes, sans compte."><meta property="og:type" content="website"><meta property="og:url" content="https://sandrineanne.github.io/premiere-visite/">
<link rel="icon" href="../images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>
{css}
header {{ padding-bottom:48px }} h1 {{ font-size:clamp(2.3rem, 5vw, 4rem) }}
.calme {{ list-style:none; padding:0; margin-top:30px; display:grid; grid-template-columns:repeat(3, 1fr); gap:28px }} .calme b {{ display:block; font-size:1.25rem; margin-bottom:4px }} .calme li {{ border-top:3px solid #1b1e55; padding-top:14px }}
.plan {{ display:grid; grid-template-columns:1.25fr 1fr; gap:clamp(24px, 4vw, 56px); align-items:center; margin-top:34px }} .plan svg {{ width:100%; height:auto }} .reperes {{ list-style:none; counter-reset:r; padding:0; display:grid; gap:16px }} .reperes li {{ counter-increment:r; position:relative; padding-left:54px }} .reperes li::before {{ content:counter(r); position:absolute; left:0; top:2px; width:38px; height:38px; border-radius:50%; background:#c4412f; color:#fff; font-weight:800; display:grid; place-items:center }} .reperes b {{ display:block; font-size:1.15rem }}
.envies {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:18px; margin-top:30px }} .envies a {{ background:#fff; color:#1b1e55; border-radius:16px; padding:20px 22px; text-decoration:none }} .envies b {{ display:block; font-size:1.25rem; text-decoration:underline; text-underline-offset:4px }} .envies a:hover b {{ text-decoration-thickness:3px }}
.mots {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(270px, 1fr)); gap:20px 34px; margin-top:28px }} .mots dt {{ font-weight:800; font-size:1.12rem }} .mots dd {{ margin:2px 0 0 }}
@media (max-width:900px) {{ .plan, .calme {{ grid-template-columns:1fr }} }}</style>
</head>
<body>
<a class="saut" href="#envies">Aller à « Que voulez-vous faire ? »</a>
<header><div class="dedans"><a class="retour" href="../">Tous les outils</a><h1>Première visite sur GitHub ?</h1><p>C’est l’atelier, pas le magasin. La porte est ouverte : on entre, on regarde, on repart avec l’outil.</p>
<ul class="calme"><li><b>Pas de compte</b>Tout se lit, s’ouvre et se télécharge sans s’inscrire.</li><li><b>Rien à casser</b>Un visiteur ne peut rien effacer ni modifier. On peut cliquer partout.</li><li><b>Rien à comprendre</b>Le code intéresse les informaticiens. L’outil, lui, est fait pour tout le monde.</li></ul></div></header>
<main>
<section><div class="dedans"><h2>Quoi regarder, quoi ignorer</h2><div class="plan">{DESSIN}<ol class="reperes">{''.join(f'<li><b>{E(a)}</b>{E(b)}</li>' for a, b in REPERES)}</ol></div></div></section>
<section id="envies" class="fonce"><div class="dedans"><h2>Que voulez-vous faire ?</h2><div class="envies">
<a href="../"><b>Me servir d’un outil</b>Tous les outils, un par un. Un clic les ouvre.</a>
<a href="../#t-direct"><b>En télécharger un</b>Pour s’en servir sans internet.</a>
<a href="/mettre-a-jour/"><b>Mettre à jour le mien</b>Pas à pas, sans perdre son travail.</a>
<a href="/ecrire/"><b>Poser une question</b>Une carte postale, sans compte ni mots techniques.</a>
<a href="/reprendre/"><b>L’installer pour un service</b>Avec le service informatique, ou une OPSN.</a>
<a href="/ecrire/?outil=manque"><b>Demander un outil</b>« Il faudrait… » : c’est comme ça que tout commence.</a></div></div></section>
<section><div class="dedans deux"><div><h2>Pourquoi tout montrer ?</h2><p>Parce que ce sont des communs. Gratuits, ouverts à tous, améliorés par ceux qui s’en servent.</p><p>Montrer la recette, c’est permettre à une autre commune de la reprendre, et à un spécialiste de dire « là, c’est faux ». C’est déjà arrivé, et l’outil est meilleur.</p></div>
<div><h2>Aider sans être informaticien</h2><p>Relire une règle de son métier. Essayer un outil et raconter. Signaler un mot obscur. Demander ce qui manque.</p><p><a href="/ecrire/">Une carte postale suffit</a>.</p></div></div></section>
<section class="clair"><div class="dedans"><h2>Les mots de la maison</h2><dl class="mots">{''.join(f'<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>' for a, b in MOTS)}</dl></div></section>
</main>
<footer><div class="dedans"><p><a href="../">Tous les outils</a>, <a href="/mettre-a-jour/">mettre à jour une copie</a>, <a href="/mentions/">mentions légales et données personnelles</a>. Cette page ne dépose aucun cookie. Elle n’est pas un site de GitHub.</p></div></footer>
</body>
</html>
'''


def fabriquer():
    (RACINE / 'premiere-visite').mkdir(exist_ok=True); p = page(); (RACINE / 'premiere-visite/index.html').write_text(p, 'utf-8'); print('premiere-visite/index.html', len(p) // 1024, 'Ko')
