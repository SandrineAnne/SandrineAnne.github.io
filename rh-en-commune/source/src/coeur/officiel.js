/* RH en commune — ce que l'administration publie déjà : fiches de service-public.gouv.fr et partenaires, rattachés à chaque situation.
   Sert aussi à la veille : une fiche modifiée après le relevé signale les situations à relire. */
(function (racine) {
  'use strict';
  const FICHES = {
    maladie: 'F490 F491 F13861 F35889 F34858 F11016', longue: 'F18089 F18098 F547 F18085 F1690', accident: 'F33252 F37556 F34604', reprise: 'F12788 F12391', naissance: 'F519 F583 F13765 F39693 F537 F517 F39471 F39477 F34536', inapte: 'F549 F34670 F1690 F13825',
    absence: 'F39774 F489 F34544 F34545 F35001 F565 F17949 F32944', conges: 'F488 F31433 F11016 F10252 F34858', recruter: 'F13839 F13272 F34827 F32810 F430', remplacer: 'F13839 F13117', renfort: 'F13839 F31245 F637', arrivee: 'F37409 F31264 F31472 F23671', stage: 'F18933 F1564 F1895',
    heures: 'F13975 F32395', supprimer: 'F3030 F18797', partiel: 'F486 F18029', prevoyance: 'F38327', primes: 'F465 F32515 F461', avancement: 'F568 F17757 F12344', supp: 'F32390 F32787 F589 F21423', cumul: 'F1648 F32923', formation: 'F18460 F3040 F3021 F34537 F2282 F3042 F36640',
    retraite: 'F2786 F31541 F13946 F37400 F12402 F12395 F21142 F12390', mutation: 'F459 F31433 F551 F543 F11683', disponibilite: 'F544 F539 F31603', demission: 'F513 F35382 F39466', fincdd: 'F1606 F38882 F13852 F12386', accord: 'F31094 F515', deces: 'F1544 F21819 F21820',
    violence: 'F32574 F34665', faute: 'F510 F13970 F13944', abandon: 'F39877', vamal: 'F496 F31472', entretien: 'F566', risques: 'F496',
  };
  // Partenaires utiles, dans l'ordre, en plus des services du centre de gestion
  const PART = {
    maladie: 'cpam sgc', longue: 'cpam cdc', accident: 'cpam fdo fnp', reprise: 'cap', naissance: 'cpam caf', inapte: 'cap mda cdc', absence: '', conges: '', recruter: 'ft cap ml', remplacer: 'ft', renfort: 'ft ml', arrivee: 'urssaf cnfpt', stage: 'cnfpt', heures: 'pref cdc', supprimer: 'pref', partiel: 'cdc', prevoyance: '', primes: 'pref sgc', avancement: 'cnfpt', supp: 'sgc', cumul: '', formation: 'cnfpt', retraite: 'cdc carsat', mutation: 'epci', disponibilite: 'ta', demission: 'ft', fincdd: 'ft', accord: 'ft', deces: 'cdc cpam', violence: 'fdo vict', faute: 'ta', abandon: 'ta', vamal: 'aract', entretien: 'cnfpt', risques: 'fnp aract', };
  const liste = t => String(t || '').split(' ').filter(Boolean);
  /* Les partenaires d'une situation pour une commune : un seul par type quand il y en a un pour elle. */
  function choisir(P, k, c) {
    const l = P.filter(p => p.k === k); if (l.length < 2 || !c) return l.slice(0, 1);
    if (k === 'fdo') { const z = l.filter(p => p.z.includes(c.c)); return z.length ? z.slice(0, 1) : pres(proches(l.filter(p => p.t === 'commissariat_police'), c)[0]); }
    if (k === 'epci') return l.filter(p => c.epci && cle(p.n) === cle(c.epci)).concat(l.filter(p => c.epci && memes(p.n, c.epci))).slice(0, 1);
    return pres(proches(l, c)[0]);
  }
  const pres = p => (p ? [Object.assign({}, p, { proche: true })] : []); // choisi à la distance : l'écran le dit
  const cle = t => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/communaute (de communes|d.agglomeration)|agglomeration|metropole|\bc[ac]\b|\(.*?\)|\b(du|de|des|la|le|les|l|d|en|et)\b/g, ' ').replace(/[^a-z]+/g, ' ').trim();
  const memes = (a, b) => { const x = cle(a).split(' ').filter(Boolean), y = cle(b).split(' ').filter(Boolean); return x.filter(m => y.includes(m)).length >= Math.min(x.length, y.length, 2); };
  // Le plus proche d'abord, d'après la commune où se trouve le partenaire (positions ajoutées par « preparer »)
  const proches = (l, c) => l.slice().sort((a, b) => (a.x == null ? 1e9 : dist(a, c)) - (b.x == null ? 1e9 : dist(b, c)));
  const dist = (a, c) => { const k = Math.cos((a.y + c.y) * Math.PI / 360); return Math.hypot((a.x - c.x) * k, a.y - c.y); };
  function preparer(o, communes) { const par = new Map(communes.map(c => [c.c, c])); for (const p of o.partenaires) { const c = par.get(p.c); if (c) { p.x = c.x; p.y = c.y; p.ville = c.n; } } o.par = new Map(o.fiches.map(f => [f[0], f])); return o; }
  const deSituation = (o, id) => liste(FICHES[id]).map(k => o.par.get(k)).filter(Boolean);
  const partenaires = (o, id, c) => liste(PART[id]).flatMap(k => choisir(o.partenaires, k, c));
  const situationsDe = f => Object.keys(FICHES).filter(k => liste(FICHES[k]).includes(f));
  const lienFiche = id => 'https://www.service-public.gouv.fr/particuliers/vosdroits/' + id;
  /* Veille : l'archive officielle des fiches (« vosdroits-latest.zip »), relue sur le poste. Renvoie les fiches suivies qui ont changé. */
  async function comparer(entrees, o, texte) {
    const r = [], vus = new Set(); let fin = '';
    for (const e of entrees) {
      const m = /(?:^|\/)(F\d+)\.xml$/.exec(e.nom); if (!m || !o.par.has(m[1])) continue; vus.add(m[1]);
      const t = texte(await e.lire()).slice(0, 6000), d = (/<dc:date>[^<]*?(\d{4}-\d\d-\d\d)<\/dc:date>/.exec(t) || [])[1] || '', i = (/dateDerniereModificationImportante="(\d{4}-\d\d-\d\d)/.exec(t) || [])[1] || '', titre = (/<dc:title>([^<]*)<\/dc:title>/.exec(t) || [])[1] || '', a = o.par.get(m[1]);
      if (d > fin) fin = d; if (d && d > a[2]) r.push({ id: m[1], titre: titre.replace(/&#39;|&apos;|'/g, '’').replace(/&amp;/g, '&') || a[1], avant: a[2], date: d, importante: !!i && i > (a[3] || '') && i > a[2], v: situationsDe(m[1]) });
    }
    if (vus.size < o.fiches.length * .5) return null; // ce n'est pas la bonne archive
    return { lues: vus.size, fin, disparues: o.fiches.filter(f => !vus.has(f[0])).map(f => ({ id: f[0], titre: f[1], v: situationsDe(f[0]) })), changees: r.sort((a, b) => (b.importante - a.importante) || (a.date < b.date ? 1 : -1)) };
  }
  const api = { FICHES, PART, preparer, deSituation, partenaires, situationsDe, lienFiche, comparer, proches, choisir };
  racine.RJ = Object.assign(racine.RJ || {}, { officiel: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
