/* « Services et modèles » : les tarifs que lisent les mairies, et les documents du centre. */
(function () {
const genre = x => (x.Convention ? 'Avec adhésion' : /compris/i.test(x.Tarif_affiche || '') ? 'Compris dans la cotisation' : 'À la demande'), O = ['Avec adhésion', 'À la demande', 'Compris dans la cotisation'], vraies = o => o.B.Communes.filter(c => /^\d{5}$/.test(c.Code_Insee)).length;
ECRAN({
  nom: 'Services et modèles', pour: '👀 Visible par les mairies', chercher: 'Un service, un modèle', role: 'Tenir les tarifs, les numéros et les modèles du centre. Un changement part avec le prochain envoi.',
  tables: { Services: 'Service Telephone Tarif_affiche Page Convention Communes_adherentes', Modeles: 'Titre Adresse Mots', Communes: 'Code_Insee' }, calculees: ['Communes_adherentes'],
  phrase: o => { const n = o.B.Modeles.length; return o.pl(o.B.Services.length, 'service', 'services') + (n ? ' et ' + o.pl(n, 'modèle', 'modèles') + ' de document' : ', aucun modèle de document'); }, sous: () => 'Ces tarifs s’affichent sur la page de chaque service, dans l’outil des mairies.',
  sections: [{
    table: 'Services', titre: 'Les services', grille: true, texte: x => [x.Service, x.Tarif_affiche, x.Telephone].join(' '), trier: (a, b) => O.indexOf(genre(a)) - O.indexOf(genre(b)) || (b.Communes_adherentes || 0) - (a.Communes_adherentes || 0) || a.id - b.id, groupe: genre, filtres: [{ nom: 'Sans tarif', si: x => !x.Tarif_affiche }, { nom: 'Sans adresse', si: x => !x.Page }], toutes: 'Tous',
    carte: (x, o) => ({ titre: x.Service, texte: x.Tarif_affiche ? x.Tarif_affiche[0].toUpperCase() + x.Tarif_affiche.slice(1) : 'Aucun tarif affiché', sous: x.Telephone, jauge: x.Convention && x.Communes_adherentes != null && { part: x.Communes_adherentes / (vraies(o) || 1), dit: x.Communes_adherentes + ' communes adhérentes sur ' + vraies(o) } }),
    gestes: [{ nom: 'Copier l’adresse de la page', si: (x, o) => o.sur(x.Page), copie: x => x.Page, dit: 'Adresse copiée. La coller dans un nouvel onglet.' }], gestesCaches: true,
    champs: [{ c: 'Tarif_affiche', nom: 'Le tarif, comme la mairie le lit', max: 160, exemple: '56 € de l’heure', aide: '« calculé par l’outil » : l’outil des mairies fait le calcul selon la commune.' }, { c: 'Telephone', nom: 'Le téléphone', type: 'tel' }, { c: 'Page', nom: 'La page du site du centre', type: 'lien', aide: 'La recopier depuis la barre du navigateur.' }, { c: 'Convention', nom: 'La convention', type: 'choix', aucun: 'Service ouvert sans convention', aide: 'Elle relie le service à la case cochée pour chaque commune, page « Communes et conventions ».', choix: () => ['Comité social', 'Médecine', 'Mutuelle et prévoyance', 'Assurance', 'Inspection', 'Retraite', 'Paie'] }],
    dessus: () => '<p class="sec">Le nom du service ne change pas : c’est lui qui relie la base à l’outil des mairies.</p>', verifier: (v, x, o) => { const d = v.Convention && o.B.Services.find(y => y.id !== x.id && y.Convention === v.Convention); return d ? `Cette convention mène déjà à « ${d.Service} ».` : ''; },
  }, {
    table: 'Modeles', titre: 'Les modèles de document', ajouter: 'Ajouter un modèle', dit: 'Modèle ajouté.', supprimer: true, vide: 'Aucun modèle. Une délibération, un arrêté, un contrat type ? L’ajouter ici : la mairie le trouve en cherchant.', texte: x => [x.Titre, x.Mots].join(' '), trier: (a, b) => a.Titre.localeCompare(b.Titre, 'fr'),
    carte: x => ({ titre: x.Titre, sous: x.Mots ? 'Trouvé avec : ' + x.Mots : 'Sans mots pour le trouver' }), gestes: [{ nom: 'Copier l’adresse', si: (x, o) => o.sur(x.Adresse), copie: x => x.Adresse, dit: 'Adresse copiée. La coller dans un nouvel onglet.' }],
    champs: [{ c: 'Titre', nom: 'Le titre', oblig: true, max: 120, exemple: 'Délibération : créer un poste' }, { c: 'Adresse', nom: 'L’adresse du document', type: 'lien', oblig: true }, { c: 'Mots', nom: 'Les mots pour le trouver', max: 200, exemple: 'poste, création, emploi permanent', aide: 'Les mots qu’une secrétaire de mairie taperait.' }],
    verifier: (v, x, o) => (o.B.Modeles.some(y => (!x || y.id !== x.id) && o.simple(y.Titre) === o.simple(v.Titre)) ? 'Un modèle porte déjà ce titre.' : ''),
  }],
});
})();
