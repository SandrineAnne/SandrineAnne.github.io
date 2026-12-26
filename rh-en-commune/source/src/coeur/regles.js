/* RH en commune — quel motif, quelles formalités (RG-01 à RG-12). Cœur pur : aucune horloge, aucun écran.
   Chaque phrase de droit porte sa preuve : la référence d'un texte ET le passage recopié. tests/test_preuves.js vérifie les passages mot à mot.
   niveau : « texte » (écrit dans la loi), « lecture » (interprétation, à confirmer avec le centre de gestion), « conseil » (pratique). */
(function (racine) {
  'use strict';
  const nb = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');
  const SGM = 'sgm', TEMPS_COMPLET = 35, MI_TEMPS = 17.5;
  const p = (ref, passage) => ({ ref, passage });

  const BESOINS = {
    permanent: { nom: 'Un poste qui va durer', aide: 'Nouveau besoin ou départ à remplacer pour de bon' },
    remplacement: { nom: 'Remplacer un agent absent', aide: 'Congé, maladie, temps partiel… la personne reviendra' },
    attente: { nom: 'Tenir en attendant un fonctionnaire', aide: 'Le poste est vacant et la recherche est lancée' },
    surcroit: { nom: 'Passer un surcroît d’activité', aide: 'Un coup de feu limité dans le temps' },
    saison: { nom: 'Couvrir une saison', aide: 'Été, centre de loisirs, piscine, espaces verts' },
    projet: { nom: 'Mener un projet précis', aide: 'Une opération identifiée, avec une fin' },
  };
  const PERMANENT = b => b === 'permanent', NON_PERMANENT = b => ['surcroit', 'saison', 'projet'].includes(b);

  /* Les sept cas de l'article L. 332-8. ouvert(e) dit si le cas s'applique ; sinon ferme(e) dit pourquoi. */
  const CAS = [
    { id: '3', alinea: '3°', titre: e => (e.type === 'groupement' ? 'Tous les emplois, sous 15 000 habitants' : 'Tous les emplois, sous 1 000 habitants'),
      ouvert: e => (e.type === 'commune' && e.pop < 1000) || (e.type === 'groupement' && e.pop < 15000),
      pourquoi: e => 'Avec ' + nb(e.pop) + ' habitants, tous les emplois permanents peuvent être confiés à un contractuel.',
      ferme: e => (e.type === 'autre' ? 'Réservé aux petites communes et à leurs groupements.' : 'Il faudrait moins de ' + (e.type === 'groupement' ? '15 000' : '1 000') + ' habitants.'),
      preuve: p('L. 332-8', '3° Pour tous les emplois des communes de moins de 1 000 habitants et des groupements de communes regroupant moins de 15 000 habitants') },
    { id: '7', alinea: '7°', titre: () => 'Secrétaire général de mairie, sous 2 000 habitants',
      ouvert: e => e.type === 'commune' && e.metier === SGM && e.pop < 2000,
      pourquoi: e => 'Le poste est celui de secrétaire général de mairie et la commune compte ' + nb(e.pop) + ' habitants.',
      ferme: e => (e.metier !== SGM ? null : 'Il faudrait une commune de moins de 2 000 habitants.'),
      preuve: p('L. 332-8', '7° Pour les emplois de secrétaire général de mairie des communes de moins de 2 000 habitants.') },
    { id: '5', alinea: '5°', titre: () => 'Emploi de moins d’un mi-temps',
      ouvert: e => e.heures < MI_TEMPS && !CAS[0].ouvert(e),
      pourquoi: e => heures(e.heures) + ' par semaine, c’est moins de la moitié d’un temps complet (17 h 30).',
      ferme: e => (CAS[0].ouvert(e) ? null : 'Il faudrait moins de 17 h 30 par semaine.'),
      preuve: p('L. 332-8', '5° Pour les autres collectivités territoriales ou établissements mentionnés à l\'article L. 4, pour tous les emplois à temps non complet lorsque la quotité de temps de travail est inférieure à 50 %') },
    { id: '6', alinea: '6°', titre: () => 'Emploi qui dépend de la décision d’une autre autorité',
      ouvert: e => !!e.autorite && ((e.type === 'commune' && e.pop < 2000) || (e.type === 'groupement' && e.pop < 10000)),
      pourquoi: () => 'L’existence du poste dépend d’une décision extérieure, par exemple l’ouverture ou la fermeture d’une classe.',
      ferme: e => (e.autorite ? 'Il faudrait moins de ' + (e.type === 'groupement' ? '10 000' : '2 000') + ' habitants.' : null),
      preuve: p('L. 332-8', '6° Pour les emplois des communes de moins de 2 000 habitants et des groupements de communes de moins de 10 000 habitants dont la création ou la suppression dépend de la décision d\'une autorité qui s\'impose à la collectivité') },
    { id: '1', alinea: '1°', titre: () => 'Aucun cadre d’emplois ne correspond', ouvert: e => !!e.sansCadre,
      pourquoi: () => 'Aucun cadre d’emplois de fonctionnaires ne permet d’assurer ces fonctions. C’est rare : à vérifier avec le centre de gestion.', ferme: () => null,
      preuve: p('L. 332-8', '1° Il n\'existe pas de cadre d\'emplois de fonctionnaires territoriaux susceptibles d\'assurer les fonctions correspondantes') },
    { id: '2', alinea: '2°', titre: () => 'Besoins du service, si aucun fonctionnaire n’a pu être recruté', condition: true, ouvert: () => true,
      pourquoi: () => 'Possible pour tout employeur, à une condition : avoir d’abord cherché un fonctionnaire, et constaté par écrit que la recherche a échoué.', ferme: () => null,
      preuve: p('L. 332-8', '2° Lorsque les besoins des services ou la nature des fonctions le justifient et sous réserve qu\'aucun fonctionnaire territorial n\'a pu être recruté') },
  ];
  function heures(h) { const e = Math.floor(h), m = Math.round((h - e) * 60); return e + ' h' + (m ? ' ' + String(m).padStart(2, '0') : ''); }

  const TEMPORAIRES = {
    remplacement: { article: 'L. 332-13', alinea: '', titre: 'Remplacer un agent momentanément absent', max: 0, duree: 'Le temps de l’absence. Le contrat peut commencer avant le départ de l’agent, pour passer le relais.',
      preuve: p('L. 332-13', 'des agents contractuels territoriaux peuvent occuper des emplois permanents […] pour assurer le remplacement d\'agents publics territoriaux'),
      preuveDuree: p('L. 332-13', 'Il peut prendre effet avant le départ de l\'agent faisant l\'objet du remplacement. […] dans la limite de la durée de l\'absence') },
    attente: { article: 'L. 332-14', alinea: '', titre: 'Attendre le recrutement d’un fonctionnaire', max: 12, duree: 'Un an au plus. Deux ans au total si la recherche d’un fonctionnaire n’a pas abouti.',
      preuve: p('L. 332-14', 'afin de faire face à une vacance temporaire d\'emploi dans l\'attente du recrutement d\'un fonctionnaire territorial, sous réserve que cette vacance ait donné lieu aux formalités prévues à l\'article L. 313-4'),
      preuveDuree: p('L. 332-14', 'dans la limite d\'un an. […] dans la limite d\'une durée totale de deux ans') },
    surcroit: { article: 'L. 332-23', alinea: '1°', titre: 'Accroissement temporaire d’activité', max: 12, duree: 'Douze mois au plus, renouvellements compris, sur une période de dix-huit mois.',
      preuve: p('L. 332-23', '1° Un accroissement temporaire d\'activité, pour une durée maximale de douze mois'),
      preuveDuree: p('L. 332-23', 'au cours d\'une période de dix-huit mois consécutifs s\'il est conclu au titre du 1°') },
    saison: { article: 'L. 332-23', alinea: '2°', titre: 'Accroissement saisonnier d’activité', max: 6, duree: 'Six mois au plus, renouvellements compris, sur une période de douze mois.',
      preuve: p('L. 332-23', '2° Un accroissement saisonnier d\'activité, pour une durée maximale de six mois'),
      preuveDuree: p('L. 332-23', 'de douze mois consécutifs s\'il est conclu au titre du 2°') },
    projet: { article: 'L. 332-24', alinea: '', titre: 'Contrat de projet', min: 12, max: 72, duree: 'Un an au moins, six ans au plus. Le contrat s’arrête avec le projet.',
      preuve: p('L. 332-24', 'pour mener à bien un projet ou une opération identifiés, recruter un agent par un contrat à durée déterminée'),
      preuveDuree: p('L. 332-25', 'pour une durée minimale d\'un an et une durée maximale fixée par les parties dans la limite de six ans') },
  };

  /* e : { type: commune|groupement|autre, pop, besoin, metier, heures, neuf (emploi à créer), autorite, sansCadre, mois (durée du contrat voulue) } */
  function voies(e) {
    if (e.besoin !== 'permanent') {
      const t = TEMPORAIRES[e.besoin], r = [{ id: e.besoin, statut: 'ouvert', article: t.article, alinea: t.alinea, titre: t.titre, pourquoi: BESOINS[e.besoin].aide + '.', duree: t.duree, preuve: t.preuve, preuveDuree: t.preuveDuree }];
      const cdg = { remplacement: '1° Remplacer des agents territoriaux momentanément indisponibles', attente: '3° Pourvoir un emploi vacant qui ne peut être immédiatement pourvu', surcroit: '2° Effectuer des missions temporaires', saison: '2° Effectuer des missions temporaires' }[e.besoin];
      if (cdg) r.push({ id: 'cdg', statut: 'aussi', article: 'L. 452-44', alinea: '', titre: 'Un agent prêté par le centre de gestion', pourquoi: 'Beaucoup de centres de gestion proposent ce service. La commune n’a alors pas de contrat à écrire.', duree: 'Selon la convention du centre de gestion.', preuve: p('L. 452-44', 'les centres de gestion peuvent mettre des agents territoriaux à leur disposition pour : […] ' + cdg) });
      return r;
    }
    const duree = 'Trois ans au plus par contrat, six ans au total. Ensuite, seul un contrat à durée indéterminée est possible.', preuveDuree = p('L. 332-9', 'par contrat à durée déterminée d\'une durée maximale de trois ans. […] dans la limite maximale de six ans. Au terme de cette durée, la reconduction ne peut avoir lieu que par décision expresse et pour une durée indéterminée');
    const r = [{ id: 'F', statut: 'principe', article: 'L. 311-1', alinea: '', titre: 'Un fonctionnaire, c’est la règle', pourquoi: 'Un emploi permanent revient d’abord à un fonctionnaire : mutation, détachement, lauréat de concours, ou recrutement direct quand le premier grade le permet.', duree: 'Sans limite de durée.', preuve: p('L. 311-1', 'Sauf dérogation prévue par le présent livre, les emplois civils permanents […] des communes et de leurs établissements publics à caractère administratif sont occupés soit par des fonctionnaires') }];
    for (const c of CAS) {
      if (c.ouvert(e)) r.push({ id: c.id, statut: c.condition ? 'condition' : 'ouvert', article: 'L. 332-8', alinea: c.alinea, titre: c.titre(e), pourquoi: c.pourquoi(e), duree, preuve: c.preuve, preuveDuree });
      else { const f = c.ferme(e); if (f) r.push({ id: c.id, statut: 'ferme', article: 'L. 332-8', alinea: c.alinea, titre: c.titre(e), pourquoi: f, preuve: c.preuve }); }
    }
    return r;
  }
  // La voie proposée : le premier motif ouvert ; à défaut, le fonctionnaire. L'agent garde le choix.
  const conseillee = liste => (liste.find(v => v.statut === 'ouvert') || liste[0]).id;
  const motif = v => 'article ' + v.article + (v.alinea ? ', ' + v.alinea : '') + ' du code général de la fonction publique';

  // Le contrôle de légalité des communes s'applique aussi aux intercommunalités.
  const epci = e => (e.type === 'groupement' ? [p('CGCT L. 5211-3', 'relatives au contrôle de légalité et à la publicité et à l\'entrée en vigueur des actes des communes sont applicables aux établissements publics de coopération intercommunale')] : []);

  /* Les formalités, dans l'ordre où elles arrivent. voie : la voie choisie (id). */
  function formalites(e, voie) {
    const contrat = voie !== 'F', permanent = !NON_PERMANENT(e.besoin), vacance = e.besoin === 'permanent' || e.besoin === 'attente', r = [], mois = Number(e.mois) || 0;
    const plus = (moment, titre, texte, niveau, ...preuves) => r.push({ moment, titre, texte, niveau, preuves });
    if (voie === 'cdg') { plus('avant', 'Appeler le centre de gestion', 'Demandez la convention, le tarif et le délai. Le centre de gestion fait le reste avec vous.', 'texte', p('L. 452-44', 'les centres de gestion peuvent mettre des agents territoriaux à leur disposition')); return r; }
    if (e.besoin === 'remplacement') plus('avant', 'Pas d’emploi à créer', 'L’emploi existe déjà. Vérifiez seulement que le maire est autorisé à recruter des remplaçants ; beaucoup de conseils prennent une délibération de principe.', 'lecture', p('L. 313-1', 'Les emplois de chaque collectivité ou établissement […] sont créés par l\'organe délibérant'));
    else if (e.besoin === 'attente' || !e.neuf && permanent) plus('avant', 'Relire la délibération qui a créé l’emploi', 'Elle doit prévoir le grade et, pour un contractuel, le motif, les fonctions, les niveaux de recrutement et de rémunération. Sinon, il en faut une nouvelle.', 'texte', p('L. 313-1', 'Elle indique, le cas échéant, si l\'emploi peut également être pourvu par un agent contractuel territorial. Dans ce dernier cas, elle indique le motif invoqué, la nature des fonctions, les niveaux de recrutement et de rémunération de l\'emploi créé'));
    else plus('avant', 'Faire créer l’emploi par le conseil', contrat ? 'La délibération donne le ou les grades, le motif du contrat, les fonctions, les niveaux de recrutement et de rémunération.' : 'La délibération donne le ou les grades. Prévoyez dès maintenant la possibilité d’un contractuel, avec son motif, si la recherche risque d’échouer.', 'texte', p('L. 313-1', 'Les emplois de chaque collectivité ou établissement […] sont créés par l\'organe délibérant'), p('L. 313-1', 'La délibération précise le grade ou, le cas échéant, les grades correspondant à l\'emploi créé'));
    if (e.besoin !== 'remplacement') plus('avant', 'Vérifier les crédits', 'Sans crédits au bon chapitre du budget, l’emploi ne peut pas être créé.', 'texte', p('L. 313-1', 'Aucune création d\'emploi ne peut intervenir si les crédits disponibles au chapitre budgétaire correspondant ne le permettent'));
    if (e.type !== 'autre' && !['remplacement', 'attente'].includes(e.besoin) && (e.neuf || !permanent)) plus('avant', 'Transmettre la délibération à la préfecture', 'Comme les autres délibérations du conseil.', 'texte', p('CGCT L. 2131-2', '1° Les délibérations du conseil municipal'), ...epci(e));
    if (vacance) plus('avant', 'Déclarer la création ou la vacance au centre de gestion', 'La déclaration se fait sur le site Emploi territorial. Elle dit pourquoi le poste est vacant et le décrit.', 'texte', p('L. 313-4', 'L\'autorité territoriale informe le centre de gestion de la fonction publique territoriale compétent de la création ou de la vacance de tout emploi permanent'));
    if (vacance) plus('recherche', 'Publier l’avis au moins un mois', 'Un mois au minimum, sauf urgence. L’avis contient quatorze informations : l’outil les prépare.', 'texte', p('D. 311-2', 'Sauf urgence, la durée de publication de l\'avis de création ou de vacance sur l\'espace numérique commun ne peut être inférieure à un mois'));
    else if (mois >= 12) plus('recherche', 'Publier l’avis : le contrat dure un an ou plus', 'La publication sur l’espace commun des employeurs publics est obligatoire, un mois au minimum sauf urgence.', 'texte', p('D. 311-1', 'pourvu par contrat pour une durée supérieure ou égale à un an fait également l\'objet de l\'obligation de publication'));
    else if (e.besoin === 'remplacement') plus('recherche', 'Faire connaître le remplacement', 'Pour un contrat de moins d’un an, une annonce sur le site de la commune ou par un autre moyen suffisant convient.', 'lecture', p('R. 311-7', 'l\'autorité compétente en assure la publication sur son site internet ou, à défaut, par tout moyen assurant une publicité suffisante'));
    else plus('recherche', 'Faire connaître le poste', 'Aucun texte de la base n’impose de publication pour un emploi non permanent de moins d’un an. Une annonce reste utile et montre l’équité du choix.', 'conseil');
    if (contrat && permanent) {
      if (e.besoin === 'permanent' || mois >= 12) plus('recherche', 'Laisser un mois pour candidater', 'Un mois au minimum à partir de la publication, sauf urgence.', 'texte', p('R. 332-8', 'dans la limite d\'un délai qui, sauf urgence, ne peut être inférieur à un mois à compter de la date de publication'));
      plus('recherche', 'Accuser réception de chaque candidature', 'Et vérifier qu’elle est recevable.', 'texte', p('R. 332-10', 'L\'autorité de recrutement accuse réception de chaque candidature et en vérifie la recevabilité'));
      if (voie === '2') plus('choix', 'Constater par écrit l’échec de la recherche d’un fonctionnaire', 'Tant que ce constat n’est pas fait, les candidatures de contractuels ne peuvent pas être examinées.', 'texte', p('R. 332-9', 'l\'examen des candidatures des personnes n\'ayant pas la qualité de fonctionnaire n\'est possible que lorsque l\'autorité de recrutement a établi le constat du caractère infructueux du recrutement d\'un fonctionnaire'));
      if (e.besoin === 'remplacement' && mois > 0 && mois <= 6) plus('choix', 'Entretien conseillé, pas obligatoire', 'Pour un remplacement de six mois ou moins, la convocation à un entretien n’est pas imposée.', 'texte', p('R. 332-14', 'sur le fondement de l\'article L. 332-13 […] pour une durée inférieure ou égale à six mois, l\'autorité de recrutement n\'est pas tenue d\'appliquer les dispositions des articles R. 332-12 et R. 332-13'));
      else plus('choix', 'Recevoir les candidats présélectionnés', 'Un ou plusieurs entretiens, avec les mêmes questions pour tous.', 'texte', p('R. 332-12', 'est convoqué à un ou plusieurs entretiens de recrutement'));
      plus('choix', 'Donner l’information sur la déontologie', 'Au candidat présélectionné qui n’est pas fonctionnaire.', 'texte', p('R. 332-17', 'Une information relative aux obligations et principes déontologiques […] est donnée au candidat présélectionné n\'ayant pas la qualité de fonctionnaire'));
      plus('choix', 'Écrire une appréciation pour chaque candidat reçu', 'Sur les compétences, l’expérience et la capacité à tenir le poste. Jamais une note globale.', 'texte', p('R. 332-18', 'un document précisant les appréciations portées sur chaque candidat présélectionné'));
      plus('choix', 'Répondre aux candidats écartés', 'Par tout moyen : un courriel suffit.', 'texte', p('R. 332-19', 'Elle informe, par tout moyen approprié, les candidats non retenus de la décision de rejet de leur candidature'));
    } else plus('choix', 'Recevoir les candidats avec les mêmes questions', 'La grille d’entretien de l’outil convient aussi ici.', 'conseil');
    if (contrat) {
      plus('arrivee', 'Écrire le contrat avec l’article et l’alinéa exacts', 'Le contrat cite le motif choisi ici. Le modèle du centre de gestion convient, à condition qu’il cite les articles actuels.', 'texte', p('R. 331-6', 'un contrat qui mentionne la disposition législative et, le cas échéant, l\'alinéa sur le fondement desquels il est établi'));
      if (['remplacement', 'attente', 'surcroit', 'saison'].includes(e.besoin)) plus('arrivee', 'Expliquer précisément le motif dans le contrat', 'Nommer l’absence, la vacance ou le surcroît. Une formule générale ne suffit pas.', 'texte', p('R. 331-8', 'comporte une définition précise du motif de recrutement'));
      if (e.besoin === 'attente') plus('arrivee', 'Joindre la fiche de poste au contrat', 'Obligatoire pour ce motif.', 'texte', p('R. 331-9', 'comporte en outre en annexe le descriptif précis du poste vacant à pourvoir'));
      if (e.type !== 'autre' && !['surcroit', 'saison'].includes(e.besoin)) plus('arrivee', 'Transmettre le contrat à la préfecture sous quinze jours', 'À compter de la signature.', 'texte', p('CGCT L. 2131-2', 'La transmission des décisions individuelles intervient dans un délai de quinze jours à compter de leur signature'), ...epci(e));
      plus('arrivee', 'Déclarer l’embauche', 'Dans les huit jours qui précèdent l’arrivée, et avant le premier jour de travail.', 'texte', p('C. trav. L. 1221-10', 'L\'embauche d\'un salarié ne peut intervenir qu\'après déclaration nominative'), p('C. trav. R. 1221-4', 'au plus tôt dans les huit jours précédant la date prévisible de l\'embauche'));
    } else plus('arrivee', 'Prendre l’arrêté de nomination', 'Le centre de gestion fournit le modèle selon le cas : mutation, détachement, stagiaire.', 'conseil');
    plus('arrivee', 'Prévoir l’examen médical', 'Auprès du service de médecine préventive.', 'texte', p('L. 812-4', '1° A un examen médical au moment de leur recrutement'));
    plus('arrivee', 'Remettre les informations essentielles', 'Dans les sept jours qui suivent le premier jour de travail.', 'texte', p('R. 115-3', 'au plus tard dans un délai de sept jours calendaires à compter du premier jour d\'exercice des fonctions'));
    return r;
  }

  function alertes(e, voie, aujourdhui) {
    const r = [], plus = (titre, texte, niveau, ...preuves) => r.push({ titre, texte, niveau, preuves });
    if (e.type !== 'autre' && e.pop != null) for (const s of e.type === 'commune' ? [1000, 2000, 3500] : [10000, 15000]) if (Math.abs(e.pop - s) <= s * 0.05) plus('Population proche du seuil de ' + nb(s) + ' habitants', 'Vérifiez la population légale de l’année auprès de l’Insee : le motif de contrat peut en dépendre.', 'conseil');
    if (e.metier === SGM && e.type === 'commune') {
      if (e.pop < 2000) plus('Grade du secrétaire général de mairie', 'Un adjoint administratif ne peut tenir ce poste que s’il relève d’un grade d’avancement, et s’il est nommé avant le 1er janvier 2028. Le premier grade ne convient pas.', 'texte', p('Décret 2006-1690, art. 3', 'Lorsqu\'ils relèvent des grades d\'avancement, les adjoints administratifs territoriaux nommés avant le 1er janvier 2028 peuvent être chargés du secrétariat de mairie dans une commune de moins de 2 000 habitants'));
      plus('Au 1er janvier 2028, la règle change', e.pop < 2000 ? 'Il faudra nommer un agent de catégorie B au moins. Autant y penser dans la délibération d’aujourd’hui.' : 'Il faudra nommer un agent de catégorie A, sauf si un directeur général des services est en poste.', 'texte',
        e.pop < 2000 ? p('CGCT L. 2122-19-1 (au 01/01/2028)', 'dans les communes de moins de 2 000 habitants, le maire nomme aux fonctions de secrétaire général de mairie un agent relevant d\'un corps ou d\'un cadre d\'emplois classé au moins dans la catégorie B') : p('CGCT L. 2122-19-1 (au 01/01/2028)', 'dans les communes de 2 000 habitants et plus, le maire nomme aux fonctions de secrétaire général de mairie un agent relevant d\'un corps ou d\'un cadre d\'emplois classé dans la catégorie A'));
    }
    const ouverts = voies(e).filter(v => v.statut === 'ouvert'); if (e.besoin === 'permanent' && ouverts.length > 1) plus('Plusieurs motifs conviennent', 'Le contrat n’en cite qu’un. Demandez au centre de gestion lequel il préfère, puis gardez le même partout.', 'lecture', p('R. 331-6', 'mentionne la disposition législative et, le cas échéant, l\'alinéa'));
    const t = TEMPORAIRES[e.besoin], mois = Number(e.mois) || 0;
    if (t && mois && t.max && mois > t.max) plus('Durée trop longue pour ce motif', mois + ' mois dépassent la limite de ' + t.max + ' mois.', 'texte', t.preuveDuree);
    if (t && mois && t.min && mois < t.min) plus('Durée trop courte pour ce motif', 'Un contrat de projet dure au moins ' + t.min + ' mois.', 'texte', t.preuveDuree);
    if (e.besoin === 'permanent' && voie !== 'F' && mois > 36) plus('Durée trop longue pour ce motif', mois + ' mois dépassent la limite de 36 mois par contrat.', 'texte', p('L. 332-9', 'd\'une durée maximale de trois ans'));
    return r;
  }

  /* Période d'essai (R. 332-22) : un jour ouvré par semaine de contrat, avec un plafond. Exactement deux ans : le texte ne fixe pas de plafond. */
  function essai(mois) {
    const m = Number(mois) || 0; if (!m) return null;
    const jours = Math.floor(m * 52 / 12), pv = x => p('R. 332-22', x);
    if (m < 6) return { jours, plafond: 'trois semaines', preuve: pv('1° Trois semaines lorsque la durée initialement prévue au contrat est inférieure à six mois') };
    if (m < 12) return { jours, plafond: 'un mois', preuve: pv('2° Un mois lorsque la durée initialement prévue au contrat est inférieure à un an') };
    if (m < 24) return { jours, plafond: 'deux mois', preuve: pv('3° Deux mois lorsque la durée initialement prévue au contrat est inférieure à deux ans') };
    if (m === 24) return { jours, plafond: null, preuve: pv('4° Trois mois lorsque la durée initialement prévue au contrat est supérieure à deux ans') };
    return { jours, plafond: 'trois mois', preuve: pv('4° Trois mois lorsque la durée initialement prévue au contrat est supérieure à deux ans') };
  }

  const api = { BESOINS, TEMPORAIRES, CAS, SGM, TEMPS_COMPLET, MI_TEMPS, voies, conseillee, motif, formalites, alertes, essai, heures, nb, PERMANENT, NON_PERMANENT };
  racine.RJ = Object.assign(racine.RJ || {}, { regles: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
