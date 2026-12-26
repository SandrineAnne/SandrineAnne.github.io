/* RH en commune — dates : jours fériés, jours francs, mois, agenda (RG-51). Cœur pur, sans horloge : « aujourd'hui » est toujours reçu. */
(function (racine) {
  'use strict';
  const bonne = d => { if (!/^\d{4}-\d{2}-\d{2}$/.test(d || '')) return false; const x = new Date(d + 'T00:00:00Z'); return !isNaN(x) && x.toISOString().slice(0, 10) === d; };
  const iso = t => new Date(t).toISOString().slice(0, 10), temps = d => Date.parse(d + 'T00:00:00Z');
  const plus = (d, jours) => (bonne(d) ? iso(temps(d) + jours * 864e5) : '');
  // Même quantième ; à défaut, dernier jour du mois (31 janvier + 1 mois = 28 ou 29 février).
  function plusMois(d, mois) {
    if (!bonne(d)) return ''; const [a, m, j] = d.split('-').map(Number), n = a * 12 + m - 1 + mois, an = Math.floor(n / 12), mo = n - an * 12;
    return iso(Date.UTC(an, mo, Math.min(j, new Date(Date.UTC(an, mo + 1, 0)).getUTCDate())));
  }
  const ecart = (de, a) => Math.round((temps(a) - temps(de)) / 864e5);
  // Dimanche de Pâques (calcul grégorien de Meeus) : trois fêtes légales en dépendent.
  function paques(an) {
    const a = an % 19, b = Math.floor(an / 100), c = an % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), n = h + l - 7 * m + 114;
    return iso(Date.UTC(an, Math.floor(n / 31) - 1, n % 31 + 1));
  }
  // Les onze fêtes légales de l'article L. 3133-1 du code du travail. Les jours propres à l'Alsace et à la Moselle n'y sont pas.
  const feries = an => { const p = paques(an); return [an + '-01-01', plus(p, 1), an + '-05-01', an + '-05-08', plus(p, 39), plus(p, 50), an + '-07-14', an + '-08-15', an + '-11-01', an + '-11-11', an + '-12-25']; };
  const ouvre = d => { const j = new Date(temps(d)).getUTCDay(); return j !== 0 && j !== 6 && !feries(Number(d.slice(0, 4))).includes(d); };
  const ouvreAvant = d => { let x = d; while (!ouvre(x)) x = plus(x, -1); return x; };
  const ouvreApres = d => { let x = d; while (!ouvre(x)) x = plus(x, 1); return x; };
  // « n jours francs au moins avant celui de la réunion » : ni le jour de l'envoi ni celui de la réunion ne comptent.
  const convocation = (seance, francs) => plus(seance, -(francs + 1));

  /* Agenda au format iCalendar : des journées entières, rien d'autre. */
  const nettoyer = t => String(t || '').replace(/\\/g, '\\\\').replace(/\r?\n/g, '\\n').replace(/([,;])/g, '\\$1');
  function plier(ligne) { // 75 octets au plus par ligne
    const r = []; let l = '', n = 0;
    for (const c of ligne) { const k = new TextEncoder().encode(c).length; if (n + k > (r.length ? 74 : 75)) { r.push(l); l = ''; n = 0; } l += c; n += k; }
    r.push(l); return r.join('\r\n ');
  }
  function agenda(evenements, nom, cree) {
    const j = d => d.replace(/-/g, ''), l = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//RH en commune//FR', 'CALSCALE:GREGORIAN', 'X-WR-CALNAME:' + nettoyer(nom)];
    evenements.filter(e => bonne(e.date)).forEach((e, i) => l.push('BEGIN:VEVENT', 'UID:' + j(e.date) + '-' + i + '-' + empreinte(nom + e.nom) + '@rh-en-commune', 'DTSTAMP:' + j(cree) + 'T000000Z', 'DTSTART;VALUE=DATE:' + j(e.date), 'DTEND;VALUE=DATE:' + j(plus(e.date, 1)), 'SUMMARY:' + nettoyer(e.nom), 'DESCRIPTION:' + nettoyer(e.detail), 'TRANSP:TRANSPARENT', 'END:VEVENT'));
    return l.concat('END:VCALENDAR', '').map(plier).join('\r\n');
  }
  const empreinte = t => { let h = 5381; for (const c of String(t)) h = (h * 33 ^ c.codePointAt(0)) >>> 0; return h.toString(36); };

  const api = { bonne, plus, plusMois, ecart, paques, feries, ouvre, ouvreAvant, ouvreApres, convocation, agenda };
  racine.RJ = Object.assign(racine.RJ || {}, { dates: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
