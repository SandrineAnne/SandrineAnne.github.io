/* RH en commune — lire sur le poste, sans bibliothèque ni réseau : archive .zip, classeur .xlsx, tableau .csv, document .docx, texte.
   Tout fichier reçu est tenu pour douteux : tailles bornées, aucun XML externe suivi, tout ressort en texte. */
(function (racine) {
  'use strict';
  const MAX = { fichier: 60e6, detendu: 40e6, entrees: 12000, lignes: 20000, colonnes: 80 };
  const u16 = (o, i) => o[i] | (o[i + 1] << 8), u32 = (o, i) => (u16(o, i) | (u16(o, i + 2) << 16)) >>> 0;
  const texte = o => { const t = new TextDecoder('utf-8').decode(o); return t.includes('\ufffd') ? new TextDecoder('windows-1252').decode(o) : t.replace(/^\ufeff/, ''); };
  class Refus extends Error {}
  async function detendre(o, taille) {
    const lecteur = new Blob([o]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(), l = []; let n = 0;
    for (;;) { const { done, value } = await lecteur.read(); if (done) break; n += value.length; if (n > MAX.detendu || (taille && n > taille + 1024)) { lecteur.cancel().catch(() => 0); throw new Refus('Fichier trop gros une fois ouvert.'); } l.push(value); }
    const r = new Uint8Array(n); let i = 0; for (const x of l) { r.set(x, i); i += x.length; } return r;
  }
  /* Renvoie les entrées d'une archive : [{ nom, lire() }] */
  function zip(o) {
    if (o.length > MAX.fichier) throw new Refus('Ce fichier est trop gros.');
    let f = o.length - 22; while (f >= 0 && f > o.length - 66000 && u32(o, f) !== 0x06054b50) f--; if (f < 0 || u32(o, f) !== 0x06054b50) throw new Refus('Ce fichier est abîmé ou n’est pas une archive.');
    const nb = u16(o, f + 10); let i = u32(o, f + 16); if (nb > MAX.entrees) throw new Refus('Trop de fichiers dans cette archive.');
    const r = [];
    for (let k = 0; k < nb; k++) {
      if (u32(o, i) !== 0x02014b50) throw new Refus('Cette archive est abîmée.');
      const mode = u16(o, i + 10), pris = u32(o, i + 20), taille = u32(o, i + 24), ln = u16(o, i + 28), le = u16(o, i + 30), lc = u16(o, i + 32), place = u32(o, i + 42), chiffre = u16(o, i + 8) & 1, nom = texte(o.subarray(i + 46, i + 46 + ln));
      r.push({ nom, taille, async lire() {
        if (chiffre) throw new Refus('Ce fichier est protégé par un mot de passe.'); if (taille > MAX.detendu) throw new Refus('Fichier trop gros une fois ouvert.');
        const d = place + 30 + u16(o, place + 26) + u16(o, place + 28), brut = o.subarray(d, d + pris); if (mode === 0) return brut; if (mode !== 8) throw new Refus('Compression inconnue.'); return detendre(brut, taille);
      } });
      i += 46 + ln + le + lc;
    }
    return r;
  }
  const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
  const clair = t => t.replace(/&(#x[0-9a-f]+|#\d+|\w+);/gi, (m, x) => (x[0] === '#' ? String.fromCodePoint(Math.min(0x10ffff, x[1] === 'x' || x[1] === 'X' ? parseInt(x.slice(2), 16) : +x.slice(1)) || 32) : ENT[x] || m));
  const attr = (b, n) => { const m = new RegExp('\\s' + n + '="([^"]*)"').exec(b); return m ? clair(m[1]) : ''; };
  const sansDoctype = t => { if (/<!DOCTYPE|<!ENTITY/i.test(t)) throw new Refus('Ce fichier contient une déclaration refusée.'); return t; };
  const z2 = n => String(n).padStart(2, '0');
  const serie = (n, d1904) => { const d = new Date(Math.round((n + (d1904 ? 1462 : 0) - 25569) * 864e5)); return isNaN(d) ? '' : d.getUTCFullYear() + '-' + z2(d.getUTCMonth() + 1) + '-' + z2(d.getUTCDate()); };
  const colonne = ref => { let n = 0; for (const c of ref) { const k = c.charCodeAt(0) - 64; if (k < 1 || k > 26) break; n = n * 26 + k; } return n - 1; };
  const DATES = new Set([14, 15, 16, 17, 22, 27, 30, 36, 50, 57]);
  /* Classeur : [{ nom, lignes: [[texte, …], …] }]. Une date devient « 2027-01-31 ». */
  async function xlsx(o) {
    const e = new Map(zip(o).map(x => [x.nom.replace(/^\//, ''), x])), lire = async n => (e.has(n) ? sansDoctype(texte(await e.get(n).lire())) : ''), cl = await lire('xl/workbook.xml'); if (!cl) throw new Refus('Ce fichier n’est pas un classeur Excel récent (.xlsx).');
    const rel = new Map([...(await lire('xl/_rels/workbook.xml.rels')).matchAll(/<Relationship\b[^>]*>/g)].map(m => [attr(m[0], 'Id'), attr(m[0], 'Target')])), d1904 = /date1904="(1|true)"/.test(cl);
    const partages = [...(await lire('xl/sharedStrings.xml')).matchAll(/<(?:x:)?si>([\s\S]*?)<\/(?:x:)?si>|<(?:x:)?si\/>/g)].map(m => [...(m[1] || '').replace(/<rPh[\s\S]*?<\/rPh>/g, '').matchAll(/<(?:x:)?t(?:\s[^>]*)?>([\s\S]*?)<\/(?:x:)?t>/g)].map(x => clair(x[1])).join(''));
    const st = await lire('xl/styles.xml'), perso = new Set([...st.matchAll(/<numFmt\b[^>]*>/g)].filter(m => /[dy]/i.test(attr(m[0], 'formatCode').replace(/"[^"]*"|\[[^\]]*\]|\\./g, ''))).map(m => +attr(m[0], 'numFmtId')));
    const xfs = [...((/<cellXfs\b[\s\S]*?<\/cellXfs>/.exec(st) || [''])[0]).matchAll(/<xf\b[^>]*>/g)].map(m => { const n = +attr(m[0], 'numFmtId'); return DATES.has(n) || perso.has(n); });
    const r = [];
    for (const m of cl.matchAll(/<(?:x:)?sheet\b[^>]*>/g)) {
      if (/state="(veryH|h)idden"/.test(m[0])) continue; const but = rel.get(attr(m[0], 'r:id')); if (!but) continue;
      const x = await lire((but.startsWith('/') ? but.slice(1) : 'xl/' + but).replace(/^xl\/\.\.\//, '')), lignes = [];
      for (const l of x.matchAll(/<(?:x:)?row\b([^>]*)>([\s\S]*?)<\/(?:x:)?row>/g)) {
        const n = +attr(l[1], 'r') || lignes.length + 1; if (n > MAX.lignes) break; while (lignes.length < n) lignes.push([]); const L = lignes[n - 1]; let suiv = 0;
        for (const c of l[2].matchAll(/<(?:x:)?c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/(?:x:)?c>)/g)) {
          const ref = attr(c[1], 'r'), i = ref ? colonne(ref) : suiv; suiv = i + 1; if (i < 0 || i >= MAX.colonnes || !c[2]) continue; const t = attr(c[1], 't'), v = /<(?:x:)?v[^>]*>([\s\S]*?)<\/(?:x:)?v>/.exec(c[2]);
          let val = t === 'inlineStr' ? [...c[2].matchAll(/<(?:x:)?t(?:\s[^>]*)?>([\s\S]*?)<\/(?:x:)?t>/g)].map(y => clair(y[1])).join('') : !v ? '' : t === 's' ? partages[+v[1]] || '' : t === 'b' ? (v[1] === '1' ? 'oui' : 'non') : t === 'e' ? '' : clair(v[1]);
          if (!t || t === 'n') { const nb = Number(val); if (val !== '' && isFinite(nb)) val = xfs[+attr(c[1], 's')] && nb > 0 && nb < 2958466 ? serie(nb, d1904) : String(Math.round(nb * 1e10) / 1e10); }
          while (L.length < i) L.push(''); L[i] = val.trim();
        }
      }
      r.push({ nom: attr(m[0], 'name'), lignes });
    }
    return r;
  }
  function csv(o) {
    const t = typeof o === 'string' ? o : texte(o), tete = t.slice(0, t.indexOf('\n') < 0 ? 2000 : t.indexOf('\n')), sep = [';', '\t', ','].map(s => [tete.split(s).length, s]).sort((a, b) => b[0] - a[0])[0][1], L = [[]]; let v = '', cote = false;
    for (let i = 0; i < t.length; i++) { const c = t[i]; if (cote) { if (c === '"') { if (t[i + 1] === '"') { v += '"'; i++; } else cote = false; } else v += c; } else if (c === '"' && !v) cote = true; else if (c === sep) { L[L.length - 1].push(v.trim()); v = ''; } else if (c === '\n') { L[L.length - 1].push(v.trim()); v = ''; if (L.length >= MAX.lignes) break; L.push([]); } else if (c !== '\r') v += c; }
    L[L.length - 1].push(v.trim()); return [{ nom: 'Tableau', lignes: L }];
  }
  /* Document Word : [{ titre: true|false, t }] ; un tableau donne une ligne par rang, cellules séparées par « : ». */
  async function docx(o) {
    const e = zip(o).find(x => x.nom === 'word/document.xml'); if (!e) throw new Refus('Ce document n’est pas un fichier Word récent (.docx).');
    const x = sansDoctype(texte(await e.lire())).replace(/<w:(del|instrText)\b[\s\S]*?<\/w:\1>/g, ''), para = p => { const s = /<w:pStyle w:val="([^"]*)"/.exec(p); return { titre: !!(s && /^(heading|titre|title)/i.test(s[1])) || /<w:outlineLvl/.test(p), t: [...p.matchAll(/<w:t(?:\s[^>]*)?>([\s\S]*?)<\/w:t>|<w:(tab|br)\b[^>]*>/g)].map(m => (m[2] ? ' ' : clair(m[1]))).join('').replace(/\s+/g, ' ').trim() }; };
    const r = [];
    for (const b of x.split(/(<w:tr\b[\s\S]*?<\/w:tr>)/)) {
      if (b.startsWith('<w:tr')) { const c = [...b.matchAll(/<w:tc\b[\s\S]*?<\/w:tc>/g)].map(m => [...m[0].matchAll(/<w:p\b[\s\S]*?<\/w:p>/g)].map(y => para(y[0]).t).filter(Boolean).join(' ')).filter(Boolean); if (c.length) r.push({ titre: false, t: c.join(' : ') }); } else for (const m of b.matchAll(/<w:p\b[^>]*>[\s\S]*?<\/w:p>/g)) { const p = para(m[0]); if (p.t) r.push(p); }
    }
    return r;
  }
  /* « 31/01/2027 », « 31-1-27 », « 2027-01-31 » → « 2027-01-31 », sinon '' */
  function date(v) {
    const t = String(v == null ? '' : v).trim(); let m = /^(\d{4})-(\d\d)-(\d\d)/.exec(t), a, b, c; if (m) [, a, b, c] = m; else if ((m = /^(\d{1,2})[/.\- ](\d{1,2})[/.\- ](\d{4}|\d{2})$/.exec(t))) { [, c, b, a] = m; if (a.length === 2) a = (+a > 45 ? '19' : '20') + a; } else return '';
    const d = new Date(Date.UTC(+a, +b - 1, +c)); return d.getUTCMonth() === +b - 1 && d.getUTCDate() === +c && +a > 1900 && +a < 2100 ? a + '-' + z2(b) + '-' + z2(c) : '';
  }
  const api = { zip, xlsx, csv, docx, texte, date, clair, attr, Refus, MAX };
  racine.RJ = Object.assign(racine.RJ || {}, { lire: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
