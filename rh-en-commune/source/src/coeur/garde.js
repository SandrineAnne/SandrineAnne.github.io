/* RH en commune — réservé à la page du centre de gestion : le contrôle avant envoi. Il se refait tout seul à chaque mise à jour acceptée.
   « bloque » : l'outil des mairies serait faux ou cassé, rien ne part. « avertit » : une personne regarde, puis décide. */
(function (racine) {
  'use strict';
  const noeud = typeof require === 'function' && typeof module !== 'undefined', R = racine.RJ || {};
  const D = noeud ? require('./dates.js') : R.dates, C = noeud ? require('./centre.js') : R.centre, B = noeud ? require('./situations.js') : R.situations, AN = noeud ? require('./annee.js') : R.annee, M = noeud ? require('./maj.js') : R.maj;
  const ABIME = /undefined|NaN|\[object|\bnull\b/, pl = (n, a, b) => n + ' ' + (n > 1 ? b : a), jm = d => d.split('-').reverse().join('/');

  /* Une petite, deux moyennes, deux grandes communes, et celles que les seuils séparent : assez pour voir une réponse cassée. */
  const temoins = communes => { const v = [100, 340, 360, 1500, 2100, 3400, 3600, 9000, 40000].map(p => communes.filter(c => c.aff !== 0).reduce((a, c) => (Math.abs(c.p - p) < Math.abs(a.p - p) ? c : a))); return [...new Set(v.concat(communes.find(c => c.aff === 0) || []))]; };
  function reponses(F, jour, long) {
    const casses = new Set(), sans = new Set();
    for (const c of temoins(F.communes)) { const k = AN.contexte(c, jour, long); for (const s of B.S) {
      let x; try { x = B.repondre(s, B.depart(s, c, jour), c, k); } catch { casses.add(s.titre); continue; }
      if (!x.essentiel || !x.etapes.length || ABIME.test(JSON.stringify([x.essentiel, x.tard, x.etapes.map(e => [e.titre, e.texte, e.quand.m]), x.attention, x.pieces]).replace(/:null|,null|\[null/g, ''))) casses.add(s.titre);
      for (const e of x.etapes) { if (!e.p.length && !e.n) sans.add(s.titre); for (const p of e.p) { const t = F.textes[p.ref]; if (!t || !JSON.stringify(t).includes(JSON.stringify(p.passage).slice(1, -1))) sans.add(s.titre); } }
    } } return { casses: [...casses], sans: [...sans] };
  }
  /* avant : la mise à jour précédente, pour voir ce qui a bougé d'un coup. */
  function controler(F, avant, jour, long) {
    const l = [], dire = (id, bon, oui, non, bloque) => l.push({ id, etat: bon ? 'bon' : bloque ? 'bloque' : 'avertit', dit: bon ? oui : non }), m = F.maj || {}, r = reponses(F, jour, long), liste = x => x.slice(0, 4).join(' ; ') + (x.length > 4 ? ' ; et ' + (x.length - 4) + ' de plus' : '');
    dire('reponses', !r.casses.length, 'Les ' + B.S.length + ' situations se calculent, pour toutes les tailles de communes.', 'Des réponses sont abîmées : ' + liste(r.casses) + '.', true);
    dire('textes', !r.sans.length, 'Chaque étape cite son texte, et le passage s’y retrouve mot pour mot.', 'Un texte de loi manque ou ne correspond plus : ' + liste(r.sans) + '.', true);
    const sans = Object.values(C.INSTANCES).filter(i => !i.seances.some(s => s.date >= jour)).map(i => i.nom); dire('seances', !sans.length, 'Chaque instance a une séance à venir.', 'Aucune séance à venir : ' + sans.join(' ; ') + '. Les mairies ne sauront pas quand envoyer un dossier.');
    const S = M.SOURCES(F), nom = k => S.filter(s => M.etat(s, jour) === k).map(s => s.nom), dep = nom('depasse'), rev = nom('revoir'); dire('sources', !dep.length && !rev.length, 'Les ' + S.length + ' sources sont à jour.', (dep.length ? 'Dépassé : ' + liste(dep) + '. ' : '') + (rev.length ? 'À revoir : ' + liste(rev) + '. ' : '') + 'Les mairies verront un avertissement sur les pages concernées.');
    const sv = z => new Map(Object.entries((z || {}).communes || {}).filter(x => x[1].sv).map(x => [x[0], x[1].sv.slice().sort().join()])), b = F.base ? F.base.communes : new Map(), a0 = sv(avant), a1 = sv(m), lu = (z, c) => (z.has(c) ? z.get(c) : (b.get(c) || []).slice().sort().join()), bouge = F.communes.filter(c => lu(a0, c.c) !== lu(a1, c.c)), vides = bouge.filter(c => !lu(a1, c.c));
    dire('masse', bouge.length <= F.communes.length / 10 && vides.length < 6, bouge.length ? pl(bouge.length, 'commune change de convention.', 'communes changent de convention.') : 'Les conventions des communes n’ont pas bougé.', pl(bouge.length, 'commune change', 'communes changent') + ' de convention d’un coup' + (vides.length ? ', dont ' + vides.length + ' qui n’en ont plus aucune' : '') + '. Est-ce voulu ? Une colonne du classeur a peut-être été décalée.');
    const L0 = F.base ? F.base.L.filter(x => !x.libre) : [], gardees = new Set((m.change || L0.map(x => ({ ref: x.t }))).map(x => x.ref || x.t)), parties = L0.filter(x => !gardees.has(x.t)); dire('retraits', parties.length <= 3, parties.length ? pl(parties.length, 'règle ancienne est sortie, signée.', 'règles anciennes sont sorties, signées.') : 'Aucune règle n’est sortie.', parties.length + ' règles anciennes sont sorties : ' + liste(parties.map(x => x.t)) + '. À relire ensemble.');
    const rv = (m.notes || []).filter(x => x.etat === 'revision').length; dire('revision', rv < 4, rv ? pl(rv, 'situation est en révision : les mairies verront qu’il faut appeler.', 'situations sont en révision : les mairies verront qu’il faut appeler.') : 'Aucune situation n’est en révision.', rv + ' situations sont en révision. Beaucoup d’appels sont à prévoir.');
    dire('adresse', !!m.adresse, 'Les mairies trouvent l’outil à une adresse fixe.', 'L’adresse où les mairies ouvrent l’outil n’est pas écrite. Sans elle, une mairie ne peut pas savoir s’il existe plus récent.');
    return { liste: l, etat: l.some(x => x.etat === 'bloque') ? 'bloque' : l.some(x => x.etat === 'avertit') ? 'avertit' : 'bon' };
  }
  /* Le fichier fabriqué est relu avant d'être donné : il doit s'ouvrir, porter la mise à jour, et ne rien contenir du centre. */
  function relire(html, maj) {
    if (!html.startsWith('<!DOCTYPE html>') || !html.trimEnd().endsWith('</html>') || html.length < 600000) return 'le fichier est incomplet'; if (html.includes('data-cote="centre"') || !html.includes("COTE = 'mairie'")) return 'des pages du centre sont restées dedans';
    for (const id of ['d-loiret', 'd-textes', 'd-documents', 'd-officiel', 'd-jurisprudence', 'd-postes']) if (!html.includes('id="' + id + '"')) return 'des données manquent (' + id + ')';
    const z = html.match(/<script type="application\/json" id="d-maj">([\s\S]*?)<\/script>/); try { if (JSON.stringify(JSON.parse(z[1])) !== JSON.stringify(JSON.parse(JSON.stringify(maj)))) return 'la mise à jour écrite n’est pas celle qui est affichée'; } catch { return 'la mise à jour écrite est illisible'; }
    return '';
  }
  /* Le message aux mairies : l'adresse, ce qui change, ce qui est nouveau depuis le dernier envoi. */
  function annonce(F, avant, long) {
    const m = F.maj, vus = new Set(((avant || {}).change || []).map(x => x.t).filter(Boolean)), neufs = (m.change || []).filter(x => x.libre && !vus.has(x.t)), n0 = new Map(((avant || {}).notes || []).map(x => [x.v, x.t])), notes = (m.notes || []).filter(x => x.t && n0.get(x.v) !== x.t).map(x => (B.S.find(s => s.id === x.v) || {}).titre), l = neufs.map(x => '- ' + x.t + ', à partir du ' + long(x.d) + '.').concat(notes.map(t => '- Une précision du centre sur : ' + t.charAt(0).toLowerCase() + t.slice(1) + '.'));
    return ['Bonjour,', '', 'L’outil « RH en commune » est à jour au ' + long(m.le) + '.' + (m.adresse ? ' Il s’ouvre toujours à la même adresse : ' + m.adresse : ''), ''].concat(l.length ? ['Ce qui est nouveau :'].concat(l, '') : [], m.adresse ? ['Le plus simple est de garder cette adresse en favori. Une mairie qui préfère un fichier sur son poste le remplace par celui que cette page propose d’enregistrer.', ''] : [], ['Bien à vous,', '[À COMPLÉTER : nom, service, téléphone]']).join('\n');
  }
  const api = { controler, relire, annonce, reponses, temoins };
  racine.RJ = Object.assign(racine.RJ || {}, { garde: api });
  if (noeud) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
