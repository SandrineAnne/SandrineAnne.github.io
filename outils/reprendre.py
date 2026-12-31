"""Fabrique reprendre/index.html : utiliser, installer ou reproduire chaque outil. Les fiches viennent de reprendre.json. Appelé par construire.py."""
import base64, hashlib, html, json, pathlib, re
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent; DEPOT = 'https://github.com/SandrineAnne/'
E = lambda t: html.escape(t, quote=True).replace(' :', '\u00a0:').replace(' ;', '\u00a0;').replace(' ?', '\u00a0?').replace(' !', '\u00a0!').replace('« ', '«\u00a0').replace(' »', '\u00a0»').replace(' %', '\u00a0%')
E = (lambda f: lambda t: re.sub(r'(?<=\d) (?=\d{3})', '\u202f', f(t)))(E)
F = json.loads((ICI / 'reprendre.json').read_text('utf-8'))
# Un lien vers une fiche (depuis un dépôt, par exemple) l'ouvre. Un bouton « Copier » sur chaque commande. Sans programme, ou si le navigateur le refuse, la page reste entière.
SCRIPT = '''const ouvrir=()=>{const f=location.hash&&document.getElementById(location.hash.slice(1));if(f&&f.matches('details')){f.open=true;f.scrollIntoView()}};addEventListener('hashchange',ouvrir);ouvrir();
if(navigator.clipboard)for(const p of document.querySelectorAll('pre')){const d=document.createElement('div'),b=document.createElement('button');d.className='commande';p.before(d);b.type='button';b.textContent='Copier';b.setAttribute('aria-live','polite');d.append(p,b);
b.onclick=async()=>{try{await navigator.clipboard.writeText(p.innerText);b.textContent='Copié'}catch(e){b.textContent='Copie refusée'}setTimeout(()=>b.textContent='Copier',2200)}}'''


DRAPEAU = ' <i class="fr" aria-hidden="true"></i>'


def fiche(f):
    ligne = lambda titre, texte: f'<div><dt>{titre}</dt><dd>{texte}</dd></div>'
    u, lien = f['utiliser']; g, guide = f['guide']
    return (f'<details class="fiche" id="{f["id"]}"><summary><b>{E(f["nom"])}</b><span>{E(f["quoi"])}{DRAPEAU if f.get("drapeau") else ""}</span></summary><div class="corps"><div class="trois">'
            f'<div><h3>Utiliser</h3><p>{E(u)}</p><a href="{lien}">Ouvrir</a></div><div><h3>Installer</h3><p>{E(f["installer"])}</p></div><div><h3>Reproduire</h3><p>{E(f["reproduire"])}</p><a href="{guide}">{E(g)}</a></div></div>'
            f'<pre tabindex="0"><code>{html.escape("git clone " + DEPOT + f["depot"] + ".git && cd " + f["depot"])}\n{html.escape(f["commande"])}</code></pre>'
            f'<dl>{ligne("Où vont les données", E(f["donnees"]))}{ligne("Mise à jour", E(f["jour"]))}{ligne("Licence", E(f["licence"]))}{ligne("À savoir avant", E(f["savoir"]))}</dl></div></details>')


def page():
    css = (ICI / 'reprendre.css').read_text('utf-8'); empreinte = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; script-src 'sha256-{empreinte}'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Utiliser, installer, reproduire les outils</title>
<meta name="description" content="Pour une DSI, une OPSN, une intercommunalité ou un département : prendre les outils, les installer chez soi avec une commande, les refaire à son nom.">
<meta property="og:title" content="Servez-vous, c’est fait pour"><meta property="og:description" content="Utiliser, installer ou reproduire chaque outil, dans toute collectivité."><meta property="og:type" content="website"><meta property="og:url" content="https://sandrineanne.github.io/reprendre/"><meta property="og:image" content="https://sandrineanne.github.io/images/partage.png">
<link rel="icon" href="../images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>
{css}</style>
</head>
<body>
<a class="saut" href="#fiches">Aller aux fiches des outils</a>
<header><div class="dedans"><a class="retour" href="../">Tous les outils</a><h1>Servez-vous, c’est fait pour.</h1><p>Pour un agent, une DSI, une OPSN, une intercommunalité, un département. Tout est libre et gratuit.</p>
<ol class="couture"><li><a href="#utiliser"><b>Utiliser</b><span>Un clic, sans compte</span></a></li><li><a href="#installer"><b>Installer</b><span>Sur un poste, ou sur son serveur</span></a></li><li><a href="#reproduire"><b>Reproduire</b><span>À son nom, pour ses communes</span></a></li></ol></div></header>
<main>
<section id="utiliser"><div class="dedans deux"><div><h2>Utiliser : un clic</h2><p>Chaque outil s’ouvre <a href="../">dans le navigateur</a>. Rien à créer, rien à payer.</p></div>
<div><p><b>Pas d’internet ce jour-là ?</b> La plupart se téléchargent en un seul fichier : un double-clic, et ça marche.</p><p><b>À plusieurs ?</b> Le planning, les salles et dix autres bases existent dans Grist, avec des droits pour chacun.</p></div></div></section>
<section id="installer" class="fonce"><div class="dedans"><h2>Installer : tous les outils sur son serveur, avec une commande</h2>
<pre tabindex="0"><code>curl -O https://sandrineanne.github.io/reprendre/installer.sh
bash installer.sh /srv/outils
python3 -m http.server 8080 --directory /srv/outils/www   # pour essayer</code></pre>
<div class="faits"><p><b>Que des fichiers</b>Ni base de données, ni compte, ni serveur d’application. N’importe quel serveur web les sert : <a href="nginx.conf">un exemple pour nginx</a>.</p>
<p><b>Sans internet ensuite</b>Essayé le 27 décembre 2026 derrière nginx, réseau coupé : tous s’ouvrent. Seul manque le contour de la commune dans l’assistant.</p>
<p><b>Mise à jour</b>La même commande, une fois par mois par exemple. L’installation d’avant est gardée : on y revient en changeant un lien.</p>
<p><b>Ce qu’il faut</b>Git et Python 3.12, le temps de l’installation. Environ 700 Mo de place à chaque mise à jour, à nettoyer de temps en temps.</p></div>
<p class="note">Lire <a href="installer.sh">le programme</a> avant de le lancer : il tient sur une page. Il n’écrit que dans le dossier choisi. Un seul outil suffit ? Sa fiche est plus bas.</p></div></section>
<section id="reproduire"><div class="dedans"><h2>Reproduire : à son nom, pour ses communes</h2>
<div class="chemins"><div><h3>Une OPSN, un centre de gestion</h3><p>Commencer par <a href="#assistant-mairie">l’assistant de mairie</a> : <a href="{DEPOT}Assistant-des-secretaires-de-mairies/blob/main/ESSAYER.md">trois communes, deux semaines, dix questions</a>. Puis une page à son nom, avec ses services et ses contacts. Pour les questions de personnel, <a href="#rh-en-commune">RH en commune</a> a une page faite pour le centre.</p></div>
<div><h3>Une intercommunalité, un département</h3><p>Les <a href="#besoins-sociaux">besoins sociaux</a> et <a href="#boussole">la Boussole</a> sont prêts à se refaire pour un territoire. <a href="#vivre">Le site d’accueil</a> aussi, en quelques jours.</p></div>
<div><h3>Une DSI</h3><p>Copier le dépôt (« Fork », ou un miroir sur sa propre forge), changer ce qui doit l’être, relancer les essais. Les robots de mise à jour se rallument dans la copie, onglet « Actions ».</p></div>
<div><h3>Il manque un outil ?</h3><p>Le coudre soi-même : <a href="#fabriquer">la méthode</a> va du besoin au paquet pour la DSI, entretien compris.</p></div></div></div></section>
<section id="fiches" class="clair"><div class="dedans"><h2>La fiche de chaque outil</h2>{"".join(fiche(f) for f in F)}</div></section>
<section id="avant"><div class="dedans"><h2>Avant d’ouvrir à tout le monde</h2><ul class="liste">
<li><b>Aucun nom, rien sur la santé dans une IA.</b> Ni nom, ni adresse, ni situation qui permette de reconnaître quelqu’un.</li>
<li><b>Le DPO et le RSSI d’abord.</b> Leur avis vient avant l’installation, pas après. <a href="/mentions/#travail">Pourquoi, et les précautions outil par outil</a>.</li>
<li><b>De nouvelles mentions légales.</b> Une copie installée ailleurs porte celles de la collectivité qui la publie, et sa propre notice sur les données. <a href="/mentions/#mentions">L’exemple du site</a>.</li>
<li><b>Une personne décide.</b> L’outil prépare et propose. Une personne vérifie, puis signe.</li>
<li><b>Accessibilité.</b> Aucun outil n’a eu d’audit complet : les déclarer « non conformes » et dire à qui signaler un blocage.</li>
<li><b>Droit et chiffres.</b> Une personne du métier relit avant le premier vrai usage.</li>
<li><b>Le nom, le logo.</b> La licence couvre le code, pas les logos ni les marques. Ne pas laisser croire à un site officiel.</li>
<li><b>Qui répond ?</b> Nommer une personne. Ici, les réponses viennent vite, sans délai garanti ni contrat. Sur une copie du site, la carte postale part encore chez Sandrine : y mettre sa propre base Grist.</li>
<li><b>Une amélioration ?</b> La licence EUPL demande de la partager quand on redistribue l’outil ou qu’on le met en ligne. Tout le monde en profite.</li></ul>
<p class="fin"><a class="bouton" href="/ecrire/">Poser une question, raconter sa reprise</a><br><small>Une carte postale, sans compte. Avec un compte GitHub, <a href="{DEPOT}SandrineAnne.github.io/issues">un ticket</a> marche aussi.</small></p></div></section>
</main>
<footer><div class="dedans"><p><a href="../">Tous les outils</a>, <a href="{DEPOT[:-1]}">leur code</a>, <a href="/mettre-a-jour/">mettre à jour une copie</a>, <a href="/fraicheur-des-outils/">leur fraîcheur</a>. Cette page ne dépose aucun cookie. <a href="/mentions/">Mentions légales et données personnelles</a>.</p></div></footer>
<script>{SCRIPT}</script>
</body>
</html>
'''


def fabriquer():
    (RACINE / 'reprendre').mkdir(exist_ok=True); (RACINE / 'reprendre/index.html').write_text(page(), 'utf-8'); print('reprendre/index.html', len(F), 'fiches')
