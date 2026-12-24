# Type « Automatisation de processus avec l'IA » (`PROCESS_AUTOMATION_WITH_AI`)

Ce qui s'ajoute au parcours commun pour un projet qui automatise une tâche avec l'IA (un skill,
un agent, un assistant). Parcours joué en production en septembre 2026 (création, 14 réponses,
fiche rédigée et écrite, sans audit ni soumission).

Le type `AI_SKILL` (« AI Skill ») a la même structure de sections (`AI_SKILL_TASK`, `MY_TEAM`,
`AI_SKILL_IMPACT`, `AI_SKILL_EXPERTISE`, `AI_SKILL_ORGANIZATION`) ; ses tags de questions
commencent par `AI_SKILL_` au lieu de `AI_TASK_`. Il n'a pas encore été joué par le connecteur :
lire ses questions sur le projet créé, comme pour tout type.

## Règles du projet de création de skill

Un projet de l'un de ces deux types crée un skill, et c'est `ts-general-creer-skill` qui mène sa
création (création et réponses de structuration sans validation, fiche et audit sans rien
demander, envoi en validation ou publication automatique : jamais « Je le publie ? »). Ces
règles valent pour tout le parcours, dans ce que Claude dit et demande à l'utilisateur :

1. **« Skill », jamais « projet » ni « brouillon ».** Pour l'utilisateur, c'est « ton skill » :
   à créer, en structuration, en attente de validation, validé. Les statuts techniques restent
   dans les requêtes.
2. **« Tâche », jamais « titre ».** Le titre du projet est la tâche à automatiser : un verbe à
   l'infinitif et son objet, 3 à 8 mots (« Rédiger les comptes rendus de réunion client »).
   L'afficher sous l'étiquette « Tâche ». La question `AI_TASK_DESCRIPTION` la détaille ensuite.
3. **Les réponses s'écrivent sans validation ; une question seulement quand la réponse
   manque.** Claude répond à chaque question, obligatoire ou non, à partir de ce que
   l'utilisateur a dit de sa tâche, et écrit la réponse directement, sans poser la question ni
   faire valider la réponse. Il ne pose une question que si la réponse demande un fait ou une
   appréciation personnelle que l'utilisateur n'a pas donné et qui ne se déduit pas (une date,
   un nom, le score de 1 à 5) : une à la fois, avec l'outil de question de l'outil IA, sous son
   libellé exact (`questionWordings.value` du projet), avec « skill » à la place de « projet »,
   sans autre reformulation, et avec des réponses proposées. La réponse de l'utilisateur
   s'écrit telle qu'il l'a donnée. Une question facultative dont on ne sait rien ne s'écrit pas
   et ne se pose pas. L'utilisateur valide le skill à la fin, sur son schéma et ses résultats
   de test (`ts-general-creer-skill`, étape 6).
4. **Des étapes de la structuration, jamais des « sections ».** Chaque section de questions est
   une étape de la structuration (« Étape 2/5 de la structuration : Impact de l'IA »).
5. **Pas de compte rendu des mises à jour.** Une correction demandée par l'utilisateur
   s'applique sans dire « j'ai mis à jour » ni « j'ai corrigé ».

## Choisir le type et l'objectif

- `projectType(where: {"tag": "PROCESS_AUTOMATION_WITH_AI"}) { id tag isDisabled titleWordings { value } aiGlobalContextWordings { value } }`.
  `aiGlobalContextWordings` (FR) est le cahier des charges de construction de l'agent IA défini
  par l'organisation : c'est la section « Instructions IA » du prompt de création, que le
  skill suit pour sa construction et ses tests une fois validé.
- Objectif : celui dont `projectTypes` contient ce type, en statut `OPEN` (souvent « skills IA »
  ou « efficience »). Un seul : le prendre sans rien demander ; plusieurs : outil de question.
- Doublons : `project(where: {"objectiveId": <id>, "projectTypeId": <id>}, order: "reverse:createdAt", limit: 50) { id title status }`.
  Une tâche proche déjà portée par un projet : le montrer et proposer de rejoindre ce projet
  plutôt que d'en créer un.

## Les 16 questions

| Section | Tag | Question | Format | Obligatoire |
|---|---|---|---|---|
| Ma tâche métier | `AI_TASK_DESCRIPTION` | Quelle tâche souhaites-tu automatiser avec l'IA ? | text | oui |
| Ma tâche métier | `AI_TASK_STEPS` | Quelles sont les étapes précises à suivre pour réaliser cette tâche ? (3 à 6 étapes) | text | oui |
| Ma tâche métier | `AI_TASK_TRIGGER` | Qu'est-ce qui déclenche précisément la réalisation de cette tâche ? | text | oui |
| Ma tâche métier | `AI_TASK_TOOLS` | Quel(s) outil(s) utilises-tu actuellement pour accomplir cette tâche ? | text | oui |
| Ma tâche métier | `AI_TASK_DELIVERABLE` | Une fois la tâche terminée, quel est le livrable exact obtenu ? Dans quel outil et sous quel format ? | text | oui |
| Impact de l'IA | `AI_TASK_DURATION` | Combien de temps prend la tâche actuellement ? | short-text | oui |
| Impact de l'IA | `AI_TASK_MONTHLY_FREQUENCY` | Combien de fois la réalises-tu par mois (environ) ? | short-text | oui |
| Impact de l'IA | `impacts-objectives` | Dans quel objectif s'inscrit ton projet ? | objective | oui, pré-rempli |
| Impact de l'IA | `AI_TASK_BENEFICIARIES` | Qui d'autre dans l'entreprise réalise cette tâche et pourra bénéficier de cette automatisation ? | short-text | oui |
| Impact de l'IA | `AI_TASK_QUALITY_GAINS` | Sur quels aspects l'IA pourrait-elle faire gagner en qualité ? | text | oui |
| Expertise métier | `AI_TASK_EXPLAINABILITY_SCORE` | À quel point sais-tu expliquer comment réaliser cette tâche et évaluer son résultat ? (1 à 5) | score | oui |
| Expertise métier | `AI_TASK_BEST_PRACTICES` | As-tu déjà en tête des bonnes pratiques à suivre ou écueils à éviter ? | text | non |
| Expertise métier | `AI_TASK_EXPERT_CONTRIBUTION` | Certaines personnes ont-elles une expertise à apporter pour mieux la réaliser ? | text | non |
| Mon équipe | `team` | Est-ce que ce projet est organisé seul(e) ou en équipe ? | boolean | oui (`"0"` / `"1"`) |
| Organisation du projet IA | `AI_TASK_IMPLEMENTATION_DATE` | Quelle est la date prévisionnelle de réalisation de ton projet ? | date | oui |
| Organisation du projet IA | `AI_TASK_IMPLEMENTATION_STEPS` | Quelles sont les étapes de mise en œuvre de ton projet ? | text | oui, pré-rempli |

Les questions et leur libellé peuvent varier selon l'organisation : lire celles du projet créé,
ce tableau sert à préparer les réponses.

- Si l'utilisateur vient de faire la tâche avec l'IA dans la conversation : en tirer la
  réponse de chaque question (règle 3).
- **Aucune donnée réelle sensible** dans les réponses (noms de clients, montants, données
  personnelles) : écrire un terme générique à la place ; la fiche sera lue par d'autres.
- Pas de dépenses ni de campagne pour ce type.

## Fiche : correspondance réponses → sections

| Section | Obligatoire | Contenu | Réponses sources |
|---|---|---|---|
| La tâche à automatiser | oui | ce que la tâche produit et pour qui, ce qui la déclenche, le temps qu'elle prend (durée × fréquence, **en gras**) | DESCRIPTION, TRIGGER, DURATION, MONTHLY_FREQUENCY |
| Comment la tâche se déroule | oui | les étapes dans l'ordre (liste), les outils, le livrable exact | STEPS, TOOLS, DELIVERABLE |
| Ce que ça pourrait changer, et pour qui | oui | ce qui se prête à l'IA, les gains de qualité, qui d'autre fait la tâche | QUALITY_GAINS, BENEFICIARIES, EXPLAINABILITY_SCORE |
| L'expertise recherchée | non | l'expertise ou le métier recherché, en quoi la personne aiderait | BEST_PRACTICES, EXPERT_CONTRIBUTION ; vide si rien |

Style observé sur les fiches existantes : 2 à 4 paragraphes courts, première personne (« Cette
tâche me prend… »), chiffres en gras, liste à puces pour les étapes, pas de titre dans le contenu.

## Mode de décision

Les objectifs de ce type sont souvent en `SIMPLE_MODERATION` : écrire
`decisionMode: "MODERATION"` (voir la table du skill, étape 2).
