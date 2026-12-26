/* RH en commune — prendre le poste : ce qu'il faut trouver, demander et savoir, dans l'ordre. Une liste à cocher, faite pour quelqu'un de seul. */
(function (racine) {
  'use strict';
  const noeud = typeof require === 'function' && typeof module !== 'undefined';
  const B = noeud ? require('./situations.js') : racine.RJ.situations, { p } = B;
  // Chaque ligne : { id, t: à faire, x: pourquoi ou comment, v: situation, s: service du centre, p: preuve, n }
  function liste(c) {
    const sv = c.sv || [], petite = c.p < 3500;
    return [
      { titre: 'Les premiers jours', l: [
        { id: 'appel', t: 'Se présenter au centre de gestion', x: 'Un appel suffit. Demander le nom de la personne qui suit la commune.', s: 'juridique' },
        { id: 'acces', t: 'Demander les accès', x: 'La paie et la déclaration sociale (Net-entreprises), les retraites (PEP’s), les offres d’emploi (Emploi territorial), les cotisations et les carrières (portails du centre de gestion).' },
        { id: 'agents', t: 'Faire la liste des agents', x: 'Nom, poste, statut, heures par semaine, fin de contrat. Le dernier livre de paie contient presque tout.' },
        { id: 'fins', t: 'Repérer les contrats qui finissent dans les six mois', x: 'Un délai de prévenance s’applique : c’est la date la plus facile à manquer.', v: 'fincdd' },
        { id: 'absents', t: 'Repérer les agents absents', x: 'Depuis quand, avec quel congé, et quelle est la prochaine échéance.', v: 'maladie' },
      ] },
      { titre: 'Le premier mois', l: [
        { id: 'delib', t: 'Retrouver les délibérations sur le personnel', x: 'Temps de travail, primes, heures supplémentaires, remplacements, mutuelle et prévoyance. Elles disent ce que la commune a le droit de faire.' },
        { id: 'emplois', t: 'Comparer le tableau des emplois et la réalité', x: 'Un poste occupé qui n’y figure pas est à régulariser.', v: 'supprimer' },
        { id: 'contrats', t: 'Retrouver les conventions signées', x: (sv.length ? 'L’annuaire du centre de gestion en indique : la page « Le centre de gestion » les liste.' : 'L’annuaire du centre de gestion n’en indique pas.') + ' Médecine préventive, assurance, prévoyance, inspection.' },
        { id: 'duerp', t: 'Trouver le document unique et le registre de sécurité', x: 'S’ils n’existent pas, les commencer maintenant, même modestement.', v: 'risques', s: 'insp' },
        { id: 'entretiens', t: 'Voir si les entretiens de l’année sont faits', x: 'Et noter les demandes de formation.', v: 'entretien' },
        { id: 'maire', t: 'Convenir d’un rendez-vous fixe avec le maire', x: 'Un quart d’heure par semaine pour les signatures et les décisions sur le personnel.' },
      ] },
      { titre: 'La première année', l: (petite ? [
        { id: 'former', t: 'Suivre la formation prévue pour le poste', x: 'Un secrétaire général de mairie qui débute y a droit dans l’année. La commune prévient le CNFPT dès l’arrivée.', v: 'formation', p: [p('L. 422-34-1', 'reçoivent, dans un délai d\'un an à compter de leur prise de poste, une formation adaptée aux besoins de la collectivité concernée'), p('R. 422-43', 'l\'autorité territoriale en informe le Centre national de la fonction publique territoriale')] },
        { id: 'grade', t: 'Vérifier son propre grade pour 2028', x: c.p < 2000 ? 'À partir du 1er janvier 2028, la règle demande un agent de catégorie B au moins. Une promotion se prépare avant le 31 mars.' : 'À partir du 1er janvier 2028, la règle demande un agent de catégorie A, sauf si un directeur général est en poste.', v: 'avancement', p: [c.p < 2000 ? p('CGCT L. 2122-19-1 (au 01/01/2028)', 'dans les communes de moins de 2 000 habitants, le maire nomme aux fonctions de secrétaire général de mairie un agent relevant d\'un corps ou d\'un cadre d\'emplois classé au moins dans la catégorie B') : p('CGCT L. 2122-19-1 (au 01/01/2028)', 'dans les communes de 2 000 habitants et plus, le maire nomme aux fonctions de secrétaire général de mairie un agent relevant d\'un corps ou d\'un cadre d\'emplois classé dans la catégorie A')] },
      ] : []).concat([
        { id: 'annee', t: 'Mettre les dates de l’année dans l’agenda', x: 'La page « L’année » les enregistre d’un coup.' },
        { id: 'voisines', t: 'Appeler deux mairies voisines', x: 'Elles connaissent les mêmes problèmes, et parfois la solution. Leurs numéros sont sur cette page.' },
      ]) },
    ];
  }
  const api = { liste };
  racine.RJ = Object.assign(racine.RJ || {}, { debuter: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
