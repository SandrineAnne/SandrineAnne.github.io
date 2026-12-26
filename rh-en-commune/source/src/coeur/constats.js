/* RH en commune — réservé à la page du centre de gestion : ce qu'un conseiller peut aborder avec une commune, les annonces métier par métier, les questions posées à la carte.
   Un « point à aborder » est un constat et une question, jamais une note ni un classement. Rien de ce fichier ne part dans l'outil des mairies. */
(function (racine) {
  'use strict';
  const noeud = typeof require === 'function' && typeof module !== 'undefined';
  const C = noeud ? require('./centre.js') : racine.RJ.centre, X = noeud ? require('./chiffres.js') : racine.RJ.chiffres;
  const { strate, contrat, evol, km, pct } = X, nb = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');

  /* Ce qu'un conseiller du centre de gestion peut vouloir aborder. Chaque point : { t: titre, x: constat, q: question à poser, s: situation ou service } */
  function points(c, rep) {
    const r = [], T = C.TRANCHES[c.tr], sv = c.sv || [], d = c.d[1] || {}, m = rep.get(strate(c.p)), pt = (id, t, x, q, o) => r.push(Object.assign({ id, t, x, q }, o || {}));
    if (sv.includes('psc')) pt('psc', 'Prévoyance : l’ancien contrat s’arrête le 31 décembre 2026', 'L’annuaire indique que la commune adhère à une convention santé ou prévoyance du centre.', 'La nouvelle adhésion est-elle votée ? Les agents sont-ils prévenus ?', { v: 'prevoyance', urgent: true });
    if (sv.includes('ass')) pt('ass', 'Assurance statutaire : nouveau contrat au 1er janvier 2027', 'La commune est dans le contrat groupe, qui se termine le 31 décembre 2026.', 'La délibération est-elle prise ?', { s: 'ass', urgent: true });
    if (sv.includes('cst') && T && T[0] >= 50) pt('seuil', 'Seuil de 50 agents', 'Le répertoire Sirene indique ' + C.tranche(c.tr) + ' (' + c.tran + ') ; l’annuaire indique le comité social du centre.', 'Quel est l’effectif au 1er janvier ? À partir de 50 agents, la commune doit avoir son propre comité.', { p: { ref: 'L. 251-5', passage: '1° Chaque collectivité ou établissement mentionné à l\'article L. 4 employant au moins cinquante agents' } });
    if (c.p < 3500) pt('sgm', 'Secrétaire général de mairie : la règle change au 1er janvier 2028', c.p < 2000 ? 'Sous 2 000 habitants, il faudra au moins un agent de catégorie B.' : 'De 2 000 à 3 499 habitants, il faudra un agent de catégorie A, sauf si un directeur général est en poste.', 'Quel est le grade de la personne en poste ? Une promotion est-elle à préparer avant le 31 mars ?', { v: 'avancement' });
    if (c.sv && !sv.includes('med')) pt('med', 'Médecine préventive', 'L’annuaire n’indique pas d’adhésion au service du centre.', 'Quel service suit les agents ? Tout employeur doit en avoir un.', { s: 'med' });
    if (c.sv && !sv.includes('insp') && T && T[1] > 2) pt('insp', 'Inspection santé et sécurité', 'L’annuaire n’indique pas de convention d’inspection.', 'Qui est chargé de l’inspection ? Le document unique est-il à jour ?', { v: 'risques', s: 'insp' });
    if (c.sv && !sv.includes('psc')) pt('psc0', 'Mutuelle et prévoyance', 'L’annuaire n’indique pas d’adhésion aux conventions du centre.', 'Comment la commune participe-t-elle ? 15 € par mois pour la santé sont obligatoires depuis 2026.', { v: 'prevoyance' });
    if (c.sv && !sv.includes('ass') && !(d.ass > 0) && !(c.d[0] && c.d[0].ass > 0) && T && T[1] < 50) pt('ass0', 'Assurance statutaire', 'Pas d’adhésion au contrat groupe dans l’annuaire, et pas de dépense d’assurance du personnel visible dans les comptes de 2021 et de 2025.', 'Qui paie si un fonctionnaire est arrêté un an ?', { s: 'ass' });
    const a = contrat(c, 0), b = contrat(c, 1);
    if (a != null && b != null && b - a >= 10) pt('ctr', 'Davantage de contractuels', 'Leur part dans les rémunérations passe de ' + Math.round(a) + ' % en 2021 à ' + Math.round(b) + ' % en 2025.', 'Remplacements, postes non pourvus, choix ? Certains contrats approchent-ils six ans ?', { v: 'recruter' });
    if (d.ext > 3000 && c.fp[7] && d.ext / c.fp[7] > 0.1) pt('ext', 'Personnel extérieur', nb(d.ext) + ' € en 2025, soit ' + Math.round(d.ext / c.fp[7] * 100) + ' % des frais de personnel.', 'Mise à disposition, intercommunalité, prestataire ? Est-ce choisi ou subi ?', { s: 'orga' });
    if (d.cho > 0) pt('cho', 'Chômage payé par la commune', nb(d.cho) + ' € en 2025.', 'Le dossier est-il suivi ? La commune adhère-t-elle à l’assurance chômage pour ses contractuels ?', { s: 'cho' });
    const e = evol(c); if (e != null && m.evol != null && m.n >= 10 && Math.abs(e - m.evol) >= 25) pt('evol', 'Des frais de personnel qui ' + (e > m.evol ? 'montent plus vite' : 'montent moins vite ou baissent'), (e >= 0 ? '+ ' : '− ') + Math.abs(Math.round(e)) + ' % de 2019 à 2025, contre ' + (m.evol >= 0 ? '+ ' : '− ') + Math.abs(Math.round(m.evol)) + ' % en valeur médiane pour les communes de ' + m.nom + '.', 'Une école, un transfert, une réorganisation l’expliquent-ils ?', { s: 'orga' });
    const vus = {}; for (const o of c.of) if (o[2] === 'C') (vus[o[1]] = vus[o[1]] || []).push(o); const bis = Object.entries(vus).filter(([, l]) => l.length >= 3 || (l.length === 2 && c.p < 5000));
    if (bis.length && c.p < 10000) pt('bis', 'Des postes parus plusieurs fois en 2026', bis.slice(0, 3).map(([k, l]) => k + ' (' + l.length + ' annonces)').join(', ') + '.', 'Le recrutement a-t-il échoué ? Le poste est-il partageable avec une voisine ?', { v: 'recruter', s: 'recrut' });
    if (c.aff === 0) pt('naff', 'Commune non affiliée', 'D’après l’annuaire et le site du centre.', c.p > 5000 ? 'Le socle commun s’applique. Quels services l’intéressent ?' : 'La commune emploie-t-elle encore un agent ? Sous 350 fonctionnaires, l’affiliation est obligatoire.', { p: { ref: 'L. 452-14', passage: 'Les communes et leurs établissements publics qui emploient moins de 350 fonctionnaires territoriaux titulaires et stagiaires à temps complet sont obligatoirement affiliés' } });
    return r;
  }

  /* Les recrutements des communes, métier par métier : qui cherche, combien d'annonces, et quelles voisines cherchent la même chose.
     « tnc » : au moins une annonce à temps non complet. C'est là qu'un poste partagé peut se construire. */
  function metiers(communes, rayon) {
    const m = new Map();
    for (const c of communes) for (const o of c.of) if (o[2] === 'C') { const z = m.get(o[1]) || m.set(o[1], new Map()).get(o[1]), x = z.get(c) || z.set(c, { c, offres: [], tnc: 0 }).get(c); x.offres.push(o); if (o[4]) x.tnc++; }
    return [...m].map(([nom, z]) => {
      const l = [...z.values()]; for (const x of l) { x.offres.sort((a, b) => (a[5] < b[5] ? 1 : -1)); x.voisines = l.filter(y => y !== x).map(y => ({ c: y.c, tnc: y.tnc, km: km(x.c, y.c) })).filter(v => v.km <= (rayon || 15)).sort((a, b) => a.km - b.km); }
      return { nom, n: l.reduce((s, x) => s + x.offres.length, 0), tnc: l.reduce((s, x) => s + x.tnc, 0), communes: l.sort((a, b) => a.c.n.localeCompare(b.c.n, 'fr')) };
    }).sort((a, b) => b.n - a.n || a.nom.localeCompare(b.nom, 'fr'));
  }

  /* Les questions que la carte sait montrer. val(c) : une classe ; classes : [clé, libellé, ton] ; ton 0 à 4, 9 = donnée absente. */
  const bornes = (l, f, u, v) => ({ classes: l.map((b, i) => [String(i), i === 0 ? 'Moins de ' + nb(b) + u : i === l.length - 1 ? nb(l[i - 1]) + u + ' et plus' : nb(l[i - 1]) + ' à ' + nb(b) + u, i]).concat([['?', 'Donnée absente', 9]]), val: c => { const x = f(c); if (x == null) return '?'; const i = l.findIndex(b => x < b); return String(i < 0 ? l.length - 1 : i); }, lire: v });
  const VUES = [
    { id: 'taille', q: 'Combien d’agents dans chaque commune ?', src: 'Répertoire Sirene, Insee, effectifs 2024', classes: [['0', '1 ou 2 agents', 0], ['1', '3 à 9', 1], ['2', '10 à 19', 2], ['3', '20 à 49', 3], ['4', '50 et plus', 4], ['?', 'Donnée absente', 9]], val: c => { const t = C.TRANCHES[c.tr]; return !t ? '?' : t[1] <= 2 ? '0' : t[1] <= 9 ? '1' : t[1] <= 19 ? '2' : t[1] <= 49 ? '3' : '4'; }, lire: c => C.tranche(c.tr) },
    { id: 'sgm', q: 'Où la règle du secrétaire de mairie change-t-elle en 2028 ?', src: 'Population : geo.api.gouv.fr', classes: [['b', 'Catégorie B au moins (moins de 2 000 habitants)', 1], ['a', 'Catégorie A (2 000 à 3 499 habitants)', 3], ['n', 'Pas concernée', 9]], val: c => (c.p < 2000 ? 'b' : c.p < 3500 ? 'a' : 'n') },
    { id: 'evol', q: 'Comment évoluent les frais de personnel depuis 2019 ?', src: 'OFGL, comptes 2019 et 2025', ...bornes([0, 15, 30, 50, Infinity], evol, ' %', c => pct(evol(c))), classes: [['0', 'En baisse', 0], ['1', '0 à 15 %', 1], ['2', '15 à 30 %', 2], ['3', '30 à 50 %', 3], ['4', '50 % et plus', 4], ['?', 'Donnée absente', 9]] },
    { id: 'contrat', q: 'Quelle part des salaires va aux contractuels ?', src: 'DGFiP, balances comptables 2025', ...bornes([10, 25, 40, 60, Infinity], c => contrat(c, 1), ' %', c => { const x = contrat(c, 1); return x == null ? '—' : Math.round(x) + ' %'; }) },
  ];
  const api = { points, metiers, VUES };
  racine.RJ = Object.assign(racine.RJ || {}, { constats: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
