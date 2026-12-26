/* RH en commune — les courriers que l'outil prépare : ceux que les règles de 2026 rendent nécessaires, et le message au centre de gestion.
   Aucun nom n'est demandé : les zones [À COMPLÉTER : …] se remplissent dans Word. */
(function (racine) {
  'use strict';
  const v = x => '[À COMPLÉTER : ' + x + ']';
  const tete = c => [{ t: 'p', x: 'Commune de ' + c.n + (c.ad ? '\n' + c.ad : '') }, { t: 'p', x: v('nom et adresse de l’agent') }, { t: 'p', x: 'À ' + c.n + ', le ' + v('date') }];
  const pied = ['Le maire,', v('nom et signature')];
  const L = {
    conges: { nom: 'Congés reportés après une absence', quand: 'À remettre dans le mois du retour, contre signature.', blocs: c => tete(c).concat([
      { t: 'p', x: 'Objet : vos congés annuels reportés' }, { t: 'p', x: 'Madame, Monsieur,' },
      { t: 'p', x: 'Vous avez repris votre travail le ' + v('date de reprise') + ' après ' + v('congé de maladie, de maternité, de paternité…') + '. Pendant cette absence, vous n’avez pas pu prendre tous vos congés annuels.' },
      { t: 'tab', entetes: ['Année', 'Jours reportés', 'À prendre avant le'], rangs: [[v('année'), v('nombre'), v('date de remise de ce courrier + 15 mois')], [v('année'), v('nombre'), v('date')]] },
      { t: 'p', x: 'Le délai de quinze mois part du jour où vous recevez ce courrier. Après cette date, les jours non pris seront perdus. Nous vous proposons de fixer ensemble les dates qui vous conviennent.' },
      { t: 'p', x: 'Ces règles viennent de l’article 5-1 du décret n° 85-1250 du 26 novembre 1985, dans sa rédaction en vigueur depuis le 13 août 2026.' },
      { t: 'p', x: pied.join('\n') }, { t: 'p', x: 'Reçu en main propre le ' + v('date') + '\nSignature de l’agent : ' + v('signature') }, { t: 'note', x: 'Pour le maire : après une maladie, le report se limite aux quatre premières semaines de congé par année. Après une maternité ou un congé parental, tous les jours se reportent. Garder une copie signée : c’est elle qui fait partir le délai.' }]) },
    retard: { nom: 'Arrêt de travail envoyé en retard', quand: 'Au premier retard. La retenue n’est possible qu’au second, dans les 24 mois.', blocs: c => tete(c).concat([
      { t: 'p', x: 'Objet : envoi tardif d’un arrêt de travail' }, { t: 'p', x: 'Madame, Monsieur,' },
      { t: 'p', x: 'Votre arrêt de travail établi le ' + v('date de l’arrêt') + ' nous est parvenu le ' + v('date de réception') + '. Il devait être envoyé dans les quarante-huit heures.' },
      { t: 'p', x: 'Ce courrier n’a pas de conséquence sur votre paie. Si un nouvel arrêt est envoyé en retard dans les vingt-quatre mois, la rémunération des jours écoulés entre la date de l’arrêt et son envoi sera réduite de moitié. Cette réduction ne s’applique pas si vous étiez hospitalisé, ou si vous montrez sous huit jours que vous ne pouviez pas envoyer l’arrêt à temps.' },
      { t: 'p', x: 'Article 15 du décret n° 87-602 du 30 juillet 1987.' }, { t: 'p', x: pied.join('\n') }]) },
    demi: { nom: 'Passage à la moitié du traitement', quand: 'Un mois avant, si possible.', blocs: (c, i) => tete(c).concat([
      { t: 'p', x: 'Objet : votre rémunération pendant votre arrêt' }, { t: 'p', x: 'Madame, Monsieur,' },
      { t: 'p', x: 'Vous êtes en arrêt depuis le ' + (i.debut || v('date')) + '. Les règles de la fonction publique prévoient 90 % du traitement pendant une première période, puis la moitié.' },
      { t: 'p', x: 'Sans reprise, votre traitement passera à la moitié à partir du ' + (i.demi || v('date')) + '.' },
      { t: 'p', x: 'Si vous avez une prévoyance, elle peut compléter votre salaire : prévenez votre assureur dès maintenant. Si votre maladie doit durer, votre médecin peut demander pour vous un congé de longue maladie. Nous pouvons en parler quand vous le souhaitez.' },
      { t: 'p', x: 'Votre interlocuteur : ' + v('nom et téléphone') }, { t: 'p', x: pied.join('\n') }]) },
  };
  L.famille = { nom: 'Vos droits après un décès', quand: 'À remettre en main propre, quand la famille le peut.', blocs: c => [{ t: 'p', x: 'Commune de ' + c.n + (c.ad ? '\n' + c.ad : '') }, { t: 'p', x: v('nom et adresse de la famille') }, { t: 'p', x: 'À ' + c.n + ', le ' + v('date') },
      { t: 'p', x: 'Madame, Monsieur,' }, { t: 'p', x: 'Toute la commune partage votre peine. ' + v('prénom') + ' comptait pour nous, et nous vous présentons nos condoléances.' }, { t: 'p', x: 'Nous voulons vous éviter des démarches. Voici, sur une page, ce que nous faisons pour vous et ce que vous seul pouvez demander. Rien ne presse : quelqu’un vous aidera à chaque étape.' },
      { t: 'h', x: 'Ce que la mairie fait' }, { t: 'l', x: ['Le salaire jusqu’au jour du décès, versé avec les congés et les jours épargnés.', 'Le capital décès : ' + v('versé par la commune, ou par la caisse primaire d’assurance maladie') + '.', 'Les papiers pour les caisses de retraite et la mutuelle.'] },
      { t: 'h', x: 'Ce que vous pouvez demander' }, { t: 'l', x: ['La pension de réversion, en ligne sur info-retraite.fr. Nous pouvons le faire avec vous.', 'Le capital de la mutuelle ou de la prévoyance, s’il y en avait une.', 'Une aide pour les obsèques, auprès de la caisse de retraite et de l’action sociale.'] },
      { t: 'h', x: 'Ce qu’il nous faudra' }, { t: 'l', x: ['L’acte de décès.', 'Le livret de famille.', 'Un RIB pour chaque personne concernée.'] },
      { t: 'p', x: 'Une seule personne vous répond à la mairie : ' + v('nom, téléphone direct') + '.' }, { t: 'p', x: pied.join('\n') }] };
  /* Message au centre de gestion : les faits utiles, sans nom d'agent. faits : [[question, réponse]] ; pretes et manquent : les pièces */
  function message(c, sit, faits, pretes, manquent, tranche) {
    return ['Bonjour,', '', 'La commune de ' + c.n + ' (' + String(c.p).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' habitants, ' + tranche + ') a besoin d’un conseil.', '', 'Situation : ' + sit.titre + '.'].concat(faits.map(f => '- ' + f[0].replace(/\s*\?$/, '') + ' : ' + f[1]), pretes.length ? ['', 'Pièces prêtes, que nous pouvons envoyer :'].concat(pretes.map(x => '- ' + x)) : [], manquent.length ? ['', pretes.length ? 'Pièces que nous réunissons encore :' : 'Pièces que nous allons réunir :'].concat(manquent.map(x => '- ' + x)) : [], ['', 'Notre question : ' + v('la question, en une phrase'), '', 'Merci de votre aide,', v('nom, fonction, téléphone')]).join('\n');
  }
  const api = { L, message };
  racine.RJ = Object.assign(racine.RJ || {}, { lettres: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
