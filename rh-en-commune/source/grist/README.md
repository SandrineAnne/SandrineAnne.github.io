# L'atelier du centre de gestion, dans Grist

**Une base partagée pour noter les questions des communes, voir ce qui revient, écrire une précision, la faire relire et mettre à jour les mairies.**

![L'accueil de l'atelier](../../images/base/10-grist-accueil.webp)

> Prototype. Les questions, huit communes et les précisions livrées sont **inventées**. Les autres tables contiennent des données publiques.

## Ce que la base apporte, et ce qu'elle n'apporte pas

| Utile au centre de gestion | Inutile dans une mairie |
|---|---|
| Plusieurs personnes répondent sans se marcher dessus | Une mairie cherche une règle : un fichier suffit |
| Une question posée trois fois devient une précision pour tous | Pas de compte à créer, pas de mot de passe |
| Chaque règle porte le nom d'une fonction et une date | |
| 32 contrôles disent ce qui cloche | |

Elle demande une instance Grist, un compte par personne, quelqu'un qui la tient, et l'avis du délégué à la protection des données avant d'y noter de vraies questions.

## Et s'il existe déjà un logiciel de suivi ?

Le centre le garde. L'atelier sert alors aux précisions, aux règles qui changent et à la publication. Voir la présentation des trois outils, dans [la notice générale](../../README.md).

## Le menu : trois verbes

![Le menu et la page « Informer les mairies »](../../images/base/24-grist-fiches.webp)

**Une page, un écran. Aucun tableau.** Chaque page dit son rôle en une phrase, puis où on en est.

| | Page | Pour quoi faire |
|---|---|---|
| 🏠 | **Répondre aux mairies** | Une commune appelle : la fiche s'affiche pendant la frappe. Noter, répondre |
| | Suivi des demandes | Où en est chaque question. Répondre, relancer, confier |
| | Questions des communes | La mémoire : retrouver une réponse déjà donnée |
| | Questions complexes | Un prompt d'expert, déjà rempli, pour une IA reliée à Légifrance et à JusticeLibre |
| | Communes et conventions | La carte : quelle commune adhère à quoi |
| | Offres d'emploi | Les communes voisines qui cherchent le même poste |
| 📣 | **Informer les mairies** | Compléter les fiches qu'elles lisent |
| | Ce qui change | Annoncer une règle nouvelle, la relire, la retirer |
| | Décisions de justice | Ce que les juges ont dit, une leçon chacune |
| | Séances et rendez-vous | L'année en un coup d'œil. Cliquer sur un jour ajoute une séance |
| | Services et modèles | Les tarifs, les téléphones, les documents |
| | Le mot du centre | Un message en haut de l'outil des mairies, jusqu'à une date |
| | Mettre à jour les règles RH | Copier un message, le coller dans une IA, relire, signer |
| | Envoyer aux mairies | Fabriquer la mise à jour |
| 🔧 | **Entretenir la base** | Ce qui cloche, ce qui est à faire, la mise à jour des écrans |
| | Dates de vérification | De quand date chaque information |
| | Messages pour l'IA | Les textes donnés à une IA. Les adapter, en ajouter |
| | Réglages et équipe | Les fonctions, les délais, qui entretient quoi |

Les tableaux existent toujours : « Données source », en bas du menu. Ils servent à dépanner, à trier ou à coller cinquante lignes.

## Dans chaque écran, les mêmes gestes

![Un clic sur une carte ouvre sa fiche](../../images/base/27-grist-fiche.webp)

- **Un clic ouvre.** Une carte ou un point de l'image ouvre la fiche.
- **Rien ne se perd.** Fermer une fiche commencée demande confirmation. Un refus de Grist s'explique, et le texte reste.
- **Tout s'annule.** Un bouton « Annuler » suit chaque enregistrement. Supprimer demande deux clics.
- **Une personne écrit, une autre signe.** Un texte corrigé perd sa signature.
- **Une colonne ajoutée par le centre** apparaît toute seule en bas de la fiche, sous « Ajouté par le centre ».

![La ligne du temps des règles nouvelles](../../images/base/25-grist-change.webp)

![L'année des séances et des dates limites](../../images/base/26-grist-seances.webp)

## Mettre à jour les écrans, en un clic

![Le bloc « Les écrans de la base »](../../images/base/28-grist-mise-a-jour.webp)

Page « Entretenir la base », « Chercher une mise à jour ». La page dit ce qui change, écran par écran. Cocher, cliquer : c'est fait.

- **Jamais tout seul**, et **jamais les données** : seul le code des écrans change.
- **Un écran modifié par le centre** est signalé. Il n'est remplacé que s'il est coché.
- **Revenir en arrière** : la flèche « Annuler », en haut de Grist.
- **Tenir sa propre copie** : publier le dossier `ecrans/` sur GitHub ou GitLab, puis écrire son adresse dans « D'où viennent les écrans ? ». `python3 build/ecrans.py <dossier du site>` le fabrique.

À savoir : un écran lit toute la base. N'écrire là que l'adresse d'origine, ou celle du centre.

## Une commune appelle

![« arret maladie » : la fiche, les modèles, les fiches officielles](../../images/base/11-grist-appel.webp)

Écrire deux mots, « arrêt maladie », ou le nom de la commune, ou les deux. Rien à valider.

- **La fiche** : ce qui change selon l'agent, puis les étapes, chacune avec son texte de loi.
- **Autour** : les modèles à remplir, les fiches de service-public.gouv.fr, les décisions de justice, les réponses déjà données.
- **Un lien copie son adresse** : une page de Grist n'a pas le droit d'ouvrir un onglet.

Les fiches viennent de `connaissances.json`, publié avec l'outil des mairies : 35 fiches, 798 modèles, 218 pages du centre, 175 fiches officielles. La page lit ce fichier à l'ouverture. La question, elle, ne sort pas du navigateur. Pour l'héberger soi-même : `node build/connaissances.js <dossier>`, puis l'adresse en tête de `assembler.py`.

## Deux communes cherchent le même poste

![Juranville et les quatre communes qui cherchent aussi une secrétaire de mairie](../../images/base/23-grist-offres.webp)

La page « Offres d'emploi » lit les annonces publiques des communes : 2 284 du 5 janvier au 20 novembre 2026, dont 883 hors du Loiret, jusqu'à 20 km.

1. **« Même besoin chez les voisines »** s'ouvre en premier. Choisir un type de poste : un trait relie deux communes à moins de 15 km qui le cherchent toutes les deux à temps non complet.
2. **Cliquer sur une commune**, ou écrire son nom : la liste dit avec qui réunir le besoin, à quelle distance et à quelle date.
3. **« Toutes les offres »** montre le reste : métier, commune, département, encore ouvertes ou non.
4. **Télécharger** la liste affichée, pour Excel.
5. **Garder une copie dans la base** : un bouton en bas de la page remplit la table « Offres ». Il faut le droit de modifier la base.

Les métiers rangés sous « Autres métiers » ne sont jamais rapprochés : ils n'ont rien en commun. Une annonce peut être pourvue depuis : appeler la mairie d'abord.

Le relevé ne se rafraîchit pas tout seul. Pour en publier un nouveau : `python3 build/postes_donnees.py 45 <dossier des relevés>`, puis `python3 build/publier.py`. La page propose alors de remplacer la copie.

## Une question complexe

![Une question complexe : le prompt est prêt](../../images/base/22-grist-complexe.webp)

1. **Écrire la question**, ou partir d'une question en cours. Le sujet se reconnaît tout seul.
2. **Choisir ce qu'il faut** : répondre à une question difficile, sécuriser une décision, chercher ce que disent les juges, mesurer le risque d'un recours.
3. **Copier le prompt**, le coller dans une IA reliée à Légifrance et à JusticeLibre. Sans ces deux sources, le prompt lui demande de s'arrêter.
4. **Faire contrôler l'analyse** par une autre IA, dans une conversation neuve. Un prompt est prévu pour cela.
5. **Relire et décider.** Une personne du centre ouvre les liens. Un dernier prompt écrit la réponse à la mairie.

Le prompt porte la taille de la commune, jamais son nom. Il refuse « M. » ou « Mme » suivi d'un nom.

**Changer un prompt, ou en ajouter un** : page « Messages pour l'IA ». Les mots entre accolades se remplissent tout seuls : {question}, {commune}, {fiche}, {textes}, {decisions}, {date}, {regles}. La ligne « Les règles communes à tous les prompts » sert à tous : elle ne s'écrit qu'une fois. Vider la clé d'une ligne la sépare de la page : ne pas y toucher.

## Suivre les demandes

![Le suivi des demandes : un fil par question, puis trois colonnes](../../images/base/21-grist-suivi.webp)

Chaque question est un fil. Il part le jour où elle arrive et s'arrête le jour de la réponse. Un fil qui dépasse sa date change de couleur, et la page l'écrit.

1. **Lire la phrase du haut** : combien de questions en cours, en retard, à relancer.
2. **Cliquer sur un fil ou une carte** : la fiche s'ouvre, avec le parcours de la question et les réponses déjà données sur le sujet.
3. **Répondre, demander un complément, relancer ou confier.** Chaque geste s'annule d'un clic. Glisser une carte d'une colonne à l'autre marche aussi.
4. **« Copier le point d'équipe »** : la liste du moment, prête à coller dans un courriel.

Si un collègue a changé la question entre-temps, la page le dit et n'écrase rien. Le délai affiché est celui de l'équipe, jamais celui d'une personne. Une nouvelle question se note dans « Répondre aux mairies », qui refuse les noms d'agents et les appels délicats.

## Répondre à une commune

![La règle pour cette commune, dans l'atelier](../../images/base/20-regle.webp)

1. Ouvrir la question, puis « Préparer la réponse ». La page du centre s'ouvre sur cette commune et ce sujet.
2. Régler les questions à gauche, puis « Mettre l'essentiel dans la réponse ». Les textes y sont.
3. Relire, puis « Réponse donnée ». Ou « En attente de la commune » : la question remontera seule dans cinq jours ouvrés, avec le message de relance.

La question ne part nulle part : les deux pages se parlent dans le navigateur. La page du centre est chargée depuis l'adresse écrite en tête de `assembler.py` : y mettre celle du centre.

![Mettre à jour les règles RH](../../images/base/15-grist-ia.webp)

![La carte des services](../../images/base/19-grist-carte.webp)

## Le geste du mois, en cinq temps

1. **« Entretenir la base »** : lire les contrôles, noter les gestes faits.
2. **« Mettre à jour les règles RH »** : copier « Ce qui change dans les règles », la coller dans l'IA.
3. **Coller sa réponse.** La page range les lignes et refuse celles qui n'ont pas de source officielle.
4. **Relire et signer.** Le texte officiel s'ouvre d'abord, la signature vient après. Si une ligne en remplace une autre, l'ancienne sort en même temps. Deux personnes valent mieux qu'une.
5. **« Envoyer aux mairies »** : le classeur se télécharge, la page du centre le lit, contrôle et fabrique l'outil des mairies.

![L'entretien et les contrôles](../../images/base/12-grist-entretenir.webp)

## Les liens entre les tables

| Dans | Colonne | Mène à |
|---|---|---|
| Questions des communes | Commune, Situation, Confiée à | la commune, la fiche, la fonction |
| Fiches, règles, décisions | Relu par, Écrite par | la fonction qui a signé |
| Règles, décisions | Situation concernée, Situations | la fiche |
| Règles, décisions | Remplace | l'ancienne ligne |
| Équipe | Service | le service du centre |
| Services | Convention des communes | la case cochée par commune, et leur nombre |
| Offres d'emploi | Fiche de la commune | la commune, trouvée par le code Insee |
| Gestes d'entretien | Fonction, Suppléant | la fonction |

- **Renommer ne casse rien** : le lien suit la ligne, pas son nom.
- **Ne pas supprimer une fonction** : cocher « Ne sert plus ». La supprimer effacerait ses signatures.
- **Un lien perdu se voit** : la page « Entretenir la base » le signale tout de suite.
- **Vérifier une copie entière** : `python3 build/verifier_base.py base.grist`. Fichier, liens, menu, écrans, droits, textes, contrôles. Il ne modifie rien.

## Les droits

Trois profils suffisent : la personne qui tient la base (propriétaire), les conseillers (éditeurs), les autres (lecteurs). Vingt et un verrous sont déjà posés :

- seule la personne qui tient la base change sa structure et ses réglages ;
- les titres et les codes qui relient la base à l'outil des mairies ne se modifient pas ;
- une règle, une décision, un envoi ne s'effacent pas : on les retire, et cela se voit.

## Avant un usage réel

1. Installer la base dans l'instance du centre : [la page des quatre gestes](https://sandrineanne.github.io/rh-en-commune/base/). Le fichier vient de `build/preparer_modele.py`, qui retire l'historique et contrôle les liens.
2. Autoriser les pages à lire et écrire (« Accès complet au document »). La carte des services lit seulement.
3. Page « Entretenir la base » : « Effacer tous les exemples d'un coup ».
4. Page « Réglages et équipe » : les fonctions, les lignes directes, qui entretient quoi.
5. Essayer avec un compte de chaque profil.
6. Garder une copie chaque mois, et en rouvrir une par trimestre pour vérifier qu'elle marche.

Ne jamais y écrire le nom d'un agent ni une information médicale. « Un agent va mal » et « un agent est menacé » ne se notent pas : la page d'accueil le refuse et donne les numéros à appeler.

## Pour la personne qui la reprend

```
charte.css                       les couleurs, une seule fois pour toutes les pages
menu.json                        le menu : les pages, leur ordre, l'écran de chacune
ecran.js, ecran.css, ecrans/     dix écrans de table : un seul moteur, un court réglage par page
atelier.js, atelier.css          « Répondre aux mairies », « Questions complexes », « Envoyer aux mairies », « Entretenir la base »
suivi.js, communes.js, offres.js, veille.js    les quatre autres pages
maj.js                           la mise à jour en un clic
nouveautes.json                  ce que change chaque version, lu par la page « Entretenir la base »
assembler.py                     fabrique les dix-huit pages, un fichier chacune (64 Ko au plus)
poser_ecrans.py                  les pose dans une copie, sur cette machine, pour les essayer
schema.json, verrous.json        les tables et leurs formules, les règles d'accès
tests/                           les essais
```

**Ajouter un écran** : un fichier dans `ecrans/` (une centaine de lignes au plus), une ligne dans `menu.json`, puis `python3 grist/assembler.py`.

```
python3 grist/assembler.py                 refait toutes les pages
python3 grist/tests/test_ecrans.py         581 contrôles sur les dix écrans (ajouter « firefox » pour Firefox)
python3 grist/tests/test_charte.py         147 : la même charte partout, en clair et en sombre
python3 grist/tests/test_entretenir.py     34 : la mise à jour en un clic, les exemples
python3 grist/tests/test_atelier.py        139
python3 grist/tests/test_suivi.py          127
python3 grist/tests/test_complexe.py       120
python3 grist/tests/test_veille.py         115
python3 grist/tests/test_offres.py         142
python3 grist/tests/test_communes.py       49
python3 grist/tests/test_chaine.py         13 : la mise à jour entière, de la réponse de l'IA à l'outil d'une mairie
node grist/tests/test_fiches.js            479
```

Deux essais se font dans un vrai Grist, sur une copie, jamais sur la base en service : `essai_vrai_grist.py` (18 essais de casse) et `essai_ecrans_reel.py` (18 essais des écrans).
