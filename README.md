# Plugins Teamstarter pour les outils IA

Ce dépôt est un marketplace de plugins pour les outils IA. Il contient trois plugins :

| Plugin | Pour qui | Connecteur Teamstarter |
|---|---|---|
| **`teamstarter-core`** | Tout collaborateur d'une organisation Teamstarter : créer un projet, le mener jusqu'à sa proposition, suivre où en sont ses projets, créer un skill ; les skills deslop et de processus | oui |
| **`teamstarter-cartography-standalone`** | Une organisation dont le référentiel des rôles, processus et tâches (RPT) est tenu en fichiers YAML : `rpt-config.yaml`, cartes déposées dans un dossier de réception et fusionnées par l'équipe qui tient le référentiel | non |
| **`teamstarter-cartography-saas`** | Une organisation dont la Cartographie est dans la plateforme Teamstarter : réglages et catalogues lus, cartes et observations déposées par le connecteur | oui |

Une organisation installe `teamstarter-core` et, si elle cartographie son travail, un des deux
plugins de cartographie : ils portent les mêmes skills, chacun dans sa variante, et ne
s'installent pas ensemble ([Cartographier ses rôles, processus et
tâches](#cartographier-ses-rôles-processus-et-tâches-rpt)).

Les plugins sont au format des plugins Claude, que ChatGPT sait aussi lire ; ChatGPT importe leur
copie du dossier [`chatgpt/`](chatgpt/README.md), sans déclaration de serveur MCP. Un plugin
réunit :

- des **skills** : la méthode, écrite en Markdown, que l'outil IA suit étape par étape ;
- le **connecteur MCP Teamstarter** : l'accès à vos données Teamstarter, avec votre propre compte.

**Teamstarter reste la source de vérité.** Statuts, réponses et fiches sont écrits dans
Teamstarter, jamais seulement dans la mémoire de l'outil IA. Un brouillon commencé dans l'app se
reprend dans une conversation, et inversement ; la liste de vos projets est la même dans Claude,
dans ChatGPT et dans l'app.

## Ce que fait `teamstarter-core`

| Skill | Pour | Exemples de demandes |
|---|---|---|
| `ts-general-creer-projet` | Créer un projet de n'importe quel type, de l'idée jusqu'à sa proposition ; reprendre un brouillon là où il s'est arrêté | « J'ai une idée de projet », « Monte un projet pour notre séminaire de juin », « Reprends mon brouillon », « Génère la fiche de mon projet », « Soumets mon projet » |
| `ts-general-lister-projets` | Voir ses projets regroupés par statut, avec l'étape suivante de chacun, et choisir lequel reprendre | « Où en sont mes projets ? », « Mes brouillons », « Qu'est-ce qu'il me reste à faire sur Teamstarter ? » |
| `ts-general-creer-skill` | Créer un skill (un agent IA) avec Teamstarter, ou mettre à jour un skill qui existe (le sien directement, celui d'un collègue par une note de modification pour son propriétaire) : comprendre la tâche, la structurer (les réponses sont écrites à partir de ce que vous avez dit, sans validation une à une ; une question seulement quand une information manque), fiche et audit, validation, construction selon le prompt de Teamstarter et tests par sous-agents avec et sans le skill, comme `skill-creator`, validation du skill sur son schéma SVG et la page des tests, première exécution | « Je veux créer un skill », « Crée-moi un agent qui… », « Crée le skill de mon projet », « Reprends mon skill », « Mets à jour le skill X », « Où en est mon skill ? », « Modifie mon skill », « Mon skill est bloqué » |
| `ts-general-deposer-skill` | Enregistrer dans Teamstarter chaque version d'un skill, en fichier `.skill` | se déclenche seul, à chaque écriture ou modification du `SKILL.md` d'un tel skill |
| `ts-general-declarer-execution-skill` | Déclarer à Teamstarter chaque utilisation d'un skill rattaché à un projet, pour ses statistiques | se déclenche seul, à la fin de l'exécution d'un tel skill |
| `ts-general-declarer-blocage` | Remonter les blocages d'un projet en réalisation : proposé dès qu'un problème bloque (par exemple l'échec d'un skill de projet), rédigé, validé, déclaré ; lister, commenter, résoudre | « Je suis bloqué sur mon projet », « Déclare un blocage », « Le blocage est levé », « Quels sont les blocages de mon projet ? » ; proposé seul quand un skill de projet échoue |
| `ts-general-lister-idees-automatisation` | Voir les idées d'automatisation déposées dans la boîte à idées et les ateliers : celles à prendre, celles déjà lancées en projet ; créer le skill de l'une d'elles | « Quelles idées d'automatisation ont été proposées ? », « Trouve-moi une idée de skill », « Qu'est-ce que les collègues veulent automatiser ? » |

Les skills deslop (voir [Retirer les marques de contenu généré](#retirer-les-marques-de-contenu-généré-deslop)) :

| Skill | Pour | Exemples de demandes |
|---|---|---|
| `ts-general-deslop-writing` | Retirer d'un texte, en français ou en anglais, les marques de texte généré par IA (tirets cadratins, libellés en gras, « Il ne s'agit pas de X mais de Y », vocabulaire gonflé, sources inventées), en gardant la voix de son auteur ; ou les lister sans réécrire | « Enlève le slop de ce texte », « Ça fait IA ? », « Rends ce mail naturel » ; s'applique aussi seul à tout texte rédigé |
| `ts-general-deslop-ui` | Retirer d'une page, d'un écran ou d'un artefact HTML les marques d'interface générée (dégradés violets, barres d'accent, capitales espacées, pilules partout, emoji en icônes, page d'accueil type, chiffres et logos inventés), le design system de l'organisation l'emportant | « Cette page fait template », « Deslop cet artefact », « Relis ce tableau de bord » |
| `ts-general-deslop-slides` | Retirer d'un deck (PowerPoint, deck HTML, plan) les marques de deck généré (titres-sujets, sommaire d'un deck court, titre et puces sur chaque slide, trios d'icônes, chiffres inventés, « Merci ! Des questions ? ») | « Ce deck fait IA », « Relis ma présentation » |

Les skills de processus (voir [Découper un processus, puis le suivre](#découper-un-processus-puis-le-suivre)) :

| Skill | Pour | Exemples de demandes |
|---|---|---|
| `ts-general-challenge-process-breakdown` | Dire si ce que vous décrivez est une tâche, un processus ou un rôle, avec la preuve ; si ce n'est pas une tâche, vous questionner sur la dernière fois réelle et le découper à une échelle qu'on peut suivre, déléguer ou confier à une IA ; challenger un découpage qui existe (procédure, check-list, fiche de poste) | « Découpe ce processus en tâches », « Est-ce une tâche ou un processus ? », « Challenge mon découpage », « Structure cette procédure » |
| `ts-general-generate-process-dashboard` | Construire et tenir à jour la page de suivi d'un déroulement d'un processus (une intégration, une clôture, un recrutement) : une section par étape, l'étape en cours et ce qui est attendu en tête, la preuve de ce qui est fait, ce qui bloque, les questions ouvertes, un questionnaire des points à compléter | « Suis ce processus », « Fais le tableau de bord de l'arrivée de Jeanne », « Où en est la clôture de novembre ? », « Mets à jour le suivi » |

Inutile de nommer le skill : l'outil IA le choisit d'après la demande.

### Créer un projet

Le skill suit le même parcours que l'app, en conversation :

1. **Nouveau projet ou reprise.** Si vous avez des brouillons, l'IA propose d'en reprendre un.
   Un brouillon repris repart de la première étape non faite, d'après son état dans Teamstarter.
2. **Type et objectif.** L'IA propose les types de projet de votre organisation (Événement,
   Automatisation de processus avec l'IA, etc.) et ses objectifs ouverts. Le mode de décision du
   projet (modération, vote, financement participatif) découle de l'objectif choisi.
3. **Titre, description, doublons.** Avant de créer quoi que ce soit, l'IA cherche les projets et
   les idées proches et vous les montre : vous pouvez rejoindre l'existant. Un projet peut aussi
   partir d'une idée de la boîte à idées ou d'un atelier ; il lui est alors relié.
   → **Validation**, puis création du brouillon. L'IA vous donne son numéro : c'est avec lui que
   vous le retrouverez.
4. **Questions de structuration.** Vous répondez vous-même, ou l'IA propose des réponses à partir
   de ce que vous avez déjà dit. → **Validation section par section** avant chaque écriture.
   Selon le projet : co-porteurs (ils reçoivent un e-mail d'invitation, l'IA vous prévient avant),
   lignes de dépense et budget.
5. **Fiche du projet.** Générée par l'IA de Teamstarter quand votre accès le permet, sinon
   rédigée dans la conversation (→ **validation**). Chaque section peut être modifiée ensuite.
6. **Audit du cadre**, quand votre accès le permet : le projet est confronté aux règles définies
   par votre organisation, et l'IA vous restitue les points d'attention et les améliorations
   suggérées. Vous corrigez puis relancez l'audit, ou vous passez outre.
7. **Proposer le projet.** L'IA vérifie que rien ne manque (questions obligatoires, sections de
   la fiche, budget), affiche un récapitulatif et ce qui va se passer : relecture par les
   animateurs, ou publication directe si votre organisation ne relit pas les projets.
   → **Confirmation explicite** obligatoire.

Vous pouvez vous arrêter à n'importe quelle étape : le brouillon reste cohérent dans
Teamstarter, et « reprends mon projet <numéro> » repart de là, dans la même conversation ou
dans une autre.

Deux types ont des consignes propres : **Événement** (date, horaires et lieu demandés, jamais
inventés ; dépenses et budget) et **Automatisation de processus avec l'IA** (la tâche, ses étapes,
le temps qu'elle prend, et aucune donnée sensible dans la fiche). Les autres types suivent le
parcours commun, avec les questions que votre organisation a définies.

### Créer un skill

`ts-general-creer-skill` passe avant le skill `skill-creator` d'Anthropic : un skill de
l'organisation est enregistré dans Teamstarter (techniquement, un projet « Automatisation de
processus avec l'IA »). L'IA parle toujours de **votre skill**, jamais de projet, et demande le
moins possible. Chacun sa partie : le skill mène le parcours dans Teamstarter, le prompt de
création de Teamstarter fixe ce que le skill doit faire et les règles de construction de votre
organisation (questions comprises), et `skill-creator` se suit en entier, sauf son entretien,
que les étapes 1 et 2 remplacent : le format du skill et sa boucle de tests (cas de test,
exécutions par des sous-agents avec et sans le skill, notation, page de revue, itération).

- **Avant de commencer.** L'IA cherche une idée ou un skill proche parmi les skills installés
  dans votre outil IA, dans Teamstarter et dans la cartographie de votre organisation, et ne vous
  en parle que si elle en trouve un : partir de l'idée, mettre à jour le skill, ou en créer un
  nouveau. Un collègue crée déjà ce skill : elle rédige le message
  qui lui demande de vous le faire rejoindre, et l'envoie après votre accord. Puis elle présente
  les étapes (sauf quand vous modifiez un skill existant).
1. **Comprendre la tâche.** Ses étapes, ses sources de données, comment vous la faites
   aujourd'hui, et si le processus se découpe en plusieurs tâches, donc en plusieurs skills.
   Chaque question vient avec des réponses proposées, par l'outil de question de l'outil IA :
   vous cliquez, ou répondez autrement. Ce que l'IA vous fait valider (les étapes de votre
   tâche, une réponse longue, le skill construit) est écrit dans la question elle-même.
2. **La structurer dans Teamstarter.** L'IA crée le skill dans Teamstarter sans vous le
   demander et écrit directement les réponses aux questions de structuration, à partir de ce
   que vous avez dit à l'étape 1, **sans vous les faire valider une à une**. Elle ne vous pose
   une question, avec son libellé exact, que lorsqu'une information lui manque et qu'elle ne
   peut pas la déduire sans l'inventer : une date, un nom, votre score de 1 à 5.
3. **Fiche et audit**, faits par l'IA sans rien vous demander, sauf une information que l'audit
   réclame et qu'elle n'a pas.
4. **Validation.** Si votre organisation fait valider les skills par ses animateurs, le skill
   leur est envoyé : revenez quand il est validé. Sinon, l'IA passe directement à la création.
5. **Construire et tester.** L'IA récupère le prompt de création généré par Teamstarter et le
   suit, pour la construction comme pour les tests, y compris les questions qu'il fait poser
   (décisions structurantes, exemples de livrables, validations humaines, cas limites) ; ce que
   vous avez déjà dit ne vous est pas redemandé. Le nom du skill suit la convention de
   l'environnement technique de votre organisation, sans vous être demandé. Le skill porte son
   id Teamstarter dans ses métadonnées (`teamstarter-project-id`). Puis l'IA le teste comme
   `skill-creator` : deux ou trois cas, que vous validez en une question (vous pouvez y ajouter
   un vrai cas), chacun exécuté par un sous-agent avec le skill et par un autre sans, sans vous
   demander la permission de les lancer. Les sous-agents n'ont personne à qui poser leurs
   questions : ils les notent, retiennent la réponse la plus raisonnable et continuent ; ils
   notent aussi les passages du skill qu'ils trouvent flous. Ils n'appellent aucun connecteur
   (ce que le skill lirait dans un outil leur est donné en fichier) et n'écrivent rien hors de
   leur dossier. Comptez plusieurs minutes.
6. **Revue**, avant tout enregistrement : un schéma SVG envoyé en carte, que vous ouvrez d'un
   clic (le nom du skill, ce qu'il prend, ses étapes numérotées, ce qu'il produit), puis la page
   des tests, en carte aussi : pour chaque cas, ce que le skill a produit et ce qu'un agent sans
   le skill a produit, les questions et les passages flous notés, les vérifications réussies.
   C'est là que vous validez le skill, et vous pouvez tout changer. Vos remarques, et les points
   relevés par les tests, sont corrigés avant une nouvelle série de tests et une nouvelle revue.
   Les cas de test restent dans votre dossier : ils ne sont pas enregistrés dans Teamstarter.
7. **Enregistrer**, après votre « Oui » : le skill est enregistré dans Teamstarter en fichier
   `.skill`, puis chaque nouvelle version, y compris celles faites plus tard avec `skill-creator`
   ou à la main (`ts-general-deposer-skill`) ; l'étape « Créer mon agent IA » est cochée, le
   registre des agents IA mis à jour quand votre organisation en a un, et le fichier vous est
   donné pour l'installer.
8. **Première exécution**, sur un cas réel, si aucun cas de test n'en était un. Si le
   résultat vous convient, l'étape « Tester l'agent en conditions réelles » est cochée. Dans
   Claude Code et Cowork, l'IA propose ensuite d'ajuster la description du skill, comme
   `skill-creator`, pour qu'il se déclenche au bon moment.

Le prompt de création se copie aussi depuis la page du skill dans Teamstarter : collé dans une
conversation, il fait démarrer la création à l'étape 5. La demande copiée depuis une tâche de la
Cartographie (« Crée le skill de ma tâche … ») démarre une nouvelle création : l'IA ne cherche
pas un skill de ce nom pour le reprendre, et ce que dit la fiche de la tâche ne vous est pas
redemandé.

**Quand un de vos skills validés fait déjà la tâche**, ou quand vous demandez où il en est, l'IA
dit l'étape qui reste et la fait quand elle le peut :

| Étape | Ce que l'IA fait | Ce que vous faites |
|---|---|---|
| Créer mon agent IA | construire, tester, enregistrer, cocher | valider à la revue |
| Tester l'agent en conditions réelles | le lancer sur un cas réel, cocher après votre « Oui » | donner le cas réel |
| Faire valider mon agent par mon ambassadeur | préparer le message | l'envoyer, obtenir la validation |
| Partager mon agent au collectif | dire où le faire | prévenir l'administrateur de votre outil IA, ou partager dans ses réglages |
| Déclarer mis en place | le déclarer après votre accord, avec sa date | donner votre accord |

Un skill qui attend la validation des animateurs ou qui est soumis au vote n'a rien à faire dans
l'IA : elle vous le dit.

Mettre à jour un skill qui existe suit une seule règle, que vous le demandiez directement (« mets à
jour le skill X ») ou que l'IA trouve un skill proche au début d'une création. Le propriétaire est
celui de la Cartographie ; si elle n'en nomme aucun, ce sont les porteurs du skill dans
Teamstarter. Vous choisissez entre partir d'un cas concret (vous lancez le skill, vous corrigez le
résultat) et dire les modifications. Si le skill est à vous, l'IA le modifie, le teste, vous le
fait valider et enregistre la version. S'il est à un collègue, elle écrit une note de modification
en `.md` (ce qui ne va pas, le cas, les modifications passage par passage) et propose de la lui
envoyer par vos canaux (Slack, mail, Teams) : le skill n'est pas touché et rien ne part sans votre
accord.

Vos corrections sont appliquées sans compte rendu : l'IA ne vous dit pas qu'elle a mis à jour le
skill, elle vous montre le résultat. Elle ne vous demande jamais de confirmer votre identité.

Chaque exécution du skill est ensuite déclarée à Teamstarter par
`ts-general-declarer-execution-skill` (heure, durée, tokens, personne) ; les statistiques sont
dans la carte « Utilisation du skill » de sa page, et l'IA les lit sur demande. Un problème qui
empêche de créer ou d'utiliser le skill devient, avec votre accord, un blocage
(`ts-general-declarer-blocage`, ci-dessous).

Le prompt de création, l'enregistrement du skill, les étapes cochées et la déclaration des
utilisations demandent des outils du connecteur que votre accès n'a peut-être pas encore. Sans
eux, l'IA vous dit quoi faire dans l'app : copier le prompt, déposer le fichier, cocher l'étape.
Sans eux, les utilisations ne sont pas comptées.

Pour que la création se fasse sans clic, autorisez une fois pour toutes les outils `run-query`,
`run-mutation`, `get-skill-creation-instructions` et `upload-project-skill` du connecteur :
« Toujours autoriser » quand l'outil IA le demande (claude.ai, Cowork), ou une règle
d'autorisation dans `/permissions` (Claude Code).

### Remonter les blocages d'un projet

Une fois un projet validé et en réalisation (`CASHEDOUT`) ou mis en place (`DELIVERED`), ses
problèmes se déclarent comme **blocages** du projet, quel que soit son type :
`ts-general-declarer-blocage`.

1. **Proposition.** Dès qu'un problème que vous ne pouvez pas lever seul empêche d'avancer
   (accès refusé, outil indisponible, donnée manquante, règle de sécurité, budget, prestataire,
   décision ou participation qui manque), l'IA propose de le déclarer, une fois par problème.
   Elle le fait d'elle-même quand l'exécution d'un skill de projet échoue sur un tel problème.
   Une erreur corrigée dans la conversation, ou qu'un nouvel essai règle, n'est pas un blocage.
2. **Pas de doublon.** L'IA lit les blocages du projet : si le même problème est déjà ouvert,
   elle propose d'y ajouter un commentaire ; s'il a été résolu et revient, de le rouvrir.
3. **Rédaction.** Un titre (120 caractères au plus), une catégorie (outil, accès, sécurité,
   budget, organisation, participation des collègues, prestataire, autre) et une description :
   ce qui bloque, ce qui a été essayé, le contournement en attendant, qui peut débloquer. Rien de
   confidentiel. → **Validation**, puis déclaration.
4. **Suite.** Personne n'est prévenu tout de suite : le blocage apparaît dans la section
   « Blocages » de la page `/manage` du projet et dans la page « Blocages » des admins, et devient
   une tâche des admins de l'organisation. L'IA liste ensuite les blocages d'un projet, lit
   l'échange avec les admins, commente, marque un blocage résolu ou le rouvre, chaque fois avec
   votre accord.

Seuls les porteurs du projet et les admins de l'organisation lisent et déclarent ses blocages.
`ts-general-lister-projets` affiche le nombre de blocages ouverts des projets en réalisation.

### Lister les idées d'automatisation

`ts-general-lister-idees-automatisation` lit les idées de la boîte à idées et des ateliers dont le
type est « Automatisation de processus avec l'IA » ou « AI Skill » : celles à prendre, les plus
récentes d'abord, avec leur auteur, leurs réactions et leurs commentaires, puis celles déjà
lancées, avec le projet qui les porte. Sur demande, il cherche aussi parmi les idées déposées sans
type celles qui parlent d'automatisation, à confirmer. Il propose ensuite de créer le skill d'une
idée avec `ts-general-creer-skill`. Lecture seule.

### Lister ses projets

Les projets sont regroupés comme dans la page « Mes projets » de l'app : structuration, en cours
de rédaction, en attente de modération, soumis au vote, en cours de financement, recherche de
participants, campagne échouée, en cours de réalisation, mis en place, terminé. Pour chacun :
titre, numéro, type, date de dernière mise à jour, étape suivante, et le lien vers l'app quand
son adresse est connue. L'IA propose ensuite de reprendre un brouillon.

Vos projets déjà proposés ou publiés sont visibles par toute l'organisation : pour ne garder que
les vôtres, l'IA vous demande de confirmer votre identité. Sans cette confirmation, elle n'affiche
que vos brouillons et vos projets en attente de modération, et dit ce qu'elle n'a pas pu lire.

Ce skill est en lecture seule : il ne modifie rien.

### Retirer les marques de contenu généré (deslop)

Un lecteur reconnaît un texte, une page ou un deck produit par une IA à ses marques avant d'en
lire le contenu : un tiret cadratin toutes les deux phrases, un libellé en gras en tête de chaque
puce, « un véritable levier », un dégradé violet sur le titre, trois cartes identiques avec un
emoji, « Merci ! Des questions ? » pour finir. Les trois skills deslop les retirent pendant
l'écriture, corrigent un contenu existant, ou les listent sans réécrire.

- Chaque skill a un script de contrôle (Python, bibliothèque standard) qui liste les marques avec
  leur ligne ou leur slide ; l'IA corrige jusqu'à ce qu'il ne reste aucune marque bloquante, puis
  relit ce qu'un script ne voit pas.
- Ce qui l'emporte sur ces skills : le guide de rédaction ou le design system de l'organisation,
  puis la voix de la personne dont c'est le texte. La typographie française reste (« », ’, point
  médian de l'écriture inclusive).
- Rien n'est inventé pour « faire humain » : ni expérience à la première personne, ni chiffre, ni
  témoignage. Le mode détection cite chaque marque et ne dit jamais qui a écrit le texte.

### Découper un processus, puis le suivre

Un travail difficile à suivre, à déléguer ou à automatiser a le plus souvent été décrit au
mauvais niveau. Une « tâche » qui cache un processus ne se termine jamais : trois personnes et
deux attentes sont dedans. Un « processus » dont l'étape suivante dépend du cas ne se suit pas :
c'est le choix que fait une personne à chaque fois.

`ts-general-challenge-process-breakdown` donne d'abord le verdict, avec la preuve tirée de ce que
vous avez donné : une tâche (on peut dire quand c'est fini, c'est fait d'une traite), un
processus (les mêmes tâches, dans le même ordre, du même déclencheur jusqu'à une preuve de
sortie) ou un rôle (des cas différents arrivent et quelqu'un choisit quoi en faire). Si ce n'est
pas une tâche, il vous questionne sur la dernière fois réelle, trois séries de questions au
plus, puis découpe : une frontière entre deux tâches est un résultat qu'on peut vérifier, un
passage de main, une attente ou une validation. Un script contrôle le découpage (un processus
d'une seule étape, sans déclencheur ou sans preuve de sortie est refusé ; une tâche de plus
d'une demi-journée, huit étapes sans phases sont à revoir) et vous recevez un fichier
`.breakdown.yaml`.

`ts-general-generate-process-dashboard` part de ce fichier, ou d'une procédure, pour suivre un
déroulement : l'arrivée d'une personne, la clôture d'un mois, l'intégration d'un client. Il écrit
un fichier de suivi, seule source de l'état, et construit une page à partir de lui.

- La page a l'architecture du processus : une section par étape, dans l'ordre, dès le premier
  jour. Une étape pas encore atteinte dit qui la fera et ce qui la remplit.
- En tête : l'étape en cours, qui la fait, pour quand, ce qui est attendu.
- Un item fait porte sa preuve et sa source ; une étape dite faite avec un item ouvert s'affiche
  « à compléter ». Le pourcentage est calculé, jamais saisi.
- « Prompt me » liste les points à compléter, à valider ou à débloquer, avec un champ de
  réponse, et copie le texte à envoyer aux personnes qui savent. Leurs réponses, recollées dans
  une conversation, mettent le suivi à jour.
- La page est un seul fichier HTML, sans ressource externe, lisible en thème clair et sombre.
  Elle se publie comme artefact, ou s'ouvre depuis un dossier.

Sans installation : chaque skill a une version « prompt », `PROMPT.md` dans son dossier, à coller
dans n'importe quel outil IA. Elle porte le modèle, la méthode et le format dans un seul texte,
ne demande ni script ni accès réseau, et donne les mêmes fichiers ; la page y est un squelette
HTML que l'assistant remplit.

### Garde-fous

- **Rien n'est écrit sans votre accord** : chaque écriture suit une validation, et la proposition
  d'un projet demande une confirmation explicite. Exception, la création d'un skill : l'IA crée
  le skill dans Teamstarter, écrit les réponses de structuration, fait la fiche et l'audit,
  l'envoie en validation, enregistre chaque version et coche ses étapes « Créer » et « Tester »
  sans vous le demander (le déclarer mis en place demande toujours votre accord) ;
  et chaque utilisation d'un skill est déclarée.
- **Rien n'est inventé** : date, lieu, montant, prestataire, co-porteur. L'IA vous les demande,
  ou écrit « à préciser » en vous le disant.
- Une réponse ou une section d'un projet n'est jamais réécrite sans vous le dire, et seulement
  celle que vous avez demandée. Pour un skill, les réponses de structuration sont écrites à
  partir de ce que vous avez dit, sans validation une à une : vous validez le skill à la fin,
  sur son schéma SVG et ses résultats de test, avant qu'il soit enregistré. Les sous-agents qui
  testent le skill n'appellent aucun connecteur et n'écrivent rien hors de leur dossier : ni
  outil tiers, ni déclaration, ni dépôt.
- Un projet proposé n'est jamais repassé en brouillon sans votre demande.

### Ce qui se fait dans l'app

Pour un projet autre qu'un skill, le plugin s'arrête à la proposition. Le suivi d'un projet déjà
proposé (vote, financement, réalisation, mise en place) et le dépôt d'idées se font dans l'app
Teamstarter.

## Cartographier ses rôles, processus et tâches (RPT)

Le référentiel RPT d'une organisation décrit ses **rôles**, ses **processus** et ses **tâches**.
Pour chaque tâche, il dit si elle est automatisée, assistée par une IA, faite à la main ou
décidée par une personne, quelles données elle utilise et ce qui la bloque. Il sert à choisir ce
qui peut être confié ensuite à un agent IA, et les connecteurs à activer pour qu'il ait ces
données.

Deux plugins portent la cartographie, un par façon de tenir le référentiel (décision du
2026-12-04). Ils ont les mêmes skills, chacun dans sa variante : une organisation installe l'un
ou l'autre, jamais les deux.

| | `teamstarter-cartography-standalone` | `teamstarter-cartography-saas` |
|---|---|---|
| Le référentiel | des fichiers YAML dans le dossier de l'OS de l'organisation (Google Drive ou dépôt) | la Cartographie de la plateforme Teamstarter (`/<tag>/cartography`) |
| La configuration | `rpt-config.yaml`, dont l'adresse est dans les instructions de Claude ; écrit par `ts-general-rpt-setup` | les réglages de la Cartographie, lus par le connecteur ; mis en place dans son administration |
| Une carte, une carte des données, une observation | déposée dans le dossier de réception (Drive) ou envoyée à l'adresse de réception, puis fusionnée par l'équipe qui tient le référentiel | déposée par le connecteur ; une carte est intégrée par la plateforme dans la minute et lue dans « Ma carte », une observation attend la décision d'un administrateur de la Cartographie |
| Les catalogues (départements, outils, données, objectifs, politique IA) | lus dans le dossier du référentiel | lus par le connecteur |
| Mettre une tâche à jour | relancer la carte du rôle | une carte qui ne porte que cette tâche, ou un prompt copié depuis la page |
| ChatGPT | `ts-general-rpt-context` génère le skill de contexte de l'organisation | sans objet : le connecteur porte le contexte |
| Connecteur Teamstarter | aucun | déclaré dans `.mcp.json` |

Les skills des deux plugins :

| Skill | standalone | saas | Pour | Exemples de demandes |
|---|---|---|---|---|
| `ts-general-rpt-setup` | oui | — | Mettre RPT en place : écrire `rpt-config.yaml` et le texte à coller dans les instructions de Claude. Une fois par organisation | « Configure RPT pour ma boîte », « Mets en place RPT » |
| `ts-general-check-process-cartography` | oui | oui | Cartographier ses rôles, processus et tâches, ou ceux de son équipe, avec le niveau d'automatisation de chaque tâche, puis envoyer la carte après un aperçu et votre accord | « Fais la carte de mes rôles », « Cartographie mon équipe », « Qu'est-ce que je pourrais automatiser ? » |
| `ts-general-data-crawl` | oui | oui | Décrire où sont les données de l'organisation, outil par outil (Drive, Notion, HubSpot, Slack, Gmail, Linear, Jira), sans lire leur contenu | « Cartographie nos données », « Où est notre donnée ? » |
| `ts-general-rpt-observe` | oui | oui | À la fin d'une tâche faite avec Claude, proposer la mise à jour de sa fiche (durée, outils, méthode, blocage) | « Mets à jour la fiche de cette tâche », « Ce bloqueur est levé » |
| `ts-general-rpt-file` | oui | oui | Ranger le livrable d'une tâche là où sa fiche le dit, sous le bon nom | « Où je range ça ? », « Range ce fichier au bon endroit » |
| `ts-general-os-place` | oui | oui | Donner sa place à un contenu produit avec Claude (document, deck, tableur, page, artefact publié) : son dossier, son entrée et ses données | « Ça a sa place dans l'OS ? », « Inscris ça dans l'OS » |
| `ts-general-rpt-context` | oui | — | Générer le skill de contexte de l'organisation pour ChatGPT, depuis son `rpt-config.yaml` | « Génère le skill de contexte RPT » |

Le déroulé est le même dans les deux modes : la cartographie lit, avec votre accord, ce que vos
connecteurs montrent de votre travail (agenda, e-mails envoyés, documents, tickets), vous
interroge, vous fait valider la carte, la vérifie avec un script, vous montre un aperçu de tout ce
qui sera envoyé, puis l'envoie après votre accord. La carte des données ne lit que des noms et
des métadonnées : dossiers, fichiers, tables, canaux, leur taille et leur date de mise à jour,
jamais leur contenu. À la fin d'une tâche, `ts-general-rpt-file` range le livrable et
`ts-general-rpt-observe` propose la mise à jour de la fiche ; un contenu qui n'est le livrable
d'aucune tâche passe par `ts-general-os-place`.

Les consignes des skills sont écrites en anglais ; l'IA vous parle dans votre langue, et la carte
est écrite dans la langue de l'organisation. Chaque plugin a son README :
[standalone](teamstarter-cartography-standalone/README.md),
[saas](teamstarter-cartography-saas/README.md).

**Rien ne part sans aperçu ni accord.** Une carte, une observation ou un fichier rangé n'est
envoyé, déposé, créé ou déplacé qu'après votre validation de ce qui sera envoyé.

**Jusqu'à la version 0.10 de `teamstarter-core`**, les skills RPT étaient dans ce plugin, en une
version qui choisissait son mode avec la clé `intake.platform` de `rpt-config.yaml`. Une
organisation qui met `teamstarter-core` à jour en 0.11.0 installe aussi le plugin de
cartographie de son mode : `teamstarter-cartography-standalone` tant que son référentiel est en
fichiers, `teamstarter-cartography-saas` une fois la Cartographie ouverte dans la plateforme.

## Installer

### Avant de commencer

- Il faut un compte Teamstarter dans l'organisation.
- Le connecteur s'autorise une fois, avec ce compte : la page de consentement fait choisir
  l'organisation et le niveau d'accès (lecture, ou lecture et écriture).
- **Créer un projet demande l'accès en écriture**, que l'administrateur de votre organisation
  doit avoir ouvert. En lecture seule, la liste des projets fonctionne, et la création produit une
  fiche Markdown à recopier dans l'app.
- **Les plugins de cartographie** demandent les connecteurs des outils où vous travaillez
  (Gmail, Slack, Notion, HubSpot, Jira selon les cas) et l'exécution de code avec Python 3 et
  PyYAML pour leurs scripts de vérification. En **standalone** : RPT mis en place dans
  l'organisation (`ts-general-rpt-setup`, puis le texte qu'il donne collé dans les instructions de
  Claude), et Google Drive pour lire `rpt-config.yaml` et déposer la carte ; sans Drive ni outil
  d'envoi d'e-mail, la carte vous est donnée en fichier, à déposer vous-même. En **saas** : la
  Cartographie ouverte à l'organisation et le connecteur Teamstarter ouvert aux membres, en
  lecture et écriture ; sans connecteur, la carte vous est donnée en fichier, à déposer dans « Ma
  carte ».

### Selon l'outil

| Outil | Comment |
|---|---|
| Claude Code | `/plugin marketplace add teamstarter/teamstarter-ai-plugin-marketplace`, puis `/plugin install teamstarter-core@teamstarter`, et, pour la cartographie, `/plugin install teamstarter-cartography-standalone@teamstarter` ou `/plugin install teamstarter-cartography-saas@teamstarter`. Depuis une copie locale du dépôt : `/plugin marketplace add <chemin du dépôt>`. Puis `/mcp` pour autoriser le connecteur. |
| claude.ai, Cowork (compte individuel) | Personnaliser → Plugins → Ajouter → téléverser `teamstarter-core.zip`, et le zip du plugin de cartographie de votre mode (voir [Empaqueter](#empaqueter)), puis connecter le connecteur depuis l'onglet Connecteurs du plugin. |
| claude.ai (Team, Enterprise) | Paramètres de l'organisation → Plugins et skills : le propriétaire téléverse le zip, ou synchronise un dépôt GitHub qu'il contrôle (une copie de celui-ci), et choisit qui a le plugin (disponible, installé par défaut, obligatoire). |
| ChatGPT (Business, Enterprise, Edu) | Un administrateur du workspace ajoute le connecteur comme app du workspace (serveur MCP personnalisé `https://app.teamstarter.co/mcp`, OAuth), puis importe le marketplace depuis GitHub avec le **chemin `chatgpt`** : le plugin y est sans `.mcp.json` et tourne sur le web, dans l'app mobile et dans l'app de bureau. Chaque membre connecte l'app Teamstarter une fois. Importé avec le chemin vide, le plugin déclare le connecteur dans `.mcp.json`, et ChatGPT le marque « Desktop only » : il ne tourne ni sur le web ni dans l'app mobile. Étapes : [chatgpt/README.md](chatgpt/README.md). Les skills seuls se téléversent depuis `dist/skills/<plugin>/`. |

### Adresse du connecteur

`https://app.teamstarter.co/mcp` vaut pour les organisations hébergées sur
`app.teamstarter.co`. Une instance Teamstarter sur une autre adresse a son propre connecteur :
remplacer l'adresse dans `teamstarter-core/.mcp.json` et `teamstarter-cartography-saas/.mcp.json`
avant d'installer ou d'empaqueter le plugin pour Claude ; dans ChatGPT, c'est l'adresse de l'app ajoutée au workspace.

### Si vous aviez déjà le skill `ts-general-creer-projet`

Une organisation qui a déjà installé un skill `ts-general-creer-projet` séparément doit le retirer
en installant le plugin : deux skills au même nom et aux mêmes déclencheurs se concurrencent.

## En cas de souci

| Situation | Ce que fait l'IA |
|---|---|
| Connecteur pas connecté | Le dit et explique comment le connecter. Pour un projet, prépare quand même les réponses et la fiche dans un fichier à recopier dans l'app. |
| Accès en lecture seule | Liste vos projets. Pour un projet, livre la fiche dans un fichier `fiche-projet-<titre>.md`. Pour écrire : l'administrateur ouvre l'accès en écriture, puis vous reconnectez le connecteur en choisissant lecture et écriture. |
| Génération de fiche ou audit absents de votre accès | Rédige la fiche elle-même, et passe l'audit en vous le disant. |
| Génération ou audit qui dépasse 5 minutes | Arrête d'attendre, dit où en est le projet ; reprenez plus tard avec « reprends mon projet <numéro> ». |
| Plusieurs connecteurs Teamstarter, ou un accès à plusieurs organisations | Vous demande lequel ou laquelle utiliser. |
| Cartographie en standalone sans adresse de `rpt-config.yaml` dans les instructions de Claude | Cherche le fichier dans Google Drive et vous le fait confirmer ; sinon vous demande de l'ajouter à la conversation. Sans ce fichier nulle part, RPT n'est pas encore mis en place : `ts-general-rpt-setup`. |
| Cartographie en saas sans connecteur, ou la Cartographie fermée à l'organisation | Le dit, explique comment connecter le connecteur (profil de la plateforme, panneau « Claude »), et vous donne la carte en fichier, à déposer dans « Ma carte ». |

## Pour les mainteneurs

### Contenu du dépôt

```
.
├── .claude-plugin/marketplace.json     # le marketplace « teamstarter » et la liste de ses plugins
├── teamstarter-core/                   # le plugin pour tous les collaborateurs
│   ├── .claude-plugin/plugin.json
│   ├── .mcp.json                       # connecteur Teamstarter : https://app.teamstarter.co/mcp
│   ├── README.md                       # description du plugin, affichée par le répertoire de Claude
│   ├── LICENSE                         # MIT
│   └── skills/
│       ├── ts-general-creer-projet/    # créer un projet jusqu'à sa proposition ; reprendre un brouillon
│       ├── ts-general-lister-projets/  # mes projets par statut ; choisir lequel reprendre
│       ├── ts-general-creer-skill/     # créer un skill : tâche, structuration, fiche, prompt, tests, première exécution
│       ├── ts-general-deposer-skill/   # enregistrer chaque version d'un skill en .skill, automatiquement
│       ├── ts-general-declarer-execution-skill/  # déclarer chaque utilisation d'un skill de projet
│       ├── ts-general-declarer-blocage/  # blocages d'un projet en réalisation : déclarer, suivre, résoudre
│       ├── ts-general-lister-idees-automatisation/  # idées d'automatisation : à prendre, lancées
│       ├── ts-general-deslop-writing/               # deslop : marques de texte généré (FR, EN)
│       ├── ts-general-deslop-ui/                    # deslop : marques d'interface générée
│       ├── ts-general-deslop-slides/                # deslop : marques de deck généré
│       ├── ts-general-challenge-process-breakdown/  # processus : tâche, processus ou rôle ? puis découper
│       └── ts-general-generate-process-dashboard/   # processus : page de suivi d'un déroulement
├── teamstarter-cartography-standalone/ # la cartographie en fichiers (pas de .mcp.json)
│   ├── .claude-plugin/plugin.json
│   ├── README.md, LICENSE
│   └── skills/                         # rpt-setup, check-process-cartography, data-crawl,
│                                       # rpt-observe, rpt-file, os-place, rpt-context (variante standalone)
├── teamstarter-cartography-saas/       # la Cartographie dans la plateforme, par le connecteur
│   ├── .claude-plugin/plugin.json
│   ├── .mcp.json                       # connecteur Teamstarter : https://app.teamstarter.co/mcp
│   ├── README.md, LICENSE
│   └── skills/                         # check-process-cartography, data-crawl, rpt-observe,
│                                       # rpt-file, os-place (variante saas)
├── chatgpt/                            # le marketplace pour ChatGPT : mêmes plugins sans .mcp.json, écrit par --sync
└── scripts/check_plugins.py            # vérifier, synchroniser les fichiers partagés et chatgpt/, empaqueter
```

### Empaqueter

```bash
python3 scripts/check_plugins.py --package
```

Écrit, pour chaque plugin, `dist/<plugin>.zip` (le plugin, pour claude.ai et Cowork),
`dist/chatgpt/<plugin>.zip` (le plugin sans `.mcp.json`, pour un workspace ChatGPT qui téléverse
un zip) et `dist/skills/<plugin>/<skill>.zip` (chaque skill seul, pour claude.ai ou ChatGPT ;
rangé par plugin, parce que les deux plugins de cartographie ont des skills de même nom).
`dist/` n'est pas versionné.

### Modifier un skill

1. Écrire dans le dossier du skill. Règles de forme : frontmatter limité aux clés du format
   agentskills.io (`name`, `description`, et au besoin `metadata`, `license`, `compatibility`,
   `allowed-tools` ; l'import claude.ai refuse les autres), `name` = nom du dossier, format
   `ts-<domaine>-<verbe>-<objet>`, description de 1024 caractères au plus, sans chevrons, avec les
   phrases qui déclenchent le skill. Corps adressé au modèle, à l'infinitif.
   Une question à l'utilisateur passe par l'outil de question et porte ce qu'elle fait valider,
   en entier ou en version courte, sans « ci-dessus » : dans claude.ai et Cowork, le texte écrit
   entre deux appels d'outils est replié en une ligne de résumé, et un texte plus long passe par
   l'outil de message (TEA-3343). Un visuel est replié de la même façon (« Visuel créé ») : ce
   que l'utilisateur doit voir avant une question, comme le schéma d'un skill, s'envoie en carte
   (fichier rendu ou artefact), pas par l'outil de visualisation ni par une image dans le texte,
   sauf dans une interface qui n'a ni outil d'envoi de fichier ni artefact (TEA-3409).
2. Un fichier utile à plusieurs skills est copié dans chacun (un skill doit pouvoir être téléversé
   seul). La source et ses copies sont listées dans `SHARED` du script ; modifier la source, puis
   `python3 scripts/check_plugins.py --sync`. Aujourd'hui : `regles-api.md`, et, pour
   `ts-general-creer-skill`, `questions-structuration.md`, `type-automatisation-ia.md`,
   `fiche-projet.md` et `scripts/tiptap.py` ; leur source est dans `ts-general-creer-projet`.
3. Monter la version dans `plugin.json` et dans `marketplace.json`. La description d'un plugin,
   dans l'un et l'autre, tient en 500 caractères : l'import claude.ai refuse le zip au-delà
   (« Plugin description must be at most 500 characters »), et le script le vérifie.
4. `python3 scripts/check_plugins.py --sync` recopie le plugin et le marketplace dans `chatgpt/`,
   sans `.mcp.json` ; puis `python3 scripts/check_plugins.py` doit répondre `OK`. Ne jamais
   modifier `chatgpt/` à la main.

### Mettre à jour les skills de cartographie, deslop et de processus

Les skills de cartographie, les skills deslop et les skills de processus ne s'écrivent pas ici.
Leur source est dans le dépôt `teamstarter`, `teamstarter-os/skills/<skill>/`, et
`teamstarter-os/tools/package_rpt_skill.py` y ajoute leurs scripts et catalogues génériques ; leur
version et leur source sont dans le `metadata` de leur frontmatter. Une modification faite ici
serait écrasée à la copie suivante.

Un skill de cartographie a une seule source pour ses deux variantes : le texte propre à un mode
y est entre deux lignes `<!-- mode: standalone -->` (ou `saas`) et `<!-- /mode -->`, et
`modes.yaml` donne à chaque variante sa description et les fichiers qu'elle laisse de côté. Le
script écrit dans chaque plugin la variante de son mode (`PLUGINS` du script) et refuse une
variante qui nomme encore les lieux de l'autre mode (`LEAKS`).

| Plugin | Skills, variante |
|---|---|
| `teamstarter-core` | deslop (3), processus (2), tels quels |
| `teamstarter-cartography-standalone` | `ts-general-rpt-setup`, `ts-general-check-process-cartography`, `ts-general-data-crawl`, `ts-general-rpt-observe`, `ts-general-rpt-file`, `ts-general-os-place`, `ts-general-rpt-context`, variante standalone |
| `teamstarter-cartography-saas` | `ts-general-check-process-cartography`, `ts-general-data-crawl`, `ts-general-rpt-observe`, `ts-general-rpt-file`, `ts-general-os-place`, variante saas |

Pour les mettre à jour :

1. Dans le dépôt `teamstarter` :
   `python3 teamstarter-os/tools/package_rpt_skill.py --marketplace <clone de ce dépôt>`
   remplace chaque `<plugin>/skills/<skill>/` déjà présent ici par la variante de son plugin, et
   laisse de côté un skill qu'un plugin ne déclare pas encore (l'ajouter est une décision prise
   ici, avec le tableau des skills de ce README). Pour relire une variante avant :
   `package_rpt_skill.py --skill <skill> --variant saas --stage <dossier>`.
2. Monter la version de chaque plugin qui a changé (dernier chiffre pour de nouvelles versions de
   skills déjà déclarés) dans son `plugin.json` et dans `marketplace.json`, puis
   `python3 scripts/check_plugins.py --sync`, qui recopie aussi les plugins dans `chatgpt/`.

Les sources publiques dont s'inspirent les skills deslop, avec la révision lue de chacune, sont
dans `teamstarter-os/skills/deslop-inspirations.yaml` du dépôt `teamstarter` ;
`teamstarter-os/tools/check_deslop_inspirations.py` dit lesquelles ont changé depuis. Le skill des
decks embarque une copie du script d'écriture et de ses listes (`SHARED` du script de
vérification).

Une PR qui ne fait que cela (nouvelles versions de skills déjà déclarés, version du plugin) est
mergée par la session qui l'ouvre, sans validation (Vincent, 2026-10-19). Un skill ajouté ou
retiré, ou un changement de la description du plugin, passe par une revue.

Pas de hook ni de dossier `bin/` : le chat claude.ai et ChatGPT ne les exécutent pas, et
claude.ai refuse un plugin qui a un `bin/` à sa racine. Pas de `mcpServers` dans `plugin.json` :
le connecteur se déclare dans `.mcp.json`, que la copie `chatgpt/` laisse de côté. Le script
vérifie les deux.
