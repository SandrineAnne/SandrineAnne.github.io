# Des outils gratuits pour les communes

[![Une journée à la mairie, en plus tranquille. Une rue dessinée : sept vraies mairies du Loiret, un grand soleil.](images/partage.png)](https://sandrineanne.github.io/)

### [➜ Ouvrir la page des outils](https://sandrineanne.github.io/)

**Une seule adresse pour tous les outils.** Un clic les ouvre dans le navigateur.

Les mêmes outils, en images et avec leur code : **[le profil GitHub](https://github.com/SandrineAnne)**.

| Dans la journée | L'outil | Ouvrir |
|---|---|---|
| **8 h 30.** Le toit de l'école fuit | Achat juste | [Ouvrir](https://sandrineanne.github.io/achat-juste-et-dans-les-regles/) · [Voir le film](https://sandrineanne.github.io/achat-juste-et-dans-les-regles/decouvrir.html#film) |
| **10 h 15.** Une question tombe au guichet | L'assistant des secrétaires de mairie | [Ouvrir](https://sandrineanne.github.io/Assistant-des-secretaires-de-mairies/) · [Voir le film](https://sandrineanne.github.io/Assistant-des-secretaires-de-mairies/video/installer-l-assistant.mp4) |
| **11 h 30.** Trois versions du planning | Une base Grist, avec l'IA | [Découvrir la méthode](https://github.com/SandrineAnne/Construire-base-Grist-avec-un-LLM) · [Voir le film](https://sandrineanne.github.io/films/grist.html) · [Essayer une base](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/) |
| **14 h.** On en est où du budget ? | Cycle budgétaire | [Ouvrir](https://sandrineanne.github.io/cycle-budgetaire/) · [Voir le film](https://sandrineanne.github.io/films/budget.html) |
| **16 h.** Le budget de l'État arrive | Du PLF 2027 au BP 2027 | [Ouvrir](https://sandrineanne.github.io/Du-PLF-2027-au-BP-2027/) |
| **18 h.** Réunion du centre d'action sociale | L'analyse des besoins sociaux | [Ouvrir](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/) · [Voir le film](https://sandrineanne.github.io/films/besoins.html) |
| **20 h.** Réunion des maires | La Boussole de territoire | [Ouvrir](https://sandrineanne.github.io/boussole-de-territoire/) (deux territoires inventés à parcourir) |
| **22 h.** Une famille hésite à venir | Vivre dans un territoire | [Ouvrir](https://sandrineanne.github.io/vivre-dans-les-loges/) (la communauté de communes des Loges, démonstration non officielle) |

## Des premières versions

Ces outils sont construits avec l'IA et l'expérience d'une fonctionnaire, plus de 24 ans en collectivité. **Ils ne remplacent ni un expert, ni un juriste.** À tester, à critiquer, à améliorer : [signaler quelque chose](https://github.com/SandrineAnne/sandrineanne.github.io/issues).

## Ajouter un outil à la page

1. Ajouter ses quelques lignes dans [`outils/outils.json`](outils/outils.json) : l'heure, le moment vécu, ce que l'on ressent, l'adresse.
2. Déposer une image de son écran, 1200 × 750, dans [`images/`](images).
3. S'il y a un film : le déposer dans [`films/`](films) avec une image d'affiche, et écrire son texte dans [`outils/films.json`](outils/films.json).
4. Lancer `python3 outils/construire.py` : la page `index.html` est refaite.

L'ouverture se joue toute seule : la journée passe au-dessus des mairies. On peut aussi **faire glisser le soleil**, au doigt, à la souris ou avec les flèches du clavier. Le ciel, la pluie, les fenêtres et l'horloge de l'hôtel de ville suivent l'heure ([`outils/journee.js`](outils/journee.js)). Les heures et les phrases viennent de `outils.json` : rien à changer ailleurs. Si les animations sont réduites sur l'ordinateur, rien ne bouge seul.

La page ne contient ni cookie, ni mesure d'audience, ni appel vers un autre site.

## Licences

Code, textes et dessins : [EUPL 1.2](LICENSE), sauf la rue des mairies ([`outils/mairies.py`](outils/mairies.py)), redessinée d'après des photos sous licence CC BY-SA : [quelles mairies, quels auteurs](images/MAIRIES.md). Polices Figtree et Young Serif : SIL Open Font License, dans [`polices/`](polices). Photos visibles dans les écrans : mairies, [auteurs et licences](https://github.com/SandrineAnne/Assistant-des-secretaires-de-mairies/blob/main/images/mairies/CREDITS.md) ; bateaux de Loire à Jargeau, Roulex_45, CC BY-SA 3.0.
