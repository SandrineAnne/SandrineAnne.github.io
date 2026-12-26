/* « Le mot du centre » : un message en haut de l'outil des mairies, et sa date de fin. */
(function () {
  const vue = (t, o) => `<div class="mot-c"><b>Le mot du centre de gestion</b>${o.esc(t)}</div>`, ici = (x, o) => x.Montrer_jusqu_au >= o.auj();
  ECRAN({
    nom: 'Le mot du centre', pour: '👀 Visible par les mairies', role: 'Afficher un message en haut de l’outil de toutes les mairies, jusqu’à une date.',
    tables: { Le_mot_du_centre: 'Message Montrer_jusqu_au' },
    phrase: o => { const L = o.B.Le_mot_du_centre.filter(x => ici(x, o)).sort((a, b) => a.Montrer_jusqu_au - b.Montrer_jusqu_au); return L.length > 1 ? L.length + ' messages affichés' : L.length ? 'Un message affiché jusqu’au ' + o.dit(L[0].Montrer_jusqu_au, 1) : 'Aucun message en ce moment'; }, sous: () => 'Il part avec le prochain envoi aux mairies, et disparaît tout seul à sa date.',
    haut: o => { const L = o.B.Le_mot_du_centre.filter(x => ici(x, o)); return `<div class="fen"><p class="fen-t" aria-hidden="true"><i></i><i></i><i></i><span>RH en commune</span></p><div class="fen-c"><h2>Ce que voient les mairies</h2>${L.length ? L.map(x => vue(x.Message, o)).join('') : '<p class="sec">Aucun message : la page s’ouvre directement sur la recherche.</p>'}<p class="fen-r" aria-hidden="true">Une question ? Deux mots suffisent.</p></div></div>`; },
    sections: [{
      table: 'Le_mot_du_centre', titre: 'Les messages', ajouter: 'Écrire un message', dit: 'Message ajouté.', toutes: 'Tous', vide: 'Aucun message. Une permanence, une fermeture, une nouveauté ? L’écrire ici.', supprimer: true, filtres: [{ nom: 'Affichés', si: ici }, { nom: 'Terminés', si: (x, o) => !ici(x, o) }],
      trier: (a, b) => b.Montrer_jusqu_au - a.Montrer_jusqu_au, nouveau: o => ({ Montrer_jusqu_au: o.auj() + 14 * o.J }), carte: (x, o) => ({ titre: x.Message, ton: ici(x, o) ? '' : 'pale', sous: ici(x, o) ? 'Affiché jusqu’au ' + o.dit(x.Montrer_jusqu_au, 1) + (x.Montrer_jusqu_au > o.auj() ? ', encore ' + o.pl(Math.round((x.Montrer_jusqu_au - o.auj()) / o.J), 'jour', 'jours') : ', dernier jour') : 'Terminé le ' + o.dit(x.Montrer_jusqu_au, 1), puces: [ici(x, o) && ['Affiché', 'v']] }),
      gestes: [{ nom: 'Arrêter de l’afficher', si: ici, faire: (x, o) => [['UpdateRecord', 'Le_mot_du_centre', x.id, { Montrer_jusqu_au: o.auj() - o.J }]], dit: 'Le message ne sera plus dans le prochain envoi.' }],
      champs: [{ c: 'Message', nom: 'Le message', type: 'long', oblig: true, max: 240, sansNom: true, exemple: 'En janvier, permanence retraite par téléphone le mardi matin.' }, { c: 'Montrer_jusqu_au', nom: 'L’afficher jusqu’au', type: 'date', oblig: true }], apercu: (v, o) => (v.Message ? vue(v.Message, o) : '<p class="sec">Le message s’affiche ici pendant la frappe.</p>'),
      verifier: (v, x, o) => (v.Montrer_jusqu_au < o.auj() ? 'Cette date est passée : le message ne s’afficherait pas.' : ''),
    }],
  });
})();
