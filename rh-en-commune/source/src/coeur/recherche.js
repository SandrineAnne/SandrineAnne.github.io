/* RH en commune — retrouver une situation ou un modèle avec les mots de tous les jours. Aucun appel extérieur, aucune trace de la recherche. */
(function (racine) {
  'use strict';
  const simple = t => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').replace(/[^a-z0-9%]+/g, ' ').trim();
  const VIDES = new Set('un une le la les l de des du d mon ma mes son sa ses ce cet cette ces en et a au aux est sont ai j je il elle on nous qui que qu quel quelle quoi quand comment pour par avec sans sur dans ne pas plus n s se si y faut faire fait dois doit peut puis veut voudrais agent agents mairie commune maire c t m ou depuis apres ete telephone numero tel appeler appelle joindre contacter coordonnees'.split(' '));
  // Mots de tous les jours vers les mots des textes
  const DIT = { 'mi temps': 'temps partiel', enceinte: 'grossesse maternite', bebe: 'naissance', malade: 'maladie', grippe: 'maladie', 'burn out': 'vamal longue', burnout: 'vamal longue', depression: 'longue vamal', cancer: 'longue maladie', vacances: 'conges', deuil: 'absence', obseques: 'absence', enterrement: 'absence', mariage: 'absence', pacs: 'absence', craque: 'vamal', deprime: 'vamal', pleure: 'vamal', suicide: 'vamal', stress: 'vamal', mort: 'deces', decede: 'deces', micro: 'cumul', entrepreneur: 'cumul', cnfpt: 'formation', stage: 'stage formation', concours: 'formation', cpf: 'formation', recuperer: 'supp', recuperation: 'supp', salaire: 'paie primes', augmenter: 'avancement primes heures', augmentation: 'avancement primes', virer: 'faute licenciement', licencier: 'accord faute supprimer', renvoyer: 'faute', embaucher: 'recruter', embauche: 'recruter arrivee', saisonnier: 'renfort', 'd ete': 'renfort saison', 'l ete': 'renfort saison', 'cet ete': 'renfort saison', interim: 'remplacer', interimaire: 'remplacer', chute: 'accident', tombe: 'accident', tombee: 'accident', blesse: 'accident', blessee: 'accident', dos: 'inapte', insulte: 'violence', insultee: 'violence', guichet: 'violence', agresse: 'violence', agressee: 'violence', harcelee: 'violence', harcele: 'violence', disparu: 'abandon', disparue: 'abandon', absent: 'remplacer maladie', absente: 'remplacer maladie', duerp: 'document unique risques', rifseep: 'primes', ifse: 'primes', cia: 'primes', atsem: 'atsem', cantine: 'heures cantine', mutuelle: 'prevoyance', chomage: 'fincdd chomage', bebes: 'naissance', pere: 'paternite naissance', papa: 'paternite naissance', senior: 'retraite', demissionne: 'demission', quitte: 'demission mutation', partir: 'mutation retraite demission', part: 'mutation retraite demission', saisonniers: 'renfort' };
  const racineMot = m => (m.length > 4 ? m.replace(/(es|s|x|e)$/, '') : m);
  function mots(texte) {
    let t = ' ' + simple(texte) + ' '; const plus = [];
    for (const [k, v] of Object.entries(DIT)) if (k !== v && t.includes(' ' + k + ' ')) plus.push(...v.split(' '));
    const l = t.trim().split(' ').filter(m => m && !VIDES.has(m) && (m.length > 1 || /\d/.test(m)));
    return { dits: [...new Set(l.map(racineMot))], proches: [...new Set(plus.map(racineMot))].filter(m => !l.map(racineMot).includes(m)) };
  }
  // Deux mots qui, ensemble, disent autre chose que chacun
  const ENSEMBLE = [[/\b(enfants?|fils|filles?|bebe|garcon|gamin|petite?)\b.*\bmalad|\bmalad\w*\b.*\b(enfants?|fils|filles?|bebe)\b/, 'absence'], [/\b(mere|pere|parents?|frere|soeur|conjoint|mari|femme)\b.*\b(mort|dece|enterrement|obseques)/, 'absence']];
  const present = (sac, m) => sac.some(x => x.startsWith(m));
  function situations(texte, S) {
    const q = mots(texte), dit = simple(texte), net = ENSEMBLE.filter(x => x[0].test(dit)).map(x => x[1]); if (!q.dits.length && !q.proches.length) return [];
    return S.map((s, i) => {
      const T = simple(s.titre).split(' '), M = simple(s.mots + ' ' + s.id).split(' '); let n = 0;
      for (const m of q.dits) n += simple(s.id).startsWith(m) && m.length > 5 ? 5.6 : present(T, m) ? 5 + 2 / T.length : present(M, m) ? 4 : 0;
      for (const m of q.proches) n += simple(s.id).startsWith(m) ? 3.5 : present(T, m) ? 2.5 : present(M, m) ? 2 : 0;
      return { s, n: net.includes(s.id) ? n + 20 : n, i };
    }).filter(x => x.n > 0).sort((a, b) => b.n - a.n || a.i - b.i).map(x => x.s);
  }
  /* index : [{ sac: [mots], ... }] préparé une fois par « preparer » */
  const preparer = l => l.map(x => Object.assign({ sac: simple(x.titre + ' ' + (x.plus || '')).split(' ') }, x));
  function documents(texte, index, max) {
    const q = mots(texte), l = q.dits.length ? q.dits : q.proches; if (!l.length) return { total: 0, liste: [] };
    const r = index.map((x, i) => { let n = 0, tous = true; for (const m of l) { if (present(x.sac, m)) n += present(simple(x.titre).split(' '), m) ? 2 : 1; else tous = false; } return { x, n: tous ? n + 10 : 0, i }; }).filter(x => x.n).sort((a, b) => b.n - a.n || a.i - b.i);
    return { total: r.length, liste: r.slice(0, max || 30).map(x => x.x) };
  }
  // Communes : début du nom, puis début d'un mot du nom, puis code postal
  function communes(texte, C) {
    const q = simple(texte); if (!q) return [];
    const st = t => simple(t).replace(/\bst\b/g, 'saint').replace(/\bste\b/g, 'sainte'), q2 = st(q);
    return C.map(c => { const n = st(c.n), cp = (c.ad || '').match(/\b45\d{3}\b/); return { c, k: n === q2 ? 0 : n.startsWith(q2) ? 1 : (' ' + n).includes(' ' + q2) ? 2 : /^\d{3,5}$/.test(q) && ((cp && cp[0].startsWith(q)) || c.c.startsWith(q)) ? 3 : 9 }; }).filter(x => x.k < 9).sort((a, b) => a.k - b.k || a.c.n.localeCompare(b.c.n, 'fr')).map(x => x.c);
  }
  /* Fautes de frappe et d'oreille : un mot inconnu est remplacé par le mot connu le plus proche, et l'écran le dit. */
  const son = m => m.replace(/ph/g, 'f').replace(/ge(?=[aou])|g(?=[eiy])/g, 'j').replace(/tion/g, 'sion').replace(/eau|au/g, 'o').replace(/ain|ein|in|im|un/g, '1').replace(/en|em|an|am/g, '2').replace(/on|om/g, '3').replace(/ai|ei|et$|er$|ez$/g, 'e').replace(/qu|q|k/g, 'c').replace(/ss|sc(?=[ei])|c(?=[ei])/g, 's').replace(/z/g, 's').replace(/ge/g, 'j').replace(/y/g, 'i').replace(/h/g, '').replace(/(.)\1+/g, '$1').replace(/[estxd]+$/, '');
  function ecart(a, b, max) { // nombre de lettres à changer, deux lettres inversées comptent pour une
    if (Math.abs(a.length - b.length) > max) return max + 1; let p2 = null, p1 = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) { const l = [i]; let bas = i; for (let j = 1; j <= b.length; j++) { let v = Math.min(p1[j] + 1, l[j - 1] + 1, p1[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1); l.push(v); if (v < bas) bas = v; } if (bas > max) return max + 1; p2 = p1; p1 = l; }
    return p1[b.length];
  }
  function lexique(textes) { const v = new Map(), sons = new Map(), formes = new Map(); for (const t of textes) for (const f of String(t).toLowerCase().split(/[^\p{L}\d]+/u)) { const m = simple(f); if (m.length > 2 && !m.includes(' ')) { v.set(m, (v.get(m) || 0) + 1); if (f !== m || !formes.has(m)) formes.set(m, f); } } for (const k of Object.keys(DIT)) for (const m of k.split(' ')) if (m.length > 2) v.set(m, (v.get(m) || 0) + 20); for (const m of VIDES) v.set(m, 1); for (const [m, n] of v) { const s = son(m); if (s.length > 2 && (!sons.has(s) || v.get(sons.get(s)) < n)) sons.set(s, m); } return { v, sons, formes, debuts: [...v.keys()] }; }
  /* Renvoie { texte, change: [[tapé, compris]] } */
  function corriger(texte, L) {
    const change = [], l = simple(texte).split(' '); if (!texte.trim()) return { texte, change };
    const r = l.map((m, i) => {
      if (m.length < 4 || /\d/.test(m) || L.v.has(m) || L.v.has(racineMot(m)) || (i === l.length - 1 && L.debuts.some(x => x.startsWith(m)))) return m;
      const s = L.sons.get(son(m)); if (s && s.length >= 4) { change.push([m, s, L.formes.get(s)]); return s; }
      const max = m.length > 7 ? 2 : 1; let mieux = null, k = 99; for (const [x, n] of L.v) { if (x.length < 4 || x[0] !== m[0]) continue; const e = ecart(m, x, max); if (e <= max && e * 100 - Math.min(n, 60) < k) { k = e * 100 - Math.min(n, 60); mieux = x; } }
      if (mieux) { change.push([m, mieux, L.formes.get(mieux)]); return mieux; } return m;
    });
    return { texte: change.length ? r.join(' ') : texte, change };
  }
  /* À la voix : ne garder que les mots connus, dire ceux qui sont écartés. */
  const ecouter = (texte, L) => String(texte).split(/\s+/).filter(Boolean).map(m => { const s = simple(m).split(' '); return { m, garde: s.some(x => x && !VIDES.has(x) && (/\d/.test(x) || (x.length > 1 && (L.v.has(x) || L.v.has(racineMot(x)))))) || (/^(enceinte|malade)$/.test(s[0])) }; });
  /* Partenaires et contacts : tous les mots tapés comptent, le nom pèse plus que le reste. */
  function gens(texte, l, max) {
    const q = mots(texte), m = q.dits; if (!m.length) return [];
    return l.map((x, i) => { const N = x.sacN || (x.sacN = simple(x.n).split(' ')), T = x.sacT || (x.sacT = simple(x.n + ' ' + (x.q || '') + ' ' + (x.m || '') + ' ' + (x.ville || '')).split(' ')); let n = 0, k = 0; for (const a of m) { if (present(N, a)) { n += 3; k++; } else if (present(T, a)) { n += 1; k++; } } return { x, n: k === m.length ? n + 5 : n, k, i }; }).filter(z => z.k && (z.k === m.length || z.n >= 3)).sort((a, b) => b.n - a.n || a.i - b.i).slice(0, max || 6).map(z => z.x);
  }
  /* Les communes citées dans une demande : « jouy retraite » → Jouy-le-Potier, et « retraite ». */
  function citees(texte, C, rh) {
    const st = t => simple(t).replace(/\bst\b/g, 'saint').replace(/\bste\b/g, 'sainte'), q = st(texte); if (!q) return { l: [], reste: '' };
    const m = q.split(' '), utile = x => x && !VIDES.has(x), noms = C.map(c => ({ c, n: st(c.n) })), entier = noms.filter(x => (' ' + q + ' ').includes(' ' + x.n + ' ')).sort((a, b) => b.n.length - a.n.length); if (entier.length) return { l: [entier[0].c], reste: (' ' + q + ' ').replace(' ' + entier[0].n + ' ', ' ').trim().split(' ').filter(utile).join(' ') };
    for (let k = m.length; k > 0; k--) for (let i = 0; i + k <= m.length; i++) { const g = m.slice(i, i + k).join(' '); if (g.length < 3 || (k === 1 && (!utile(g) || ['saint', 'sainte', 'les', 'la', 'le'].includes(g) || rh.has(g) || (rh && [...rh].some(x => g.length > 4 && x.startsWith(g)))))) continue; const l = noms.filter(x => x.n.startsWith(g) && (x.n.length === g.length || k > 1 || x.n[g.length] === ' ' || m.length === 1 || g.length > 4)); if (l.length && l.length <= (m.length === k ? 12 : 4)) return { l: l.map(x => x.c), reste: m.slice(0, i).concat(m.slice(i + k)).filter(utile).join(' ') }; }
    return { l: [], reste: texte };
  }
  const api = { citees, lexique, corriger, ecouter, gens, ecart, son, simple, mots, situations, preparer, documents, communes };
  racine.RJ = Object.assign(racine.RJ || {}, { recherche: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
