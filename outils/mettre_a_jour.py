"""Fabrique mettre-a-jour/index.html : vérifier si un outil déjà téléchargé est à jour, et le remplacer sans perdre son travail.
Les fiches viennent de mettre_a_jour.json. Appelé par construire.py.
Chaque outil renvoie ici avec son numéro : ?outil=cycle-budgetaire&v=2.2.6. La page lit le fichier VERSION de chaque dépôt : le numéro
écrit dans mettre_a_jour.json ne sert que si cette lecture échoue. Un outil ouvert sans internet n'envoie rien : seul un clic mène ici."""
import base64, hashlib, html, json, pathlib, re
ICI = pathlib.Path(__file__).resolve().parent; RACINE = ICI.parent; DEPOT = 'https://github.com/SandrineAnne/'; BRUT = 'https://raw.githubusercontent.com/SandrineAnne/'
E = lambda t: re.sub(r'(?<=\d) (?=\d{3})', '\u202f', html.escape(t, quote=True).replace(' :', '\u00a0:').replace(' ;', '\u00a0;').replace(' ?', '\u00a0?').replace('« ', '«\u00a0').replace(' »', '\u00a0»'))
F = json.loads((ICI / 'mettre_a_jour.json').read_text('utf-8'))
dire = lambda v: '/'.join(reversed(v.split('.'))) if v.startswith('20') else v   # 2026.12.31 se lit 31/12/2026
SCRIPT = '''const F=JSON.parse(document.getElementById('fiches').textContent),q=new URLSearchParams(location.search),$=i=>document.getElementById(i);
const propre=v=>/^\\d+([.-]\\d+){1,3}$/.test(v||'')?v.replace(/-/g,'.'):'',dire=v=>/^20\\d\\d/.test(v)?v.split('.').reverse().join('/'):v,nom=v=>'version '+(/^20\\d\\d/.test(v)?'du ':'')+dire(v);
const compare=(a,b)=>{const x=a.split('.').map(Number),y=b.split('.').map(Number);for(let i=0;i<Math.max(x.length,y.length);i++)if((x[i]||0)!==(y[i]||0))return (x[i]||0)-(y[i]||0);return 0};
const f=F.find(x=>x.id===q.get('outil')),mien=propre(q.get('v'));
function verdict(){if(!f)return;const z=$('verdict'),t=$('v-titre'),p=$('v-texte'),fiche=$(f.id);let etat='choix';
if(f.version&&mien)etat=compare(mien,f.version)<0?'vieux':'bon';
t.textContent=etat==='bon'?'Tout va bien, c’est la dernière':etat==='vieux'?f.seuil&&compare(mien,f.seuil)<0?'Il existe plus récent':'Il existe plus récent. Rien d’urgent':f.nom;
p.textContent=etat==='bon'?f.nom+', '+nom(mien)+'. Rien à faire.':etat==='vieux'?f.nom+' : ce fichier est en '+nom(mien)+'. La dernière est la '+nom(f.version)+'. Deux minutes suffisent, et l’ancien fichier reste là si besoin.'+(f.seuil&&compare(mien,f.seuil)<0?' Avant de réutiliser un résultat, lire « À savoir ».':''):(f.version?'La dernière est la '+nom(f.version)+'. ':'')+'Plus bas, la fiche dit où lire la sienne.';
z.className=etat;z.hidden=false;if(etat!=='bon'){fiche.open=true;$('v-lien').href='#'+f.id;$('v-lien').hidden=false}else $('v-lien').hidden=true}
verdict();const ouvrir=()=>{const d=location.hash&&$(location.hash.slice(1));if(d&&d.matches('details')){d.open=true;d.scrollIntoView()}};addEventListener('hashchange',ouvrir);ouvrir();
for(const x of F)if(x.suivi)fetch('https://raw.githubusercontent.com/SandrineAnne/'+x.suivi,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'}).then(r=>r.ok?r.text():'').then(t=>{const v=propre(t.trim());if(!v||compare(v,x.version)<=0)return;x.version=v;$('n-'+x.id).textContent=dire(v);if(x===f)verdict()}).catch(()=>{});'''


def fiche(f):
    boutons = ''.join(f'<a class="bouton plein" href="{u}"{f" download={chr(34)}{n}{chr(34)}" if n else ""}>{E(t)}{f" <small>({E(p)})</small>" if p else ""}</a>' for t, u, n, p in f['fichiers'])
    numero = f'version {"du " if f["version"].startswith("20") else ""}<span id="n-{f["id"]}">{dire(f["version"])}</span>' if f['version'] else 'refait chaque nuit'
    return (f'<details class="fiche" id="{f["id"]}"><summary><b>{E(f["nom"])}</b><span>Le dernier : {numero}</span></summary><div class="corps">'
            f'<p class="lire"><b>Lire sa version.</b> {E(f["lire"])}</p>' + (f'<p class="refaire"><b>À savoir.</b> {E(f["refaire"])}</p>' if f['refaire'] else '') +
            f'<ol class="gestes3"><li><b>Garder son travail</b>Dans l’outil actuel. {E(f["avant"])}</li><li><b>Télécharger le nouveau</b><span class="boutons">{boutons}</span><span class="aide">Il arrive dans le dossier « Téléchargements ».</span></li><li><b>L’ouvrir d’un double-clic</b>{E(f["apres"])}</li><li><b>Tout y est ?</b>Ranger l’ancien dans un autre dossier. Un doute ? Garder les deux : l’ancien marche toujours.</li></ol>'
            f'<p><a href="{f["journal"]}">Ce qui a changé, version par version</a></p></div></details>')


def page():
    css = (ICI / 'reprendre.css').read_text('utf-8'); hache = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    donnees = json.dumps([{k: f[k] for k in ('id', 'nom', 'suivi', 'version', 'seuil') if k in f} for f in F], ensure_ascii=False).replace('<', '\\u003c')
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; script-src 'sha256-{hache}'; connect-src https://raw.githubusercontent.com; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mettre à jour un outil déjà téléchargé</title>
<meta name="description" content="Vérifier si un outil déjà téléchargé est à jour, et le remplacer sans perdre son travail.">
<meta property="og:title" content="Mettre à jour un outil, sans rien casser"><meta property="og:description" content="Deux minutes, pas à pas, même la première fois."><meta property="og:type" content="website"><meta property="og:url" content="https://sandrineanne.github.io/mettre-a-jour/">
<link rel="icon" href="../images/icone.png">
<!-- Page fabriquée par outils/construire.py : ne pas modifier à la main. -->
<style>
{css}
header {{ padding-bottom:44px }} h1 {{ font-size:clamp(2.3rem, 5vw, 4rem) }}
#verdict {{ margin-top:30px; background:#fff; border-radius:18px; padding:24px 28px; max-width:760px }} #verdict[hidden] {{ display:none }} #verdict h2 {{ font-size:1.9rem; max-width:none }} #verdict p {{ margin-top:8px; font-size:1.15rem }} #verdict.bon {{ background:#1d7a63; color:#fff }} #verdict.vieux {{ background:#1b1e55; color:#fff }} #v-lien[hidden] {{ display:none !important }} #v-lien {{ display:inline-block; margin-top:14px; font-weight:700 }}
.corps > p {{ margin-top:14px }} .corps a:not(.bouton) {{ font-weight:600 }} .refaire {{ background:#fff3d1; border-radius:12px; padding:12px 18px }}
.gestes3 {{ list-style:none; counter-reset:g; padding:0; margin-top:22px; display:grid; grid-template-columns:repeat(4, 1fr); gap:24px }} .aide {{ display:block; margin-top:8px; font-size:1rem }} .calme {{ list-style:none; padding:0; margin-top:30px; display:grid; grid-template-columns:repeat(3, 1fr); gap:28px }} .calme b {{ display:block; font-size:1.25rem; margin-bottom:4px }} .calme li {{ border-top:3px solid #1b1e55; padding-top:14px }} .gestes3 li {{ counter-increment:g; border-top:3px solid #1b1e55; padding-top:12px }} .gestes3 b {{ display:block; font-size:1.18rem; margin-bottom:6px }} .gestes3 b::before {{ content:counter(g) ". " }}
.boutons {{ display:flex; flex-direction:column; align-items:flex-start; gap:10px }} .bouton {{ display:inline-block; background:#1b1e55; color:#fff; font-weight:700; text-decoration:none; padding:12px 18px; border-radius:12px; min-height:44px }} .bouton:hover {{ text-decoration:underline }} .bouton small {{ font-weight:500 }}
@media (max-width:1000px) {{ .gestes3 {{ grid-template-columns:1fr 1fr }} }} @media (max-width:700px) {{ .gestes3, .calme {{ grid-template-columns:1fr }} }}</style>
</head>
<body>
<a class="saut" href="#outils">Aller à la liste des outils</a>
<header><div class="dedans"><a class="retour" href="../">Tous les outils</a><h1>Mettre à jour, sans rien casser</h1><p>Un outil déjà téléchargé ? Voici comment prendre le plus récent, pas à pas. Même la première fois.</p>
<div id="verdict" role="status" hidden><h2 id="v-titre"></h2><p id="v-texte"></p><a id="v-lien" href="#outils" hidden>Voir comment faire, pas à pas</a></div>
<ul class="calme"><li><b>Rien d’urgent</b>L’outil actuel continue de s’ouvrir. On s’en occupe quand on a deux minutes.</li><li><b>Rien à casser</b>Le nouveau se pose à côté de l’ancien. Il n’efface rien.</li><li><b>Rien à installer</b>C’est un fichier à télécharger, comme une pièce jointe. Pas de mot de passe, pas de compte.</li></ul></div></header>
<main>
<section id="outils" class="clair"><div class="dedans"><h2>Quel outil ?</h2><p>Cliquer sur son nom : tout est écrit dans l’ordre.</p>
{''.join(map(fiche, F))}
</div></section>
<section><div class="dedans"><h2>Et si ça coince ?</h2><div class="chemins">
<div><h3>« Rien ne se passe quand je télécharge »</h3><p>Regarder dans le dossier « Téléchargements ». Au bureau, le téléchargement est parfois bloqué : demander au service informatique, en lui donnant l’adresse de cette page.</p></div>
<div><h3>« Le fichier s’appelle “(1)” »</h3><p>C’est normal : l’ancien porte déjà ce nom. Les deux marchent.</p></div>
<div><h3>« Je ne retrouve pas mon travail »</h3><p>Le fichier de l’étape 1 est dans « Téléchargements » : c’est lui qu’il faut choisir. Et l’ancien outil n’a pas été touché, on peut y revenir.</p></div>
<div><h3>« Je préfère qu’on m’aide »</h3><p>C’est permis ! Un collègue, l’intercommunalité, ou <a href="/ecrire/">une carte postale à l’atelier</a>, sans compte et sans mots techniques.</p></div></div></div></section>
<section class="clair"><div class="dedans deux"><div id="autres"><h2>Le plus simple</h2><p>Ouvrir l’outil sur le site, plutôt que de le télécharger : il est toujours à jour, et rien de ce qui est écrit dedans ne part.</p>
<p><b>L’assistant de mairie</b> se met à jour <a href="/Assistant-des-secretaires-de-mairies/#mettre-a-jour">en deux minutes, dans Mistral Vibe</a>.</p>
<p><b>Une base Grist déjà remplie ne se remplace pas</b> : elle contient le travail. Elle continue de marcher. Pour y ajouter une nouveauté, en faire d’abord une copie, avec la personne qui la tient. <a href="/Construire-base-Grist-avec-un-LLM/">Les onze bases</a>, <a href="{DEPOT}boussole-de-territoire#readme">la Boussole</a>.</p>
<p><b>Sauf « Planning en temps annualisé »</b>, qui se met à jour remplie, sans perdre une ligne. Dans la base : « Entretenir la base », « Chercher une mise à jour ». Elle montre ce qui change, puis attend un accord. La première fois, en deux temps : cette page d’abord, puis les calculs et les écrans.</p>
<p><b>Une skill</b> se remplace par le nouveau fichier : <a href="{DEPOT}donner-un-visage-aux-donnees-publiques#readme">Donner un visage aux données publiques</a>, <a href="{DEPOT}fabriquer-et-maintenir-ses-outils#readme">Fabriquer et maintenir ses outils</a>.</p></div>
<div><h2>Pourquoi l’outil ne prévient pas</h2><p>Parce qu’il ne se connecte à rien. Ce qui est écrit dedans ne sort pas, et c’est voulu. Le revers : c’est à nous d’aller voir.</p>
<p>Deux bons moments : en janvier, avec les textes de l’année, et avant un acte important.</p>
<p>Pas de lien « Vérifier » en bas de l’outil ? Il date d’avant le 31 décembre 2026 : autant prendre le nouveau.</p></div></div></section>
<section class="fonce"><div class="dedans"><h2>Service informatique, centre de gestion, OPSN</h2><p>Le numéro publié se lit dans un petit fichier, un par outil. De quoi comparer chaque mois avec la copie installée.</p>
<pre tabindex="0"><code>curl -s {BRUT}cycle-budgetaire/main/VERSION</code></pre>
<p class="note">Un fil Atom suit chaque dépôt : <a href="{DEPOT}cycle-budgetaire/commits/main.atom">celui du Cycle budgétaire</a>, par exemple. <a href="/reprendre/">Installer ou refaire un outil chez soi</a>.</p></div></section>
</main>
<footer><div class="dedans"><p><a href="../">Tous les outils</a>, <a href="/fraicheur-des-outils/">leur fraîcheur</a>, <a href="/mentions/">mentions légales et données personnelles</a>. Cette page lit les numéros de version chez GitHub, qui l’héberge. Elle ne dépose aucun cookie et ne garde rien.</p></div></footer>
<script type="application/json" id="fiches">{donnees}</script>
<script>{SCRIPT}</script>
</body>
</html>
'''


def fabriquer():
    (RACINE / 'mettre-a-jour').mkdir(exist_ok=True); p = page(); (RACINE / 'mettre-a-jour/index.html').write_text(p, 'utf-8'); print('mettre-a-jour/index.html', len(p) // 1024, 'Ko')
