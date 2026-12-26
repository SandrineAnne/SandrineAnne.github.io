/* RH en commune — lire les chiffres publics d'une commune : comptes, repères, voisines. Une donnée absente reste absente. */
(function (racine) {
  'use strict';
  const noeud = typeof require === 'function' && typeof module !== 'undefined';
  const C = noeud ? require('./centre.js') : racine.RJ.centre;
  const STRATES = [[0, 249], [250, 499], [500, 999], [1000, 1999], [2000, 3499], [3500, 9999], [10000, Infinity]];
  const nb = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');
  const strate = p => STRATES.find(s => p >= s[0] && p <= s[1]);
  const nomStrate = s => (s[1] === Infinity ? '10 000 habitants et plus' : s[0] === 0 ? 'moins de 250 habitants' : nb(s[0]) + ' à ' + nb(s[1]) + ' habitants');
  const mediane = l => { const a = l.filter(x => x != null && isFinite(x)).sort((x, y) => x - y), n = a.length; return n ? (n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2) : null; };
  const parHab = c => (c.fp[7] > 0 && c.p ? c.fp[7] / c.p : null);
  const part = c => (c.fp[7] > 0 && c.df > 0 ? c.fp[7] / c.df * 100 : null);
  // Part des contractuels dans les rémunérations de titulaires et de contractuels (comptes 6411 et 6413).
  const contrat = (c, i) => { const d = c.d[i]; if (!d) return null; const t = Math.max(0, d.tit || 0), k = Math.max(0, d.ctr || 0); return t + k > 5000 ? k / (t + k) * 100 : null; };
  const evol = c => (c.fp[1] > 5000 && c.fp[7] > 0 ? (c.fp[7] / c.fp[1] - 1) * 100 : null); // 2019 → 2025
  function reperes(communes) {
    const r = new Map();
    for (const s of STRATES) { const l = communes.filter(c => strate(c.p) === s); r.set(s, { n: l.length, nom: nomStrate(s), parHab: mediane(l.map(parHab)), part: mediane(l.map(part)), contrat: mediane(l.map(c => contrat(c, 1))), evol: mediane(l.map(evol)) }); }
    return r;
  }
  const rad = x => x * Math.PI / 180;
  const km = (a, b) => 12742 * Math.asin(Math.sqrt(Math.sin(rad(b.y - a.y) / 2) ** 2 + Math.cos(rad(a.y)) * Math.cos(rad(b.y)) * Math.sin(rad(b.x - a.x) / 2) ** 2));
  const voisines = (communes, c, n) => communes.filter(x => x !== c).map(x => ({ c: x, km: km(c, x) })).sort((a, b) => a.km - b.km).slice(0, n || 6);
  // Comité social propre : au moins 50 agents d'après Sirene et pas de mention du comité du centre dans l'annuaire.
  const cstPropre = c => !(c.sv || []).includes('cst') && !!C.TRANCHES[c.tr] && C.TRANCHES[c.tr][0] >= 50;

  const total = (communes, i) => communes.reduce((s, c) => s + (c.fp[i] || 0), 0);

  const pct = x => (x == null ? '—' : (x > 0 ? '+ ' : x < 0 ? '− ' : '') + Math.abs(Math.round(x)) + ' %');
  const api = { STRATES, strate, nomStrate, mediane, parHab, part, contrat, evol, reperes, km, voisines, cstPropre, total, pct };
  racine.RJ = Object.assign(racine.RJ || {}, { chiffres: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
