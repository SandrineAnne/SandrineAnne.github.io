/* RH en commune — le centre de gestion du Loiret : dates 2027, services, tarifs 2027 votés le 26 novembre 2026, lignes téléphoniques.
   Sources publiques relevées le 25/12/2026 sur www.cdg45.fr (voir docs/sources.md). Aucun nom de personne.
   À remplacer par les données d'un autre centre pour changer de département. */
(function (racine) {
  'use strict';
  const S = 'https://www.cdg45.fr/', D = S + 'wp-content/uploads/', V = S + 'connaitre-le-cdg-45/le-cdg-vous-accompagne/';
  const INSTANCES = {
    cst: { nom: 'Comité social territorial', court: 'comité social', source: D + '2026/07/Calendrier-CST-2027-CDG45.pdf', seances: [
      { date: '2027-02-11', limite: '2026-12-29' }, { date: '2027-05-20', limite: '2027-04-07' }, { date: '2027-09-23', limite: '2027-08-11' }], suite: 'Une séance est prévue en novembre 2027, date à définir.' },
    cap: { nom: 'Commissions administratives et consultative paritaires', court: 'commission paritaire', source: D + '2026/07/Calendrier-CAP-CCP-2027-CDG45.pdf', seances: [
      { date: '2027-02-11', limite: '2027-01-20' }, { date: '2027-05-20', limite: '2027-04-26' }, { date: '2027-09-23', limite: '2027-09-01' }], suite: 'Une séance est prévue en novembre 2027, date à définir.' },
    cmr: { nom: 'Conseil médical, formation restreinte', court: 'conseil médical', source: S + 'garantir-la-sante-et-la-securite/lindisponibilite-physique/le-conseil-medical/', seances: ['2027-01-05', '2027-02-02', '2027-03-16', '2027-04-06', '2027-05-11', '2027-06-15', '2027-07-06'].map(date => ({ date })), suite: 'La date limite de dépôt n’est pas publiée : la demander au secrétariat.' },
    cmp: { nom: 'Conseil médical, formation plénière', court: 'conseil médical', source: S + 'garantir-la-sante-et-la-securite/lindisponibilite-physique/le-conseil-medical/', seances: [
      { date: '2027-02-03', limite: '2027-01-13' }, { date: '2027-03-17', limite: '2027-02-24' }, { date: '2027-04-07', limite: '2027-03-17' }, { date: '2027-05-12', limite: '2027-04-21' }, { date: '2027-06-16', limite: '2027-05-26' }, { date: '2027-07-07', limite: '2027-06-16' }], suite: 'Les séances après juillet 2027 ne sont pas encore publiées.' },
  };
  // cle : présence dans l'annuaire public du centre ; sans clé, l'annuaire ne dit rien de l'adhésion.
  const SERVICES = [
    { id: 'juridique', nom: 'Conseil juridique et statutaire', cle: 'socle', quoi: 'Répond aux questions de droit : contrats, congés, procédures, modèles d’actes.', compris: true, tel: '02 38 75 85 39', url: S + 'contacts-du-cdg/' },
    { id: 'cm', nom: 'Conseil médical', cle: 'socle', quoi: 'Donne un avis sur les longues maladies, les fins de droits, les accidents discutés.', compris: true, tel: '02 38 75 66 28', url: INSTANCES.cmr.source },
    { id: 'cst', nom: 'Comité social territorial du centre', cle: 'cst', quoi: 'Donne l’avis obligatoire sur l’organisation, le temps de travail, les primes, les postes supprimés. Pour les employeurs de moins de 50 agents.', compris: true, tel: '02 38 75 85 39', url: S + 'gerer-les-ressources-humaines/les-relations-sociales/les-instances-consultatives/le-comite-social-territorial/' },
    { id: 'med', nom: 'Médecine préventive', cle: 'med', quoi: 'Visites d’embauche et de suivi, aménagements de poste, conseils sur le lieu de travail.', tel: '02 38 75 85 28', url: V + 'la-medecine-preventive/', prix: { type: 'taux', taux: 0.33, taux0: 0.35, texte: '0,33 % des rémunérations par an' }, doc: '2026/01/Modele-de-deliberation-adhesion-medecine.doc' },
    { id: 'ass', nom: 'Assurance statutaire', cle: 'ass', quoi: 'Rembourse les salaires et les soins que la commune paie quand un agent est malade ou accidenté.', tel: '02 38 75 85 22', url: V + 'le-contrat-risques-statutaires/', prix: { type: 'texte', texte: 'taux selon le contrat et les risques choisis' }, doc: '2026/06/Modele-Deliberation-Adhesion-COLL-30-agents-et-moins-CNRACL-2027.doc' },
    { id: 'psc', nom: 'Mutuelle et prévoyance des agents', cle: 'psc', quoi: 'Contrats négociés pour tous : complément de salaire en cas d’arrêt long, frais de santé.', tel: '02 38 75 85 22', url: V + 'la-protection-sociale-complementaire/', prix: { type: 'psc' }, frais: [[4, 20, 30], [9, 25, 40], [19, 45, 80], [29, 65, 120], [39, 85, 160], [49, 105, 200], [99, 125, 240], [199, 180, 350], [Infinity, 255, 500]], doc: '2026/11/Modele-de-deliberation-sante-prevoyance.doc' },
    { id: 'insp', nom: 'Inspection santé et sécurité', cle: 'insp', quoi: 'Un inspecteur visite les locaux et dit quoi corriger. Chaque employeur doit en désigner un.', tel: '02 38 75 85 40', url: V + 'linspection-en-sante-et-securite-au-travail/', prix: { type: 'agents', grille: [[9, 350], [29, 680], [49, 1100], [99, 2100], [199, 2700], [349, 3200], [749, 4950], [Infinity, 11700]] /* au-delà de 350 agents : 5 500 € et 13 000 €, moins 10 % pour les affiliés */, unite: 'par an' }, doc: '2021/01/01-C-Modele_Deliberation_Mission_Inspection-du-CDG45-Dec2024-1.docx' },
    { id: 'paie', nom: 'Paie', cle: 'paie', quoi: 'Le centre fait les bulletins des agents et des élus, et les déclarations sociales.', tel: '02 38 75 85 30', url: V + 'la-prestation-paie/', prix: { type: 'paie', forfait: [[10, 150], [50, 350], [100, 550], [200, 800]], bulletin: 3.8 }, doc: '2024/03/Modele-de-deliberation-dadhesion-a-la-prestation-paie-CDG.docx' },
    { id: 'ret', nom: 'Dossiers de retraite', cle: 'ret', quoi: 'Le centre vérifie la carrière, calcule la pension et monte le dossier.', tel: '02 38 75 85 33', url: V + 'la-prestation-retraite/', prix: { type: 'fixe', aff: '90 € par dossier de retraite, 50 € par simulation', non: '140 € par dossier de retraite, 70 € par simulation' } },
    { id: 'emploi', nom: 'Remplacement par un agent du centre', quoi: 'Un agent administratif vient en mairie : comptabilité, état civil, paie, urbanisme, élections.', tel: '02 38 75 85 38', url: V + 'laide-a-lemploi/', prix: { type: 'texte', texte: '210 € par jour de remplacement, 250 € par jour pour aider une prise de poste' }, doc: '2025/04/05_DELIBERATION_MODELE_ADHESION_SCE-AIDE-A-lEMPLOI.docx' },
    { id: 'recrut', nom: 'Aide au recrutement', quoi: 'Définir le besoin, trier les candidatures, préparer et mener les entretiens.', tel: '02 38 75 85 38', url: V + 'laide-au-recrutement/', prix: { type: 'texte', texte: '56 € de l’heure' } },
    { id: 'cho', nom: 'Chômage des anciens agents', quoi: 'Calcule les droits quand la commune doit payer elle-même le chômage.', tel: '02 38 75 66 27', url: V + 'la-prestation-chomage/', prix: { type: 'texte', texte: '100 € par étude de droits, 70 € par simulation' }, doc: '2022/07/Modele-Deliberation-Adhesion-mission-chomage-CDG.docx' },
    { id: 'signal', nom: 'Signalement des violences et du harcèlement', quoi: 'Une plateforme et un numéro pour les agents, traités par un tiers indépendant. Chaque employeur doit avoir un dispositif.', tel: '02 38 75 85 22', url: S + 'garantir-la-sante-et-la-securite/le-dispositif-de-signalement-des-actes-de-violence-discrimination-harcelement-et-agissements-sexistes/', prix: { type: 'agents', grille: [[9, 60], [30, 130], [50, 210], [150, 450], [300, 800], [500, 1500], [Infinity, 2000]], unite: 'par an' }, doc: '2023/11/Modele_Deliberation_Dispositif_Signalement_-CDG45-Juin2026.docx' },
    { id: 'mpo', nom: 'Médiation avant un procès', quoi: 'Un médiateur cherche un accord entre l’agent et la commune avant le tribunal.', tel: '02 38 75 85 39', url: V + 'la-mediation-prealable-obligatoire/', prix: { type: 'fixe', aff: 'adhésion gratuite, puis 400 € par médiation', non: 'adhésion gratuite, puis 500 € par médiation' }, doc: '2023/06/Modele-deliberation-adhesion-a-la-MPO.docx' },
    { id: 'orga', nom: 'Conseil en organisation', quoi: 'Un regard extérieur sur les services, les postes, une mutualisation, une tension.', tel: '02 38 75 85 22', url: V + 'le-conseil-en-organisation/', prix: { type: 'texte', texte: '56 € de l’heure' } },
    { id: 'cep', nom: 'Conseil en évolution professionnelle', quoi: 'Aide un agent à changer de métier : bilan de compétences, reclassement.', tel: '02 38 75 66 34', url: V + 'le-conseil-en-evolution-professionnelle/', prix: { type: 'texte', texte: '62 € de l’heure, 1 500 € le bilan de compétences' } },
    { id: 'arch', nom: 'Archives', quoi: 'Une archiviste trie, classe et élimine dans les règles.', tel: '02 38 75 66 30', url: V + 'laide-a-larchivage/', prix: { type: 'texte', texte: '280 € par jour, diagnostic gratuit si la mission suit' } },
  ];
  const COTISATION = { obligatoire: 0.65, additionnelle: 0.17, socle: 0.07 };
  // Tranches d'effectif du répertoire Sirene (Insee) : [de, à]
  const TRANCHES = { '00': [0, 0], '01': [1, 2], '02': [3, 5], '03': [6, 9], '11': [10, 19], '12': [20, 49], '21': [50, 99], '22': [100, 199], '31': [200, 249], '32': [250, 499], '41': [500, 999], '42': [1000, 1999], '51': [2000, 4999] };
  const milliers = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f'), tranche = t => { const x = TRANCHES[t]; return !x ? 'effectif inconnu' : x[1] <= 2 ? '1 ou 2 agents' : milliers(x[0]) + ' à ' + milliers(x[1]) + ' agents'; };
  const eur = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f') + ' €';
  const arrondi = n => (n < 1000 ? Math.round(n / 10) * 10 : n < 10000 ? Math.round(n / 50) * 50 : Math.round(n / 100) * 100);

  /* Coût d'un service pour une commune. Renvoie { texte, base } ; base dit d'où vient le calcul. */
  function cout(s, c) {
    const x = s.prix; if (s.prixTexte) return { texte: s.prixTexte, base: '' }; if (s.compris) return { texte: 'compris dans la cotisation', base: '' }; if (!x) return null;
    const d = c.d && c.d[1], brut = d && d.bru, t = TRANCHES[c.tr];
    if (x.type === 'taux') { const taux = c.aff === 0 ? x.taux0 : x.taux; return brut > 0 ? { texte: 'environ ' + eur(arrondi(brut * taux / 100)) + ' par an', base: String(taux).replace('.', ',') + ' % des rémunérations de 2025 (' + eur(brut) + ')' } : { texte: x.texte, base: '' }; }
    if (c.aff === 0 && (x.type === 'agents' || x.type === 'paie')) return { texte: 'tarif des non-affiliés, à demander', base: '' };
    if (x.type === 'agents' && t) { const f = n => x.grille.find(g => n <= g[0])[1], a = f(Math.max(1, t[0])), b = f(Math.max(1, t[1])); return { texte: (a === b ? eur(a) : eur(a) + ' à ' + eur(b)) + ' ' + x.unite, base: 'pour ' + tranche(c.tr) }; }
    if (x.type === 'paie') { const f = t && x.forfait.find(g => t[1] <= g[0]), n = t && t[1] <= 200; return { texte: (f ? eur(f[1]) + ' à l’adhésion, puis ' : '') + '3,80 € par bulletin', base: n ? 'soit ' + eur(Math.max(1, t[0]) * 12 * x.bulletin) + ' à ' + eur(Math.max(1, t[1]) * 12 * x.bulletin) + ' par an pour ' + tranche(c.tr) : '' }; }
    // Prévoyance : 1,68 % (moins de 21 agents) ou 1,44 % ; l'employeur paie au moins la moitié. Santé : 15 € par mois et par agent au moins.
    if (x.type === 'psc') { const taux = t && t[1] < 21 ? [1.68] : t && t[0] > 20 ? [1.44] : [1.44, 1.68], v = brut > 0 ? taux.map(y => eur(arrondi(brut * y / 200))) : null; return { texte: v ? 'environ ' + v.join(' à ') + ' par an de prévoyance' : 'au moins la moitié de la cotisation de prévoyance', base: 'la moitié de ' + taux.map(y => String(y).replace('.', ',')).join(' ou ') + ' % des rémunérations. Santé : 15 € par mois et par agent en plus, au minimum' }; }
    if (x.type === 'fixe') return { texte: c.aff === 0 ? x.non : x.aff, base: '' };
    return { texte: x.texte, base: '' };
  }
  const etat = (s, c) => (!s.cle || !c.sv ? 'inconnu' : c.sv.includes(s.cle) ? 'oui' : 'non');
  /* Ouverture du téléphone et des courriels du centre (page « Accès et horaires », 25/12/2026) : du lundi au vendredi, 8 h 30 à 12 h 30 et 13 h 30 à 17 h. */
  const HORAIRES = { texte: 'du lundi au vendredi, 8 h 30 à 12 h 30 et 13 h 30 à 17 h', plages: [[510, 750], [810, 1020]], source: S + 'acces-et-horaires/' };
  function ouverture(jour, minutes, D) { // { ouvert, suite }
    if (D.ouvre(jour)) { const p = HORAIRES.plages; if (p.some(x => minutes >= x[0] && minutes < x[1])) return { ouvert: true, suite: 'jusqu’à ' + (minutes < p[0][1] ? '12 h 30' : '17 h') }; if (minutes < p[0][0]) return { ouvert: false, suite: 'ouvre à 8 h 30' }; if (minutes < p[1][0]) return { ouvert: false, suite: 'rouvre à 13 h 30' }; }
    let d = D.plus(jour, 1); while (!D.ouvre(d)) d = D.plus(d, 1); const n = D.ecart(jour, d); return { ouvert: false, suite: 'rouvre ' + (n === 1 ? 'demain' : ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'][new Date(d + 'T00:00:00Z').getUTCDay()]) + ' à 8 h 30', jour: d };
  }
  const api = { HORAIRES, ouverture, INSTANCES, SERVICES, COTISATION, TRANCHES, tranche, cout, etat, eur, arrondi, SITE: S, DOCS: D };
  racine.RJ = Object.assign(racine.RJ || {}, { centre: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
