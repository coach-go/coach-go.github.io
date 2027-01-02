# Coach : tout ce qu'il faut savoir avant de toucher à l'appli

Appli de séances (à la maison au poids du corps, et en salle), pour une seule personne, sur iPhone (393 × 852, installée depuis Safari sur l'écran d'accueil). En ligne : https://coach-go.github.io. Ce dépôt est public : n'y mettre ni prénom, ni e-mail, ni séances, ni mot de passe, ni dans les fichiers, ni dans les messages de commit.

## Fichiers
- `index.html` : toute l'appli (styles, lettres géantes, polices et code dans un seul fichier). C'est la source, on la modifie directement. Les lignes `@font-face` et `const GL=` (dessin des lettres) sont énormes : ne pas les afficher en entier. Chercher avec `grep -n … | cut -c1-200`.
- `sw.js` : fait marcher l'appli sans réseau. Il prend toujours la dernière version en ligne d'abord. Changer `coach-1` seulement si la liste des fichiers gardés change.
- `manifest.webmanifest`, `icone-*.png`, `ouverture-1179.png` : installation et image d'ouverture. Logo en grand : `outils/logo-1024.png`.
- `outils/test.py` : joue une vraie séance sur deux tailles de téléphone. À lancer avant chaque mise en ligne (`pip install playwright` puis `playwright install chromium` si besoin), puis REGARDER les captures dans `/tmp/coach-essai`.

## Le code en bref
- `S` = état de l'écran et séance en cours. `draw()` redessine tout, chaque écran est une fonction : `home`, `setView` (série), `restView` (repos), `endView` (fin), `savedView`, `weekView`, `statsView`, `calView` (régularité), `santeView` (onglet Santé), `protView` (Manger), `poidsView`, `peserView`, `alimView` (mes aliments).
- `record()` / `recordView` : l’écran RECORD juste après la série, quand on bat tout ce qui est noté (une fois par exercice et par séance).
- Santé : `dormirView`, `corpsView` (douleurs des 30 derniers jours). Progrès : `objectifView`, `musclesView`, `moisView`, `bloqueView` (3 séances sans avancer ; « Semaine plus légère » est notée « Semaine légère » et ne compte pas dans les objectifs).
- Les boutons portent `data-act="action:valeur"`, tout passe par un seul écouteur de clic.
- `PROGRAM` : les 6 séances (lundi à samedi). `ex(nom, séries, reps, repos en secondes, conseil)`. Séries : 4 au plus. `max` et `30-60 s` sont acceptés pour les reps.
- `PAS` : échauffement et étirements guidés (écrans `chaud` et `froid`, `guideView`). Les textes de la liste d’accueil sont `CHAUD` et `FROID` : garder les deux d’accord.
- `FICHES` : « Comment faire » (3 étapes et l’erreur à éviter) pour chaque exercice et mouvement. Un nouvel exercice doit avoir sa fiche.
- `VIDEO` : la page MuscleWiki de chaque mouvement (bouton « Voir la vidéo » de « Comment faire »). Seulement un lien, rien n’est copié. N’ajouter une page qu’après avoir regardé qu’elle montre le même mouvement (leurs titres se trompent parfois). Pas de page juste : pas de bouton.
- Bibliothèque : `NEUFS` et `MAISON_PLUS` (maison), `SALLE_EXOS` (salle), `DEJA` (muscle de ceux du programme de départ), `BIB` et `CAT` en sont tirés. Ne jamais renommer un exercice sans convertir le journal.
- Changer une séance : écrans `modif`, `exo`, `bib`, `muscle`, `conf`. `PROGRAM` = `ORIG` + les changements de `P`, remis à jour par `applique()`. Un changement arrive le lundi suivant ; un lundi avant la séance, tout de suite ; « Ça fait mal », tout de suite.
- `PLUS` : la variante juste au-dessus de chaque exercice. `plusDur()` la propose (fin de séance, Progrès) quand toutes les séries sont au max ; `battu()` compare la séance à la précédente (rien si douleur).
- « Pressé ? » (accueil, écrans `temps` et `court`) : la séance du jour en plus court. `courte()` garde les premiers exercices à 3 séries (2 s’il n’en reste pas deux), l’échauffement et les étirements restent. Les durées (`duree()`, `minutes()`) sont des estimations. Le programme ne change pas.
- `goals()` : objectif = la dernière fois, plus une répétition sur la série la plus faible (5 s pour le gainage). C'est le cœur de l'appli.
- `streaks()` : jours d'affilée, le dimanche ne casse pas la série.
- `geant('MOT')` dessine un mot étiré qui remplit sa place. Un caractère absent de `GL` n'est pas dessiné : l'ajouter depuis la police Anton.

## Version ordinateur
- Classe `pc` sur `<html>` (écran large avec souris, constante `PC`) : en-tête avec le menu, et en double page sur l’accueil, la série, le repos, l’échauffement et les étirements (`bureau()`, `page_()`). Les autres écrans restent au milieu. Le téléphone ne change pas.
- L’ordinateur a ses propres données, sauf avec la synchro ci-dessous. À la main : « Garder une copie » (téléchargée sur ordinateur) puis « Remettre une copie ».

## Maison et salle
- Après le GO, l'écran `porteView` (pilule Maison / Salle, on la touche ou on la glisse), sauf si une séance est en cours. La même pastille (`pastille()`) est en bas de Semaine. Choix gardé dans `coach-lieu`.
- `MAISON` : les 6 séances par jour. `SALLE` : 4 séances (`Haut A`, `Jambes A`, `Haut B`, `Jambes B`) faites dans l'ordre (`suivante()`). `PROGRAM` = celles du côté choisi ; `ORIG` = toutes.
- En salle, journal : « Salle Haut A » comme nom de séance, et une 12e colonne avec les kilos par série (`40/40/42.5`). `poids()` : répétitions d'abord, puis un cran de kilos ; machine qui aide : moins d'aide.
- `SALLE_EXOS` : les exercices de salle avec leur fiche. `SOUS` : les parties de chaque muscle (chacune doit avoir au moins un exercice de chaque côté, sauf Cardio). Pas de développé couché ni aucun développé pour les pecs (choix de la personne).
- « Machine prise ? » (`planView`, `prends()`) : remplace pour aujourd'hui, ou pour de bon (règle du lundi).

## Données : ne jamais les perdre
Tout est sur le téléphone, dans localStorage :
- `coach-journal` : une ligne par exercice `[date JJ/MM/AAAA, "Lundi PUSH force", exercice, série 1 à 4, total, ressenti, sommeil, notes]`
- `coach-programme` : les séances modifiées `{actif, attente, le, min}` (exercices en `[nom, séries, reps]`). Part avec « Garder une copie » (ligne `#programme`).
- `coach-v1` : la séance en cours. `coach-prot` : les protéines du jour.
- `coach-poids` : `[["AAAA-MM-JJ", kilos]]`. `coach-aliments` : `[[nom, grammes de protéines]]`. Les deux partent avec « Garder une copie » (lignes `#poids`, `#aliments`).
- `coach-sommeil` `[["AAAA-MM-JJ", heures]]`, `coach-objectif` `[[exercice, cible, départ, date]]`, `coach-corps` `{zone: date « ça va mieux »}` : copiés aussi. `coach-leger` `{exercice: fin}` : temporaire.
Ne pas renommer ces clés ni changer ce format sans convertir l'ancien. Renommer un exercice coupe son historique : convertir aussi les anciennes lignes. « Garder une copie » et « Remettre une copie » (page Régularité) doivent toujours marcher. L'adresse du site ne doit pas changer, les données y sont liées.

## Notifications (sans Firebase ni compte)
- Réglage : écran `notifView` (lien en bas de Semaine). L’abonnement et les clés VAPID sont créés sur le téléphone, gardés dans `coach-notif` (jamais dans « Garder une copie »). « Copier mon code » donne le texte à coller dans le secret GitHub `COACH_NOTIF`.
- Ce code est secret : jamais dans le dépôt, jamais dans une conversation, jamais affiché ni écrit dans un journal (le dépôt et ses journaux sont publics).
- `.github/workflows/notif.yml` + `outils/robot/notif.mjs` : envoie à l’heure de Paris, une seule fois par jour (marque gardée dans le cache GitHub). Sans secret, rien.
- `outils/reveil.gs` : le script Google Apps Script qui lance le robot toutes les 10 minutes sauf la nuit. Le jeton est dans ses propriétés (`JETON`).
- `sw.js` affiche toujours une notification (obligatoire sur iPhone) ; le texte vient d’IndexedDB `coach-notif` (noms des séances et dernier jour fait).

## Synchro entre appareils
- Écran `synchroView` (lien sur la page Régularité). `outils/synchro.gs` : script Google déployé par la personne, qui range `coach-synchro.json` dans son Drive (14 copies de secours). Réglage gardé dans `coach-synchro` (adresse, clé, dernier état commun), jamais dans « Garder une copie ».
- `aplat()` / `fusion()` / `depose()` : mélange à trois (dernier état commun, ici, ailleurs). Le journal ne perd jamais une ligne. Une nouvelle donnée à garder s’ajoute dans `aplat()` et `depose()`.
- L’adresse du script et le code sont secrets : jamais dans le dépôt ni dans une conversation.

## Style
En grand, les séances ont des mots de 4 lettres (PUSH, PULL, LEGS, HAUT) : `titre()` affiche LEGS pour « Jambes ». Les noms de muscles gardent tous la même lettre, calés à gauche (`geant(mot, plusLong(liste))`).
Un écran, un seul truc énorme. Mots et chiffres géants en Anton étirés, le reste en Instrument Sans. Angles droits (seules exceptions : le bouton vert « Nouveautés prêtes » et la pilule Maison / Salle, arrondis), aplats, pas d'ombre, pas de dégradé, pas d'emoji, pas de petites flèches décoratives.
- Push `#9e1649`, Jambes `#6b0e31`, Pull `#4e0a24`, Repos et ouverture `#310617`, textes et boutons crème `#f6f3ea`.
- Deux écrans s'inversent exprès, fond crème et chiffres pourpres : le chrono de repos au fil du temps, et STOP (« J'ai mal »).
- Gros boutons (76 px de haut), lisibles au sol pendant l'effort. Textes courts, au tutoiement, sans jargon.
- Avant un gros changement de style, montrer des visuels et attendre le choix. Une petite retouche se fait directement.

## Mettre en ligne
1. `git pull`, puis modifier.
2. `python3 outils/test.py`, regarder les captures sur les deux tailles.
3. Commit avec une adresse anonyme (`noreply@anthropic.com`), message court en français, `git push origin main`. GitHub Pages met environ une minute.
4. Vérifier que le nouveau code est bien servi sur https://coach-go.github.io, pas seulement que l'envoi est passé.
5. Rappeler de fermer puis rouvrir l'appli.
À chaque mise en ligne d’un changement de l’appli, augmenter le numéro de `<meta name="version">` dans `index.html` (1, 2, 3…), sinon le bouton vert « Nouveautés prêtes » ne s’affiche jamais. Ce bouton ne doit jamais apparaître pendant une séance : un nouvel écran hors séance s’ajoute à la liste de `occupe`.
Jamais Netlify. Aucun service payant.
