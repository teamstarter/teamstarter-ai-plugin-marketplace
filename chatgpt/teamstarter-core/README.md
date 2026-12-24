# Teamstarter

Créez et suivez vos projets Teamstarter depuis votre conversation avec Claude. Le plugin
s'adresse à tout collaborateur d'une organisation qui utilise
[Teamstarter](https://teamstarter.co), la plateforme d'innovation collaborative : projets,
objectifs, idées, ateliers.

Teamstarter reste la source de vérité. Statuts, réponses et fiches sont écrits dans
Teamstarter, jamais seulement dans la conversation : un brouillon commencé dans l'app se reprend
avec Claude, et inversement.

La cartographie des rôles, processus et tâches de votre organisation (RPT) n'est plus dans ce
plugin depuis la version 0.11.0 : elle est dans `teamstarter-cartography-standalone` (référentiel
tenu en fichiers) ou dans `teamstarter-cartography-saas` (la Cartographie dans Teamstarter, par
le connecteur). Installez celui que votre organisation utilise.

## Ce que fait le plugin

| Skill | Pour | Exemples de demandes |
|---|---|---|
| `ts-general-creer-projet` | Créer un projet de n'importe quel type (événement, automatisation avec l'IA, autre) jusqu'à sa proposition, ou reprendre un brouillon là où il s'est arrêté | « J'ai une idée de projet », « Reprends mon brouillon », « Soumets mon projet » |
| `ts-general-lister-projets` | Voir ses projets regroupés par statut, avec l'étape suivante de chacun | « Où en sont mes projets ? », « Mes brouillons » |
| `ts-general-creer-skill` | Créer un skill (un agent IA) avec Teamstarter, ou mettre à jour un skill qui existe (le sien directement, celui d'un collègue par une note de modification pour son propriétaire) : comprendre la tâche, la structurer (les réponses sont écrites à partir de ce que vous avez dit, sans validation une à une ; une question seulement quand une information manque), fiche et audit, validation, construction selon le prompt de Teamstarter et tests par sous-agents avec et sans le skill, comme `skill-creator`, validation du skill sur son schéma SVG et la page des tests, première exécution | « Je veux créer un skill », « Crée le skill de mon projet », « Reprends mon skill », « Mets à jour le skill X », « Où en est mon skill ? », « Mon skill est bloqué » |
| `ts-general-deposer-skill` | Enregistrer dans Teamstarter chaque version d'un skill, en fichier `.skill` | se déclenche seul, à chaque écriture ou modification du `SKILL.md` d'un tel skill |
| `ts-general-declarer-execution-skill` | Déclarer à Teamstarter chaque utilisation d'un skill rattaché à un projet | se déclenche seul, à la fin de l'exécution d'un tel skill |
| `ts-general-declarer-blocage` | Remonter les blocages d'un projet en réalisation : proposé dès qu'un problème bloque (par exemple l'échec d'un skill de projet), validé, déclaré ; lister, commenter, résoudre | « Je suis bloqué sur mon projet », « Le blocage est levé » ; proposé seul quand un skill de projet échoue |
| `ts-general-lister-idees-automatisation` | Voir les idées d'automatisation de la boîte à idées : à prendre, déjà lancées ; créer le skill de l'une d'elles | « Quelles idées d'automatisation ont été proposées ? », « Trouve-moi une idée de skill » |
| `ts-general-deslop-writing` | Deslop : retirer d'un texte, en français ou en anglais, les marques de texte généré par IA, en gardant la voix de son auteur ; ou les lister sans réécrire | « Enlève le slop de ce texte », « Ça fait IA ? » |
| `ts-general-deslop-ui` | Deslop : retirer d'une page, d'un écran ou d'un artefact HTML les marques d'interface générée ; le design system de l'organisation l'emporte | « Cette page fait template », « Deslop cet artefact » |
| `ts-general-deslop-slides` | Deslop : retirer d'un deck les marques de deck généré (titres-sujets, mêmes puces partout, trios d'icônes, chiffres inventés) | « Ce deck fait IA », « Relis ma présentation » |
| `ts-general-challenge-process-breakdown` | Processus : dire si ce que vous décrivez est une tâche, un processus ou un rôle, puis le découper à une échelle qu'on peut suivre, déléguer ou confier à une IA ; challenger un découpage qui existe | « Découpe ce processus en tâches », « Est-ce une tâche ou un processus ? » |
| `ts-general-generate-process-dashboard` | Processus : construire et tenir à jour la page de suivi d'un déroulement d'un processus (l'étape en cours, ce qui est attendu, les preuves, les blocages, les questions ouvertes) | « Suis ce processus », « Où en est la clôture de novembre ? », « Mets à jour le suivi » |

**Créer un projet** suit le parcours de l'app : choix du type et de l'objectif, recherche des
projets et idées proches, création du brouillon, questions de structuration, fiche du projet
(générée par Teamstarter ou rédigée dans la conversation), audit du cadre quand l'organisation
l'a activé, puis proposition du projet. Vous pouvez vous arrêter à chaque étape et reprendre plus
tard.

**Créer un skill** se fait en conversation, en parlant toujours de votre skill : Claude regarde
si une idée ou un skill proche existe déjà (skills installés, Teamstarter, cartographie), présente les étapes, comprend la tâche (étapes,
sources de données, découpage en plusieurs skills), crée le skill dans Teamstarter, écrit les
réponses aux questions de structuration à partir de ce que vous avez dit, sans vous les faire
valider une à une, et ne vous demande que ce qui lui manque, fait la fiche et l'audit, l'envoie
en validation ou le publie quand votre organisation ne modère pas, construit le skill en
suivant le prompt de création de Teamstarter (y compris les questions qu'il fait poser), le
teste comme le skill `skill-creator` d'Anthropic (quelques cas, exécutés par des sous-agents
avec et sans le skill, notés, sur une page de revue), vous le fait valider sur un schéma SVG
(entrées, étapes, sorties) et cette page, puis,
après votre « Oui », l'enregistre dans Teamstarter et propose une première exécution sur un cas
réel. Il ne vous demande jamais
de confirmer votre identité, et applique vos corrections sans compte rendu. Chaque utilisation du skill est ensuite déclarée à Teamstarter ; les
statistiques sont dans la carte « Utilisation du skill » de sa page. Quand un de vos skills validés
fait déjà la tâche, Claude dit l'étape qui reste et la fait quand il le peut : le lancer sur un cas
réel, préparer le message pour votre ambassadeur, le déclarer mis en place après votre accord.

**Mettre à jour un skill** suit une seule règle, que vous le demandiez directement (« mets à jour
le skill X ») ou que l'IA trouve un skill proche au début d'une création. Le propriétaire est
celui de la Cartographie ; si elle n'en nomme aucun, ce sont les porteurs du skill dans
Teamstarter. Vous choisissez entre partir d'un cas concret (vous lancez le skill, vous corrigez le
résultat) et dire les modifications. Si le skill est à vous, l'IA le modifie, le teste, vous le
fait valider et enregistre la version. S'il est à un collègue, elle écrit une note de modification
en `.md` (ce qui ne va pas, le cas, les modifications passage par passage) et propose de la lui
envoyer par vos canaux (Slack, mail, Teams) : le skill n'est pas touché et rien ne part sans votre
accord.

**Remonter les blocages** : sur un projet en réalisation ou mis en place, de n'importe quel type,
dès qu'un problème que vous ne pouvez pas lever seul empêche d'avancer, Claude propose de le
déclarer comme blocage du projet ; il le fait de lui-même quand l'exécution d'un skill de projet
échoue sur un tel problème. Il vérifie que le même blocage n'est pas déjà ouvert, rédige le
titre, la catégorie et la description, et ne déclare qu'après votre validation. Le blocage est
visible par les porteurs et les admins, et devient une tâche des admins ; personne n'est prévenu
au moment de la déclaration.

**Lister les idées d'automatisation** montre celles de la boîte à idées et des ateliers, à prendre
ou déjà lancées, et propose de créer le skill de l'une d'elles.

**Lister ses projets** les regroupe comme la page « Mes projets » de l'app, et propose de
reprendre un brouillon.

**Les skills deslop** retirent d'un texte, d'une page ou d'un deck les marques de contenu généré
par une IA : tirets cadratins, libellés en gras, « un véritable levier », dégradés violets, emoji
en icônes, titre et puces sur chaque slide, chiffres et témoignages inventés. Ils corrigent en
gardant la voix de l'auteur et la typographie française, ou listent les marques sans réécrire. Le
guide de rédaction et le design system de l'organisation l'emportent sur eux.

**Les skills de processus** servent à découper un travail, puis à suivre son déroulement.
`ts-general-challenge-process-breakdown` dit si ce que vous décrivez est une tâche, un processus
ou un rôle, vous questionne sur la dernière fois réelle et donne un découpage contrôlé par un
script. `ts-general-generate-process-dashboard` en fait la page de suivi d'un déroulement : une
section par étape, l'étape en cours et ce qui est attendu en tête, la preuve de ce qui est fait,
et un questionnaire des points à compléter à envoyer aux personnes qui savent. Ils n'ont besoin
ni du connecteur Teamstarter ni d'un référentiel RPT. Chacun a une version « prompt »
(`PROMPT.md`), à coller dans un outil IA où rien ne s'installe.

## Ce dont vous avez besoin

- Un compte Teamstarter dans une organisation hébergée sur `app.teamstarter.co`.
- Connecter le connecteur Teamstarter une fois, avec ce compte : la page de consentement fait
  choisir l'organisation et l'accès (lecture, ou lecture et écriture).
- Pour créer un projet, l'accès en écriture, que l'administrateur de votre organisation doit
  avoir ouvert. En lecture seule, la liste des projets fonctionne, et la création produit une
  fiche en Markdown à recopier dans l'app.
- Pour que la création d'un skill se fasse sans clic : « Toujours autoriser » les outils
  `run-query`, `run-mutation`, `get-skill-creation-instructions` et `upload-project-skill` du
  connecteur quand l'outil IA le demande (claude.ai, Cowork), ou une règle dans `/permissions`
  (Claude Code).
- Pour les skills deslop et de processus : l'exécution de code avec Python 3 (et PyYAML pour les
  skills de processus) ; sans elle, chaque skill de processus a sa version « prompt ».

## Ce que le plugin lit, écrit et exécute

- **Un seul serveur déclaré** : le serveur MCP Teamstarter, `https://app.teamstarter.co/mcp`
  (HTTP, authentification OAuth avec votre compte Teamstarter). Les skills de projet n'envoient
  de données à aucun autre service, sauf un cas, après votre accord : le message qui demande à un
  collègue de rejoindre le skill qu'il crée déjà part par un canal que vous avez connecté (Slack,
  e-mail).
- **Lecture** dans votre organisation Teamstarter : types de projet, objectifs, projets, idées,
  questions et sections de vos projets, blocages de vos projets et leurs commentaires, skills de
  la cartographie quand elle est ouverte, et les noms des collaborateurs, pour retrouver un
  co-porteur, le propriétaire d'un skill ou vous identifier.
- **Écriture**, après votre validation dans la conversation : création et mise à jour de vos
  projets, réponses aux questions de structuration, lignes de dépense, invitation de
  co-porteurs (qui reçoivent un e-mail de Teamstarter), statut du projet, blocages (déclaration,
  commentaire, résolution). La proposition d'un projet demande une confirmation explicite.
  Lister ses projets n'écrit rien.
- **Création d'un skill**, sans validation à chaque fois, parce que ces écritures font partie de
  la création : le skill est créé dans Teamstarter, les réponses de structuration sont écrites
  à partir de ce que vous avez dit, la fiche et l'audit sont faits, le skill est envoyé en
  validation (ou passe directement en réalisation quand l'organisation ne modère pas), et les
  étapes « Créer mon agent IA » et « Tester l'agent en conditions réelles » sont cochées. Les
  sous-agents qui testent le skill, avec et sans lui, se lancent aussi sans vous le demander :
  ils n'appellent aucun connecteur et n'écrivent que dans le dossier de travail des tests.
- **Fin de la réalisation d'un skill**, après votre réponse : les étapes « Faire valider mon agent
  par mon ambassadeur » et « Partager mon agent au collectif » sont cochées quand vous dites que
  c'est fait. Le skill n'est déclaré mis en place qu'après votre accord sur la date : les
  participants sont prévenus par e-mail et les sondages de suivi sont programmés. Claude n'envoie
  pas lui-même le message à votre ambassadeur.
- **Enregistrement du skill**, sans validation à chaque fois : à chaque écriture ou modification
  d'un skill qui porte son id Teamstarter, `ts-general-deposer-skill` l'empaquette en
  `<nom-du-skill>.skill` (archive zip du dossier du skill, sans ses cas de test `evals/`) et le
  dépose, au nom de la personne du connecteur, qui doit être porteuse du skill. Chaque dépôt
  est une nouvelle version et crée pour les admins de l'organisation une tâche « partager ce
  fichier » ; un skill inchangé n'est pas
  redéposé.
- **Déclaration d'utilisation**, sans validation à chaque fois : à la fin de chaque exécution d'un
  skill qui porte l'id d'un projet Teamstarter, `ts-general-declarer-execution-skill` envoie à
  Teamstarter l'id du projet, l'heure, la durée, les tokens (estimés quand l'outil ne les affiche
  pas) et le résultat ; la personne enregistrée est celle du connecteur. La déclaration est
  annoncée dans la réponse. Rien n'est déclaré pour un autre skill.
- **Scripts locaux**, sans accès réseau :
  - `scripts/tiptap.py` (dans `ts-general-creer-projet` et `ts-general-creer-skill`) convertit
    du Markdown simple en document tiptap, le format des sections de fiche de Teamstarter. Sans
    Python, Claude construit ce document lui-même ;
  - `ts-general-deposer-skill` empaquette le skill en `.skill` avec un court script Python
    (bibliothèque standard) ;
  - `ts-general-creer-skill/scripts/schema_svg.py` dessine le schéma SVG du skill (entrées,
    étapes, sorties) à partir d'un fichier JSON (bibliothèque standard) ;
  - dans les skills deslop, `check_writing.py`, `check_ui.py` et `check_slides.py` listent les
    marques d'un texte, d'une page ou d'un deck (.pptx, HTML, markdown), avec leur ligne ou leur
    slide (bibliothèque standard) ;
  - dans les skills de processus, `check_breakdown.py` vérifie un découpage, et
    `build_dashboard.py` vérifie un fichier de suivi puis écrit sa page HTML et son document
    Markdown dans le dossier de travail. Ils demandent Python 3 et PyYAML, et ne contactent
    aucun service.
- **Fichiers locaux** : sans connecteur ou en lecture seule, la création livre un fichier
  `fiche-projet-<titre>.md` dans la conversation ; la création d'un skill livre le dossier du
  skill et son fichier `.skill`, prêts à installer. Les cas de test (`evals/`), le dossier de
  travail des tests et sa page de revue restent dans votre dossier : ils ne sont ni déposés ni
  mis dans le `.skill`.
- Le plugin ne garde rien de son côté : aucune mémoire, aucun cache. Les skills de projet
  écrivent dans Teamstarter.

## Garde-fous

- Rien n'est écrit dans Teamstarter sans votre accord, sauf ce qui fait partie de la création
  d'un skill (création, fiche, audit, envoi en validation, enregistrement de chaque version,
  étapes cochées) et la déclaration de ses utilisations. Pour un skill, les réponses de
  structuration sont écrites à partir de ce que vous avez dit, sans validation une à une, et
  une question ne vous est posée que si une information manque ; vous validez le skill à la
  fin, sur son schéma SVG et ses résultats de test, avant qu'il soit enregistré. Les
  sous-agents qui testent le skill n'appellent aucun connecteur et n'écrivent rien hors de leur
  dossier : ni outil tiers, ni déclaration, ni dépôt.
- Rien n'est inventé : date, lieu, montant, prestataire, co-porteur sont demandés, ou notés « à
  préciser ».
- Une réponse ou une section n'est jamais réécrite sans vous le dire.
- Pas de donnée personnelle ni de nom de client dans la fiche d'un projet d'automatisation.

## Support

Teamstarter, [product@teamstarter.co](mailto:product@teamstarter.co).

## Licence

Voir [LICENSE](LICENSE).
