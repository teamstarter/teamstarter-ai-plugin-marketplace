# Tests d'un skill : cas, exécutions, notation, itérations

Lu à l'étape 5 de `ts-general-creer-skill` (« Tester », point 2), avant de lancer la boucle de
tests de `skill-creator`, et à chaque nouvelle itération. Ce qui suit complète cette boucle ;
les règles de la conversation de `SKILL.md` (règles 6, 7 et 8) s'appliquent.

**Les cas de test.** Deux ou trois demandes réalistes, telles que l'utilisateur les taperait,
tirées des exemples de l'étape 1 et des cas limites et validations humaines du prompt, écrites
au format de `skill-creator` (dossier `evals/` du skill). Les données restent fictives,
réalistes et anonymisées, sauf un vrai cas que l'utilisateur donne. Ce que le skill lirait dans
un outil (CRM, Drive, boîte mail) se met dans les fichiers d'entrée du cas (`files/`) : des
données fictives, ou, pour un vrai cas, l'extrait que Claude a lu. Les faire valider en une
question, qui les porte (règles 7 et 8) : « Je teste <nom> sur ces <n> cas, avec et sans lui
(quelques minutes) : 1. … · 2. … · 3. … » → « Oui, ces cas me vont » / « Ajouter un vrai cas,
je te le donne » / « Changer un cas ». C'est la question de `skill-creator` sur ses cas de test,
et l'exemple réel que le prompt veut quand l'utilisateur en a un ; elle valide les cas, pas le
lancement des tests. Un vrai cas s'ajoute aux autres ; ses données restent dans `evals/`, qui
ne se dépose pas (étape 7).

**Les exécutions.** Lancées sans demander (règle 6) : pour chaque cas, un sous-agent avec le
skill et un sans, tous dans le même tour, comme le dit `skill-creator`. À sa consigne
d'exécution, ajouter ces lignes, parce que le sous-agent n'a personne à qui parler et ne doit
rien écrire ailleurs :

```
- Personne ne répond pendant ce test. À chaque question ou validation que la tâche ferait
  poser, écris la question dans questions.md, dans le dossier des sorties, retiens la réponse
  la plus raisonnable et continue.
- N'utilise ni la mémoire de l'utilisateur, ni ses notes, ni ses conversations passées, ni une
  version installée du skill testé : seulement cette tâche, les fichiers donnés et, s'il t'est
  donné, le skill du chemin indiqué (les autres skills installés restent utilisables).
- Ce que la tâche lirait dans un outil est dans les fichiers donnés : n'appelle aucun
  connecteur.
- N'écris rien hors du dossier des sorties. Ce que la tâche écrirait dans un outil (mail, CRM,
  document partagé, Teamstarter), écris-le dans les sorties. Ne déclare pas l'exécution et
  n'enregistre pas le skill, même si le skill le demande.
- Avec le skill : note dans notes.md, dans le dossier des sorties, chaque passage du skill que
  tu as trouvé ambigu, contradictoire ou incomplet, et ce que tu as fait.
```

- **Ce sont des tests** : aucune de ces exécutions ne se déclare à Teamstarter, même sur un vrai
  cas, et aucune version ne se dépose pendant la boucle.
- **Le témoin « sans le skill » n'est pas neutre** quand l'outil IA donne la mémoire de
  l'utilisateur à ses sous-agents malgré la consigne : une exécution sans skill qui y a trouvé
  les règles de la tâche (sa transcription le montre) se signale dans les notes du benchmark,
  et l'écart entre « avec » et « sans » est alors sous-estimé.
- **Les tests durent plusieurs minutes** (de 2 à 12 minutes par exécution, de 100 000 à 230 000
  tokens chacune). Pendant qu'ils tournent, dire en deux phrases au plus, sans jargon et par
  l'outil de message (règle 8), ce qui est vérifié et ce que la page des tests montrera, sans
  détailler les vérifications : elles se lisent sur la page.
- **Sans sous-agents** (outil IA qui n'en a pas) : suivre la section de `skill-creator` pour
  claude.ai. Claude exécute chaque cas lui-même, l'un après l'autre, sous la même consigne
  (personne ne répond, aucun connecteur, rien d'écrit hors des sorties, rien de déclaré ni de
  déposé), sans témoin, sans benchmark ni page ; la question de l'étape 6 donne les résultats
  avec le skill seulement.
- **L'utilisateur dit qu'il ne veut pas de tests** : ne pas les lancer, comme `skill-creator` le
  permet.

**Notation, benchmark, page.** Noter chaque exécution, agréger, faire la passe d'analyse et
produire la page de revue comme le dit `skill-creator` ; la page en fichier HTML autonome
(son option `--static`) quand l'outil IA n'a pas de navigateur (Cowork). Le correcteur écrit sa
notation à côté des sorties de chaque exécution, comme `skill-creator` le prévoit. Puis aller à
l'étape 6 **sans corriger le skill** : `skill-creator` veut que l'utilisateur voie les
résultats avant toute correction.

**Les points relevés par les tests** se comptent sur les exécutions avec le skill seulement :
une vérification échouée, un passage noté dans `notes.md`, une question de `questions.md` que
le skill ne prévoit pas de poser. Ils se corrigent après la revue, avec les remarques de
l'utilisateur.

**Nouvelle itération.** Après la réponse à la question de l'étape 6 (un changement, ou
« Corrige-les ») : corriger le skill, puis relancer tous les cas, témoin compris, dans
l'itération suivante (`iteration-<N+1>/`), comme le dit `skill-creator`. Un changement qui ne
touche que le nom ou la description du skill ne relance pas les tests : la page de la dernière
itération se renvoie telle quelle, et un nouveau nom renomme le dossier du skill, son schéma et
son dossier de travail. Une **modification d'un skill déjà enregistré** suit la même boucle :
avant de modifier, copier le dossier du skill dans `<nom-du-skill>-workspace/skill-snapshot/`,
qui sert de témoin (le « old_skill » de `skill-creator`) ; les cas sont ceux de `evals/` quand
le dossier les a encore, sinon de nouveaux cas, validés comme plus haut.
