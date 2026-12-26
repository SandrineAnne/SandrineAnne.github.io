/* RH en commune — lire les tableaux d'une réponse collée : Markdown, ou copiés d'une page ou d'un tableur (tabulations). Sert à l'outil et à la base Grist. */
(function (racine) {
  'use strict';
  const cellules = l => l.replace(/^\s*\|/, '').replace(/\|\s*$/, '').split(/(?<!\\)\|/).map(x => x.replace(/\\\|/g, '|').replace(/<br\s*\/?>/gi, ' ').replace(/\*\*|`/g, '').replace(/^\s*_(.*)_\s*$/, '$1').trim());
  const lienNu = t => { const m = /^\[[^\]]*\]\((https:\/\/[^)\s]+)\)$/.exec(t) || /^<(https:\/\/[^>\s]+)>$/.exec(t); return m ? m[1] : t; };
  function tableaux(texte) {
    const r = []; let cours = null;
    for (const brut of String(texte || '').slice(0, 400000).split(/\r?\n/)) {
      const l = brut.trim(), md = l.startsWith('|') || (l.includes(' | ') && !brut.includes('\t')); if (!l || (!md && !brut.includes('\t'))) { cours = null; continue; }
      const c = md ? cellules(l) : brut.split('\t').map(x => x.trim()); if (c.every(x => /^:?-{2,}:?$/.test(x) || x === '')) continue; if (!cours) r.push(cours = []); cours.push(c.map(lienNu));
    }
    return r.filter(t => t.length);
  }
  /* Deux lignes parlent-elles de la même règle ? Les mots pleins des titres, ramenés à leur début, et le lien. Sert à demander, jamais à décider. */
  const VIDES = new Set('avec dans pour plus sans entre apres avant agent agents commune mairie peut doit etre quand leur cette nouveau nouvelle regle depuis jusqu fonction publique territoriale partir quel quelle centre gestion'.split(' '));
  const mots = t => new Set(String(t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').split(/[^a-z0-9]+/).filter(x => x.length > 3 && !VIDES.has(x)).map(x => x.slice(0, 5)));
  const parente = (a, b) => { const x = mots(a), y = mots(b), n = [...x].filter(z => y.has(z)).length; return n ? n / Math.max(2, Math.min(x.size, y.size)) : 0; };
  const page = u => String(u || '').replace(/[?#].*$/, '').replace(/\/(\d{4}-\d\d-\d\d)?\/?$/, '');
  /* a, b : { t: titre, u: lien, s: [situations] } */
  const proches = (a, b) => { const p = parente(a.t, b.t), m = (a.s || []).some(x => (b.s || []).includes(x)); return (!!page(a.u) && page(a.u) === page(b.u)) || p >= .75 || (m && p >= .34); };
  const api = { tableaux, parente, proches };
  racine.RJ = Object.assign(racine.RJ || {}, { tableaux: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
