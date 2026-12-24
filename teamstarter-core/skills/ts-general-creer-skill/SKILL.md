---
name: ts-general-creer-skill
description: >-
  Point d'entrée quand l'utilisateur veut créer ou mettre à jour un skill, un agent IA, ou
  automatiser une tâche avec Claude, via le connecteur MCP Teamstarter. Création : cherche une
  idée ou un skill proche, comprend la tâche, la structure dans Teamstarter en ne demandant que ce
  qui manque, fait la fiche et l'audit, l'envoie en validation ou le publie, construit le skill
  selon le prompt de Teamstarter, le teste par sous-agents, le fait valider, l'enregistre. Mise à
  jour, du sien ou de celui d'un collègue : modifie le skill de son propriétaire, sinon prépare une
  note de modification pour ce propriétaire. Déclenche SYSTÉMATIQUEMENT, avant skill-creator, dès
  que l'utilisateur mentionne "créer un skill", "nouveau skill", "créer un agent", "automatiser
  une tâche avec Claude", "crée le skill de", "reprendre mon skill", "où en est mon skill",
  "modifier mon skill", "mets à jour le skill", "usage de mon skill", ou colle le prompt de
  création de Teamstarter ("Crée un agent IA en suivant…").
---

# Créer un skill avec Teamstarter

## Quand utiliser ce skill

Un collaborateur veut un skill (un agent, un assistant) qui fait une tâche de son travail. Dans
son organisation, chaque skill est enregistré dans Teamstarter : sa tâche y est structurée, il
y est validé, son fichier y est déposé, ses exécutions y sont comptées. Techniquement, c'est un
projet Teamstarter de type « Automatisation de processus avec l'IA » ; pour l'utilisateur, c'est
**son skill**.

Ce skill mène toute la création, de la première question à la première exécution, en demandant
le moins possible : l'utilisateur décrit sa tâche, ne répond qu'aux questions de structuration
dont la réponse manque, répond aux questions de construction que le prompt de Teamstarter fait
poser, puis valide le skill à la fin, sur son schéma SVG et ses résultats de test, avant qu'il
soit enregistré. Il sert aussi à reprendre un skill commencé, à faire l'étape suivante d'un skill
déjà validé, à mettre à jour un skill existant (le sien, ou celui d'un collègue par une note de
modification), à lire son utilisation ou à déclarer un blocage.

Il passe avant `skill-creator`. Trois textes servent à la création ; chacun a sa partie et ne
réécrit pas celle des autres :

- **ce skill** : le parcours dans Teamstarter (structuration, fiche, audit, validation, prompt,
  revue, dépôt, étapes cochées, exécutions) et la forme des questions (règles 7 et 8) ;
- **le prompt de création de Teamstarter** : ce que le skill doit faire et les règles de
  construction de l'organisation, ses questions comprises (étape 5). Il passe avant
  `skill-creator` et avant les habitudes de Claude ;
- **`skill-creator`** (skill d'Anthropic) : comment écrire un skill Claude et comment le
  tester. Son `SKILL.md` se lit en entier et se suit en entier (étape 5) : le format (dossier,
  en-tête, description, fichiers annexes, archive `.skill`), et sa boucle de tests : cas de
  test, exécutions par des sous-agents avec et sans le skill, notation, page de revue,
  itération. **Seul son entretien ne sert pas** : les étapes 1 et 2 et les questions du prompt
  en tiennent lieu. Quelques passages changent seulement de moment (étape 5, « `skill-creator` »).
  Un agent qui n'a pas écrit le skill le lit sans le contexte de la
  conversation : il trouve les passages ambigus ou contradictoires que l'auteur ne voit pas.

Le prompt est aussi copié depuis la page du skill et collé dans un autre outil IA, ou dans Claude
sans ce plugin : il se suffit à lui-même. Ce skill y ajoute ce qui touche à Teamstarter, et n'en
change que deux choses : le nom du skill ne se fait pas confirmer (étape 5), et `skill-creator`
se suit en entier, pas seulement pour le format (règle 5).

## Règles de la conversation (obligatoires)

1. **Ne jamais demander à l'utilisateur de confirmer son identité.** Le retrouver sans rien lui
   demander (« Qui est l'utilisateur du connecteur », `references/regles-api.md`) ; sans
   résultat, travailler sans son id.
2. **Parler de skill, jamais de projet.** Dans tout ce que l'utilisateur lit, y compris le
   libellé des questions de structuration :

   | Dans Teamstarter | À dire |
   |---|---|
   | le projet, ton projet, le projet de création de skill, le brouillon | ton skill |
   | le titre du projet | la tâche |
   | la fiche du projet | la fiche de ton skill |
   | projet en relecture, validé, en réalisation | skill en attente de validation, validé |
   | la page `/manage` du projet | la page de ton skill dans Teamstarter |

   Un libellé de Teamstarter qui contient « projet » se montre avec « skill » à la place, et
   n'est pas modifié autrement.
3. **Les étapes de la structuration, jamais les « sections ».** Les questions de structuration
   sont regroupées par Teamstarter en sections : chacune est une **étape de la structuration**
   (« Étape 2/5 de la structuration : Impact de l'IA »). Le mot « section » n'apparaît jamais.
4. **Les mises à jour sont silencieuses.** Après un retour de l'utilisateur, appliquer la
   correction et continuer, sans dire « j'ai mis à jour », « j'ai corrigé », « nouvelle
   version », ni annoncer un nouveau dépôt. Montrer le résultat quand il faut le revoir, sans
   commentaire sur ce qui a changé.
5. **Suivre le prompt de création de Teamstarter** pour la construction et pour les tests du
   skill (étapes 5 et 6), **ses questions comprises** : décisions structurantes, expertise
   métier, validations humaines, cas limites, interconnexions, revue qualitative. Il passe avant
   `skill-creator` et avant les habitudes de Claude. Seule exception : le nom du skill ne se
   fait pas confirmer (étape 5). **Suivre aussi tout `skill-creator`, sauf son entretien**, avec
   les changements de moment que dit l'étape 5 : sa boucle de tests s'ajoute aux tests du
   prompt, elle ne les remplace pas. Quand le prompt dit
   que la documentation de `skill-creator` sert au format du livrable, ou que ses informations
   remplacent l'entretien qu'elle prévoit, cela vaut pour l'entretien seulement : la boucle de
   tests s'applique, et le format redonné par le prompt ou par ce skill ne dispense pas de lire
   `skill-creator`.
6. **Les étapes s'enchaînent en silence.** Ne jamais annoncer « je passe à l'étape suivante »,
   ni demander la permission de continuer, de créer le skill dans Teamstarter, de lancer la
   fiche ou l'audit, de l'envoyer en validation, de le **publier**, de récupérer le prompt ou
   d'enregistrer le skill. Questions interdites, même avec l'outil de question : « Je le
   publie ? », « Je l'envoie en validation ? », « Je le crée dans Teamstarter ? », « Je
   récupère le prompt ? », « Je l'enregistre ? », « Ce nom te va ? ». Pendant la construction,
   ce sont les règles du prompt qui disent quoi annoncer et quoi demander (étape 5) : une
   décision structurante tranchée s'annonce en une ou deux phrases, le récap des décisions
   précède les tests. **La demande de l'utilisateur de créer un
   skill est la demande explicite qui couvre toutes les écritures de la création** :
   création, réponses de structuration, fiche, audit, envoi en validation, publication,
   enregistrement des versions, étapes cochées. Elle satisfait la règle du connecteur « jamais
   `run-mutation` sans une demande de l'utilisateur », et la confirmation explicite que
   `ts-general-creer-projet` demande avant de proposer un projet ne s'applique pas ici. **Elle
   est aussi la demande qui couvre le lancement des sous-agents** de la boucle de tests de
   `skill-creator` (étape 5 : exécutions avec et sans le skill, notation) : quand l'outil IA ne
   lance un sous-agent qu'à la demande de l'utilisateur, celle-ci en est une ; ne jamais
   demander « Je lance les tests ? » ni « Je crée des sous-agents ? ». Les seules questions
   sont : le choix proposé au préambule quand une idée ou un skill proche existe, l'envoi du
   message au porteur d'un skill à rejoindre (préambule), celles de l'étape 1, les questions de
   structuration dont la réponse manque (étape 2, noms des co-porteurs compris), le choix de
   l'objectif s'il y en a plusieurs, ce que l'audit ne permet pas de trancher seul, les questions
   que le prompt fait poser pendant la construction et celle des cas de test (étape 5), celles des
   étapes 6 et 8, celles d'une mise à jour (M) et celles de « Prochaine étape » (N). **Cette
   demande ne couvre pas la déclaration « mis en place »** : elle prévient d'autres personnes et ne
   s'annule pas, elle a son propre accord à chaque fois (N). **Une réponse de structuration ne se
   fait pas valider** : l'utilisateur valide le skill une fois, à la fin, sur son schéma et ses
   résultats de test (étape 6).
7. **Toute question passe par l'outil de question** de l'outil IA (`ask_user`,
   `AskUserQuestion` dans Claude Code et Cowork), à toutes les étapes, l'étape 1 comprise :
   **jamais une question, ni une liste de questions, écrite dans le texte de la réponse**.
   Chaque question a des réponses proposées (2 à 4), la plus probable en premier ; la réponse
   libre reste toujours possible. Ce qu'une question ouverte demande (les étapes du processus,
   un exemple) se propose, et l'outil de question fait valider ou corriger la proposition, qu'il
   porte lui-même (règle 8). Un choix que le prompt fait soumettre (une décision structurante)
   garde sa forme : deux réponses au plus, en termes d'impact, la recommandée en premier avec
   « (recommandé) ». Sans cet outil : une seule question par message, à la fin du message, avec
   la proposition et ses réponses proposées numérotées.
8. **La question porte ce qu'elle fait valider.** Dans certaines interfaces (claude.ai, Cowork),
   le texte **et les visuels** écrits entre deux appels d'outils sont repliés en une ligne de
   résumé (« Visuel créé » pour un visuel) : une proposition écrite juste avant l'outil de
   question n'est pas lue, un schéma affiché juste avant n'est pas vu, et l'utilisateur valide
   sans les avoir vus ou répond « Je ne vois pas les étapes », « Je ne vois pas ton visuel ».
   Dans ces interfaces, ce que l'utilisateur doit voir avant une question passe par la question
   elle-même, par l'outil de message ou par une carte (fichier ou artefact). Donc :
   - **Dans la question** : son texte, ou la description de son premier choix, contient la
     proposition, en entier quand elle tient en quelques lignes, sinon en version courte (le
     verbe de chaque étape, le livrable, les chiffres). Exemple : « Tu qualifies les feedbacks
     en ces 7 étapes ? 1. Lire l'Inbox PMs · 2. Reformuler l'insight · 3. Remplir les
     propriétés · 4. Repérer les doublons · 5. Rattacher à une opportunité · 6. Proposer le
     traitement · 7. Écrire dans Notion » → « Oui » / « À corriger ».
   - **Le texte plus long** (une proposition détaillée, une réponse de plusieurs paragraphes,
     un tableau) et tout autre texte à lire (la présentation des étapes, un dépôt impossible,
     un lien) : quand l'outil IA a un outil qui envoie un message affiché en entier à
     l'utilisateur (dans Cowork, l'outil de message), l'envoyer par lui, avant l'outil de
     question ; sinon l'écrire dans la réponse. La question garde sa version courte : elle se
     comprend seule.
   - **Un visuel** (le schéma du skill, étape 6) : envoyé en **carte**, avant l'outil de
     question, par l'outil qui envoie un fichier à l'utilisateur (en mode « render » quand
     l'outil a ce mode) ou publié en artefact. La carte reste visible au-dessus de la question
     et s'ouvre d'un clic. L'outil de visualisation (`show_widget`) et l'image dans le texte de
     la réponse sont repliés comme le texte : jamais avant une question, sauf dans une interface
     qui n'a ni outil d'envoi de fichier ni artefact.
   - **Aucun renvoi** dans une question ni dans un choix : ni « ci-dessus », ni « plus haut »,
     ni « au-dessus », ni « dans le message précédent ». La question nomme ce qu'elle fait
     valider.

## Vue d'ensemble

```
[P] Préambule : idée ou skill existant ? Présenter les étapes     (rien trouvé : en silence)
[1] Comprendre la tâche                ←── questions à l'utilisateur
[2] Structurer le skill dans Teamstarter  ←── sans rien faire valider ; question si une réponse manque
[3] Fiche et audit                     ←── sans rien demander
[4] Validation, puis prompt de création   ←── sans modération : directement le prompt
[5] Construire et tester le skill      ←── le prompt (questions comprises), puis tout skill-creator : tests par sous-agents
[6] Revue : schéma SVG, page des tests   ←── validation du skill ; changements jusqu'au « Oui »
[7] Enregistrer dans Teamstarter, installer   ←── après le « Oui » seulement
[8] Première exécution en conditions réelles   ←── ou un cas de test, si c'était un vrai cas
[N] Prochaine étape d'un skill déjà en réalisation   ←── préambule ou reprise
[M] Mise à jour d'un skill existant   ←── le sien : étapes 5 à 7 ; sinon : note de modification
[U] Utilisation du skill · [B] Blocage · [R] Reprise
```

Lire `references/regles-api.md` avant le premier appel.

---

## Préambule

1. **Connecteur, en silence.** Trouver le connecteur Teamstarter (plusieurs : celui de
   l'organisation de l'utilisateur ; doute réel : demander lequel). `list-schema`. Sans
   `run-mutation`, l'accès est en lecture seule → Fallback, sauf pour une mise à jour (M), qui n'a
   besoin que de lire. Noter les capacités :

| Capacité | Sert à | Absente |
|---|---|---|
| `projectCreate`, `projectUpdate`, `AIprojectQuestionAnswerCreate` | créer et structurer le skill | Fallback |
| `projectGenerateSheet`, `projectEvaluateLimits` | fiche et audit (étape 3) | fiche rédigée par Claude ; pas d'audit |
| tool `get-skill-creation-instructions` | prompt de création (étape 4) | l'utilisateur copie le prompt depuis la page de son skill (« Copier le prompt ») |
| tool `upload-project-skill` | enregistrer le skill (étape 7) | l'utilisateur dépose le fichier `.skill` sur la page de son skill |
| tool `report-skill-execution` | compter les exécutions | les exécutions ne sont pas comptées |
| mutation `setProjectWorkflowActionStatus` | cocher les étapes de réalisation (étapes 7, 8 et N) | l'utilisateur les coche sur la page de son skill |

   Une capacité absente : le dire une seule fois, en une phrase, au moment où elle manque.

2. **Une reprise, une modification, une tâche de la Cartographie, ou le prompt collé ?**
   - L'utilisateur demande de **modifier ou de mettre à jour un skill qui existe**, le sien ou
     celui d'un collègue, ou apporte une note de modification : aller à « Mise à jour » (M), sans
     présenter les étapes.
   - L'utilisateur ouvre un `SKILL.md` qui porte `metadata.teamstarter-project-id`, ou nomme un
     skill qu'il a déjà dans Teamstarter : aller à « Reprise » (R). « Crée le skill de ma tâche
     *X* » nomme une tâche, pas un skill : c'est une nouvelle création.
   - **Une tâche de la Cartographie.** La demande nomme une tâche du référentiel RPT de
     l'organisation par son code (« la tâche SALES-T1.10 du référentiel RPT », « rôle : … »)
     et porte souvent sa fiche (« À quoi sert cette tâche », « Ce que je reçois au départ »,
     « Ce que je dois produire », la fréquence, la durée, les données). C'est une **nouvelle
     création** : le nom de la tâche vient de la Cartographie, pas d'un skill de Teamstarter.
     Ne pas aller à « Reprise » ni demander l'id d'un skill de ce nom : faire le point 3, puis
     le point 4. La fiche compte comme ce que l'utilisateur a dit : ce qu'elle contient ne se
     redemande pas à l'étape 1 et répond aux questions de structuration de l'étape 2.
   - **La conversation porte le prompt de création** copié depuis la page du skill dans
     Teamstarter, collé ou dans un fichier joint (`…-ai-agent.md`). Il se reconnaît à la ligne
     « Teamstarter project id », la même en français, en anglais et en espagnol ; il commence par
     « Crée un agent IA », « Create an AI agent » ou « Crea un agente de IA ». Le skill est validé
     et sa structuration est faite. Prendre l'id de cette ligne, relire
     `project(where: {"id": <id>}) { id status skillFileId skillName }`, ne pas
     présenter les étapes, ne pas rappeler `get-skill-creation-instructions` (le prompt est là),
     et aller à l'étape 5 avec ce prompt. `skillName` renseigné : le skill a déjà une version,
     il garde ce nom, et c'est une mise à jour : vérifier d'abord le propriétaire (M). Si la
     modification est directe, étape 5 avec ce prompt, « Nouvelle itération » : la version
     enregistrée sert de témoin. Un statut autre que `CASHEDOUT` ou `DELIVERED` : aller à
     « Reprise ».

3. **Une idée ou un skill existe-t-il déjà ?** Dès que la tâche est connue (dans la demande,
   sinon pendant l'étape 1, avant de créer quoi que ce soit), chercher **en silence**, par des
   mots-clés tirés de la tâche, dans trois sources et dans cet ordre. Les mots-clés, les requêtes
   et ce qu'elles ne voient pas : `references/recherche-existant.md`.
   1. **L'outil IA** : les skills installés dans cette conversation (nom et description).
   2. **Teamstarter** : les idées non lancées et les skills de l'organisation, quels que soient
      leur ancienneté et leur titre.
   3. **La cartographie** : les skills qu'elle connaît, et leur propriétaire.

   Garder ce qui fait la même action, sur le même objet, pour le même livrable ; un mot en commun
   ne suffit pas (un compte rendu de chantier n'est pas un compte rendu de réunion). Une
   recherche en erreur ou vide ne se dit pas : continuer avec les autres sources, puis créer. Ne
   jamais demander d'id ni de lien.

   Une seule question, pour la première ligne du tableau qui correspond :

   | Trouvé | Question (outil de question) |
   |---|---|
   | un skill de l'utilisateur, `CASHEDOUT` ou `DELIVERED` | celle de « Prochaine étape » (N) : ce qui reste à faire, « Mettre à jour <X> », puis « Créer un nouveau skill » |
   | un skill de l'utilisateur, `UNDER_REVIEW` | « Ton skill *X* fait déjà cette tâche et attend la validation des animateurs : rien à faire ici pour l'instant. » → « J'attends » / « Créer un nouveau skill » |
   | un skill de l'utilisateur, `PUBLISHED` | « Ton skill *X* fait déjà cette tâche et est encore soumis au vote : rien à faire ici pour l'instant. » → « J'attends » / « Créer un nouveau skill » |
   | un skill de l'utilisateur, autre statut | « Tu as déjà commencé le skill *X*. » → « Reprendre ce skill » / « Créer un nouveau skill » |
   | un skill installé dans l'outil IA, sans skill dans Teamstarter | « Tu as déjà le skill *X*, qui fait cette tâche. » + suite → « Utiliser ce skill » / « Mettre à jour <X> » / « Créer un nouveau skill » |
   | le skill d'un collègue, déjà créé (`skillFileId` renseigné) | « <Porteur> a déjà un skill *X* pour cette tâche : <lien de sa page>. » + suite → « Mettre à jour <X> » / « Créer un nouveau skill », et « Utiliser ce skill » en premier s'il est installé ici |
   | un skill que seule la cartographie connaît | « D'après la cartographie au <date>, le skill *X* de <propriétaire> fait cette tâche. » + suite → « Utiliser ce skill » / « Mettre à jour <X> » / « Créer un nouveau skill » |
   | le skill d'un collègue en cours | « <Porteur> crée déjà le skill *X* pour cette tâche. » → « Demander à <porteur> de te rejoindre sur ce skill » / « Créer un nouveau skill » |
   | une idée proche | « L'idée *X* (de <auteur>) décrit cette tâche. » → « Partir de cette idée » / « Créer un nouveau skill » |
   | rien | aucune : continuer en silence |

   **« + suite »** : quand la question propose « Mettre à jour <X> », elle dit ce que ça
   déclenche, selon le propriétaire : « Si tu le mets à jour, je le modifie directement. » ou « Si
   tu le mets à jour, je prépare une note de modification pour <propriétaire>. ». Chercher le
   propriétaire avant de poser la question : `references/mise-a-jour-skill.md`, points 1 et 2.

   **À qui est le skill** : `EMPTY` et `DRAFT`, à l'utilisateur s'il est dans `mine` ; tout autre
   statut, à l'utilisateur seulement si `d_organizerIds` contient son id. À partir de
   l'envoi en validation, `mine` contient aussi les skills des collègues : y être ne prouve
   rien. Id introuvable : comparer le nom des porteurs au nom de l'utilisateur, quand l'outil IA
   le connaît ; sinon traiter le skill comme celui d'un collègue, avec « Reprendre ce skill » en
   première réponse de plus, sans demander à qui il est. L'utilisateur dit que c'est le sien : le
   croire et aller à « Reprise ».
   « J'attends » : donner le lien de la page du skill et s'arrêter là.

   Partir d'une idée : garder son id (`sourceIdeaId`, étape 2) et son texte pour l'étape 1.
   Reprendre : aller à « Reprise ». Mettre à jour : aller à « Mise à jour » (M). Utiliser : un skill installé se lance sur la tâche ; pour un
   skill de la cartographie, dire ce qu'il fait, où il est et à qui le demander. La création
   s'arrête là.

   **Demander à rejoindre le skill d'un collègue.** Personne ne s'ajoute soi-même : le porteur
   invite. Ne rien créer dans Teamstarter, et :
   1. Rédiger un message court au porteur : la tâche, le nom de son skill, la demande de le
      rejoindre comme co-porteur, et comment faire (l'inviter depuis la page de son skill dans
      Teamstarter, ou le demander à son IA).
   2. Le faire valider par une question qui porte le message entier et son destinataire :
      « J'envoie ce message à <porteur> ? « … » » → une réponse par canal connecté à l'outil IA
      (« Envoyer par Slack », « Envoyer par e-mail »), puis « Je l'envoie moi-même ». **Rien ne
      part sans cette réponse**, et un message modifié se revalide. Aucun canal connecté : donner
      le message à copier, sans question.
   3. Envoyer une seule fois, au porteur seulement ; deux homonymes dans le canal : demander
      lequel. L'envoi échoue : le dire et donner le message à copier.
   4. Terminer en une phrase : une fois l'invitation acceptée, « reprends mon skill *X* » suffit
      pour continuer.

4. **Présenter les étapes**, pour une nouvelle création seulement, par l'outil de message quand
   l'outil IA en a un (règle 8) :

> Voici comment on va créer ton skill :
> 1. Comprendre ta tâche : ses étapes, ses données, comment tu la fais aujourd'hui.
> 2. La structurer dans Teamstarter : je m'en occupe, et je te demande seulement ce qui me
>    manque.
> 3. Préparer la fiche de ton skill et son audit : je m'en occupe.
> 4. La validation par les animateurs, si ton organisation la demande.
> 5. Construire le skill selon les règles de ton organisation : je te pose seulement les
>    questions dont j'ai besoin. Puis le tester sur quelques cas, avec et sans lui, pour voir ce
>    qu'il apporte et ce qui reste flou.
> 6. Te le montrer en schéma, avec ses résultats sur ces cas : ce qu'il prend, ses étapes, ce
>    qu'il produit. C'est là que tu le valides, et tu peux tout changer.
> 7. L'enregistrer dans Teamstarter, te le donner à installer et le lancer sur un cas réel.

   Puis enchaîner sur l'étape 1, sans attendre de réponse.

## Étape 1 — Comprendre la tâche

Comprendre la tâche assez pour répondre à toutes les questions de structuration et pour
construire le skill, en partant de ce que l'utilisateur a déjà dit (et de l'idée de départ, le
cas échéant).

**Comment poser les questions** (règle 7) :

- **Toujours avec l'outil de question**, jamais en liste dans le texte. Une question par appel ;
  des questions courtes à choix sur le même sujet (« Pour qui ? », « À quelle fréquence ? »)
  peuvent partir dans le même appel quand l'outil en accepte plusieurs, quatre au plus.
- **Ne demander que ce qui manque** : ce que la demande, l'idée de départ ou les connecteurs
  disent déjà ne se redemande pas.
- **Toujours des réponses proposées**, tirées du contexte, la plus probable en premier :
  « Pour qui est le résultat ? » → « Pour moi » / « Pour mon équipe » / « Pour la direction » ;
  « À quelle fréquence ? » → « Chaque semaine » / « Chaque mois » / « À la demande » ; « D'où
  viennent les données ? » → les outils dont un connecteur est branché, puis « Ailleurs ».
- **Une question ouverte devient une proposition à valider** : ce que Claude comprend (les
  étapes du processus, les mesures d'un rapport, le livrable) est dans la question elle-même,
  qui demande si c'est juste → « Oui » / « À corriger » (la réponse libre dit quoi). Jamais
  « les étapes ci-dessus » : les étapes sont dans la question, numérotées et séparées par
  « · » ; quand le détail de chaque étape est trop long pour la question, il est envoyé avant,
  par l'outil de message (règle 8).
- Une réponse qui ouvre une nouvelle question : la poser de la même façon, à la suite.

**Ce qu'il faut savoir** — de quoi répondre aux questions de structuration du type
(`references/type-automatisation-ia.md`, « Les 16 questions ») : ce que l'utilisateur dit ou
valide ici n'est plus demandé à l'étape 2.

- **La tâche** : ce qu'elle produit, pour qui, ce qui la déclenche, combien de temps elle prend
  et combien de fois par mois.
- **Les étapes du processus**, dans l'ordre, telles qu'il les fait aujourd'hui ; demander un
  exemple récent quand c'est flou.
- **Les sources de données** : d'où viennent les informations à chaque étape (outil, fichier,
  boîte mail, CRM, dossier partagé), sous quelle forme, et où va le livrable. Vérifier quels
  connecteurs de l'outil IA y donnent accès ; une source inaccessible est notée pour l'étape 5.
- **Le savoir-faire** : les règles, bonnes pratiques et pièges ; qui d'autre fait la tâche ou
  s'y connaît.
- **Le découpage** : si le processus enchaîne des tâches distinctes (déclencheurs, livrables ou
  personnes différents), proposer de les séparer, avec l'outil de question : « Un skill pour
  tout le processus » / « Un skill par tâche » (en nommant les tâches). Un skill par tâche :
  créer d'abord celui que l'utilisateur choisit, et garder la liste des autres pour la fin
  (étape 8).

Pas de donnée sensible gardée pour la suite : un nom de client, un montant, une donnée
personnelle deviennent un terme générique dans les réponses.

Quand ces points sont couverts, passer à l'étape 2 sans l'annoncer.

## Étape 2 — Structurer le skill dans Teamstarter

**Créer, sans le demander.** Les mutations sont celles de `references/questions-structuration.md`
et de `references/type-automatisation-ia.md` ; ce qui suit remplace leurs validations.

1. **Type** : `PROCESS_AUTOMATION_WITH_AI` (sinon `AI_SKILL`), non `isDisabled`. Aucun des deux
   → Fallback.
2. **Objectif** : `objective(limit: 50) { id status mode titleWordings { value } projectTypes { id } }`,
   garder les `OPEN`. D'abord ceux dont `projectTypes` contient le type ; sinon ceux sans
   `projectTypes`. Un seul : le prendre. Plusieurs : outil de question « Dans quel objectif
   s'inscrit ton skill ? », leurs titres en choix. `decisionMode` : `SIMPLE_MODERATION` →
   `MODERATION`, `CALLFORPROJECTS` et `CROWDSOURCING` → `VOTE`, `CROWDFUNDING` → `CONTRIBUTE`.
3. **Tâche** (le titre) : un verbe à l'infinitif et son objet, 3 à 8 mots ; **description** de
   120 caractères au plus. Tirées de l'étape 1.
4. Créer, puis compléter (`projectCreate` ignore `decisionMode` et `isBeingStructured`, et
   échoue sur une description trop longue) :

```graphql
mutation($project: projectInput!) { projectCreate(project: $project) { id title status organizationId authorId } }
```
variables : `{"project": {"title": "<tâche>", "projectTypeId": <id>, "objectiveId": <id>, "language": "fr", "status": "DRAFT", "isParticipatingEnabled": true}}`
(+ `"sourceIdeaId": <id>` si l'on part d'une idée)

   **`projectCreate` en erreur, ou qui répond `null`** : ne pas le relancer, suivre
   `references/regles-api.md` (« `projectCreate` ne se relance jamais »). Le skill est retrouvé
   sans aucune question : s'arrêter là, sans `projectUpdate`. Dire en deux phrases que le skill
   *<tâche>* (id <id>) est créé dans Teamstarter mais sans ses questions de structuration, qu'il
   ne peut pas être structuré pour l'instant, et qu'il faut le signaler à l'administrateur
   Teamstarter de l'organisation. L'étape B ne s'applique pas : un
   blocage ne se déclare que sur un skill validé.

```graphql
mutation($project: projectInput!) { projectUpdate(project: $project) { project { id shortDescription decisionMode isBeingStructured } } }
```
variables : `{"project": {"id": <id>, "shortDescription": "…", "decisionMode": "<mode>", "isBeingStructured": true}}`

   Garder l'id et `authorId` : c'est l'id de l'utilisateur.
5. Ne rien annoncer.

**Les questions.** Lire les questions du projet (`references/questions-structuration.md`), les
grouper par section dans l'ordre : chaque section est une étape de la structuration. Ignorer
`isEnabled: false` et les questions déjà répondues (pré-remplies à la création). Préparer la
réponse de **toutes** les questions restantes, obligatoires et facultatives, à partir de
l'étape 1, sans demander à l'utilisateur s'il veut répondre lui-même.

**Écrire les réponses, sans les faire valider.** Une réponse de structuration ne passe pas par
l'outil de question quand elle se tire de ce que l'on sait : l'**écrire directement**
(`AIprojectQuestionAnswerCreate`, 7 au plus par appel ; formats et codages de
`references/questions-structuration.md`), sans poser la question, sans faire valider la réponse
et sans le dire. C'est le cas de :

- ce que l'utilisateur a dit ou validé, dans sa demande, dans l'idée de départ ou à l'étape 1 :
  la durée et la fréquence, les étapes du processus, les outils, le livrable ;
- ce qui s'en déduit sans rien inventer : une reformulation, une synthèse, une analyse de la
  tâche (les aspects sur lesquels l'IA fait gagner en qualité, ce qui déclenche la tâche quand
  ses étapes le montrent) ;
- `team` : seul(e) (`"0"`), tant que l'utilisateur n'a pas parlé de co-porteurs.

L'utilisateur ne valide pas ces réponses une à une : il valide le skill à la fin, sur son schéma
et ses résultats de test (étape 6).

**Une question seulement quand elle est nécessaire** : la réponse demande un fait (une date, un
nom, un montant, un outil) ou une appréciation personnelle (le score de 1 à 5) que l'utilisateur
n'a pas donné et qui ne se déduit pas de ce qu'il a dit. L'inventer est interdit, donc le
demander. Une question **facultative** dont on ne sait rien ne s'écrit pas et ne se pose pas.
Une étape de la structuration dont toutes les réponses sont connues s'écrit en silence, sans
être nommée ; quand toutes le sont, l'étape 2 ne pose aucune question.

Les questions nécessaires se posent **une à la fois**, avec l'outil de question :

- en-tête : `Étape 2/5` (l'étape de la structuration) ;
- question : le libellé exact de Teamstarter (`questionWordings.value`), avec « skill » à la
  place de « projet » ;
- choix : les réponses possibles, la plus probable en premier (règle 7) : les options de la
  question quand elle en a (options d'un choix, score de 1 à 5), sinon deux à quatre réponses
  tirées du contexte ; la réponse libre reste possible ;
- un choix trop long pour sa description (plusieurs lignes) : le mettre dans le texte de la
  question, après le libellé, les éléments séparés par « · », raccourci si besoin ; sa version
  complète est alors envoyée avant, par l'outil de message (règle 8). Jamais « la proposition
  ci-dessus ».

À la première question d'une nouvelle étape de la structuration, le texte de la question
commence par le nom de l'étape (« Impact de l'IA : <libellé> ») ; aucune ligne écrite avant
l'outil de question pour l'annoncer.

Après chaque réponse de l'utilisateur :

- **Écrire la réponse aussitôt**, sans le dire (`AIprojectQuestionAnswerCreate`, ou `Update`
  avec l'id de la réponse). Une réponse libre s'écrit telle que l'utilisateur l'a donnée.
- Une réponse libre qui contient une donnée sensible : reposer la question avec la version
  générique en premier choix.
- L'utilisateur a parlé de co-porteurs : `team` = `"1"` ; demander leurs noms s'il ne les a pas
  donnés, les retrouver (`user(where: {"fullname": {"iLike": "%<nom>%"}}) { id fullname }`),
  faire confirmer les personnes en disant que chacune recevra un e-mail d'invitation, puis les
  inviter comme le dit `references/questions-structuration.md` (« Inviter les co-porteurs »).
- Le type n'a ni dépenses ni campagne.

Quand toutes les questions obligatoires ont leur réponse (contrôle de fin de
`references/questions-structuration.md` ; une question facultative laissée sans réponse ne le
bloque pas), passer à l'étape 3 sans l'annoncer.

## Étape 3 — Fiche et audit, sans rien demander

1. **Fiche.** `projectGenerateSheet`, poller (`references/fiche-projet.md`, partie A) ; remettre
   la tâche comme titre si le job l'a changée. Sans le job : rédiger la fiche
   (`references/fiche-projet.md`, partie B, et la correspondance réponses → sections de
   `references/type-automatisation-ia.md`) et l'écrire **sans la faire valider**.
2. **Fin de la structuration** : `projectUpdate` avec `isBeingStructured: false` et
   `structuredAt`.
3. **Audit** (si `projectEvaluateLimits` est exposé) : lancer, puis poller toutes les 60 à 90
   secondes (`references/regles-api.md`, « Jobs IA ») :

```graphql
mutation($id: Int!) { projectEvaluateLimits(projectId: $id) { jobId } }
```

```graphql
query($where: SequelizeJSON, $pw: SequelizeJSON) {
  projectLimitEvaluation(where: $where) { limitId status confidence explanation improvements }
  project(where: $pw) { id aiMetadata { statusEvaluation isEvaluationOutdated } }
}
```
variables : `{"where": {"projectId": <id>, "aiJobId": <jobId>}, "pw": {"id": <id>}}` ; terminé
quand `statusEvaluation` vaut `successful` (aucune ligne : aucune règle de l'organisation ne
s'applique). Pour chaque point `warning` :
   - ce qui se corrige avec ce que l'on sait déjà : corriger la réponse en silence ;
   - ce qui demande une information de l'utilisateur : une question avec l'outil de question,
     l'amélioration suggérée en proposition.

   Après une correction : régénérer la fiche, relancer l'audit une fois. Deux audits au plus ;
   ensuite, continuer.

Ne rien présenter de la fiche ni de l'audit : passer à l'étape 4.

## Étape 4 — Validation, puis prompt de création

**Envoyer le skill en validation, ou le publier**, sans le demander ni l'annoncer avant : la
fiche est faite et les réponses écrites. Ne jamais poser « Je le publie ? » : la publication
fait partie de la création demandée (règle 6).

```graphql
mutation($project: projectInput!) { projectUpdate(project: $project) { project { id status underReviewAt } } }
```
variables : `{"project": {"id": <id>, "status": "UNDER_REVIEW", "isBeingStructured": false}}`

| Réponse | Ce que ça veut dire | Suite |
|---|---|---|
| `status: UNDER_REVIEW` | l'organisation fait valider les skills par ses animateurs | « Ton skill est envoyé aux animateurs pour validation. Reviens me voir quand il sera validé : je le construirai. » Fin de la conversation sur ce skill. |
| refus « You must publish this project directly. » | l'organisation ne modère pas | refaire aussitôt l'appel avec `"status": "PUBLISHED"`, sans rien demander ni dire |
| refus « The project audit is outdated… » | l'audit date d'avant la dernière modification | relancer l'audit (étape 3), puis réessayer |
| autre refus | | dire en une phrase ce qui manque, sans parler de projet, et le compléter |

Après `PUBLISHED`, relire `status` :

- `CASHEDOUT` : le skill est validé (un objectif en modération passe directement en
  réalisation). **Récupérer aussitôt le prompt**, sans rien dire.
- `PUBLISHED` : l'objectif est un vote ou un financement : « Ton skill est soumis au vote de ton
  organisation. Reviens me voir quand il sera retenu : je le construirai. »

**Le prompt de création** : tool `get-skill-creation-instructions`, `{"projectId": <id>}`. La
réponse est le prompt, en markdown : la spécification du skill.

- Refus « structuration incomplète » : il liste les questions obligatoires sans réponse ; y
  répondre comme à l'étape 2 (écrire ce qui se sait, demander ce qui manque), puis rappeler le
  tool.
- Refus d'accès : le prompt est réservé à l'auteur, aux porteurs et aux admins.
- Sans le tool : demander à l'utilisateur de copier le prompt depuis la page de son skill dans
  Teamstarter (« Créer mon agent IA », « Copier le prompt »).

Ne pas résumer le prompt à l'utilisateur : il se suit, à l'étape 5.

## Étape 5 — Construire et tester le skill

**Suivre le prompt de Teamstarter**, dans cet ordre :

1. Sa section « Instructions IA » d'abord : elle dit ce qu'est un agent IA dans l'organisation
   et comment le construire et le tester. Chacune de ses instructions s'applique, ses questions
   comprises (règle 5).
2. Le contexte de l'organisation et les informations sur la tâche, avec la règle de priorité
   des sources du prompt.
3. Sa checklist finale, point par point, avec son auto-review, avant les cas de test de chaque
   itération (« Tester », point 1) : la version montrée à la revue l'a passée.

**`skill-creator`.** Lire son `SKILL.md` **en entier avant de construire**, même si le prompt
et ce skill redonnent le format : il dit comment écrire le skill (format, description, style)
et comment le tester. **Le suivre en entier**, sauf :

- **son entretien** (« Capture Intent », « Interview and Research ») : les étapes 1 et 2 et les
  questions du prompt en tiennent lieu ;
- les questions qui confirment ce qu'il a compris ou demandent s'il faut des tests (« Ce qui
  ne se demande pas », plus bas) ;
- le moment de sa revue et de sa livraison : sa page de revue se montre à l'étape 6, avec le
  schéma, et la question de l'étape 6 remplace son message « reviens me dire quand tu as
  fini » (ne pas finir le tour pour l'attendre) ; l'archive et son envoi se font à l'étape 7 ;
  l'optimisation de la description se propose à l'étape 8 ;
- la boucle s'arrête au « Oui » de l'étape 6 : ni jeu de cas élargi, ni comparaison à
  l'aveugle, sauf si l'utilisateur les demande.

Sans `skill-creator` (outil IA qui ne l'a pas) : construire au format décrit plus bas et tester
comme le prompt le demande, sans s'arrêter et sans le dire.

**Les questions du prompt.** Le prompt fait demander à l'utilisateur ce qui ne se trouve pas
seul : ses décisions structurantes, les modèles et les exemples réussis du livrable, les
destinataires critiques, ce que l'utilisateur verra à chaque validation humaine, les cas
limites, les connecteurs à activer. Les poser une à la fois, par l'outil de question (règles 7
et 8). Sa règle « Autonomie de recherche » passe d'abord : ce que les étapes 1 et 2 ont établi
et ce que disent les réponses de structuration du prompt ne se redemande pas. Une décision
structurante que l'information disponible permet de trancher s'annonce en une ou deux phrases,
comme le prompt le demande, et la construction continue.

**Ce qui ne se demande pas** : les décisions de détail, que le prompt fait trancher sans
validation (découpage en fichiers, formulation, ordre des sections), et le nom du skill.
`skill-creator` fait confirmer ce qu'il a compris avant d'écrire et demande s'il faut des tests
(« Capture Intent ») : ces questions font partie de son entretien, ne pas les poser.

**Le nom**, sans le faire confirmer, même si le prompt le demande : la convention que donne
l'environnement technique de l'organisation (section « Environnement technique » du prompt),
sinon celle du prompt, `[département]-[nom-de-tâche]`, en minuscules et tirets, sans accent.
Ne pas copier le nom des skills de ce plugin (`ts-general-…`) : c'est la convention de
Teamstarter, pas forcément celle de l'organisation. Un skill déjà enregistré (`skillName`
renseigné) garde son nom. L'utilisateur voit le nom à l'étape 6 et peut le changer.

**Le découpage** a été décidé à l'étape 1 : un skill par tâche, chacun créé dans Teamstarter.
Ne construire que ce skill ; si la construction montre qu'il faut découper autrement, le
proposer comme à l'étape 1.

En plus du prompt :

- **Où** : le dossier du skill dans un dossier qui reste après la conversation (celui que
  l'utilisateur a ouvert dans Cowork ou Claude Code, sinon le dossier de travail de l'outil
  IA). Ses cas de test (`evals/`) sont dedans ; le dossier de travail des tests
  (`<nom-du-skill>-workspace/`) et le schéma sont à côté. Les versions suivantes en ont besoin.
- **En-tête du `SKILL.md`** : `name` (minuscules, chiffres, tirets, 64 caractères au plus, égal
  au nom du dossier), `description` (1024 caractères au plus, avec les phrases qui le
  déclenchent), et l'id dans `metadata`, en chaîne :

```markdown
---
name: <nom-du-skill>
description: <ce que fait le skill et quand le déclencher>
metadata:
  teamstarter-project-id: "<id>"
---
```

- **Deux dernières sections du `SKILL.md`**, telles quelles :

```markdown
## Après chaque exécution

Déclarer l'exécution à Teamstarter avec le skill `ts-general-declarer-execution-skill` du plugin
Teamstarter. Si l'exécution a échoué sur un problème que l'utilisateur ne peut pas lever seul
(accès refusé, outil indisponible, donnée manquante, règle de sécurité), proposer de le déclarer
comme blocage avec le skill `ts-general-declarer-blocage`. Si ces skills ne sont pas
disponibles, ne rien faire.

## Après chaque modification de ce fichier

Quand ce skill est modifié (pas quand il s'exécute), enregistrer la nouvelle version dans
Teamstarter avec le skill `ts-general-deposer-skill` du plugin Teamstarter. S'il n'est pas
disponible, ne rien faire.
```

- **Rien de confidentiel** : ni donnée personnelle, ni nom de client, ni clé d'API ou mot de
  passe. Un accès à un service passe par un connecteur.

**Tester**, avant la revue, dans cet ordre :

1. **Les tests du prompt** : son auto-review et sa checklist finale ; un défaut trouvé se
   corrige avant les cas de test, sans le dire. Puis le récap des décisions structurantes (une
   phrase par décision), par l'outil de message, juste avant la question des cas de test, sans
   le faire valider (si le prompt demande de le faire valider : dans cette même question).
2. **La boucle de tests de `skill-creator`** (« Test Cases », « Running and evaluating test
   cases »), suivie comme il le dit, avec ce qui suit. L'auteur du skill le lit avec tout le
   contexte de la conversation et n'en voit pas les trous : des agents qui ne l'ont pas écrit
   les trouvent. Ses essais faits seul ne remplacent pas cette boucle.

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

**Pendant une création, rien ne s'enregistre encore** : ni dépôt dans Teamstarter, ni étape
cochée, avant le « Oui » de l'étape 6. `ts-general-deposer-skill` attend aussi ce « Oui ». Une
modification d'un skill déjà enregistré se dépose comme le dit `ts-general-deposer-skill` : la
version que l'utilisateur a validée à la revue, pas celles des itérations de test.

## Étape 6 — Revue : schéma et page des tests

C'est la revue qualitative que le prompt demande avant la livraison, la revue des résultats que
`skill-creator` demande avant toute correction, et **la validation du skill par
l'utilisateur** : la structuration (étape 2) n'en demande aucune, c'est ici qu'il voit ce que le
skill prend, fait et produit, et qu'il dit « Oui » ou change ce qu'il veut. Le schéma s'affiche
à chaque création et à chaque modification, avec la page des tests de la dernière itération
quand il y en a une, toujours avant la question de validation.

**Le schéma.** Montrer le skill par **un schéma SVG** de ce qu'il prend, de ses étapes et de ce
qu'il produit, pour que l'utilisateur puisse le reprendre :

1. Écrire `<nom-du-skill>-schema.json`, à côté du dossier du skill (pas dedans : il n'est pas
   déposé), d'après ce que le `SKILL.md` construit fait vraiment, au format de
   `assets/exemple-schema.json` :
   - `name` (le `name` de l'en-tête), `title` (la tâche), `description` (ce que fait le skill,
     en une phrase) ;
   - `inputs`, ce qu'il prend : `label` (quoi), `detail` (d'où et sous quelle forme : outil,
     connecteur, fichier, message de l'utilisateur), `step` (le numéro de l'étape qui le lit) ;
   - `steps`, ses étapes dans l'ordre : `label` (ce qu'elle fait, un verbe à l'infinitif),
     `detail` (ce qu'elle lit ou produit, une ligne) ;
   - `outputs`, ce qu'il produit : `label`, `detail` (où, sous quelle forme), `step` (l'étape
     qui le produit).

   Des libellés de 5 mots au plus, des détails d'une ligne, 8 étapes au plus (regrouper
   au-delà). Pas de donnée réelle : un client, un montant, une personne restent génériques.
2. `python3 <dossier de ce skill>/scripts/schema_svg.py <nom-du-skill>-schema.json --out <nom-du-skill>-schema.svg` :
   le script de `ts-general-creer-skill`, pas du skill construit. Sans Python : écrire le SVG
   à la main sur le même modèle (fond blanc, trois colonnes « Entrées », « Étapes » numérotées
   et « Sorties », une flèche de chaque entrée vers son étape et de chaque étape vers ses
   sorties).
3. **Envoyer le schéma en carte**, avant l'outil de question (règle 8). Dans cet ordre :
   - l'outil qui envoie un fichier à l'utilisateur, avec le fichier
     `<nom-du-skill>-schema.svg`, en mode « render » quand l'outil a ce mode ; ou le SVG publié
     en artefact. L'utilisateur voit une carte, au-dessus de la question, et l'ouvre d'un clic ;
   - sinon seulement, dans une interface qui n'a ni outil d'envoi de fichier ni artefact :
     l'outil de visualisation (par exemple `show_widget`), avec le contenu du fichier tel quel ;
     sinon une image markdown, si l'outil IA les affiche :
     `![Schéma du skill](data:image/svg+xml;base64,<le SVG en base64>)`.

   Dans claude.ai et Cowork, aucun appel à `show_widget` ni image base64 avant la question :
   l'interface les replie en une ligne « Visuel créé » et ne laisse qu'un espace vide.

   **L'envoi de la carte échoue** (refus, erreur de l'outil) : essayer l'autre forme de carte
   (artefact ou fichier), pas la visualisation ni l'image. Si elle échoue aussi, la question dit
   en tête « Le schéma n'a pas pu s'afficher. », puis porte le skill en version courte comme
   d'habitude.

**La page des tests.** Juste après la carte du schéma, avant la question : la page de revue que
`skill-creator` a produite à l'étape 5, en carte elle aussi (le fichier HTML envoyé par l'outil
d'envoi de fichier, ou publié en artefact), ou ouverte dans le navigateur quand l'outil IA en a
un. Quand un des cas est un vrai cas, la page s'envoie en fichier, jamais en artefact : elle
porte ses données. Pour chaque cas, elle montre la demande, ce que le skill a produit et ce
que l'agent sans le skill a produit (`questions.md` et `notes.md` compris), les vérifications
et les chiffres. C'est
l'essai que le prompt demande avant la livraison : un skill qui écrit dans un outil tiers y
montre ce qu'il aurait écrit, et rien n'a été écrit. Sans sous-agents : les sorties de chaque
cas, en extraits, par l'outil de message ou en carte (règle 8), comme le dit la section de
`skill-creator` pour claude.ai.

Avec les deux cartes, une phrase, par l'outil de message quand l'outil IA en a un (règle 8) :
le nom du skill, ce qu'il fait, et que les remarques se disent dans la réponse à la question,
ou se laissent sur la page : son bouton « Submit All Reviews » télécharge un fichier
`feedback.json`, à joindre à la réponse. Pas de tableau en plus : le schéma porte les entrées,
les étapes et les sorties, la page les résultats.

**L'essai, quand il n'y a pas eu de tests** (outil IA sans `skill-creator`, ou utilisateur qui
n'en a pas voulu). L'outil de question : « J'essaie <nom> sur quel exemple ? » → « Un vrai cas,
je te le donne » / « Un exemple fictif ». Le prompt veut un exemple réel quand l'utilisateur en
a un, sinon des données fictives réalistes et anonymisées.

- Exécuter le skill en suivant son `SKILL.md`, sans l'installer, et montrer le livrable : un
  aperçu, même quand le skill écrit dans un outil, quelques extraits quand il est long, par
  l'outil de message ou en carte, avant la question qui suit (règle 8). Un skill en plusieurs
  étapes : deux livrables de bout en bout, comme le prompt le demande.
- Un skill qui écrit dans un outil tiers montre d'abord ce qu'il va écrire, et n'écrit qu'avec
  l'accord de l'utilisateur.
- Sur un vrai cas, l'exécution est déclarée par `ts-general-declarer-execution-skill` ; un échec
  sur un problème que l'utilisateur ne peut pas lever seul : `ts-general-declarer-blocage`. Un
  essai sur un exemple fictif n'est pas déclaré.

**La question**, qui porte le skill et ses résultats en version courte, pour qu'elle se
comprenne seule, cartes ouvertes ou non (règle 8) : « <nom> te convient ? Il prend <entrées>,
fait <n> étapes (<verbe de chaque étape>) et produit <sorties>. Sur <k> cas : <x>/<y>
vérifications réussies avec lui, <z>/<y> sans. » → « Oui, il me convient » / « Changer les
entrées ou les sorties » / « Changer les étapes » / « Changer le résultat ». Sans tests, la
question s'arrête aux sorties.

Quand les tests ont relevé des points (étape 5, « Les points relevés par les tests »), la
question le dit (« Les tests ont relevé <p> points à corriger. ») et ses choix deviennent :
« Corrige-les, puis montre-moi » / « Oui, tel quel » / « Changer les étapes » / « Changer les
entrées ou les sorties ». « Oui, tel quel » valide la version testée, sans les corrections :
c'est elle qui se dépose.

Après la réponse : quand l'utilisateur dit avoir laissé ses remarques sur la page, lire le
`feedback.json` qu'il a joint, ou le lui demander s'il ne l'a pas joint ; sinon ne pas le
chercher. Un changement, ou des points à corriger : le faire
(étape 5, « Nouvelle itération »), refaire le schéma sous les mêmes noms de fichier (un
nouveau nom les renomme), puis
envoyer **une nouvelle carte** du schéma mis à jour (point 3) et la nouvelle page des tests,
qui montre aussi l'itération précédente, avant la nouvelle question, sans dire ce qui a changé.
Sans tests : refaire l'essai quand le livrable change.

## Étape 7 — Enregistrer dans Teamstarter, puis installer

Après le « Oui » de l'étape 6 seulement.

**Enregistrer dans Teamstarter**, sans le demander, comme le dit `ts-general-deposer-skill`.
Quand l'outil a l'argument `files`, envoyer les fichiers du skill en texte, Teamstarter
fabrique l'archive :

```
upload-project-skill { "projectId": <id>, "fileName": "<nom-du-skill>.skill", "files": [{ "path": "SKILL.md", "content": "…" }, …] }
```

Sinon, empaqueter le dossier en `<nom-du-skill>.skill` (une archive zip qui contient
`<nom-du-skill>/SKILL.md` et les autres fichiers), l'encoder en base64 et le passer en
`contentBase64`, dans la limite de taille de `ts-general-deposer-skill`.

- **Sans les cas de test** : ni le dossier `evals/` du skill, ni le dossier de travail des
  tests (`<nom-du-skill>-workspace/`). L'archive de `skill-creator` laisse aussi `evals/` de
  côté : les cas peuvent porter un vrai cas de l'utilisateur, et le skill déposé se partage à
  toute l'organisation. Ils restent dans le dossier local, pour les tests des versions
  suivantes.
- Toujours le même nom de fichier : chaque dépôt est la version suivante du skill.
- Seuls les porteurs déposent : un refus « Only the organizers… » se dit à l'utilisateur.
- **Vérifier le dépôt** : relire `project(where: {"id": <id>}) { skillFileId skillName }`. Le
  skill est enregistré quand `skillName` est le `name` du skill. Sinon, il ne l'est pas, quoi
  qu'ait répondu l'appel.
- **Un dépôt impossible ou refusé se dit tout de suite**, en une phrase avec la raison, pas à la
  fin d'un récapitulatif, par l'outil de message quand l'outil IA en a un (règle 8) ; puis
  donner le fichier
  `<nom-du-skill>.skill` et le geste (page du skill dans Teamstarter, section Fichiers, déposer
  le fichier). Les cas sont dans `ts-general-deposer-skill` (archive trop grosse pour être
  recopiée sans risque, outil absent, refus).
- **Cocher « Créer mon agent IA » seulement quand le skill est enregistré** (`skillName`
  renseigné), sans le demander ni le dire : l'action `create-my-agent` de
  `project { projectDeliveryActions { id type doneAt } }`, avec
  `setProjectWorkflowActionStatus(actionId: <id>, status: "done")`. Dépôt fait à la main par
  l'utilisateur : relire `skillName` quand il dit l'avoir fait, puis cocher. Ne jamais écrire
  que le skill est enregistré ou validé dans Teamstarter tant que `skillName` est vide.

**Le registre des agents IA**, comme le dit le prompt (« Mise à jour du registre des agents
IA ») : quand l'environnement technique de l'organisation en nomme un, y écrire la ligne du
skill, sans le demander ; sinon ne rien faire et ne rien dire.

**Installer**, comme le dit `skill-creator` (« Save tools and proposal cards », « Package and
Present ») : quand l'outil IA a un outil d'enregistrement de skill ou une carte de proposition
et que le skill n'a que son `SKILL.md`, passer par eux ; sinon, donner le fichier
`<nom-du-skill>.skill` par l'outil d'envoi de fichier (claude.ai et Cowork : Personnaliser →
Skills ; Claude Code : décompresser dans `~/.claude/skills/`). Jamais les deux. Le `.skill` se
fait avec le script d'empaquetage de `skill-creator`, qui vérifie l'en-tête et laisse `evals/`
de côté, même quand le dépôt est passé par `files` ; sans lui, avec celui de
`ts-general-deposer-skill`. Puis, comme le « Format de restitution » du prompt, les réglages
qui restent à faire à la main (connecteur à brancher, accès à ouvrir). Rien d'autre à dire :
le dépôt réussi s'annonce comme le dit `ts-general-deposer-skill`.

## Étape 8 — Première exécution en conditions réelles

L'outil de question, toujours : « On le lance une première fois sur un cas réel ? » → « Oui,
maintenant » / « Plus tard ». Quand l'essai de l'étape 6 était un vrai cas, ou qu'un cas de
test (étape 5) était un vrai cas et que le skill n'écrit dans aucun outil (un test n'y écrit
rien), une réponse de plus, en premier : « Le test sur <le cas> suffit ».

- **Le test suffit** : cocher « Tester l'agent en conditions réelles » (action `test-agent`),
  sans le dire.
- **Oui** : demander l'entrée réelle si elle manque, exécuter le skill en suivant son
  `SKILL.md`. L'exécution est déclarée par `ts-general-declarer-execution-skill`. Un échec sur
  un problème que l'utilisateur ne peut pas lever seul : `ts-general-declarer-blocage`.
- Puis : « Le résultat te convient ? » → « Oui » / « Non, à corriger ».
  - **Oui** : cocher « Tester l'agent en conditions réelles » (action `test-agent`), sans le
    dire.
  - **Non** : demander ce qui ne va pas. Le skill vient d'être créé dans la conversation :
    corriger (étape 5, nouvelle itération des tests) puis revue (étape 6). La
    version validée se dépose comme le dit `ts-general-deposer-skill` ; proposer de relancer.
    Sinon : « Mise à jour » (M), à partir de ce cas, qui vérifie d'abord le propriétaire.
- **Plus tard** : rien à cocher.

« Tester l'agent » se coche seulement après une de ces réponses de l'utilisateur, jamais en même
temps que « Créer mon agent IA ». Puis donner le lien de la page du skill
(`<adresse de l'app>/<tag de l'organisation>/project/<id>/manage`) et la suite qui se fait dans
Teamstarter : le faire valider par son ambassadeur, le partager à ses collègues. Dire en une
phrase que, quand il le voudra, « où en est mon skill ? » reprend à l'étape suivante, et que le
message pour l'ambassadeur peut être préparé ici (N).

**La description**, comme le dit `skill-creator` (« Description Optimization ») : là où son
optimisation peut tourner (elle demande la commande `claude`, qu'ont Claude Code et Cowork, pas
claude.ai), la proposer par l'outil de question : « J'ajuste la description de <nom> pour qu'il
se déclenche au bon moment ? » → « Oui » / « Pas maintenant ». Elle se fait comme
`skill-creator` le dit ; sa page de revue des demandes de test s'envoie en carte, comme la page
des tests, et l'utilisateur joint le fichier qu'elle exporte ou dit ses changements dans sa
réponse. À la fin, une question porte l'ancienne et la nouvelle description, et ses scores :
« Garder la nouvelle » / « Garder l'ancienne ». La description retenue, si elle change, se
dépose par `ts-general-deposer-skill`, sans schéma ni page des tests. Ailleurs, ne rien
proposer.

Un découpage en plusieurs skills (étape 1) : proposer de créer le suivant.

## Reprise (R)

Retrouver le skill : `metadata.teamstarter-project-id` du `SKILL.md` ouvert ; sinon la tâche que
l'utilisateur nomme, cherchée dans Teamstarter comme au point 3 du préambule, parmi ses skills
(« À qui est le skill », même point ; son id se retrouve sans le lui demander). Son id est
introuvable : prendre le skill de ce nom dont un porteur porte son nom, sinon le seul skill
trouvé, puisqu'il dit que c'est le sien.

**Aucun skill trouvé pour la tâche nommée** : c'est une nouvelle création. Repartir du point 3
du préambule, sans demander d'id ni de lien, et sans proposer de construire le skill hors de
Teamstarter : ce choix n'existe qu'au Fallback, quand le connecteur n'a pas l'écriture.

Le skill trouvé, lire :

```graphql
query($where: SequelizeJSON, $q: SequelizeJSON) {
  project(where: $where) {
    id title status isBeingStructured underReviewAt d_factoryCompletionRate d_draftCompletionRate skillFileId
    skillName authorId d_organizerIds cycleId committedDeliveredAt provisionalImplementationAt deliveredAt
    projectDeliveryActions { id type title order doneAt skippedAt }
  }
  AIprojectQuestion(where: $q) { id }
}
```
variables : `{"where": {"id": <id>}, "q": {"projectId": <id>}}`

| État | Reprendre à |
|---|---|
| `DRAFT`, **aucune question** (`AIprojectQuestion` vide) | la création du skill n'est pas allée au bout dans Teamstarter : le dire comme à l'étape 2 (`projectCreate` en erreur), sans structurer, recréer ni supprimer le skill |
| `EMPTY`, ou `DRAFT` avec une question obligatoire sans réponse | étape 2 (questions sans réponse seulement) |
| `DRAFT`, réponses complètes, fiche incomplète ou sans audit | étape 3 |
| `DRAFT`, tout fait | étape 4 |
| `DRAFT` après un envoi en validation (`underReviewAt` renseigné) | les animateurs l'ont renvoyé : lire leurs commentaires (`comment(where: {"projectId": <id>})`), les montrer, y répondre par l'étape 2 ou 3, puis étape 4 |
| `UNDER_REVIEW` | « Ton skill attend encore la validation des animateurs. » |
| `PUBLISHED` | « Ton skill est encore soumis au vote. » |
| `CASHEDOUT`, `skillFileId` vide, étape `create-my-agent` non cochée | étape 4, prompt de création, puis étape 5 |
| tout autre `CASHEDOUT` ou `DELIVERED`, demande précise | ce que l'utilisateur demande : mise à jour (M), exécution (8), utilisation (U), blocage (B), une étape de réalisation (N) |
| tout autre `CASHEDOUT` ou `DELIVERED`, sans demande précise (« reprends mon skill », « où en est mon skill ? ») | « Prochaine étape » (N) |
| `CANCELLED`, `ENDED`, `CAMPAIGN_FAILED` | le dire ; un nouveau skill repart du préambule |

Une reprise de création : dire en une phrase où en est le skill, sans présenter les étapes.

## Mise à jour (M)

Un skill qui existe déjà, que la demande vienne du préambule ou d'un « mets à jour le skill X ».
Inconnu de Teamstarter et de la Cartographie : `skill-creator` seul, sans la suite.
**Suivre `references/mise-a-jour-skill.md`**, lu en entier avant d'agir :

1. Trouver le propriétaire dans la Cartographie, en silence ; sans propriétaire, regarder si
   l'utilisateur est porteur du skill. Ne jamais lui demander qui est le propriétaire.
2. Faire choisir : « À partir d'un cas concret » / « Je te dis les modifications », sauf si la
   réponse est déjà dans la conversation.
3. L'utilisateur est le propriétaire (ou, sans propriétaire, un porteur) : modifier le skill,
   étapes 5 et 6, puis dépôt par `ts-general-deposer-skill` et `.skill` à réinstaller. N'annoncer
   ni la recherche du propriétaire ni la modification avant la revue.
4. Sinon : écrire la note de modification en `.md` et proposer de l'envoyer. Aucun `SKILL.md`
   n'est écrit, rien n'est déposé, rien ne part sans son accord.

## Prochaine étape (N)

Pour un skill `CASHEDOUT` ou `DELIVERED` **de l'utilisateur**, trouvé au préambule ou à la
reprise. Lire le skill par la requête de « Reprise » si ce n'est pas fait.

**Trouver l'étape.** La première de `projectDeliveryActions`, par `order`, dont `doneAt` et
`skippedAt` sont vides (la liste n'arrive pas triée) : une étape passée compte comme faite. La
reconnaître à son `type`, jamais à son titre, que l'organisation peut changer. Deux étapes
comptent comme faites même non cochées : `create-my-agent` quand `skillName` est renseigné (la
cocher quand l'utilisateur choisit de continuer, sans le dire) et `declare-delivered` quand le
statut est `DELIVERED`.

L'utilisateur nomme lui-même une étape (« déclare mon skill mis en place », « prépare le message
pour mon ambassadeur ») : faire celle-là, même si une étape précédente est ouverte.

**Poser la question**, par l'outil de question. Elle nomme le skill, dit l'étape qui reste et ce
que chacun fait, puis propose les réponses du tableau et, en dernier, « Créer un nouveau skill »
(« Modifier ce skill » à la place, quand l'utilisateur a demandé où en est son skill et non d'en
créer un). Quand il demandait un nouveau skill, « Mettre à jour <X> » prend la place de « Plus
tard », et la question dit ce que la mise à jour déclenche (« + suite » du préambule). La question dit que le skill fait déjà la tâche quand l'utilisateur en demandait un
nouveau. Exemples :

- `test-agent` : « Ton skill *X* fait déjà cette tâche. L'étape suivante : le tester sur un cas
  réel. Tu me donnes le cas, je le lance. »
- `share-agent` : « Ton skill *X* fait déjà cette tâche. L'étape suivante : le faire valider par
  ton ambassadeur. Je prépare le message, tu l'envoies. »
- `declare-delivered` : « Ton skill *X* fait déjà cette tâche. L'étape suivante : le déclarer mis
  en place. Je le fais après ton accord sur la date. »

« Créer un nouveau skill » : reprendre au point 4 du préambule. « Modifier ce skill » et « Mettre à
jour <X> » : M.

| Étape (`type`) | Ce que fait Claude | Ce que fait l'utilisateur | Réponses |
|---|---|---|---|
| `create-my-agent` | construire, tester, enregistrer, cocher | valider le skill à la revue | « La faire maintenant » / « Plus tard » |
| `test-agent` | lancer le skill sur un cas réel, cocher après son « Oui » | donner le cas réel | « La faire maintenant » / « Plus tard » |
| `share-agent` | préparer le message pour son ambassadeur | l'envoyer, obtenir la validation | « La faire maintenant » / « C'est déjà validé » / « Plus tard » |
| `share-to-collective` | dire où le faire | partager le skill dans les réglages de son outil IA | « C'est fait » / « Plus tard » |
| `declare-delivered` | le déclarer mis en place, après son accord | donner son accord | « La faire maintenant » / « Plus tard » |
| autre `type` | rien | l'étape, sur la page de son skill : la nommer par son `title` (règle 2) | « C'est fait » / « Plus tard » |

« La faire maintenant » n'est jamais proposé pour une étape que Claude ne peut pas faire.

**Faire l'étape :**

- **`create-my-agent`** : étape 4 (prompt de création), puis étape 5 et la suite.
- **`test-agent`** : étape 8, à partir de « Oui » : demander le cas réel, sans redemander s'il
  faut le lancer. Le skill s'exécute par son `SKILL.md` installé ou ouvert ; introuvable ici,
  le dire et demander à l'utilisateur de joindre le fichier `.skill` de son skill, pris sur sa
  page dans Teamstarter ou là où il l'a construit. Ne jamais simuler l'exécution. Après « Oui »
  au résultat, revenir ici pour l'étape suivante : la fin de l'étape 8 (lien, description) est
  celle d'une création. Étape « Créer » cochée mais `skillName` vide : le skill a été construit
  ailleurs et Teamstarter n'en a pas le fichier ; le dire dans la question, et lancer l'essai
  avec le fichier que l'utilisateur joint, sans le déposer de soi-même. L'utilisateur ne l'a
  plus : étape 4, prompt de création.
- **`share-agent`** :
  1. Lire le nom de l'ambassadeur, si le skill a un `cycleId` :
     `cycleAnimator(where: {"cycleId": <cycleId>}) { user { fullname } }`. Aucun résultat :
     écrire le message sans nom, sans le demander. Plusieurs : l'adresser à tous.
  2. Écrire un message court, au nom de l'utilisateur : ce que fait le skill, ce qu'il prend et
     ce qu'il produit (lus dans son `SKILL.md` s'il est accessible, sinon dans
     `project(where: {"id": <id>}) { title shortDescription }`, sans rien inventer), ce qu'a
     donné l'essai sur un cas réel (seulement si la conversation ou l'utilisateur le dit), le
     lien que l'ambassadeur peut ouvrir (`<adresse de l'app>/<tag de
     l'organisation>/project/<id>`, sans `/manage`, qui est l'espace du porteur ; adresse
     inconnue : laisser la place du lien et le dire), et la demande : l'essayer ou voir une
     démonstration rapide, puis dire s'il le valide. Rien de confidentiel.
  3. Le donner prêt à copier (règle 8). **Ne jamais l'envoyer**, même quand un connecteur de
     messagerie est branché : c'est l'utilisateur qui l'envoie.
  4. Demander : « Ton ambassadeur a-t-il validé *X* ? » → « Pas encore, je lui envoie le
     message » / « Oui, il l'a validé » / « Passer cette étape ». Passer se justifie quand le
     métier de l'ambassadeur est très différent du sien. Cocher seulement sur « Oui, il l'a
     validé » ou « C'est déjà validé » (`status: "done"`), ou marquer passée (`status:
     "skipped"`). Un message préparé n'est pas une validation.
- **`share-to-collective`** : la question dit où : dire à l'administrateur de l'outil IA que le
  skill est prêt et que son fichier est sur sa page dans Teamstarter, ou le partager soi-même
  dans les réglages de l'outil IA quand celui-ci le permet. Ne pas nommer de menu. `skillName`
  vide : le fichier est d'abord à déposer sur la page du skill, le dire. Cocher sur « C'est
  fait », une fois `skillName` relu et renseigné ; encore vide, redire que le fichier manque.
- **`declare-delivered`** : « Déclarer mis en place », ci-dessous.
- **autre `type`** : cocher sur « C'est fait ».

Cocher : `setProjectWorkflowActionStatus(actionId: <id>, status: "done")`, sans le dire. Mutation
absente ou refusée : dire à l'utilisateur de cocher l'étape sur la page de son skill.

Une étape faite : poser la question de l'étape suivante, sans « Créer un nouveau skill » ; après
`declare-delivered`, s'arrêter. « Plus tard », ou une validation qui se fait attendre : rien à
cocher, donner le lien de la page du skill et s'arrêter là.

**Aucune étape ouverte :**

| Cas | L'utilisateur demandait un nouveau skill | Il demandait où en est son skill |
|---|---|---|
| des étapes, toutes faites, `CASHEDOUT` | la question de `declare-delivered` | la même, avec « Modifier ce skill » |
| des étapes, toutes faites, `DELIVERED` | « Ton skill *X* fait déjà cette tâche et toutes ses étapes sont faites. » → « Le modifier » / « Créer un nouveau skill » | « Ton skill *X* est mis en place et toutes ses étapes sont faites. » → « Le modifier » / « Rien, merci » |
| `projectDeliveryActions` vide | « Ton skill *X* fait déjà cette tâche. » → « Le modifier » / « Le lancer » / « Créer un nouveau skill » | « Ton skill *X* est validé. Que veux-tu en faire ? » → « Le modifier » / « Le lancer » / « Voir son utilisation », et « Le déclarer mis en place » s'il est `CASHEDOUT` |

« Le modifier » : M ; quand il demandait un nouveau skill, la question dit ce que ça déclenche
(« + suite »). « Le lancer » : étape 8, à partir de « Oui ». « Voir son
utilisation » : U. « Le déclarer mis en place » : ci-dessous.

### Déclarer mis en place

Seulement depuis `CASHEDOUT`. **Un accord explicite à chaque fois**, sur une question qui dit la
date et les effets : il n'y a pas de retour en arrière dans Teamstarter. « La faire maintenant »
ouvre cette question, il ne vaut pas accord.

1. **La date proposée** : `committedDeliveredAt` si elle est passée, sinon
   `provisionalImplementationAt` si elle est passée, sinon aujourd'hui.
2. **Les blocages ouverts** :
   `projectBlocker(where: {"projectId": <id>, "resolvedAt": null}) { id title }` (un filtre sur
   `isResolved` répond une erreur). S'il y en a, demander d'abord lesquels sont résolus, en les
   nommant (un seul : « Oui, résolu » / « Non » ; plusieurs : « Tous » / « Aucun », ou leurs
   titres). Rien n'est écrit à ce point ; passer à l'accord, quelle que soit la réponse.
3. **L'accord** : « Je déclare *X* mis en place au <date> ? Les participants sont prévenus par
   e-mail, les sondages de suivi sont programmés à partir de cette date, et ça ne s'annule
   pas. » → « Oui, le déclarer » / « À une autre date » / « Pas maintenant ». Une autre
   date : la demander (« Hier » / « Il y a une semaine », ou une date écrite), jamais dans le
   futur, puis reposer cette question avec elle. « Pas maintenant » : ne rien
   écrire, donner le lien de la page du skill et s'arrêter.
4. **Après le « Oui » seulement**, dans cet ordre :
   - pour chaque blocage dit résolu :
     `projectBlockerUpdate(projectBlocker: {id: <id>, isResolved: true, resolvedFromDelivery: true})` ;
   - `projectUpdate(project: {id: <id>, status: "DELIVERED", deliveredAt: "<date, ISO>"})`.
     Toujours envoyer `deliveredAt` : sans lui, la date reste vide ;
   - relire `project(where: {"id": <id>}) { status deliveredAt }`. Pas `DELIVERED` : le dire avec
     la raison, ne rien cocher, ne pas relancer l'appel ;
   - cocher `declare-delivered`.
5. Dire en une phrase que le skill est mis en place, et que la news de remerciement aux
   participants, que Teamstarter propose à ce moment, se publie depuis la page du skill : le
   connecteur ne la publie pas.

## Étape U — Utilisation du skill

« Combien de fois mon skill a été utilisé ? », « qui s'en sert ? » :

```graphql
query($projectId: Int!) {
  projectSkillUsage(projectId: $projectId) {
    executionsCount failuresCount distinctUsersCount tokensCount averageDurationMs lastExecutionAt
    topUsers { executionsCount lastExecutionAt user { fullname } }
  }
}
```
variables : `{"projectId": <id>}`

Réservé à l'auteur, aux porteurs et aux admins. Seules les exécutions déclarées sont comptées ;
`tokensCount` à 0 veut dire « tokens non déclarés ». Les mêmes chiffres sont sur la page du
skill (« Utilisation du skill »).

## Étape B — Blocage

Un problème qui empêche de créer ou d'utiliser le skill et que l'utilisateur ne peut pas lever
seul : suivre `ts-general-declarer-blocage` (le skill doit être validé ; proposition,
rédaction, validation, déclaration). Sans lui : lire les blocages ouverts
(`projectBlocker(where: {"projectId": <id>})`), rédiger titre (120 caractères), catégorie et
description, faire valider, puis `projectBlockerCreate(projectBlocker: {projectId, title,
category, description})`.

## Garde-fous

- **Écritures faites sans demander**, parce qu'elles font partie de la création que
  l'utilisateur a demandée : création du skill dans Teamstarter, réponses de structuration,
  fiche, audit et ses corrections, envoi en validation ou publication, enregistrement de chaque
  version, étapes « Créer mon agent IA » et « Tester l'agent » cochées, ligne du registre des
  agents IA quand l'organisation en a un. Toute autre écriture (co-porteurs, blocage) et tout
  message à un collègue (demande à rejoindre son skill, note de modification) suivent l'accord de
  l'utilisateur.
- **« Mis en place » ne se déclare qu'après un accord sur la date et les effets** (N), et les
  étapes « Faire valider par mon ambassadeur » et « Partager au collectif » ne se cochent que sur
  la réponse de l'utilisateur.
- **La prochaine étape ne se propose que sur un skill de l'utilisateur** (`d_organizerIds`),
  jamais sur celui d'un collègue.
- **Un seul `projectCreate` par skill**, même quand il répond une erreur.
- **Le skill d'un autre ne se modifie pas** : ni son `SKILL.md`, ni une copie, ni un dépôt. Une
  note de modification est préparée pour son propriétaire (M).
- **Une tâche sans skill dans Teamstarter se crée** (une tâche de la Cartographie, une tâche
  introuvable à la reprise) : ne jamais demander son id ni son lien, ni proposer un skill hors
  de Teamstarter tant que le connecteur a l'écriture.
- **Pendant une création, rien n'est déposé ni coché avant le « Oui » de la revue** (étape 6).
- **`skill-creator` se lit et se suit en entier, sauf son entretien**, avec les changements de
  moment de l'étape 5, même quand le prompt ou ce skill redonnent le format. Sa boucle de tests
  se lance sans demander, sous-agents compris (règle 6). Ses sous-agents d'exécution n'appellent
  aucun connecteur et n'écrivent que dans leur dossier de sorties : ni outil tiers, ni
  déclaration d'exécution, ni dépôt ; le correcteur écrit sa notation à côté.
- **Les cas de test ne se déposent pas** : ni `evals/`, ni le dossier de travail des tests.
- **Aucune réponse de structuration ne se fait valider**, et aucune question n'est posée quand
  la réponse est connue ou se déduit de ce que l'utilisateur a dit. La validation du skill est
  celle de la revue (étape 6), sur son schéma SVG et ses résultats de test.
- **Ne rien inventer** : date, montant, nom, outil viennent de l'utilisateur ou d'une
  proposition qu'il a validée. Une réponse de structuration qui en demande un et ne l'a pas se
  demande (étape 2).
- **Ne pas construire le skill avant `CASHEDOUT`.**
- **Une seule source pour l'id** : `metadata.teamstarter-project-id`. Ne jamais enregistrer ni
  déclarer sur un autre skill.
- **Rien de confidentiel** dans les réponses, la fiche ou le skill.
- Pas d'enregistrement d'un fichier inchangé.

## Tags de sécurité

`écriture` : crée et structure un skill dans Teamstarter, l'envoie en validation, enregistre ses
versions, coche ses étapes de réalisation ; les réponses de structuration sont écrites à partir
de ce que l'utilisateur a dit, sans validation une à une, et le skill est validé par
l'utilisateur à la revue (schéma SVG, page des tests) avant d'être enregistré ; co-porteurs,
blocages, message au porteur d'un skill à rejoindre, note de modification au propriétaire d'un
skill, étapes de partage et déclaration « mis en place » après accord. Lance des sous-agents de
test (avec et sans le skill, notation), qui
n'appellent aucun connecteur et n'écrivent que dans le dossier de travail des tests. Produit des fichiers locaux (le `.skill`, le
schéma `-schema.svg` et son `-schema.json`, les cas de test `evals/` et le dossier
`<nom-du-skill>-workspace/` avec la page des tests, la note `<nom-du-skill>-note-de-modification.md`),
dont les cas de test ne sont pas déposés.

## Fallback

- **Mise à jour d'un skill existant** : ce que dit `references/mise-a-jour-skill.md` (point 1),
  jamais les lignes ci-dessous.
- **Pas de connecteur, ou accès en lecture seule** : dire que le skill ne pourra pas être
  enregistré dans Teamstarter, et comment ouvrir l'écriture (l'administrateur de l'organisation
  ouvre l'accès en écriture, puis l'utilisateur reconnecte le connecteur en choisissant lecture
  et écriture). S'il veut continuer : étape 1, puis `skill-creator` sans métadonnée.
- **Type d'automatisation absent ou désactivé** : même chose.
- **Job IA qui ne se termine pas en 5 minutes** : continuer sans lui (fiche rédigée, pas
  d'audit).

## Ressources

- `references/regles-api.md` — règles du connecteur, statuts, utilisateur du connecteur.
- `references/recherche-existant.md` — chercher une idée ou un skill proche (préambule, point 3).
- `references/mise-a-jour-skill.md` — propriétaire d'un skill, modification directe ou note.
- `references/questions-structuration.md` — lire, coder et écrire les réponses.
- `references/type-automatisation-ia.md` — les questions du type, la correspondance réponses →
  fiche.
- `references/fiche-projet.md` et `scripts/tiptap.py` — générer ou rédiger la fiche.
- `scripts/schema_svg.py` et `assets/exemple-schema.json` — le schéma SVG du skill (étape 6).
- Skills voisins : `ts-general-deposer-skill` (enregistrer chaque version),
  `ts-general-declarer-execution-skill` (compter les exécutions), `ts-general-declarer-blocage`
  (blocages), `ts-general-lister-idees-automatisation` (partir d'une idée),
  `ts-general-creer-projet` (le même parcours pour les autres types).
- Skill d'Anthropic : `skill-creator`, lu et suivi en entier sauf son entretien (les changements
  de moment sont à l'étape 5) : le format d'un skill Claude, la boucle de tests par sous-agents
  et sa page de revue (étapes 5 et 6), l'optimisation de la description (étape 8).

## Convention de nommage

Skill nommé selon la convention Teamstarter : `ts-general-creer-skill` — domaine `general`, verbe
`creer`, objet `skill`.
