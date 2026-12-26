/* « Informer les mairies » : ajouter une phrase du centre sur une fiche, puis la faire relire. */
(function () {
const VIE = ['Il arrive', 'Quelque chose change', 'Il est absent', 'C\'est tendu', 'Il part', 'Chaque année'], rang = x => (VIE.indexOf(x.Famille) + 7) % 7, vieille = (x, o) => !!x.Relu_le && o.auj() - x.Relu_le > o.regle('relecture', 365) * o.J, ETAT = { 'À écrire': 'r', 'À relire': 'j', 'Prête': 'v' };
ECRAN({
  nom: 'Informer les mairies', pour: '👀 Visible par les mairies', chercher: 'Un mot, une situation', signe: { table: 'Equipe', colonne: 'Fonction' },
  role: 'Compléter les fiches que les mairies lisent dans leur outil. Une personne écrit, une autre relit.',
  tables: { Situations: 'Situation Precision_du_centre Etat Relu_par Relu_le Famille Ecrite_par Questions_12_mois Circuit Mots', Demandes: 'Situation Question Reponse Recue_le Etat', Equipe: 'Fonction Ne_sert_plus', Reglages: 'Cle Valeur' }, calculees: ['Questions_12_mois', 'Circuit'],
  phrase: o => { const n = c => o.B.Situations.filter(s => s.Circuit === c).length, e = n('À écrire'), r = n('À relire'); return o.B.Situations.length + ' fiches' + (e || r ? ' : ' + [e && e + ' à écrire', r && r + ' à relire'].filter(Boolean).join(', ') : ', rien à faire'); },
  sous: o => `Une fiche est « à écrire » quand la même question revient ${o.regle('seuil', 3)} fois en douze mois.`,
  haut: o => o.parcours(0, VIE.map(f => { const L = o.B.Situations.filter(s => s.Famille === f); return { nom: f.replace("'", '’'), filtre: f, n: L.length, points: L.map(s => o.rond(0, s, ETAT[s.Circuit], s.Situation + (s.Questions_12_mois ? ', ' + o.pl(s.Questions_12_mois, 'question', 'questions') : '') + (ETAT[s.Circuit] ? ', ' + s.Circuit.toLowerCase() : ''), 13 + Math.min(4, Math.sqrt(s.Questions_12_mois || 0) * 1.6) * 5)) }; })) + o.legende([['r', 'phrase à écrire'], ['j', 'à relire'], ['v', 'prête'], ['n', 'rien à ajouter']], 'Un point, une fiche. Plus il est gros, plus la question est revenue.'),
  sections: [{
    table: 'Situations', grille: true, texte: x => [x.Situation, x.Precision_du_centre, x.Famille, x.Mots].join(' '),
    filtres: ['À écrire', 'À relire', 'Prête'].map(n => ({ nom: n === 'Prête' ? 'Prêtes' : n, si: x => x.Circuit === n })).concat({ nom: 'Relues il y a plus d’un an', si: vieille }, { nom: 'En révision', si: x => x.Etat === 'En révision' }, VIE.map(f => ({ nom: f, cache: true, si: x => x.Famille === f }))),
    trier: (a, b) => rang(a) - rang(b) || a.id - b.id, groupe: x => String(x.Famille || 'Autres').replace("'", '’'),
    carte: (x, o) => ({ titre: x.Situation, texte: x.Precision_du_centre, sous: x.Questions_12_mois ? o.pl(x.Questions_12_mois, 'question', 'questions') + ' en douze mois' : '', puces: [x.Etat === 'En révision' && ['En révision', 'r'], x.Circuit === 'À écrire' ? ['À écrire', 'r'] : x.Circuit === 'À relire' ? ['À relire', 'j'] : x.Circuit === 'Prête' && (vieille(x, o) ? ['À signer de nouveau', 'j'] : ['Prête', 'v'])] }),
    relecture: { par: 'Relu_par', le: 'Relu_le', auteur: 'Ecrite_par', champs: ['Precision_du_centre'], si: x => !!x.Precision_du_centre, perime: vieille, nom: x => (x.Relu_par && x.Relu_le ? 'Toujours juste : signer de nouveau' : 'Marquer comme relue'), dit: 'Précision relue : elle partira avec la prochaine mise à jour.' },
    champs: [{ c: 'Precision_du_centre', nom: 'La phrase du centre', type: 'long', max: 600, sansNom: true, exemple: 'Ce que la règle ne dit pas : qui appeler, sous quel délai, avec quelle pièce', aide: 'Laisser vide pour ne rien ajouter : la fiche montre la règle seule.' },
      { c: 'Etat', nom: 'La fiche', type: 'choix', oblig: true, choix: () => [['Valable', 'Valable'], ['En révision', 'En révision : les mairies sont invitées à appeler avant de décider']] }],
    apercu: (v, o) => (v.Precision_du_centre ? `<p>${o.esc(v.Precision_du_centre)}</p>` : '<p class="sec">Rien pour l’instant : la fiche montre la règle seule.</p>'),
    dessus: (x, o) => (x.Precision_du_centre ? `<p class="sec">${[x.Ecrite_par && 'Écrite par : ' + o.esc(o.nom('Equipe', x.Ecrite_par, 'Fonction')), x.Relu_par && x.Relu_le ? 'relue le ' + o.dit(x.Relu_le) + ' par : ' + o.esc(o.nom('Equipe', x.Relu_par, 'Fonction')) : 'pas encore relue'].filter(Boolean).join(', ')}.</p>` : ''),
    dessous: (x, o) => { const L = o.B.Demandes.filter(d => d.Situation === x.id).sort((a, b) => b.Recue_le - a.Recue_le).slice(0, 6); return `<div class="lit"><h3>Ce que les communes ont demandé</h3>${L.length ? `<ul>${L.map(d => `<li><strong>${o.esc(d.Question)}</strong>${d.Reponse ? '<br>' + o.esc(d.Reponse) : ''}</li>`).join('')}</ul>` : '<p class="sec">Aucune question notée.</p>'}</div>`; },
  }],
});
})();
