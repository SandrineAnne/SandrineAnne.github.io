# Le robot de nuit

**Le centre signe dans Grist le soir. Au matin, l'outil des communes est à jour.** Personne ne touche à un fichier.

[➜ L'outil tenu à jour par le robot](https://sandrineanne.github.io/rh-en-commune/a-jour/) · [➜ Son journal](https://sandrineanne.github.io/rh-en-commune/a-jour/journal.html)

## Ce qu'il fait, chaque nuit

1. **Il lit la base Grist.** Douze tables, dont les fiches, les règles, les décisions, les séances et les tarifs. Jamais les questions des communes.
2. **Il garde seulement ce qui est signé.** Une ligne sans signature attend.
3. **Il refait l'outil des communes**, avec les mêmes pages que le centre utilise à la main.
4. **Il passe huit contrôles**, puis ouvre l'outil sans internet et pose une question.
5. **Tout est vert ?** Il publie et l'écrit dans le journal. **Un contrôle refuse ?** L'ancienne version reste, et GitHub envoie un courriel.

Il regarde aussi si le ministère a publié un nouveau relevé d'offres d'emploi. Si oui, il refait la carte.

## L'essayer tout de suite

1. Dans le dépôt, ouvrir l'onglet **Actions**.
2. À gauche, choisir **RH en commune, mise à jour de nuit**.
3. À droite, **Run workflow**, puis le bouton vert.
4. Trois minutes plus tard, une coche verte. Le journal dit ce qui a changé.

## Pour un centre de gestion

| À préparer | Où |
|---|---|
| La base, dans son propre Grist | [les quatre gestes](https://sandrineanne.github.io/rh-en-commune/base/) |
| L'identifiant de la base | dans son adresse, ligne `GRIST_BASE` |
| L'adresse du Grist | ligne `GRIST_SERVEUR` |
| Une clé d'accès, en lecture seule | un secret du dépôt nommé `GRIST_CLE`, **jamais dans un fichier** |
| L'adresse publique de l'outil | ligne `ADRESSE` |

La clé donne accès à la base : la prendre sur un compte qui peut seulement lire. Le service informatique et la personne chargée de la protection des données donnent leur accord avant.

## Dans un GitLab interne

Même robot, autre bouton : copier `gitlab/gitlab-ci.yml` à la racine du projet, sous le nom `.gitlab-ci.yml`, puis suivre les lignes du haut du fichier. **Pas encore essayé sur un GitLab** : le service informatique le valide d'abord.

Les écrans de la base se publient de la même façon : `python3 build/ecrans.py <dossier du site>`, depuis [le code](../source/). Écrire ensuite l'adresse du dossier `ecrans/` dans la page « Entretenir la base ».

## Ce qu'il ne fait pas

- **Il ne signe pas.** Une personne lit le texte officiel et signe, toujours.
- **Il n'appelle aucune IA.**
- **Il ne change pas d'année tout seul** pour les offres d'emploi : en janvier, repartir du nouveau fichier.
- **GitHub arrête les tâches de nuit** d'un dépôt public resté soixante jours sans activité. Un clic les relance.

## Les fichiers

```
robot.py               lit la base, fabrique, contrôle, publie
offres.py              regarde si un nouveau relevé d'offres est paru
lecture_offres.py      range les offres par commune et par type de poste
communes-offres.json   les communes du Loiret et des sept départements voisins
envoyer-widget.html    la page « Envoyer aux mairies » de la base
grist-en-memoire.js    la base lue, rendue à cette page
tache-github.yml       la tâche de nuit ; sa copie active est dans .github/workflows
gitlab/gitlab-ci.yml   la même tâche, pour un GitLab
```
