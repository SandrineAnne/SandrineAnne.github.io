/* RH en commune — les besoins publiés et le poste à plusieurs. Cœur pur : aucune horloge, aucun écran.
   On rapproche des heures de service, jamais des personnes : aucun nom, aucune note, aucun classement de communes ou de candidats.
   La semaine, le blocage et la lecture des heures viennent de « À plusieurs, un vrai emploi » (décembre 2026). */
(function (racine) {
  'use strict';
  const JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'], COMPLET = 35, PLAFOND = 40.25, DEMI = 3.5, MAX = 4; // 115 % de 35 heures ; une demi-journée
  const rad = x => x * Math.PI / 180, plat = s => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').replace(/\bste?\b/g, m => (m === 'st' ? 'saint' : 'sainte')).replace(/[^a-z0-9]+/g, ' ').trim();
  function km(a, b) { const p = rad(b.lat - a.lat), q = rad(b.lon - a.lon), h = Math.sin(p / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(q / 2) ** 2; return 12742 * Math.asin(Math.min(1, Math.sqrt(h))); }
  const JOUR = 86400000, jourDe = n => new Date(Date.UTC(2026, 0, 1) + n * JOUR).toISOString().slice(0, 10), rangDe = iso => Math.round((Date.parse(iso + 'T00:00:00Z') - Date.UTC(2026, 0, 1)) / JOUR);

  /* Lire les données fabriquées par build/postes_donnees.py. Un besoin : une commune, une famille de métiers, ses annonces de la plus récente à la plus ancienne. */
  function lire(D) {
    const noms = new Map(D.voisins.concat([[D.dep, D.nom]])), communes = D.communes.map(([code, n, lon, lat, p, e]) => { const d = code.slice(0, 2); return { code, n, lon, lat, p, epci: e < 0 ? '' : D.epci[e], dep: d, depnom: noms.get(d), dedans: d === D.dep, cle: plat(n), besoins: new Map() }; });
    for (const [c, f, tnc, j, fin, h, nature, ref] of D.offres) { const x = communes[c], b = x.besoins.get(f) || x.besoins.set(f, { c: x, f, annonces: [], tnc: false, heures: 0 }).get(f); b.annonces.push({ tnc: !!tnc, j, fin, heures: h, nature, ref: ref || '' }); if (tnc) { b.tnc = true; if (h && !b.heures) b.heures = h; } }
    return { dep: D.dep, nom: D.nom, fait: D.fait, jusqu: D.jusqu, voisins: D.voisins, familles: D.familles.map(([id, nom], i) => ({ i, id, nom })), communes, par: new Map(communes.map(c => [c.code, c])) };
  }
  /* Les besoins d'une famille. o : { tnc: temps non complet seulement, voisins: départements limitrophes aussi } */
  const besoins = (B, f, o) => B.communes.filter(c => c.besoins.has(f) && (o.voisins || c.dedans)).map(c => c.besoins.get(f)).filter(b => !o.tnc || b.tnc);
  const ecart = (a, b) => Math.min(...a.annonces.flatMap(x => b.annonces.map(y => Math.abs(x.j - y.j))));
  /* Les voisines qui cherchent le même métier, de la plus proche à la plus loin. */
  const autour = (B, c, f, o) => besoins(B, f, o).filter(b => b.c !== c).map(b => ({ b, km: km(c, b.c), jours: c.besoins.has(f) ? ecart(c.besoins.get(f), b) : null })).filter(x => x.km <= o.rayon).sort((x, y) => x.km - y.km);
  /* Le constat d'une famille : combien de communes du département cherchent, combien ont une voisine qui cherche aussi, et combien à moins de trois mois d'écart. */
  function bilan(B, f, o) {
    const T = besoins(B, f, { ...o, tnc: true }), ici = T.filter(b => b.c.dedans); let avec = 0, meme = 0, dehors = 0;
    for (const b of ici) { const l = autour(B, b.c, f, { ...o, tnc: true }); if (l.length) avec++; if (l.some(x => x.jours <= 92)) meme++; if (l.length && l.every(x => !x.b.c.dedans)) dehors++; }
    return { tnc: ici.length, tout: besoins(B, f, { ...o, tnc: false }).filter(b => b.c.dedans).length, avec, meme, dehors };
  }
  /* Un point de départ pour une commune : elle, puis les voisines qui cherchaient au même moment (trois mois d'écart au plus), puis les autres, de la plus proche à la plus loin, à condition qu'elles soient aussi proches entre elles. */
  function proposer(B, c, f, o) {
    const l = [c], tard = x => (x.jours !== null && x.jours > 92 ? 1 : 0); for (const x of autour(B, c, f, { ...o, tnc: true }).sort((a, b) => tard(a) - tard(b) || a.km - b.km)) if (l.length < (o.max || 3) && l.every(y => km(y, x.b.c) <= o.rayon)) l.push(x.b.c); return l;
  }

  /* Des heures aux demi-journées d'environ 3 h 30. L'arrondi se fait sur le total, puis se répartit. */
  function demiJournees(heures) {
    const h = heures.map(x => Math.max(0, Number(x) || 0)), voulu = Math.max(Math.round(h.reduce((a, b) => a + b, 0) / DEMI), h.filter(Boolean).length), r = h.map(x => (x ? Math.max(1, Math.floor(x / DEMI)) : 0));
    let reste = voulu - r.reduce((a, b) => a + b, 0); h.map((x, i) => [x / DEMI - r[i], i]).filter(([, i]) => h[i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).forEach(([, i]) => { if (reste > 0) { r[i]++; reste--; } }); return r;
  }
  const joursDe = m => (m.jours && m.jours.length ? [...new Set(m.jours)].filter(j => j >= 0 && j < 6).sort((a, b) => a - b) : [0, 1, 2, 3, 4]);
  /* La semaine : sans conflit, avec peu de journées coupées en deux, sans samedi si possible, et les jours d'une même commune qui se suivent. */
  function semaine(membres) {
    const n = membres.length, reste = demiJournees(membres.map(m => m.heures)), jours = membres.map(joursDe), marge = 12 - reste.reduce((a, b) => a + b, 0), g = Array.from({ length: 6 }, () => [null, null]); let meilleur = null, cout = Infinity, essais = 0; const minimum = reste.filter(Boolean).length - 1;
    (function poser(j, c, avant, vides) {
      if (++essais > 200000 || cout === minimum) return; let encore = 0; for (let i = 0; i < n; i++) if (reste[i] > 0) { if (i !== avant) encore++; let place = 0; for (let k = j; k < 6; k++) if (jours[i].includes(k)) place += 2; if (place < reste[i]) return; }
      if (c + (avant === null ? Math.max(0, encore - 1) : encore) >= cout) return; if (j === 6) { cout = c; meilleur = g.map(x => x.slice()); return; }
      const ici = []; if (avant !== null) ici.push(avant); for (let i = 0; i < n; i++) if (i !== avant) ici.push(i); const la = ici.filter(i => reste[i] > 0 && jours[i].includes(j)), choix = [];
      for (const i of la) if (reste[i] >= 2) choix.push([i, i]); for (const i of la) for (const k of la) if (i !== k) choix.push([i, k]); if (vides < marge) for (const i of la) choix.push([i, null]); if (vides + 1 < marge) choix.push([null, null]);
      for (const [a, b] of choix) { g[j] = [a, b]; if (a !== null) reste[a]--; if (b !== null) reste[b]--; const x = (a !== null && avant !== null && a !== avant ? 1 : 0) + (b !== null && a !== b ? 101 : 0) + (j === 5 && a !== null ? 150 : 0); poser(j + 1, c + x, b !== null ? b : a !== null ? a : avant, vides + (a === null) + (b === null)); if (a !== null) reste[a]++; if (b !== null) reste[b]++; g[j] = [null, null]; }
    })(0, 0, null, 0);
    const total = membres.reduce((s, m) => s + (Number(m.heures) || 0), 0); return { possible: !!meilleur, grille: meilleur, total, trop: total > PLAFOND };
  }
  /* Pourquoi une semaine ne tient pas : le plus petit groupe qui demande plus de demi-journées que ses jours n'en offrent. */
  function blocage(membres) {
    const b = demiJournees(membres.map(m => m.heures)), jours = membres.map(joursDe); let r = null;
    for (let k = 1; k < 1 << membres.length; k++) { const qui = membres.map((_, i) => i).filter(i => k >> i & 1 && b[i]), u = [...new Set(qui.flatMap(i => jours[i]))].sort((x, y) => x - y), d = qui.reduce((s, i) => s + b[i], 0); if (qui.length && d > 2 * u.length && (!r || qui.length < r.qui.length)) r = { qui, jours: u, besoin: d / 2 }; } return r;
  }
  function lireHeures(texte) { const x = String(texte).trim().toLowerCase().replace(/heures?/, 'h'), m = /^(\d{1,2})\s*h\s*(\d{1,2})?$/.exec(x), v = m ? Number(m[1]) + Number(m[2] || 0) / 60 : /^\d{1,2}([.,]\d{1,2})?$/.test(x) ? Number(x.replace(',', '.')) : NaN; return isFinite(v) && !(m && Number(m[2] || 0) > 59) && v <= COMPLET ? Math.round(v * 4) / 4 : null; }
  const heures = x => { const h = Math.floor(x), m = Math.round((x - h) * 60); return h + '\u00a0h' + (m ? '\u00a0' + String(m).padStart(2, '0') : ''); };

  /* ---------- Le bon contrat ---------- */
  const p = (ref, passage) => ({ ref, passage });
  /* Ce que le total change pour l'agent. « Au total » : toutes ses communes additionnées. */
  const SEUILS = [
    { h: 17.5, nom: 'Mi-temps', dit: 'Un fonctionnaire rejoint un cadre d’emplois, même avec plusieurs communes.', p: p('L. 613-2', 'employé par une ou plusieurs collectivités ou établissements mentionnés à l\'article L. 4 pendant une durée supérieure ou égale à la moitié de la durée légale du travail') },
    { h: 28, nom: 'Retraite des fonctionnaires', dit: 'Un fonctionnaire cotise à la caisse de retraite des fonctionnaires territoriaux (CNRACL).', p: p('L. 613-5', 's\'il effectue un nombre minimal d\'heures de travail fixé par décret'), plus: 'Le seuil de 28 heures est celui que donne collectivites-locales.gouv.fr. Avec plusieurs communes, faire confirmer le calcul par le centre de gestion.' },
    { h: 35, nom: 'Temps complet', dit: 'Un salaire entier, comme dans une grande collectivité.' },
    { h: 40.25, nom: 'Plafond', dit: 'Plusieurs emplois à temps non complet ne dépassent pas 115 % d’un temps complet.', p: p('Décret 91-298, art. 8', 'que si la durée totale de service qui en résulte n\'excède pas de plus de 15 p. 100 celle afférente à un emploi à temps complet') },
  ];
  /* Les quatre formes possibles pour une personne à recruter. membres : [{ c, heures }]. La première « ouverte » n'est pas la meilleure : elles sont dans l'ordre du plus simple au plus lourd pour l'agent. */
  function formes(membres) {
    const C = membres.map(m => m.c), n = C.length, ep = new Set(C.map(c => c.epci)), meme = ep.size === 1 && !ep.has(''), deps = [...new Set(C.map(c => c.dep))], total = membres.reduce((s, m) => s + m.heures, 0), petit = C.every(c => c.p < 3500), nb = ['', 'une commune', 'deux communes', 'trois communes', 'quatre communes'][n] || n + ' communes';
    return [
      { id: 'cdg', statut: 'demande', nom: 'Le centre de gestion emploie', phrase: 'Il recrute la personne et la partage entre ' + (n > 1 ? 'les ' + nb : 'les communes') + '.', employeurs: 1, bulletins: 1, paie: 'Le centre paie, chaque commune rembourse ses heures.', absence: 'Le centre peut chercher un remplaçant.', vote: 'Une convention avec le centre, votée par chaque conseil.',
        etapes: ['Demander si ce service existe, son tarif et son délai.', 'Décrire ensemble les heures, les jours et les tâches.', ...(petit && total >= 17.5 ? ['Moins de 3 500 habitants et au moins un mi-temps : le centre peut recruter pour une durée plus longue et compléter ailleurs, avec l’accord de l’agent.'] : [])],
        textes: [p('L. 452-44', '4° Effectuer des missions permanentes à temps complet ou non complet'), ...(petit && total >= 17.5 ? [p('L. 452-48', 'les centres de gestion peuvent procéder à un recrutement pour une durée supérieure')] : [])], alerte: deps.length > 1 ? 'Deux départements, donc deux centres de gestion : les réunir dès le départ.' : '' },
      { id: 'commun', statut: meme ? 'ouvert' : 'ferme', nom: 'Un service commun avec l’intercommunalité', phrase: meme ? 'La communauté emploie, les communes accueillent.' : 'Ces communes ne sont pas dans la même intercommunalité.', employeurs: 1, bulletins: 1, paie: 'La communauté paie, les communes participent.', absence: 'Une équipe peut prendre le relais.', vote: 'Une convention, une fiche d’impact et l’avis du comité social.',
        etapes: ['Demander à l’intercommunalité si elle a déjà ce service.', 'Écrire la fiche d’impact pour les agents.', 'Recueillir l’avis du comité social, puis signer la convention.'],
        textes: [p('CGCT L. 5211-4-2', 'peuvent se doter de services communs, chargés de l\'exercice de missions fonctionnelles ou opérationnelles'), p('CGCT L. 5211-4-2', 'La convention et ses annexes sont soumises à l\'avis du ou des comités sociaux territoriaux compétents')], alerte: '' },
      { id: 'mad', statut: 'demande', nom: 'Une commune emploie, les autres accueillent', phrase: 'C’est la mise à disposition. Elle vaut pour un fonctionnaire.', employeurs: 1, bulletins: 1, paie: 'Une commune paie, les autres remboursent.', absence: 'La commune qui emploie s’en occupe.', vote: 'Une convention par commune d’accueil, trois ans au plus, renouvelable.',
        etapes: ['Obtenir l’accord de l’agent. Il lit la convention avant la signature.', 'Informer le conseil de la commune qui emploie.', n > 2 ? 'Signer une convention avec chaque commune d’accueil.' : 'Signer la convention.', 'Prendre l’arrêté : trois ans au plus, renouvelables.'],
        textes: [p('L. 512-13', 'Le fonctionnaire territorial peut être mis à disposition pour y accomplir tout ou partie de son service'), p('L. 512-15', 'La mise à disposition donne lieu à remboursement'), p('Décret 2008-580, art. 3', 'Elle est prononcée pour une durée maximale de trois ans et peut être renouvelée')], alerte: 'Pour un contractuel, la loi ne prévoit pas ce prêt entre deux communes voisines.' },
      { id: 'cumul', statut: 'ouvert', nom: 'Chaque commune recrute pour ses heures', phrase: 'La même personne a un emploi dans chaque commune.', employeurs: n, bulletins: n, paie: 'Chaque commune paie ses heures.', absence: 'Chaque commune cherche de son côté, sauf accord.', vote: 'Une délibération et une annonce par commune.',
        etapes: ['Chaque conseil crée son emploi et fixe ses heures.', 'Publier le même jour, faire un seul entretien ensemble.', 'Signer un accord sur les jours, les congés et les trajets.'],
        textes: [p('Décret 91-298, art. 3', 'fixe la durée hebdomadaire de service afférente à l\'emploi en fraction de temps complet exprimée en heures'), p('Décret 91-298, art. 14', 'par l\'autorité de la collectivité ou de l\'établissement auquel le fonctionnaire consacre la plus grande partie de son activité')], alerte: deps.length > 1 ? 'Deux départements : prévenir les deux centres de gestion.' : '' },
    ];
  }
  /* Si la personne n'est pas fonctionnaire : le motif que la loi ouvre à chaque commune, avant puis après le regroupement. */
  function motif(c, h, f) {
    if (c.p < 1000) return { n: '3°', dit: 'moins de 1 000 habitants', p: p('L. 332-8', '3° Pour tous les emplois des communes de moins de 1 000 habitants') };
    if (f === 'secretariat' && c.p < 2000) return { n: '7°', dit: 'secrétaire général, moins de 2 000 habitants', p: p('L. 332-8', '7° Pour les emplois de secrétaire général de mairie des communes de moins de 2 000 habitants') };
    if (h && h < 17.5) return { n: '5°', dit: 'moins d’un mi-temps', p: p('L. 332-8', 'pour tous les emplois à temps non complet lorsque la quotité de temps de travail est inférieure à 50 %') };
    return { n: '2°', dit: 'si aucun fonctionnaire n’a pu être recruté', p: p('L. 332-8', '2° Lorsque les besoins des services ou la nature des fonctions le justifient et sous réserve qu\'aucun fonctionnaire territorial n\'a pu être recruté') };
  }
  const DUREE = p('L. 332-9', 'sont engagés par contrat à durée déterminée d\'une durée maximale de trois ans');

  /* ---------- Le projet d'accord et le message ---------- */
  const v = x => '[À COMPLÉTER : ' + x + ']', et = l => l.join(', ').replace(/, ([^,]*)$/, ' et $1');
  const de = n => { const s = n.replace(/^(Le|La|Les|Aux) |^L[’']/, ''); return /^Les /.test(n) ? 'des ' + s : /^Aux /.test(n) ? 'des ' + s : /^Le /.test(n) ? 'du ' + s : /^La /.test(n) ? 'de La ' + s : /^L[’']/.test(n) ? 'de L’' + s : /^[AEIOUYHÉÈÊÂÎÔŒ]/i.test(n) ? 'd’' + n : 'de ' + n; };
  function accord(membres, metier, s, F) {
    const l = membres.map(m => 'Commune ' + de(m.c.n)), tri = membres.slice().sort((a, b) => b.heures - a.heures), chef = tri[0], egal = tri.length > 1 && tri[1].heures === chef.heures, nom = i => (i === null ? 'libre' : membres[i].c.n), P = x => ({ t: 'p', x }), H = x => ({ t: 'h', x }), art = (n, titre, ...x) => [H('Article ' + n + '. ' + titre), ...x.map(y => (typeof y === 'string' ? P(y) : y))];
    const jours = JOURS.map((j, k) => [j[0].toUpperCase() + j.slice(1), nom(s.grille[k][0]), nom(s.grille[k][1])]).filter((x, k) => k < 5 || s.grille[5].some(z => z !== null));
    return { titre: 'Projet d’accord pour un poste à plusieurs', blocs: [{ t: 'note', x: 'Projet préparé par un outil d’essai. À relire avec le centre de gestion ou un juriste avant toute signature.' }, P('Métier : ' + metier + '.'),
      { t: 'tab', entetes: ['Collectivité', 'Représentée par', 'Heures par semaine'], rangs: membres.map((m, i) => [l[i], v('nom et fonction, délibération du…'), heures(m.heures)]).concat([['Total', '', heures(s.total)]]), largeurs: [44, 34, 22] },
      ...(F ? [P('Forme envisagée : ' + F.nom.toLowerCase() + '. ' + F.phrase + ' Le choix se fait avec le centre de gestion.')] : []),
      ...art(1, 'La semaine', 'Point de départ, à ajuster avec la personne recrutée :', { t: 'tab', entetes: ['Jour', 'Matin', 'Après-midi'], rangs: jours, largeurs: [20, 40, 40] }, 'Un changement de jour se décide à l’avance, entre les communes et l’agent.'),
      ...art(2, 'Recruter ensemble', 'Une seule annonce, un seul entretien, avec un représentant de chaque commune. Chaque employeur prend sa propre décision.'),
      ...art(3, 'Congés, absences et remplacements', 'Les congés se demandent à toutes les communes en même temps. En cas d’absence : ' + v('qui prévient qui, et quel relais') + '.'),
      ...art(4, 'Trajets', 'Temps et frais de trajet entre deux mairies le même jour : ' + v('règle retenue') + '.'),
      ...art(5, 'Carrière et évaluation', 'Pour un fonctionnaire employé par plusieurs communes, la commune ' + (egal ? 'où il fait le plus d’heures, ou celle qui l’a recruté en premier si les heures sont égales,' : de(chef.c.n) + ', où il fait le plus d’heures,') + ' prend les décisions d’avancement et d’évaluation, après l’avis des autres (décret n° 91-298 du 20 mars 1991, article 14).'),
      ...art(6, 'Changer les heures', 'Aucune commune ne modifie ses heures sans prévenir les autres et l’agent.'),
      ...art(7, 'Ce qui doit s’améliorer pour les habitants', v('par exemple les heures d’ouverture de la mairie') + '. On le vérifie avec un signe simple : ' + v('par exemple le délai de réponse') + '.'),
      ...art(8, 'Données et outils d’IA', 'Chaque commune garde ses données. L’agent a des accès séparés. Il n’utilise que les outils d’IA autorisés par la commune pour laquelle il travaille à ce moment-là.'),
      ...art(9, 'Le temps rendu', 'Si la façon de travailler change et libère du temps, les communes décident ensemble où il va, avec l’agent. Il ne réduit pas les heures prévues ici.'),
      ...art(10, 'Bilan', 'Les communes se retrouvent après trois mois, puis chaque année, avec l’agent : service rendu, charge, trajets, ce qu’il faut corriger.'),
      H('Signatures'), { t: 'tab', entetes: ['Collectivité', 'Date et signature'], rangs: l.map(x => [x, v('date et signature')]), largeurs: [46, 54] }] };
  }
  function message(membres, metier, s) {
    return ['Bonjour,', '', 'Nos communes cherchent la même compétence : ' + metier.toLowerCase() + '.', '', ...membres.map(m => '- ' + m.c.n + ' (' + m.c.dep + ') : ' + heures(m.heures) + ' par semaine'), '', 'Au total : ' + heures(s.total) + ' par semaine.', '', 'Le centre de gestion peut-il recruter une personne et la partager entre nous ? À quel tarif, et dans quel délai ?', 'Sinon, quelle forme conseille-t-il ?', '', 'Merci de votre aide,', v('nom, fonction, téléphone')].join('\n');
  }
  const lien = ref => (/^O\d{15}$/.test(ref) ? 'https://choisirleservicepublic.gouv.fr/offre-emploi/' + ref + '/' : '');
  const api = { JOURS, COMPLET, PLAFOND, MAX, SEUILS, DUREE, plat, km, jourDe, rangDe, lire, besoins, ecart, autour, bilan, proposer, demiJournees, semaine, blocage, lireHeures, heures, formes, motif, accord, message, lien, de, et };
  racine.RJ = Object.assign(racine.RJ || {}, { postes: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
