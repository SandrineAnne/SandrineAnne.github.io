/* « Dates de vérification » : de quand date chaque information, et quand la revoir. */
(function () {
const reste = x => (typeof x.A_revoir_avant === 'number' ? x.A_revoir_avant : (x.Verifiee_le || 0) + (x.Tous_les || 0) * 86400);
ECRAN({
  nom: 'Dates de vérification', pour: '🔒 Réservé au centre', signe: { table: 'Equipe', colonne: 'Fonction' }, role: 'Savoir de quand date chaque information. Une source trop ancienne affiche un avertissement chez les mairies.',
  tables: { Relectures: 'Source Verifiee_le Relu_par Tous_les A_revoir_avant Alerte', Equipe: 'Fonction Ne_sert_plus' }, calculees: ['A_revoir_avant', 'Alerte'],
  phrase: o => { const r = o.B.Relectures.filter(x => x.Alerte === 'À revoir').length, b = o.B.Relectures.filter(x => x.Alerte === 'Bientôt').length; return r ? o.pl(r, 'source à revoir', 'sources à revoir') : b ? 'Tout est à jour, ' + o.pl(b, 'source à revoir bientôt', 'sources à revoir bientôt') : 'Les ' + o.B.Relectures.length + ' sources sont à jour'; }, sous: () => 'Vérifier, c’est ouvrir la source et la comparer. Puis cliquer sur « Vérifiée aujourd’hui ».',
  sections: [{
    table: 'Relectures', grille: true, filtres: [{ nom: 'À revoir', si: x => x.Alerte === 'À revoir' }, { nom: 'Bientôt', si: x => x.Alerte === 'Bientôt' }], trier: (a, b) => reste(a) - reste(b),
    carte: (x, o) => ({ titre: x.Source, texte: x.Verifiee_le ? 'Vérifiée le ' + o.dit(x.Verifiee_le) + (x.Relu_par ? ', par : ' + o.nom('Equipe', x.Relu_par, 'Fonction') : '') : 'Jamais vérifiée',  jauge: x.Verifiee_le && x.Tous_les && (p => ({ part: Math.max(0, p), ton: x.Alerte === 'À revoir' ? 'r' : x.Alerte === 'Bientôt' ? 'j' : 'v', dit: p > 0 ? o.pl(Math.round(p * x.Tous_les), 'jour', 'jours') + ' avant de la revoir' : 'Périmée' }))(1 - (o.auj() - x.Verifiee_le) / (x.Tous_les * o.J)), puces: [x.Alerte === 'À revoir' ? ['À revoir', 'r'] : x.Alerte === 'Bientôt' ? ['Bientôt', 'j'] : ['À jour', 'v']] }),
    gestes: [{ nom: 'Vérifiée aujourd’hui', signe: true, faire: (x, o) => [['UpdateRecord', 'Relectures', x.id, { Verifiee_le: o.auj(), Relu_par: o.qui }]], dit: (x, o) => '« ' + x.Source + ' » : vérification notée.' }],
    champs: [{ c: 'Verifiee_le', nom: 'Vérifiée le', type: 'date' }, { c: 'Relu_par', nom: 'Par', type: 'choix', ref: true, aucun: 'Non précisé', choix: (o, x) => o.enService('Equipe', x.Relu_par).map(e => [e.id, e.Fonction]) }, { c: 'Tous_les', nom: 'À revoir tous les … jours', type: 'nombre', oblig: true, min: 1, maxi: 730 }], verifier: (v, x, o) => (v.Verifiee_le > o.auj() ? 'Cette date est à venir.' : ''),
  }],
});
})();
