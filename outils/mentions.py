"""Fabrique mentions/index.html : qui publie, qui héberge, ce que deviennent les données, et les trois règles avant de se servir d'un outil au travail.
Tous les outils renvoient ici : #travail, #donnees. Appelé par construire.py. Textes de loi et adresses relus le 31 décembre 2026."""
import html, json, pathlib, re
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent; DEPOT = 'https://github.com/SandrineAnne/'; RELU = '31 décembre 2026'
E = lambda t: html.escape(t, quote=True).replace(' :', '\u00a0:').replace(' ;', '\u00a0;').replace(' ?', '\u00a0?').replace('« ', '«\u00a0').replace(' »', '\u00a0»')
LCEN = 'https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000049568614'; RGPD = 'https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:02016R0679-20160504'
L78 = 'https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000037823131'; CNIL = 'https://cnil.fr/fr/comment-deployer-une-ia-generative-la-cnil-apporte-de-premieres-precisions'

# Les outils où une personne peut apparaître : ce qui est propre à chacun. Les autres n'ont que les trois règles.
PERSONNES = [
    ('L’assistant de mairie', 'Les questions partent chez l’éditeur de l’IA. Décrire la situation, jamais la personne : ni nom, ni adresse, ni date de naissance, ni dossier d’aide sociale. Relire chaque courrier et chaque arrêté avant de signer.'),
    ('RH en commune', 'Aucun nom d’agent, aucun motif d’arrêt de travail, aucun diagnostic. La dictée peut passer par le navigateur : l’outil le demande avant. Une règle affichée ne remplace pas l’avis du centre de gestion.'),
    ('Planning 1607', 'Un prénom ou un numéro suffit. Noter « absent », jamais pourquoi. Le planning se présente au comité social ; l’employeur le décide.'),
    ('Les clés de la salle', 'Une réservation contient un nom et un téléphone : l’inscrire au registre des traitements et effacer les anciennes.'),
    ('Bazar compris et Dossiers au clair', 'Les documents d’un service citent des gens. Le fichier « INTERNE » se protège comme le dossier lui-même.'),
    ('L’analyse des besoins sociaux', 'Des chiffres par commune, jamais une liste de personnes. Sous une dizaine de cas, ne pas publier.'),
    ('Les bases Grist', 'Poser les droits d’accès avant d’inviter l’équipe. Choisir où la base est hébergée : c’est une question pour le délégué à la protection des données.')]


def page():
    css = (ICI / 'reprendre.css').read_text('utf-8')
    ligne = lambda a, b: f'<div><dt>{E(a)}</dt><dd>{b}</dd></div>'
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mentions légales et données personnelles</title>
<meta name="description" content="Qui publie ces outils, qui les héberge, ce que deviennent les données, et trois règles avant de s’en servir au travail.">
<link rel="icon" href="../images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>
{css}
header {{ padding-bottom:44px }} h1 {{ font-size:clamp(2.3rem, 5vw, 4rem) }} section a:not(.bouton) {{ font-weight:600 }} .regles {{ list-style:none; padding:0; margin-top:30px; display:grid; grid-template-columns:repeat(3, 1fr); gap:28px }} .regles b {{ display:block; font:400 1.6rem/1.2 "Young Serif", Georgia, serif; color:#ffd95a; margin-bottom:10px }} .un {{ grid-template-columns:1fr 1fr }} section h3 {{ margin-top:44px }}
@media (max-width:900px) {{ .regles {{ grid-template-columns:1fr }} }}</style>
</head>
<body>
<a class="saut" href="#travail">Aller aux trois règles</a>
<header><div class="dedans"><a class="retour" href="../">Tous les outils</a><h1>Mentions légales et données personnelles</h1><p>Qui publie, qui héberge, ce que deviennent les données. Et trois règles avant de s’en servir au travail.</p></div></header>
<main>
<section id="travail" class="fonce"><div class="dedans"><h2>Avant de s’en servir au travail</h2>
<ol class="regles"><li><b>Aucun nom, rien sur la santé dans une IA.</b>Ni nom, ni adresse, ni situation qui permette de reconnaître quelqu’un. Même avec un compte payant.</li>
<li><b>Le DPO et le RSSI d’abord.</b>Le délégué à la protection des données et le responsable de la sécurité informatique donnent leur avis avant d’installer un outil pour un service. Une petite commune les trouve souvent au centre de gestion, à l’intercommunalité ou à l’OPSN.</li>
<li><b>Une personne décide.</b>L’outil prépare, calcule, propose. Une personne vérifie, puis signe. Toujours.</li></ol>
<p class="note">D’où viennent ces règles : les <a href="{CNIL}">recommandations de la CNIL</a> sur l’IA générative ; le <a href="{RGPD}">RGPD</a>, articles 9 (santé), 35 (analyse d’impact) et 39 (délégué) ; la <a href="{L78}">loi du 6 janvier 1978, article 47</a> (décision automatisée). La collectivité qui installe un outil est responsable des données qu’elle y met.</p></div></section>
<section class="clair"><div class="dedans"><h2>Là où une personne peut apparaître</h2><dl>{"".join(ligne(a, E(b)) for a, b in PERSONNES)}</dl>
<p class="note">Les autres outils n’ont pas besoin de données sur des personnes. <a href="/reprendre/#fiches">La fiche de chaque outil</a> dit où vont les données.</p></div></section>
<section id="mentions"><div class="dedans"><h2>Mentions légales</h2><dl class="un">
{ligne("Qui publie", "L’atelier de Sandrine. Un site personnel, non professionnel. Il n’engage aucune collectivité, aucun centre de gestion, aucune administration.")}
{ligne("Qui héberge les pages et les outils", f"GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis. <a href='https://support.github.com/'>support.github.com</a>")}
{ligne("Qui héberge les cartes postales", f"Grist Labs, Inc., 93 4th Avenue, n° 1127, New York, NY 10003, États-Unis. <a href='https://www.getgrist.com/privacy/'>getgrist.com/privacy</a>")}
{ligne("Une copie installée ailleurs", "Une collectivité peut installer un outil chez elle. Elle devient alors l’éditrice de sa copie : elle y met ses propres mentions légales, et sa propre notice sur les données.")}
{ligne("Une erreur, un droit de réponse", f"Une <a href='/ecrire/'>carte postale</a>, ou <a href='{DEPOT}SandrineAnne.github.io/issues'>un ticket public</a>. Un droit de réponse peut aussi passer par l’hébergeur, qui transmet.")}
{ligne("Droits sur les outils", "Le code est libre : licence EUPL 1.2, sauf mention contraire dans le dépôt. Les logos et les marques ne sont pas couverts.")}
{ligne("Le texte de loi", f"<a href='{LCEN}'>Loi du 21 juin 2004 pour la confiance dans l’économie numérique, article 1-1</a>. Un site non professionnel peut n’indiquer que son hébergeur.")}</dl></div></section>
<section id="donnees" class="clair"><div class="dedans"><h2>Données personnelles</h2>
<h3>En se servant d’un outil</h3><p>Ce qui est écrit dans un outil reste dans le navigateur, ou dans le fichier enregistré. L’atelier n’y a pas accès. Trois exceptions, signalées sur place : l’assistant de mairie, qui passe par une IA ; les bases Grist ; la dictée de RH en commune, si elle est acceptée.</p>
<h3>En visitant le site</h3><p>Aucun cookie, aucune mesure d’audience. GitHub enregistre l’adresse IP des visiteurs, pour la sécurité (<a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages">sa page le dit</a>). L’atelier ne la voit pas.</p>
<h3 id="carte">En envoyant une carte postale</h3><dl class="un">
{ligne("Ce qui part", "Le message, l’outil, l’endroit, la version, le type de message et la date. Aucun nom ni adresse n’est demandé. Tout est facultatif, sauf le message.")}
{ligne("Pourquoi", "Corriger et améliorer les outils. C’est l’intérêt légitime de l’atelier (RGPD, article 6, 1, f). Aucune décision automatique, aucune publicité.")}
{ligne("Qui le lit", "Sandrine. Elle peut confier un message à une IA (Claude, d’Anthropic, aux États-Unis) pour préparer la correction, après avoir vérifié qu’il ne désigne personne.")}
{ligne("Où il est gardé", "Dans une base privée, chez Grist, aux États-Unis. Grist dit encadrer ce transfert par les clauses types de la Commission européenne ou par l’accord Europe-États-Unis (Data Privacy Framework).")}
{ligne("Combien de temps", "Un an après la réception. Ensuite, la carte est effacée. Ce qui a servi à corriger reste dans un ticket public, sans aucun nom.")}
{ligne("Voir, corriger, effacer sa carte", "Accès, rectification, effacement, limitation, opposition : poster une nouvelle carte, avec la date de la première et ses premiers mots. Sans cela, rien ne permet de la retrouver : la carte est anonyme (RGPD, article 11).")}
{ligne("Un désaccord", "<a href='https://www.cnil.fr/fr/plaintes'>Une plainte à la CNIL</a>, 3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07.")}</dl>
<p class="note">Page relue le {RELU}.</p>
<p class="fin"><a class="bouton" href="../">Revenir aux outils</a></p></div></section>
</main>
<footer><div class="dedans"><p><a href="../">Tous les outils</a>, <a href="/reprendre/">les installer chez soi</a>, <a href="/ecrire/">écrire à l’atelier</a>.</p></div></footer>
</body>
</html>
'''


def fabriquer():
    (RACINE / 'mentions').mkdir(exist_ok=True); p = page(); (RACINE / 'mentions/index.html').write_text(p, 'utf-8'); print('mentions/index.html', len(p) // 1024, 'Ko')
