/* RH en commune — les rendez-vous de l'année pour une commune, à partir d'un jour donné. Cœur pur : « jour » est toujours reçu. */
(function (racine) {
  'use strict';
  const noeud = typeof require === 'function' && typeof module !== 'undefined';
  const C = noeud ? require('./centre.js') : racine.RJ.centre, X = noeud ? require('./chiffres.js') : racine.RJ.chiffres, B = noeud ? require('./situations.js') : racine.RJ.situations;
  const { p } = B;
  /* k.long : écrit une date en toutes lettres. Renvoie [{ d, m, t, x, p, v (situation), s (service), fort }] trié ; d peut manquer (m dit alors la période). */
  function rendezVous(c, jour, k) {
    const r = [], sv = c.sv || [], T = C.TRANCHES[c.tr], ev = (d, t, x, o) => { if (d >= jour) r.push(Object.assign({ d, t, x }, o || {})); }, I = C.INSTANCES;
    if (!X.cstPropre(c)) for (const s of I.cst.seances) ev(s.limite, 'Dernier jour pour envoyer un dossier au comité social', 'Séance du ' + k.long(s.date) + '. Suppression de poste, changement d’heures de plus de 10 %, primes, temps de travail, taux d’avancement.', { s: 'cst', fort: true, a: 'au plus tard le' });
    for (const s of I.cap.seances) ev(s.limite, 'Dernier jour pour les commissions paritaires', 'Séance du ' + k.long(s.date) + '. Refus de temps partiel, refus de titularisation, révision d’un entretien.', { a: 'au plus tard le' });
    for (const s of I.cmp.seances) ev(s.limite, 'Dernier jour pour le conseil médical, formation plénière', 'Séance du ' + k.long(s.date) + '. Accidents discutés, invalidité.', { a: 'au plus tard le', discret: true });
    if (sv.includes('psc')) ev('2026-12-31', 'Voter l’adhésion au nouveau contrat de prévoyance et de mutuelle', 'L’ancien contrat du centre de gestion s’arrête ce jour-là. L’annuaire indique que la commune y adhère. Sans nouveau contrat, les agents ne sont plus couverts par la commune au 1er janvier.', { v: 'prevoyance', s: 'psc', fort: true, a: 'au plus tard le' });
    if (sv.includes('ass')) ev('2026-12-31', 'Voter l’adhésion au nouveau contrat d’assurance statutaire', 'L’ancien contrat s’arrête ce jour-là. La commune délibère avant le 1er janvier 2027 pour rester assurée sans interruption.', { s: 'ass', fort: true, a: 'au plus tard le' });
    ev('2027-01-01', 'Compter les agents', 'L’effectif du 1er janvier décide du comité social (50 agents) et de plusieurs tarifs.', { p: p('R. 251-32', 'est apprécié au 1er janvier de chaque année'), a: 'le' });
    ev('2027-01-01', 'Absences pour la famille : la règle nationale commence', 'Enfant malade, mariage, deuil : les mêmes jours dans toutes les communes. Prévenir les agents.', { v: 'absence', fort: true, neuf: true, a: 'à partir du', p: p('Décret 2026-604, art. 24', 'Le présent décret entre en vigueur le 1er janvier 2027') });
    ev('2027-01-29', 'Webinaire : les formations obligatoires en santé et sécurité', 'Proposé par le centre de gestion.', { s: 'insp', a: 'le', discret: true });
    ev('2027-03-11', 'Se former aux premiers secours en santé mentale', 'Les 11 et 12 mars à Orléans, au centre de gestion. Pour les agents et les élus.', { v: 'vamal', a: 'le', discret: true });
    ev('2027-01-31', 'Écrire aux agents dont les congés ont été refusés pour le service', 'Combien de jours de 2026 sont reportés, et jusqu’à quand. Règle nouvelle, depuis le 13 août 2026.', { p: p('Décret 85-1250, art. 5-1', 'avant le 31 janvier de l\'année suivant celle au titre de laquelle le congé annuel est dû'), a: 'avant le', neuf: true, l: 'conges' });
    if (c.aff !== 0) ev('2027-03-31', 'Dernier jour pour proposer un agent à la promotion interne', 'Dossier au centre de gestion. Un formulaire existe pour les secrétaires généraux de mairie.', { v: 'avancement', fort: true, a: 'avant le' });
    ev('2027-12-09', 'Journée de la laïcité', 'Le référent laïcité l’organise ; celui du centre de gestion peut aider.', { p: p('L. 124-3', 'Il est chargé d\'organiser une journée de la laïcité le 9 décembre de chaque année'), a: 'le', discret: true });
    if (c.p < 3500) ev('2028-01-01', 'Nouvelle règle pour le secrétaire général de mairie', c.p < 2000 ? 'Un agent de catégorie B au moins.' : 'Un agent de catégorie A, sauf si un directeur général est en poste.', { v: 'avancement', a: 'à partir du', p: c.p < 2000 ? p('CGCT L. 2122-19-1 (au 01/01/2028)', 'dans les communes de moins de 2 000 habitants, le maire nomme aux fonctions de secrétaire général de mairie un agent relevant d\'un corps ou d\'un cadre d\'emplois classé au moins dans la catégorie B') : p('CGCT L. 2122-19-1 (au 01/01/2028)', 'dans les communes de 2 000 habitants et plus, le maire nomme aux fonctions de secrétaire général de mairie un agent relevant d\'un corps ou d\'un cadre d\'emplois classé dans la catégorie A') });
    if (!sv.includes('psc')) ev('2029-01-01', 'Prévoyance : la moitié de la cotisation à la charge de la commune', 'Avec un contrat collectif et une adhésion obligatoire des agents.', { v: 'prevoyance', a: 'à partir du', p: p('Loi 2025-1251, art. 6', 'à compter du 1 er janvier 2029') });
    for (const x of api.plus) ev(x.d, x.t, x.x || '', { a: x.a || 'le', v: x.v || undefined, s: x.s || undefined, centre: true, fort: !!x.fort }); // rendez-vous ajoutés par la mise à jour du centre
    r.sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : 0));
    // Les tâches sans date fixée par un texte
    const f = [
      { m: 'Une fois par an', t: 'Un entretien avec chaque agent', x: 'Convocation huit jours avant, compte rendu dans les quinze jours.', v: 'entretien' },
      { m: T && T[0] >= 11 ? 'Une fois par an' : 'À chaque changement', t: 'Mettre à jour le document unique des risques', x: T && T[0] >= 11 ? 'Chaque année à partir de onze agents.' : 'Et après un accident.', v: 'risques' },
      { m: 'Au printemps', t: 'Remplir les données sociales', x: T && T[0] >= 50 ? 'La commune établit son propre rapport social unique, puis le présente au comité et au conseil.' : 'Le centre de gestion en fait le rapport social unique pour toutes les communes de moins de 50 agents. En 2026, la saisie allait du 22 avril au 30 novembre.', p: T && T[0] >= 50 ? p('L. 231-4', 'est présenté à l\'assemblée délibérante des collectivités territoriales') : p('R. 231-5', 'le rapport social unique est établi par le président du centre de gestion') },
      { m: 'Une fois par an', t: 'Revoir le plan de formation', x: 'À partir des demandes faites pendant les entretiens. Il est présenté au conseil et envoyé au CNFPT.', p: p('L. 423-3', 'Le plan de formation est présenté à l\'assemblée délibérante et transmis à la délégation compétente') },
      { m: 'Tous les cinq ans au moins', t: 'Une visite médicale pour chaque agent', x: 'Tous les quatre ans pour un suivi renforcé, avec une visite intermédiaire à deux ans. C’était tous les deux ans avant décembre 2025.', s: 'med', p: p('Décret 85-603, art. 20-1', 'La visite d\'information et de prévention est organisée au minimum tous les cinq ans'), neuf: true },
    ];
    return { dates: r, fond: f };
  }
  /* Ce que chaque situation a besoin de savoir : le jour, les séances dont la date limite n'est pas passée, le comité dont dépend la commune. */
  function contexte(c, jour, long) {
    const f = (l, k) => l.filter(s => (s[k] || s.date) >= jour), I = C.INSTANCES;
    return { jour, long, cst: f(I.cst.seances, 'limite'), cap: f(I.cap.seances, 'limite'), cmr: f(I.cmr.seances, 'date'), cmp: f(I.cmp.seances, 'limite'), cstPropre: X.cstPropre(c), tranche: C.TRANCHES[c.tr] || [0, 0] };
  }
  const api = { rendezVous, contexte, plus: [] };
  racine.RJ = Object.assign(racine.RJ || {}, { annee: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
