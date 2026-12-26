/* RH en commune — du premier jour voulu au conseil municipal (RG-19 à RG-22). Cœur pur : « aujourdhui » est toujours reçu.
   Une durée fixée par un texte porte ce texte. Les autres sont des estimations de l'agent, affichées comme telles. */
(function (racine) {
  'use strict';
  const D = typeof require === 'function' && typeof module !== 'undefined' ? require('./dates.js') : racine.RJ.dates;
  const p = (ref, passage) => ({ ref, passage });
  const francs = e => (e.type === 'commune' && e.pop < 3500 ? 3 : 5);
  const publie = e => e.besoin === 'permanent' || e.besoin === 'attente' || (Number(e.mois) || 0) >= 12;
  const delibere = e => e.besoin === 'permanent' ? !!e.neuf : ['surcroit', 'saison', 'projet'].includes(e.besoin);

  /* d : { preavis (mois), choix (jours), annonce (jours), validation (jours) } */
  function retro(e, arrivee, d, aujourdhui) {
    if (!D.bonne(arrivee)) return null;
    const r = [], plus = (date, nom, detail, source) => r.push({ date, nom, detail, source });
    const decision = d.preavis ? D.plusMois(arrivee, -d.preavis) : arrivee, cloture = D.plus(decision, -d.choix), publication = D.ouvreAvant(publie(e) ? D.plusMois(cloture, -1) : D.plus(cloture, -d.annonce));
    plus(D.plus(arrivee, 7), 'Informations essentielles remises', 'Dernier jour pour les donner à l’agent.', p('R. 115-3', 'au plus tard dans un délai de sept jours calendaires à compter du premier jour d\'exercice des fonctions'));
    plus(arrivee, 'Premier jour de l’agent', 'Un poste prêt, un collègue référent, les consignes de sécurité.', 'choix');
    plus(D.plus(arrivee, -8), 'Déclaration d’embauche possible', 'Pour un contractuel : pas plus tôt, et avant l’arrivée.', p('C. trav. R. 1221-4', 'au plus tôt dans les huit jours précédant la date prévisible de l\'embauche'));
    if (d.preavis) plus(decision, 'Choix fait et annoncé', d.preavis === 3 ? 'Trois mois : le préavis le plus long que l’employeur actuel d’un fonctionnaire peut exiger en général.' : 'Le temps que la personne quitte son poste actuel.', d.preavis === 3 ? p('L. 511-3', 'Elle peut exiger de lui qu\'il respecte un délai maximal de préavis de trois mois') : 'estimation');
    else plus(decision, 'Choix fait et annoncé', 'Sans préavis : la personne est disponible tout de suite.', 'estimation');
    plus(cloture, 'Fin des candidatures', d.choix + ' jours ensuite pour lire, recevoir et choisir.', 'estimation');
    plus(publication, publie(e) ? 'Avis publié, au plus tard' : 'Annonce publiée', publie(e) ? 'Un mois de publication au moins, sauf urgence.' : d.annonce + ' jours pour candidater.', publie(e) ? p('D. 311-2', 'Sauf urgence, la durée de publication de l\'avis de création ou de vacance sur l\'espace numérique commun ne peut être inférieure à un mois') : 'estimation');
    let debut = publication;
    if (delibere(e)) {
      const conseil = D.ouvreAvant(D.plus(publication, -d.validation)), envoi = D.ouvreAvant(D.convocation(conseil, francs(e)));
      plus(conseil, 'Conseil qui crée l’emploi, au plus tard', d.validation + ' jours ensuite pour transmettre, déclarer et publier.', 'estimation');
      plus(envoi, 'Convocation du conseil, au plus tard', francs(e) === 3 ? 'Trois jours francs avant la séance.' : 'Cinq jours francs avant la séance.', e.type === 'commune' ? (francs(e) === 3 ? p('CGCT L. 2121-11', 'la convocation est adressée trois jours francs au moins avant celui de la réunion') : p('CGCT L. 2121-12', 'Le délai de convocation est fixé à cinq jours francs')) : e.type === 'groupement' ? p('CGCT L. 5211-1', 'Pour l\'application des articles L. 2121-11 et L. 2121-12, ces établissements sont soumis aux règles applicables aux communes de 3 500 habitants et plus') : 'estimation');
      debut = envoi;
    }
    r.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
    return { etapes: r, debut, tard: debut <= aujourdhui };
  }
  // La première arrivée possible si tout démarre demain, avec les mêmes durées : on avance jour par jour jusqu'à ce que le calcul à l'envers tienne.
  function auPlusTot(e, d, aujourdhui) {
    let x = D.plusMois(D.plus(aujourdhui, d.choix + (publie(e) ? 28 : d.annonce)), d.preavis || 0);
    for (let i = 0; i < 90; i++, x = D.plus(x, 1)) if (!retro(e, x, d, aujourdhui).tard) return x;
    return '';
  }
  const api = { retro, auPlusTot, francs, publie, delibere };
  racine.RJ = Object.assign(racine.RJ || {}, { calendrier: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
