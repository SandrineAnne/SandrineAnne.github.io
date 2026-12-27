const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], N = '\u00a0', calme = matchMedia('(prefers-reduced-motion:reduce)').matches;
const E = v => String(v).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';'), attendre = ms => new Promise(r => setTimeout(r, calme ? 0 : ms));
const f = $('#f'), carte = $('#carte'), texte = $('#message'), dessous = $('.dessous'), vue = $('#vue'), MAX = 2000;
const ENCRES = { 'Ça coince': ['#a92d1c', 'Encre rouge. On respire, et on raconte ce qui se passe.'], 'Une idée': ['#2338a8', 'Encre bleue. Les meilleures idées arrivent souvent à la machine à café.'], 'Un bravo': ['#17694f', 'Encre verte. Ça arrive aussi, et ça fait la journée.'] };
let choisi = null, punaise = null, laisses = new Set(), parti = false, attend = false;

// Le timbre : il quitte le carnet et se colle sur la carte.
function coller(id, vol) {
  const t = T.find(x => x.id === id), r = f.querySelector('[name=outil][value="' + id + '"]'); if (!t || !r) return;
  const pose = r.closest('.pose'), avant = pose.querySelector('.timbre').getBoundingClientRect(), place = $('#place'); r.checked = true; choisi = t; punaise = null;
  const c = pose.querySelector('.timbre').cloneNode(true); place.replaceChildren(c); place.classList.add('plein'); place.setAttribute('aria-label', 'Timbre collé' + N + ': ' + t.nom);
  if (vol && !calme && c.animate && avant.width) { const a = c.getBoundingClientRect(); c.animate([{ transform: `translate(${avant.left - a.left}px,${avant.top - a.top}px) scale(${avant.width / a.width})`, transformOrigin: '0 0' }, { transform: 'translate(0,-16px) rotate(-7deg) scale(1.12)', offset: .8 }, { transform: 'rotate(2.5deg)' }], { duration: 620, easing: 'cubic-bezier(.4,0,.2,1)' }); }
  const image = !!t.image; vue.hidden = !image; $('#sans-vue').hidden = image; vue.style.setProperty('--ciel', t.ciel); $('#sans-vue').style.setProperty('--ciel', t.ciel);
  if (image) { $('#photo').src = '../images/' + t.image; $('#photo').alt = 'Un écran de l’outil' + N + ': ' + t.nom; $('#photo').onload = e => { vue.style.aspectRatio = e.target.naturalWidth / e.target.naturalHeight; if ($('.scene').style.height) $('.scene').style.height = $('#recto').offsetHeight + 'px'; }; } else $('#sans-vue').innerHTML = pose.querySelector('.art svg').outerHTML + '<p>' + E(t.vide) + '</p>';
  $('#depuis').textContent = image ? 'Bons baisers de ' + (t.carte || t.court) : 'Bons baisers d’ailleurs'; $('#montrer').hidden = !image; planter();
}
// La punaise : un clic, ou les flèches du clavier.
const coin = p => { const v = p.y < 34 ? 'en haut' : p.y > 66 ? 'en bas' : 'au milieu', h = p.x < 34 ? 'à gauche' : p.x > 66 ? 'à droite' : 'au centre'; return v === 'au milieu' && h === 'au centre' ? 'en plein milieu' : v + ' ' + h; };
function planter(neuve) {
  const p = $('#punaise'); p.style.display = punaise ? '' : 'none';
  if (punaise) { p.style.left = punaise.x + '%'; p.style.top = punaise.y + '%'; if (neuve) { p.classList.remove('neuve'); void p.getBoundingClientRect(); p.classList.add('neuve'); } }
  $('#dit-punaise').textContent = punaise ? 'Punaise plantée ' + coin(punaise) + '.' : choisi && !choisi.image ? '' : 'Un clic là où ça se passe, et la punaise se plante.';
  $('#montrer').textContent = punaise ? 'Punaise plantée ' + coin(punaise) : 'Montrer l’endroit sur la photo';
}
vue.addEventListener('click', e => { const b = vue.getBoundingClientRect(); punaise = e.detail ? { x: Math.round((e.clientX - b.left) / b.width * 100), y: Math.round((e.clientY - b.top) / b.height * 100) } : { x: 50, y: 50 }; planter(true); });
vue.addEventListener('keydown', e => { const d = { ArrowLeft: [-4, 0], ArrowRight: [4, 0], ArrowUp: [0, -4], ArrowDown: [0, 4] }[e.key]; if (!d) return; e.preventDefault(); const p = punaise || { x: 50, y: 50 }; punaise = { x: Math.min(98, Math.max(2, p.x + d[0])), y: Math.min(98, Math.max(6, p.y + d[1])) }; planter(!punaise); });
function tourner(dos) { carte.classList.toggle('tournee', dos); $('#verso').inert = dos; $('#recto').inert = !dos; $('#tourner').textContent = dos ? 'Revenir au message' : 'Retourner la carte'; $('#tourner').setAttribute('aria-pressed', dos);
  if (innerWidth <= 640) { $('.scene').style.height = dos ? $('#recto').offsetHeight + 'px' : ''; if (dos) carte.scrollIntoView({ block: 'center', behavior: 'smooth' }); } }

// Ce qui ressemble à une donnée personnelle se souligne pendant la frappe. Rien ne sort de la page avant l'envoi.
const MOTIFS = [/[\w.+-]+@[\w-]+\.[\w.-]*\w/g, /(?:\+33\s?|0)[1-9](?:[\s.-]?\d{2}){4}/g, /\b(?:M\.|Mr|Mme|Mlle|Monsieur|Madame)\s+[A-ZÀ-Þ][\wÀ-ÿ’'-]+(?:\s+[A-ZÀ-Þ][\wÀ-ÿ’'-]+)?/g];
const noms = t => [...new Set(MOTIFS.flatMap(m => t.match(m) || []))].filter(x => !laisses.has(x));
function relire() {
  const t = texte.value, l = noms(t + ' ' + $('#ou').value); let h = E(t); l.forEach(x => h = h.split(E(x)).join('<mark>' + E(x) + '</mark>')); dessous.innerHTML = h + '\n'; dessous.scrollTop = texte.scrollTop;
  $('#gomme').hidden = !l.length; if (l.length) $('#dit-gomme').innerHTML = '<b>Ça ressemble à une donnée personnelle' + N + ':</b> ' + l.map(x => '«' + N + E(x) + N + '»').join(', ') + '. Personne n’a besoin de savoir qui. La gomme s’en charge' + N + '?';
  $$('.niveau').forEach(n => n.style.setProperty('--n', n.closest('.pot').querySelector('input').checked ? Math.max(.04, 1 - t.length / MAX) : 1));
  const reste = MAX - t.length; $('#reste').textContent = reste < 400 ? (reste > 0 ? 'Il reste de l’encre pour ' + reste + N + 'signes.' : 'L’encrier est vide. Tout est dit, ou presque.') : ENCRES[nature()][1];
}
const nature = () => f.querySelector('[name=nature]:checked').value;
function encre() { const [c] = ENCRES[nature()]; carte.style.setProperty('--stylo', c); relire(); }
$('#gommer').addEventListener('click', async () => { const g = $('#gomme'), l = noms(texte.value + ' ' + $('#ou').value); g.classList.add('frotte'); await attendre(620); g.classList.remove('frotte'); for (const c of [texte, $('#ou')]) l.forEach(x => { while (c.value.includes(x)) { const i = c.value.indexOf(x), debut = !i || /[.!?]\s*$/.test(c.value.slice(0, i)); c.value = c.value.slice(0, i) + (debut ? 'Quelqu’un' : 'quelqu’un') + c.value.slice(i + x.length); } }); relire(); if (attend) dire('C’est gommé. À relire, et la carte peut partir.', [['Poster la carte', () => poster(), true]]); else texte.focus(); });
$('#laisser').addEventListener('click', () => { noms(texte.value + ' ' + $('#ou').value).forEach(x => laisses.add(x)); dire(''); relire(); });
texte.addEventListener('input', relire); $('#ou').addEventListener('input', relire); texte.addEventListener('scroll', () => dessous.scrollTop = texte.scrollTop);
f.addEventListener('change', e => { if (e.target.name === 'outil') { coller(e.target.value, true); if (attend) attendre(700).then(() => dire('Timbre collé' + N + ': la carte peut partir.')); else dire(''); } if (e.target.name === 'nature') encre(); });
$('#tourner').addEventListener('click', () => { if (!choisi && !carte.classList.contains('tournee')) { return dire('Un timbre d’abord' + N + ': la photo dépend de l’outil.', [['Choisir un timbre', auxTimbres]]); } tourner(!carte.classList.contains('tournee')); });
$('#montrer').addEventListener('click', () => { tourner(true); attendre(500).then(() => vue.focus({ preventScroll: true })); });
$('#place').addEventListener('click', () => { if (!choisi) f.querySelector('[name=outil]').focus(); });
// Un timbre se glisse aussi, pour le plaisir.
$$('.pose').forEach(p => { p.draggable = true; p.addEventListener('dragstart', e => e.dataTransfer.setData('text/plain', p.querySelector('input').value)); });
['dragover', 'dragleave', 'drop'].forEach(n => carte.addEventListener(n, e => { e.preventDefault(); carte.classList.toggle('survol', n === 'dragover'); if (n === 'drop') coller(e.dataTransfer.getData('text/plain')); }));

// Une explication se voit toujours : elle vient à l'écran, avec les gestes qui débloquent. Personne ne reste devant un bouton muet.
function dire(t, gestes) {
  const e = $('#err'), c = $('#choix'); e.textContent = ''; c.replaceChildren(...(gestes || []).map(([mot, faire, plein]) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'bt petit' + (plein ? ' plein' : ''); b.textContent = mot; b.addEventListener('click', () => faire(b)); return b; })); $('#avis').hidden = !t; if (!t) return;
  requestAnimationFrame(() => { e.textContent = t; $('#avis').scrollIntoView({ block: 'center', behavior: calme ? 'auto' : 'smooth' }); });
}
const auxTimbres = () => { $('.carnet').scrollIntoView({ block: 'start', behavior: calme ? 'auto' : 'smooth' }); f.querySelector('[name=outil]').focus({ preventScroll: true }); };
async function copier(b) { const v = texte.value.trim(); try { await navigator.clipboard.writeText(v); } catch (x) { texte.focus(); texte.select(); document.execCommand('copy'); } b.textContent = 'Copié'; }
async function poster(sansTimbre) {
  if (parti) return; tourner(false); attend = true;
  if (!texte.value.trim()) { texte.placeholder = 'La carte est vide. Un mot, même petit' + N + '?'; return dire('La carte est vide. Un mot, même petit' + N + '?', [['Écrire', () => texte.focus(), true]]); }
  if (noms(texte.value + ' ' + $('#ou').value).length) return dire('Il y a peut-être un nom ou une adresse dans le texte, souligné sur la carte. On le gomme' + N + '?', [['Gommer', () => $('#gommer').click(), true], ['Ce n’en est pas un, poster', () => { $('#laisser').click(); poster(sansTimbre); }]]);
  // Un bravo part toujours. Pour le reste, on demande l'outil une fois, sans l'exiger.
  const libre = !choisi; if (libre) { if (nature() !== 'Un bravo' && !sansTimbre) return dire('Pour quel outil' + N + '? Un timbre le dirait. La carte peut aussi partir sans.', [['Choisir un timbre', auxTimbres], ['Poster sans timbre', () => poster(true), true]]); coller('page', false); }
  parti = true; const b = $('#poster'); b.disabled = true; b.textContent = 'En route…'; dire(''); carte.classList.add('oblitere');
  const ou = [libre ? 'Sans timbre' : '', $('#ou').value.trim(), punaise ? 'Punaise ' + coin(punaise) + ' de l’image (' + punaise.x + ' %, ' + punaise.y + ' %)' : ''].filter(Boolean).join('. '), stop = new AbortController(), delai = setTimeout(() => stop.abort(), 15000);
  try {
    const [r] = await Promise.all([fetch(ENVOI, { method: 'POST', credentials: 'omit', signal: stop.signal, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ records: [{ fields: { Outil: choisi.ref, Message: texte.value.trim().slice(0, MAX), Ou: ou, Version: $('#version').value.trim(), Nature: nature() } }] }) }), attendre(900)]);
    if (!r.ok) throw new Error(r.status);
  } catch (x) {
    parti = false; b.disabled = false; b.textContent = 'Poster la carte'; carte.classList.remove('oblitere');
    return dire('Le triporteur a crevé' + N + ': la carte n’est pas partie. Au bureau, certains réseaux bloquent Grist, où arrivent les cartes. Le texte est toujours là' + N + ': réessayer, ou le copier et le poster depuis un téléphone.', [['Réessayer', () => poster(true), true], ['Copier le texte', copier], ['Formulaire tout simple', () => location.assign(SIMPLE)]]);
  } finally { clearTimeout(delai); }
  await emporter(); arriver();
}
f.addEventListener('submit', e => { e.preventDefault(); poster(); });
async function emporter() {
  const rue = $('#rue'), trip = $('.trip'); if (calme || !carte.animate) return;
  rue.scrollIntoView({ block: 'end', behavior: 'smooth' }); await attendre(520);
  const a = carte.getBoundingClientRect(), t = trip.getBoundingClientRect(), x = t.left + t.width * .75 - (a.left + a.width / 2), y = t.top + t.height * .5 - (a.top + a.height / 2);
  carte.style.zIndex = 5; carte.style.position = 'relative'; await carte.animate([{ transform: 'none' }, { transform: `translate(${x * .55}px,${y * .3 - 90}px) scale(.42) rotate(-9deg)`, offset: .55 }, { transform: `translate(${x}px,${y}px) scale(.05) rotate(12deg)` }], { duration: 950, easing: 'cubic-bezier(.45,0,.4,1)', fill: 'forwards' }).finished;
  rue.classList.add('part'); await attendre(2100);
}
function arriver() {
  const t = choisi; f.hidden = true; $('#arrivee').hidden = false; $('#titre').textContent = 'C’est arrivé' + N + '!'; $('#chapo').textContent = 'La carte vient de tomber dans la case «' + N + t.court + N + '». Le triporteur, lui, est déjà au café.';
  $$('.casier li').forEach((li, i) => { const la = T[i].id === t.id; li.classList.toggle('ici', la); li.querySelector('.trou').innerHTML = la ? ENVELOPPE : ''; const d = Math.min(Math.max(T.indexOf(t) - 1, 0), T.length - 4); li.classList.toggle('voisin', !la && i >= d && i < d + 4); li.setAttribute('aria-current', la); });
  $('#tickets').href = 'https://github.com/SandrineAnne/' + t.depot + '/issues'; $('#tickets').textContent = 'Voir ceux de «' + N + t.court + N + '»';
  document.title = 'C’est arrivé'; scrollTo({ top: 0, behavior: 'auto' }); $('#titre').focus({ preventScroll: true });
}
$('#encore').addEventListener('click', () => { const u = new URL(location.href); u.search = ''; location.href = u.href; });
const jour = new Date(); $('#jour').textContent = jour.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' }).toUpperCase();
tourner(false); encre(); planter(); const voulu = new URLSearchParams(location.search).get('outil') || (f.querySelector('[name=outil]:checked') || {}).value; if (voulu) coller(voulu);
