/* RH en commune — archive ZIP sans compression, pour écrire un .docx sans bibliothèque extérieure. */
(function (racine) {
  'use strict';
  const TABLE = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc = o => { let c = 0xffffffff; for (const b of o) c = TABLE[(c ^ b) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  function zip(fichiers) {
    const enc = new TextEncoder(), morceaux = [], centre = []; let place = 0;
    const entier = (v, n) => Array.from({ length: n }, (_, i) => (v >>> (8 * i)) & 255);
    for (const [nom, contenu] of Object.entries(fichiers)) {
      const n = enc.encode(nom), d = typeof contenu === 'string' ? enc.encode(contenu) : contenu;
      // Drapeau 0x0800 : noms en UTF-8. Date fixe (1er janvier 1980) : même contenu, même fichier.
      const commun = [...entier(20, 2), ...entier(0x0800, 2), 0, 0, 0, 0, 0x21, 0, ...entier(crc(d), 4), ...entier(d.length, 4), ...entier(d.length, 4), ...entier(n.length, 2), 0, 0];
      morceaux.push(new Uint8Array([0x50, 0x4b, 3, 4, ...commun]), n, d);
      centre.push(new Uint8Array([0x50, 0x4b, 1, 2, 20, 0, ...commun, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, ...entier(place, 4)]), n);
      place += 30 + n.length + d.length;
    }
    const taille = centre.reduce((s, x) => s + x.length, 0), nb = Object.keys(fichiers).length;
    const tout = [...morceaux, ...centre, new Uint8Array([0x50, 0x4b, 5, 6, 0, 0, 0, 0, ...entier(nb, 2), ...entier(nb, 2), ...entier(taille, 4), ...entier(place, 4), 0, 0])];
    const r = new Uint8Array(tout.reduce((s, x) => s + x.length, 0)); let i = 0; for (const x of tout) { r.set(x, i); i += x.length; } return r;
  }
  const api = { zip, crc };
  racine.RJ = Object.assign(racine.RJ || {}, { archive: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
