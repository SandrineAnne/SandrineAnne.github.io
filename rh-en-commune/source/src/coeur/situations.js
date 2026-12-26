/* RH en commune — les situations de tous les jours, côté absences, naissances et retours.
   Cœur pur : aucune horloge, aucun écran. Chaque étape de droit porte sa preuve : la référence d'un texte ET le passage recopié.
   tests/test_preuves.js vérifie chaque passage mot à mot dans src/donnees/textes.json.
   n : « texte » (écrit dans la loi), « confirmer » (lecture à confirmer avec le centre de gestion), « conseil » (pratique). */
(function (racine) {
  'use strict';
  const D = typeof require === 'function' && typeof module !== 'undefined' ? require('./dates.js') : racine.RJ.dates;
  const p = (ref, passage) => ({ ref, passage });
  const nb = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');
  // quand : { d: date ISO, m: « avant le » | « au plus tard le » | « à partir du » | « le » } ou { m: texte seul }
  const le = (d, m) => ({ d, m: m || 'le' }), avant = d => le(d, 'avant le'), tard = d => le(d, 'au plus tard le'), des = d => le(d, 'à partir du'), dit = m => ({ m });
  const e = (quand, titre, texte, o) => Object.assign({ quand, titre, texte, n: 'texte', p: [], doc: [] }, o || {});

  const STATUT = { id: 'statut', q: 'Quel est son statut ?', choix: [['cnracl', 'Fonctionnaire, 28 h ou plus'], ['regime', 'Fonctionnaire, moins de 28 h'], ['contrat', 'Contractuel']], defaut: 'cnracl', aide: 'Titulaire ou stagiaire. Avec plusieurs employeurs publics, les heures s’additionnent.' };
  const anc = (choix, defaut) => ({ id: 'anc', q: 'Depuis combien de temps est-il employé ?', choix, defaut, si: r => r.statut === 'contrat' });
  const jour = (id, q, decale, aide) => ({ id, q, date: true, decale: decale || 0, aide });

  /* Prochaine séance dont la date limite de dépôt n'est pas passée à « d ». seances : [{date, limite}] */
  const seance = (seances, d) => seances.find(s => s.limite && s.limite >= d) || null;
  /* Formation restreinte du conseil médical : aucune date limite n'est publiée. On cite les deux prochaines séances et on renvoie au secrétariat. */
  function restreinte(k, d) { const l = k.cmr.filter(s => s.date >= d).slice(0, 2).map(s => k.long(s.date)); return l.length ? 'Prochaines séances : ' + l.join(', puis ') + '. La date limite de dépôt n’est pas publiée : appeler le secrétariat.' : 'Les prochaines séances ne sont pas encore publiées : appeler le secrétariat.'; }
  const derniereAvant = (seances, d) => { const l = seances.filter(s => s.date <= d); return l.length ? l[l.length - 1] : null; };

  const S = [];

  /* ---------- 1. Arrêt maladie ---------- */
  S.push({ id: 'maladie', groupe: 'absent', titre: 'Un agent est en arrêt maladie', mots: 'malade arret maladie cmo conge ordinaire grippe absence medecin prolongation carence demi traitement ijss',
    page: 'garantir-la-sante-et-la-securite__lindisponibilite-physique__les-conges-pour-maladie-et-accident',
    questions: [STATUT, anc([['0', 'Moins de 4 mois'], ['4', '4 mois à 2 ans'], ['24', '2 à 3 ans'], ['36', '3 ans et plus']], '24'), jour('debut', 'Premier jour de l’arrêt')],
    reponse(r, c, k) {
      const d = r.debut, fct = r.statut !== 'contrat', m = fct ? 3 : { 0: 0, 4: 1, 24: 2, 36: 3 }[r.anc], bas = fct ? 9 : m, et = [];
      et.push(e(tard(D.plus(d, 2)), 'Recevoir l’arrêt de travail', 'L’agent l’envoie dans les 48 heures. En cas de retard, un courrier l’avertit. Au second retard en 24 mois, la paie des jours de retard est réduite de moitié.', { lettre: 'retard', p: [p('Décret 87-602, art. 15', 'dans un délai de quarante-huit heures suivant son établissement, un avis d\'interruption de travail'), p('Décret 87-602, art. 15', 'En cas de nouvel envoi tardif dans le délai mentionné à l\'alinéa précédent')] }));
      et.push(e(dit('en le recevant'), 'Regarder la durée de l’arrêt', '31 jours au plus pour un premier arrêt, 62 jours pour une prolongation. Au-delà, le médecin doit l’avoir justifié sur l’arrêt. Règle nouvelle, depuis le 1er septembre 2026.', { neuf: true, p: [p('CSS R. 162-1-7-1', 'trente et un jours pour une première prescription et à soixante-deux jours pour une prolongation'), p('CSS L. 162-4-1', 'Ils peuvent déroger au plafond prévu')] }));
      et.push(e(dit('pour la paie du mois'), 'Prévenir la paie', 'Le premier jour n’est pas payé, sauf exceptions : reprise de moins de 48 heures, affection de longue durée, grossesse déclarée, accident de service.', { p: [p('Loi 2017-1837, art. 115', 'qu\'à compter du deuxième jour de ce congé')] }));
      if (r.statut !== 'cnracl') et.push(e(dit('dans la foulée'), 'Suivre les indemnités de la Sécurité sociale', 'L’agent dépend de la caisse primaire. Ses indemnités journalières se déduisent du traitement versé par la commune.', { p: [fct ? p('Décret 91-298, art. 38', 'viennent selon le cas en déduction ou en complément des sommes allouées par les collectivités') : p('Décret 88-145, art. 12', 'sont déduites du traitement ou de la fraction de traitement maintenus par les collectivités')] }));
      et.push(e(dit('dans le délai du contrat'), 'Déclarer l’arrêt à l’assurance de la commune', (c.sv || []).includes('ass') ? 'La commune est dans le contrat groupe du centre de gestion. Le délai de déclaration est écrit dans le contrat.' : 'Si la commune a une assurance statutaire. Le délai de déclaration est écrit dans le contrat.', { n: 'conseil', service: 'ass' }));
      et.push(e(dit('si le service en a besoin'), 'Organiser le remplacement', 'Un contrat de remplacement peut durer le temps de l’absence. Le centre de gestion peut aussi prêter un agent administratif.', { n: 'conseil', vers: 'remplacer', service: 'emploi' }));
      if (m) et.push(e(des(D.plusMois(d, m)), 'Le traitement passe à la moitié', 'Au bout de ' + m + ' mois d’arrêt sur douze mois. Prévenir l’agent un mois avant, et vérifier s’il a une prévoyance.', { lettre: 'demi', service: 'psc', p: [fct ? p('L. 822-3', '2° Pendant les neuf autres mois, la moitié de son traitement') : p('Décret 88-145, art. 7', { 4: '1° Après quatre mois de services, un mois à 90 % de son traitement et un mois à demi-traitement', 24: '2° Après deux ans de services, deux mois à 90 % de son traitement et deux mois à demi-traitements', 36: '3° Après trois ans de services, trois mois à 90 % de son traitement et trois mois à demi-traitement' }[r.anc])] }));
      if (r.statut === 'cnracl') et.push(e(des(D.plusMois(d, 6)), 'Faire faire la visite de contrôle', 'Obligatoire quand l’arrêt dépasse six mois d’affilée. Un médecin agréé la réalise ; l’agent est prévenu par lettre recommandée.', { p: [p('Décret 87-602, art. 15', 'Elle procède à cette visite au moins une fois au-delà de six mois consécutifs de congé de maladie')] }));
      if (fct) {
        const fin = D.plusMois(d, 12), s = derniereAvant(k.cmr, fin);
        et.push(e(avant(fin), 'Saisir le conseil médical avant la fin des droits', 'Après douze mois d’arrêt, l’agent ne reprend qu’avec l’avis favorable du conseil médical.' + (s ? ' Dernière séance connue avant cette date : ' + k.long(s.date) + '.' : ' Les séances de cette période ne sont pas encore publiées.'), { service: 'cm', doc: ['2021/02/Saisine-CM-FR.docx', '2021/02/Dossier-de-saisine-du-CM-FR.docx'], n: r.statut === 'regime' ? 'confirmer' : 'texte', p: [p('Décret 87-602, art. 17', 'il ne peut, à l\'expiration de sa dernière période de congé, reprendre son service sans l\'avis favorable du conseil médical réuni en formation restreinte')] }));
      } else if (m) et.push(e(des(D.plusMois(d, 2 * m)), 'Fin des droits à traitement', 'Si l’agent est encore malade : congé sans traitement d’un an au plus, à voir avec le centre de gestion.', { doc: ['2024/01/137.-Modele-darrete-de-mise-en-conge-sans-traitement-apres-un-conge-maladie-ordinaire-contractuel.docx'], p: [p('Décret 88-145, art. 13', 'est placé en congé sans rémunération pour une durée maximale d\'un an')] }));
      et.push(CONGES());
      return {
        essentiel: fct ? 'Le premier jour n’est pas payé. Ensuite 90 % du traitement pendant trois mois, puis la moitié pendant neuf mois.' : m ? 'Le premier jour n’est pas payé. Ensuite 90 % du traitement pendant ' + m + ' mois, puis la moitié pendant ' + m + ' mois.' : 'Avant quatre mois de services, la commune ne verse pas de traitement pendant l’arrêt. La Sécurité sociale indemnise selon ses règles.',
        paie: m ? [[m, 90], [bas, 50]] : null, etapes: et,
        attention: ['Les dates supposent qu’il n’y a pas eu d’autre arrêt dans les douze mois précédents. Sinon, les jours déjà pris se déduisent.', 'Les primes pendant l’arrêt dépendent de la délibération de la commune.'].concat(m ? [] : ['Le contractuel doit envoyer son arrêt à sa caisse et à la commune.']),
        pieces: ['l’arrêt de travail (volet employeur, sans le motif médical)', 'le dernier arrêté ou le contrat', 'le relevé des arrêts des douze derniers mois'],
      };
    } });

  /* Étape commune : congés reportés, règle du 13 août 2026. */
  function CONGES() {
    return e(dit('dans le mois du retour'), 'Écrire à l’agent combien de congés il garde', 'Le nombre de jours reportés et la date limite pour les prendre. Le délai de 15 mois ne démarre que le jour où l’agent reçoit cette information. Règle nouvelle, depuis le 13 août 2026.', { neuf: true, lettre: 'conges', p: [p('Décret 85-1250, art. 5-1', 'Dans le mois qui suit la date de reprise de ses fonctions'), p('Décret 85-1250, art. 5-1', 'La période de report mentionnée au I débute à la date à laquelle le fonctionnaire reçoit les informations')] });
  }

  /* ---------- 2. Longue maladie ---------- */
  S.push({ id: 'longue', groupe: 'absent', titre: 'La maladie va durer', mots: 'longue maladie longue duree clm cld grave maladie cancer depression invalidant conseil medical',
    page: 'garantir-la-sante-et-la-securite__lindisponibilite-physique__le-conseil-medical',
    questions: [STATUT, anc([['0', 'Moins de 3 ans'], ['36', '3 ans et plus']], '36'), jour('depot', 'Quand le dossier peut-il partir ?', 7)],
    reponse(r, c, k) {
      const et = [], cn = r.statut === 'cnracl';
      if (r.statut === 'contrat' && r.anc === '0') return { essentiel: 'Avant trois ans de services, un contractuel n’a pas droit au congé de grave maladie. Le congé de maladie ordinaire s’applique.', etapes: [e(dit('dès maintenant'), 'Suivre la situation « arrêt maladie »', 'Les durées dépendent de l’ancienneté.', { vers: 'maladie', p: [p('Décret 88-145, art. 8', 'L\'agent contractuel en activité et comptant au moins trois années de services')] })], attention: [], pieces: [] };
      et.push(e(dit('dès maintenant'), 'Recevoir la demande de l’agent', 'Avec le certificat de son médecin. Le résumé médical part directement au conseil médical, sous pli confidentiel : la mairie ne le lit pas.', { p: cn ? [p('Décret 87-602, art. 25', 'doit adresser à l\'autorité territoriale une demande appuyée d\'un certificat d\'un médecin'), p('Décret 87-602, art. 25', 'Le médecin adresse au président du conseil médical un résumé de ses observations')] : [r.statut === 'regime' ? p('Décret 91-298, art. 36', 'le fonctionnaire bénéficie d\'un congé de grave maladie pendant une période maximale de trois ans') : p('Décret 88-145, art. 8', 'bénéficie d\'un congé de grave maladie pendant une période maximale de trois ans')] }));
      if (!cn) et.push(e(dit('ensuite'), 'Demander l’examen d’un spécialiste agréé', 'Il est obligatoire pour un congé de grave maladie.', { p: [r.statut === 'regime' ? p('Décret 91-298, art. 36', 'L\'intéressé est soumis à l\'examen d\'un spécialiste agréé') : p('Décret 88-145, art. 8', 'l\'intéressé est soumis à l\'examen d\'un spécialiste agréé')] }));
      et.push(e(dit('dès qu’il est complet'), 'Envoyer le dossier au conseil médical', 'Formation restreinte. ' + restreinte(k, r.depot), { service: 'cm', doc: ['2021/02/Saisine-CM-FR.docx', '2021/02/Dossier-de-saisine-du-CM-FR.docx'], p: cn ? [p('Décret 87-602, art. 5', '1° L\'octroi d\'une première période de congé de longue maladie ou de longue durée')] : [r.statut === 'regime' ? p('Décret 91-298, art. 36', 'sur avis du conseil médical saisi du dossier') : p('Décret 88-145, art. 8', 'sur avis émis par le conseil médical saisi du dossier')] }));
      et.push(e(dit('après l’avis'), 'Décider et recalculer la paie', 'Le congé part du premier jour de la maladie : les mois payés à moitié peuvent devoir être complétés.', { n: cn ? 'texte' : 'confirmer', p: cn ? [p('Décret 87-602, art. 25', 'la première période de congé de longue maladie ou de longue durée part du jour de la première constatation médicale de la maladie')] : [] }));
      et.push(e(dit('dans le délai du contrat'), 'Prévenir l’assurance statutaire', 'Le changement de congé modifie le remboursement.', { n: 'conseil', service: 'ass' }));
      if (cn) {
        et.push(e(dit('tous les six mois au plus'), 'Renouveler sur certificat médical', 'Le renouvellement se fait sans repasser devant le conseil médical, sauf en fin de droits.', { neuf: true, p: [p('Décret 87-602, art. 26', 'peut être accordé ou renouvelé, dans la limite de six mois')] }));
        et.push(e(dit('chaque année'), 'Faire examiner l’agent par un médecin agréé', 'Une fois par an au moins, par lettre recommandée.', { p: [p('Décret 87-602, art. 26', 'L\'autorité territoriale fait procéder à l\'examen médical du fonctionnaire par un médecin agréé au moins une fois par an')] }));
      }
      et.push(CONGES());
      return {
        essentiel: cn ? 'Longue maladie : trois ans au plus, dont un an payé en entier. Longue durée, pour cinq maladies fixées par la loi : cinq ans, dont trois payés en entier.' : 'Congé de grave maladie : trois ans au plus, dont un an payé en entier et deux ans à moitié.',
        paie: cn ? null : [[12, 100], [24, 50]], paies: cn ? [['Longue maladie', [[12, 100], [24, 50]]], ['Longue durée', [[36, 100], [24, 50]]]] : null, etapes: et,
        preuves: cn ? [p('L. 822-8', '1° Pendant un an, la totalité de son traitement ; 2° Pendant les deux années suivantes, la moitié de celui-ci'), p('L. 822-15', '1° Pendant trois ans à l\'intégralité de son traitement ; 2° Pendant les deux années suivantes à la moitié de celui-ci')] : [],
        attention: ['Ne jamais demander le nom de la maladie : le secret médical s’impose à la mairie.'], pieces: ['la demande écrite de l’agent', 'le formulaire de saisine signé', 'le pli confidentiel du médecin, fermé', 'le relevé des arrêts depuis le début'],
      };
    } });

  /* ---------- 3. Accident ---------- */
  S.push({ id: 'accident', groupe: 'absent', titre: 'Un agent s’est blessé au travail', mots: 'accident travail service trajet chute blesse citis maladie professionnelle imputabilite declaration',
    page: 'garantir-la-sante-et-la-securite__prevention__suivi-des-accidents-et-maladies-professionnelles',
    questions: [STATUT, anc([['0', 'Moins d’un an'], ['12', '1 à 3 ans'], ['36', '3 ans et plus']], '12'), jour('debut', 'Jour de l’accident'), { id: 'recu', q: 'Déclaration de l’agent reçue le', date: true, decale: 1, si: r => r.statut === 'cnracl' }],
    reponse(r, c, k) {
      const d = r.debut, et = [];
      if (r.statut === 'cnracl') {
        et.push(e(dit('dans les 48 heures'), 'Donner à l’agent le formulaire de déclaration', 'S’il le demande. Il décrit les circonstances ; son médecin remplit le certificat.', { p: [p('Décret 87-602, art. 37-2', 'Ce formulaire est transmis par l\'autorité territoriale à l\'agent qui en fait la demande, dans un délai de quarante-huit heures')] }));
        et.push(e(tard(D.plus(d, 15)), 'Recevoir la déclaration de l’agent', 'Quinze jours après l’accident. S’il y a un arrêt, le certificat arrive dans les 48 heures.', { p: [p('Décret 87-602, art. 37-3', 'La déclaration d\'accident de service ou de trajet est adressée à l\'autorité territoriale dans le délai de quinze jours à compter de la date de l\'accident')] }));
        et.push(e(dit('dans la foulée'), 'Prévenir l’assurance et la médecine préventive', 'La commune paie aussi les soins : l’assurance statutaire compte beaucoup ici.', { service: 'med', p: [p('Décret 85-603, art. 25', 'est informé par l\'autorité territoriale dans les plus brefs délais de chaque accident de service'), p('L. 822-24', 'a droit au remboursement des honoraires médicaux et des frais directement entraînés par sa maladie ou son accident')] }));
        const s = seance(k.cmp, D.plus(r.recu || d, 7));
        et.push(e(s ? tard(s.limite) : dit('en cas de doute seulement'), 'En cas de doute, saisir le conseil médical', 'Formation plénière, si une faute personnelle ou une circonstance particulière peut détacher l’accident du service.' + (s ? ' Séance du ' + k.long(s.date) + '.' : ''), { service: 'cm', doc: ['2021/02/Saisine-CM-FP.docx', '2021/02/Saisine-CM-FP-pieces-a-fournir.pdf'], option: true, p: [p('Décret 87-602, art. 37-6', '1° Lorsqu\'une faute personnelle ou toute autre circonstance particulière est potentiellement de nature à détacher l\'accident du service')] }));
        et.push(e(tard(D.plusMois(r.recu || d, 1)), 'Décider si l’accident vient du service', 'Un mois à partir de la déclaration. Un accident sur le lieu et pendant le temps de travail est présumé lié au service. Trois mois de plus en cas d’enquête, d’expertise ou de conseil médical.', { p: [p('L. 822-18', 'Est présumé imputable au service tout accident survenu à un fonctionnaire, quelle qu\'en soit la cause, dans le temps et le lieu du service'), p('Décret 87-602, art. 37-5', '1° En cas d\'accident, d\'un mois à compter de la date de réception de la déclaration'), p('Décret 87-602, art. 37-5', 'Un délai supplémentaire de trois mois s\'ajoute')] }));
        et.push(e(dit('si le délai est dépassé'), 'Placer l’agent en congé provisoire', 'Sans décision à temps, le congé pour accident est accordé à titre provisoire.', { p: [p('Décret 87-602, art. 37-5', 'l\'agent est placé en congé pour invalidité temporaire imputable au service à titre provisoire')] }));
      } else {
        et.push(e(le(D.plus(d, 1), 'au plus tard le'), 'L’agent prévient la mairie', 'Le jour même, ou dans les 24 heures.', { p: [p('CSS R. 441-2', 'dans la journée où l\'accident s\'est produit ou au plus tard dans les vingt-quatre heures')] }));
        let j = d, n = 0; while (n < 2) { j = D.plus(j, 1); if (new Date(j + 'T00:00:00Z').getUTCDay() !== 0 && !D.feries(Number(j.slice(0, 4))).includes(j)) n++; }
        et.push(e(avant(j), 'Déclarer l’accident à la caisse primaire', 'Sous 48 heures, sans compter les dimanches et jours fériés. La commune déclare même si elle a un doute, et l’écrit.', { p: [p('CSS L. 441-2', 'L\'employeur ou l\'un de ses préposés doit déclarer tout accident dont il a eu connaissance à la caisse primaire'), p('CSS R. 441-3', 'dans les quarante-huit heures non compris les dimanches et jours fériés')] }));
        et.push(e(dit('dans la foulée'), 'Prévenir la médecine préventive', 'Et l’assurance statutaire si le contrat couvre ces agents.', { service: 'med', p: [p('Décret 85-603, art. 25', 'est informé par l\'autorité territoriale dans les plus brefs délais de chaque accident de service')] }));
      }
      et.push(e(dit('dans la semaine'), 'Chercher la cause et mettre à jour le document unique', 'Pour que cela n’arrive pas une seconde fois.', { service: 'insp', p: [p('C. trav. R. 4121-2', '3° Lorsqu\'une information supplémentaire intéressant l\'évaluation d\'un risque est portée à la connaissance de l\'employeur')] }));
      const mois = { 0: 1, 12: 2, 36: 3 }[r.anc];
      return {
        essentiel: r.statut === 'contrat' ? 'La caisse primaire décide si c’est un accident du travail. La commune verse le plein traitement pendant ' + mois + ' mois, puis la caisse prend le relais.' : r.statut === 'regime' ? 'La caisse primaire décide si c’est un accident du travail. La commune verse le plein traitement jusqu’à la fin de l’arrêt.' : 'C’est la commune qui décide, dans le mois. L’agent garde tout son traitement et ses soins sont remboursés par la commune.',
        preuves: r.statut === 'contrat' ? [p('Décret 88-145, art. 9', { 0: '1. Pendant un mois dès son entrée en fonctions', 12: '2. Pendant deux mois après un an de services', 36: '3. Pendant trois mois après trois ans de services' }[r.anc])] : r.statut === 'regime' ? [p('Décret 91-298, art. 37', 'Il a droit au versement par l\'autorité territoriale de son plein traitement jusqu\'à l\'expiration de son congé')] : [p('L. 822-22', 'conserve l\'intégralité de son traitement jusqu\'à ce qu\'il soit en état de reprendre son service')],
        etapes: et, attention: ['Le premier jour est payé : pas de jour de carence.', 'Un accident de trajet suit presque les mêmes règles, mais l’agent doit apporter la preuve du trajet.'], pieces: ['la déclaration de l’agent, datée', 'le certificat médical initial', 'le rapport du responsable et les témoignages', 'la fiche de poste'],
      };
    } });

  /* ---------- 4. Reprise à temps partiel thérapeutique ---------- */
  S.push({ id: 'reprise', groupe: 'absent', titre: 'Il reprend à temps partiel pour raison de santé', mots: 'reprise mi-temps therapeutique tpt retour temps partiel sante',
    page: 'garantir-la-sante-et-la-securite__le-maintien-dans-lemploi',
    questions: [STATUT, jour('demande', 'Demande de l’agent reçue le'), { id: 'apres', q: 'Il revient d’un congé long ou d’un accident ?', choix: [['non', 'Non'], ['oui', 'Oui']], defaut: 'non' }],
    reponse(r, c, k) {
      const cn = r.statut === 'cnracl', et = [];
      et.push(e(dit('dès maintenant'), 'Vérifier la demande', 'Un certificat médical qui dit le temps de travail, la durée et l’organisation : 50, 60, 70, 80 ou 90 %.', { p: [cn ? p('Décret 87-602, art. 13-1', 'La quotité de travail est fixée à 50 %, 60 %, 70 %, 80 % ou 90 %') : r.statut === 'regime' ? p('Décret 91-298, art. 34-1', 'La quotité de temps de travail est fixée à 50 %, 60 %, 70 %, 80 % ou 90 %') : p('Décret 88-145, art. 9-1', 'est fixée à 50 %, 60 %, 70 %, 80 % ou 90 %')] }));
      if (!cn) et.push(e(dit('dès maintenant'), 'Attendre l’accord de la caisse primaire', 'L’agent dépend du régime général : la caisse indemnise la partie non travaillée si elle est d’accord.', { n: 'confirmer', p: [r.statut === 'regime' ? p('Décret 91-298, art. 34-1', 'qui satisfait aux critères définis par l\'article L. 323-3 du code de la sécurité sociale') : p('Décret 88-145, art. 9-1', 'qui satisfait aux critères définis par l\'article L. 323-3 du code de la sécurité sociale')] }));
      et.push(e(dit('dans la foulée'), 'Informer le médecin du travail', 'Il conseille sur le poste et les horaires.', { service: 'med', n: 'conseil' }));
      et.push(e(r.apres === 'oui' ? dit('au plus tard le jour de la reprise') : tard(D.plus(r.demande, 30)), 'Décider', r.apres === 'oui' ? 'Après un congé long, la décision est prise au plus tard le jour du retour.' : 'Trente jours au plus après la demande. Un refus se motive ; pour un motif de service, il faut d’abord un entretien.', { neuf: cn, n: r.statut === 'regime' ? 'confirmer' : 'texte', p: r.apres === 'oui' ? [p('Décret 87-602, art. 13-2', 'la décision de l\'autorité territoriale intervient au plus tard au jour de la reprise')] : [p('Décret 87-602, art. 13-2', 'la décision de l\'autorité territoriale intervient au plus tard trente jours à compter de la date de la réception de la demande')] }));
      et.push(e(dit('pendant toute la période'), 'Ne pas demander d’heures en plus', 'L’agent ne fait ni heure supplémentaire ni heure complémentaire.', { p: [p('Décret 87-602, art. 13-9', 'ne peut pas effectuer')] }));
      et.push(CONGES());
      return { essentiel: cn ? 'L’agent travaille moins et garde tout son traitement. L’autorisation dure un an au plus.' : 'L’agent travaille moins. La caisse primaire indemnise le temps non travaillé si elle est d’accord.', preuves: cn ? [p('L. 823-4', 'perçoit l\'intégralité de son traitement, du supplément familial de traitement et de l\'indemnité de résidence'), p('Décret 87-602, art. 13-2', 'L\'autorisation de servir à temps partiel pour raison thérapeutique est accordée dans la limite d\'une année')] : [], etapes: et, attention: ['Les primes pendant cette période dépendent de la délibération de la commune.'].concat(cn ? ['Une nouvelle année est possible après un an de reprise normale.'] : []), pieces: ['la demande écrite', 'le certificat médical avec la quotité et la durée', 'les horaires proposés'] };
    } });

  /* ---------- 5. Naissance ---------- */
  S.push({ id: 'naissance', groupe: 'absent', titre: 'Un enfant arrive', mots: 'enceinte grossesse maternite paternite naissance adoption bebe conge parental accouchement',
    page: 'gerer-les-ressources-humaines__le-temps-de-travail-et-les-absences__les-conges',
    questions: [{ id: 'qui', q: 'Qui est l’agent ?', choix: [['mere', 'La future mère'], ['parent', 'Le père ou l’autre parent']], defaut: 'mere' }, jour('terme', 'Date prévue de la naissance', 90)],
    reponse(r, c, k) {
      const t = r.terme, et = [];
      if (r.qui === 'mere') {
        const a = D.plus(t, -42), b = D.plus(t, 70);
        et.push(e(dit('dès l’annonce'), 'Adapter le poste si besoin', 'Pas de port de charge, pas de produits dangereux : le médecin du travail conseille.', { service: 'med', n: 'conseil' }));
        et.push(e(dit('dès l’annonce aussi'), 'Laisser le temps des examens', 'Tous les examens obligatoires sont payés comme du travail. Le conjoint peut en accompagner trois.', { p: [p('C. trav. L. 1225-16', 'bénéficie d\'une autorisation d\'absence pour se rendre aux examens médicaux obligatoires'), p('Décret 2026-604, art. 6', 'L\'agent bénéficie des autorisations spéciales d\'absence prévues à l\'article L. 1225-16 du code du travail')] }));
        et.push(e(dit('dès le troisième mois'), 'Accorder une heure par jour', 'Payée, jusqu’au congé de maternité, si le service le permet. Règle nationale depuis le 1er janvier 2027.', { neuf: true, p: [p('Décret 2026-604, art. 12', 'à raison d\'une heure par jour à compter du premier jour de son troisième mois de grossesse')] }));
        et.push(e(le(a), 'Début du congé de maternité', 'Six semaines avant la date prévue. L’agent peut en reporter trois après la naissance, avec l’accord de sa sage-femme ou de son médecin.', { doc: ['2024/01/103.-Modele-darrete-dattribution-dun-conge-de-maternite-contractuel.docx'], p: [p('C. trav. L. 1225-17', 'une période qui commence six semaines avant la date présumée de l\'accouchement et se termine dix semaines après la date de celui-ci'), p('Décret 2021-846, art. 3', 'La durée du report est égale à celle précisée par le certificat dans la limite de trois semaines')] }));
        et.push(e(avant(a), 'Préparer le remplacement', 'Le contrat peut commencer avant le départ, pour passer le relais.', { vers: 'remplacer', p: [p('L. 332-13', 'Il peut prendre effet avant le départ de l\'agent faisant l\'objet du remplacement')] }));
        et.push(e(le(b), 'Fin du congé de maternité', 'Dix semaines après la naissance. Plus long à partir du troisième enfant ou pour des jumeaux.', { n: 'confirmer' }));
      } else {
        et.push(e(tard(D.plusMois(t, -1)), 'Recevoir la demande de congé', 'Un mois avant la date prévue, avec le certificat de grossesse.', { doc: ['2024/01/108.-Modele-darrete-dattribution-dun-conge-de-paternite-contractuel.docx', '2024/01/106.-Modele-darrete-dattribution-dun-conge-de-naissance-contractuel.docx'], p: [p('Décret 2021-846, art. 13', 'au moins un mois avant la date présumée de l\'accouchement')] }));
        et.push(e(le(t), 'Congé de naissance puis quatre jours obligatoires', 'Les quatre premiers jours suivent aussitôt le congé de naissance. Restent 21 jours à prendre.', { p: [p('C. trav. L. 1225-35', 'Ce congé est composé d\'une période de quatre jours calendaires consécutifs')] }));
        et.push(e(tard(D.plusMois(t, 6)), 'Prendre le reste du congé', 'Dans les six mois, en une ou deux fois. L’agent confirme ses dates un mois avant.', { p: [p('Décret 2021-846, art. 13', 'prises dans les six mois suivant la naissance de l\'enfant'), p('Décret 2021-846, art. 14', 'Un mois avant la prise de la seconde période de congé')] }));
      }
      et.push(e(dit('après ce congé'), 'Proposer le congé supplémentaire de naissance', 'Un ou deux mois de plus, au choix de l’agent. Payé 70 % le premier mois, 60 % le second. Règle nouvelle de 2026.', { neuf: true, doc: ['2026/06/106.-Modele-darrete-dattribution-dun-conge-supplementaire-de-naissance.docx'], p: [p('Décret 2021-846, art. 14-2', 'perçoit 70 % de son traitement le premier mois'), p('C. trav. L. 1225-46-2', 'La durée de ce congé est soit d\'un mois, soit de deux mois, au choix du salarié')] }));
      if (r.qui === 'mere') et.push(e(dit('au retour, si elle allaite'), 'Donner une heure par jour', 'Payée, pendant un an après la naissance, en une ou plusieurs fois. À régler ensemble.', { neuf: true, option: true, p: [p('Décret 2026-604, art. 16', 'd\'interrompre son travail pendant une durée totale maximale d\'une heure par jour')] }));
      et.push(e(dit('chaque mois'), 'Garder les primes', 'Elles suivent le traitement pendant ces congés.', { p: [p('L. 714-6', 'sont maintenus dans les mêmes proportions que le traitement durant les congés liés aux responsabilités parentales')] }));
      et.push(CONGES());
      return { essentiel: r.qui === 'mere' ? 'Seize semaines de congé pour un premier ou un deuxième enfant, payées en entier. Le congé est automatique : il ne se refuse pas.' : 'Vingt-cinq jours de congé, payés en entier. Quatre jours sont obligatoires juste après la naissance.', preuves: r.qui === 'mere' ? [p('Décret 2021-846, art. 2', 'Même en l\'absence de demande de sa part, la fonctionnaire est placée en congé de maternité')] : [p('C. trav. L. 1225-35', 'de vingt-cinq jours calendaires ou de trente-deux jours calendaires en cas de naissances multiples')], etapes: et, attention: ['Fonctionnaires et contractuels ont les mêmes congés.'], pieces: ['le certificat de grossesse', 'la demande de l’agent avec ses dates', 'l’acte de naissance, dans les huit jours'] };
    } });

  /* ---------- 6. Inaptitude ---------- */
  S.push({ id: 'inapte', groupe: 'absent', titre: 'Il ne peut plus faire son métier', mots: 'inapte inaptitude reclassement ppr amenagement poste handicap restrictions dos',
    page: 'garantir-la-sante-et-la-securite__le-maintien-dans-lemploi__le-reclassement-pour-inaptitude-physique',
    questions: [{ id: 'statut', q: 'Quel est son statut ?', choix: [['fct', 'Fonctionnaire'], ['contrat', 'Contractuel']], defaut: 'fct' }, jour('depot', 'Quand le dossier peut-il partir ?', 14)],
    reponse(r, c, k) {
      const et = [];
      et.push(e(dit('dès maintenant'), 'Voir le médecin du travail', 'Il est le seul à pouvoir proposer un aménagement de poste. La commune peut demander la visite, en prévenant l’agent.', { service: 'med', p: [p('Décret 85-603, art. 24', 'Le médecin du travail est seul habilité à proposer des aménagements de poste de travail'), p('Décret 85-603, art. 21-2', 'L\'autorité territoriale peut demander au médecin du travail de recevoir un agent')] }));
      if (r.statut === 'fct') {
        et.push(e(dit('en premier'), 'Essayer d’adapter le poste', 'Matériel, horaires, tâches échangées avec un collègue. Le référent handicap du centre de gestion peut aider à trouver des financements.', { p: [p('L. 826-1', 'son poste de travail fait l\'objet d\'une adaptation, lorsque cela est possible')] }));
        et.push(e(dit('sinon'), 'Saisir le conseil médical', 'Formation restreinte. ' + restreinte(k, r.depot), { service: 'cm', doc: ['2021/02/Saisine-CM-FR.docx'], p: [p('Décret 87-602, art. 5', '6° Le reclassement dans un autre emploi à la suite d\'une altération de l\'état de santé du fonctionnaire')] }));
        et.push(e(dit('dès l’avis reçu'), 'Informer l’agent de son droit à un an de préparation', 'La période de préparation au reclassement : formations, stages, essais sur d’autres postes, payés comme avant.', { doc: ['2023/01/Courrier-dinformation-du-droit-a-PPR.doc', '2023/01/Arrete-Octroi-dune-PPR-apres-avis-du-CM.docx', '2023/01/Convention-PPR.docx'], p: [p('Décret 85-1054, art. 2', 'L\'agent est informé de son droit à une période de préparation au reclassement dès la réception de l\'avis du conseil médical'), p('L. 826-2', 'a droit à une période de préparation au reclassement, avec maintien du traitement, pendant une durée maximale d\'un an')] }));
        et.push(e(dit('dans les deux mois'), 'Signer la convention avec l’agent et le centre de gestion', 'Elle décrit le projet. L’agent a quinze jours pour la signer.', { service: 'cep', p: [p('Décret 85-1054, art. 2-3', 'au plus tard deux mois après le début de la période de préparation au reclassement')] }));
      } else {
        et.push(e(dit('ensuite'), 'Faire constater l’inaptitude par un médecin agréé', 'Puis chercher un reclassement écrit et précis avant tout licenciement.', { doc: ['2024/01/145.-Modele-davenant-de-reclassement-pour-inaptitude-physique.docx'], p: [p('Décret 88-145, art. 13', 'le licenciement ne peut être prononcé que lorsque le reclassement de l\'agent')] }));
        et.push(e(dit('avant toute décision'), 'Appeler le centre de gestion', 'Entretien, commission, préavis, délai de réponse : la procédure est longue et stricte.', { n: 'conseil', service: 'juridique' }));
      }
      return { essentiel: r.statut === 'fct' ? 'D’abord adapter le poste. Sinon, un an payé pour préparer un autre métier, avec le centre de gestion.' : 'D’abord adapter le poste, puis chercher un autre emploi dans la commune. Le licenciement vient en tout dernier.', etapes: et, attention: ['La mairie reçoit des restrictions (« pas de charge de plus de dix kilos »), jamais un diagnostic.'], pieces: ['l’avis du médecin du travail', 'la fiche de poste', 'les aménagements déjà essayés', 'la liste des postes vacants'] };
    } });

  /* Range les étapes par date. Une étape sans date reste accrochée à celle qui la précède. */
  function ordonner(l) {
    const b = [{ d: '', l: [] }]; for (const x of l) { if (x.quand.d) b.push({ d: x.quand.d, l: [x] }); else b[b.length - 1].l.push(x); }
    return b.map((x, i) => ({ x, i })).sort((u, v) => (u.x.d < v.x.d ? -1 : u.x.d > v.x.d ? 1 : u.i - v.i)).flatMap(u => u.x.l);
  }
  const repondre = (s, r, c, k) => { const x = s.reponse(r, c, k); return Object.assign({}, x, { etapes: ordonner(x.etapes), attention: x.attention || [], pieces: x.pieces || [], docs: x.docs || [], preuves: x.preuves || [], tard: x.tard || null }); };
  const depart = (s, c, jour) => { const r = {}; for (const q of s.questions) r[q.id] = q.date ? D.plus(jour, q.decale || 0) : typeof q.defaut === 'function' ? q.defaut(c) : q.defaut; return r; };
  const api = { S, repondre, depart, e, p, restreinte, le, avant, tard, des, dit, STATUT, jour, seance, derniereAvant, CONGES, nb };
  racine.RJ = Object.assign(racine.RJ || {}, { situations: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
