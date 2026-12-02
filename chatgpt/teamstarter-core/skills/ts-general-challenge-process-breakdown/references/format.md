# The format `process-breakdown/v1`

One YAML file per context examined. It holds the verdict (which level the context is), then
the cut: the roles, the processes and the tasks found. `scripts/check_breakdown.py` checks it.
A filled-in example: `assets/exemple.breakdown.yaml`.

The keys and the closed values are in English; the texts (names, results, questions) are in the
person's language.

Between `{ }` or `[ ]`, a text that holds a comma, a colon or a question mark is written between
quotes (`evidence: '« jamais, il y en a toujours une »'`); otherwise YAML cuts it at the comma and
the script reports an unknown key. A long text is easier on its own line (`why: >-`).

## 1. The file

```yaml
format: process-breakdown/v1
meta:
  title: <what was examined, in a few words>
  date: 'YYYY-MM-DD'
  language: fr
  organization: <optional>
  author: <who answered the questions, optional>
  sources: [<a document read, a conversation, a file>]
verdict: {…}          # section 2
roles: [ … ]          # section 3, when the level is role or position
processes: [ … ]      # section 4, when the level is process, role or position
tasks: [ … ]          # section 5
open_questions: [ … ] # section 6
findings: [ … ]       # section 7, when an existing breakdown was challenged
```

Required: `format`, `meta.title`, `meta.date`, `verdict`, and the lists the level calls for
(section 2).

## 2. The verdict

```yaml
verdict:
  level: role
  first_read: task
  why: Quatre sortes de cas arrivent et chacune est traitée autrement.
  answers:
    finished: {answer: 'no', evidence: '« ça ne s''arrête jamais, il y a toujours une session en cours »'}
    fixed_order: {answer: 'no', evidence: un report ne suit pas les étapes d'une session confirmée}
    choice: {answer: 'yes', evidence: « je regarde ce qui arrive et je décide »}
  basis: declared
```

| Key | Values | Meaning |
|---|---|---|
| `level` | `task`, `process`, `role`, `position`, `other` | The level of the context (`references/levels.md`). `position`: a post or a team, cut into roles. `other`: an objective, a tool, a rule; `other` then says which, and what work it points to. |
| `first_read` | same values, optional | What the context was called or looked like before the questions. Written when it differs from `level`: it is what the person learns. |
| `why` | text | One or two sentences, in the person's words when possible. |
| `answers` | `finished`, `fixed_order`, `choice` | The three questions, all three required even when the first yes gave the level: the two others are what the person checks the verdict against. Each has `answer` (`'yes'`, `'no'`, `'unclear'`, between quotes: YAML reads a bare yes as a boolean) and `evidence` (a quote, a fact read, a date). `finished` is yes only when both halves of question 1 hold: one can tell when it is finished, and it is done in one go by one person, one agent or one tool. A process has an end too: for it the answer is no, and the evidence says what breaks « one go ». |
| `other` | text | Required when `level` is `other`. |
| `basis` | `observed`, `declared`, `inferred` | Read in a source, said by the person, or deduced. An `inferred` verdict has an entry in `open_questions`. |

What each level calls for:

| `level` | The file holds |
|---|---|
| `task` | exactly one task, no process, no role |
| `process` | at least one process and its tasks; no role required |
| `role` | at least one role with its routing, its processes and its tasks |
| `position` | at least two roles |
| `other` | nothing required; the work it points to, when the person named it |

## 3. A role

```yaml
- id: R1
  name: Organiser les sessions de formation
  mission: Faire en sorte que chaque session confirmée se tienne, soit évaluée et facturée.
  holders: [Chargée de formation]
  entries:
    - {what: session confirmée par un client, from: équipe commerciale, frequency: 6 par mois}
  routing:
    - {case: Session confirmée, to: P1}
    - {case: Demande de report d'un client, to: T9}
    - {case: Litige sur une facture, to: Direction (Camille Roche)}
  fallback: Camille Roche
```

Required: `id` (`R<n>`), `name` (verb and object), `routing` (at least two cases). `to` is the
id of a process, of a task or of another role, or a free text naming a person. `fallback` is the
person for the cases the routing does not list.

A process that was named and not cut yet is written in `to` as a text (« à découper : Renouveler
le contrat d'un client ») and listed in `open_questions`: one process is cut per conversation.

## 4. A process

```yaml
- id: P1
  name: Organiser une session de formation
  role: R1
  recurrence: recurring
  trigger: {what: le client confirme la session par écrit, type: event, frequency: 6 par mois}
  steps: [T1, T2, T3, T4, T5, T6, T7, T8]
  phases:
    - {name: Réserver, steps: [T1, T2], result: 'salle réservée, formateur confirmé, déroulé validé'}
    - {name: Convoquer, steps: [T3, T4], result: 'convocations envoyées, dossier de la session prêt'}
    - {name: Tenir, steps: [T5], result: session tenue et émargée}
    - {name: Clôturer, steps: [T6, T7, T8], result: 'évaluations lues, attestations et facture envoyées'}
  exit: Feuilles d'émargement signées, évaluations reçues, facture envoyée.
  gates:
    - {after: T2, who: Responsable pédagogique, what: valide le déroulé}
  variants:
    - {case: session financée par un OPCO, change: ajoute l'envoi du dossier de prise en charge après T1}
  next: []
```

Required: `id` (`P<n>`), `name`, `trigger.what`, `steps` (at least two task ids, in order),
`exit` (the proof that it is over).

| Key | Values | Meaning |
|---|---|---|
| `recurrence` | `recurring`, `one-off` | `one-off`: a project cut to be followed, not yet a process. Default `recurring`. |
| `trigger.type` | `event`, `schedule`, `manual` | What starts it: something that happens, a date, a person who decides. |
| `fixed_order` | `true`, `false` | `false` means the next step depends on the case: the script refuses it as a process (it is a routing). Default `true`. |
| `phases` | list of `{name, steps, result, parallel}` | Optional up to 7 steps, expected beyond. The phases hold every step once, in the order of `steps`. `parallel: true` says the tasks of the phase have no order between them: they start together, and the phase ends when all are done. |
| `gates` | list of `{after, who, what}` | A human validation that can stop the process, after the step `after`, by someone who does not do that step. A validation that is a piece of work of its own (a meeting where someone decides, a review of an hour) is a task, with no gate on it: one event is written once. |
| `variants` | list of `{case, change}` | A case that keeps the path with a step added or skipped. `change` says the step, who does it and its result when they are known; the step a variant adds is not written as a task. |
| `next` | list of process ids | The processes that start when this one ends. |

## 5. A task

```yaml
- id: T3
  name: Envoyer les convocations aux participants
  role: R1
  by: Chargée de formation
  input: Liste des inscrits, lieu et horaires confirmés
  output: Convocation reçue par chaque inscrit, avec le lieu, les horaires et le programme
  minutes: 30
  wait_after: réponses des participants (jusqu'à J-3)
  tools: [messagerie, modèle de convocation]
  status: C
  notes: Le modèle existe ; la liste des inscrits est recopiée à la main.
```

Required: `id` (`T<n>`), `name` (verb and object), `output` (the result someone can check).
Expected: `by` (who does it: a job, a person, a tool, an agent), `input` (what it starts from),
`minutes` (one execution, for a task done by a person).

| Key | Meaning |
|---|---|
| `input` | What the task starts from. |
| `output` | The result, as someone else can check it. « Le devis est envoyé » rather than « envoi du devis ». |
| `by` | One name. A list when several people each do the task alone, or hold it together (a meeting, with `live: true`); two people one after the other are two tasks. |
| `minutes` | The work of one execution, without the waits. Not written for a task a tool does alone. |
| `live` | `true` for a meeting, a workshop, a call or a session held with other people: it is one task whatever its length, and the script does not question its duration. |
| `wait_after` | What is waited for once the task is done, before the next step or before the end of the phase, and how long. |
| `deadline` | When the task must be done by, as the person says it: « avant le premier jour », « quinze jours avant la session ». |
| `status` | Optional, how it is done today: `A` automated, `S` done by the AI with a skill and validated by a person, `C` helped by an AI in a conversation, `M` manual, `J` human judgment. |

## 6. Open questions

```yaml
open_questions:
  - about: T6
    question: Qui relance les participants qui n'ont pas répondu à l'évaluation ?
    assumption: personne aujourd'hui ; le bilan part avec les réponses reçues
```

What the person could not answer, with the assumption kept. An assumption is never written as a
fact in a task.

## 7. Findings, when an existing breakdown was challenged

```yaml
findings:
  - about: « Gérer les inscriptions » (étape 2 de la procédure)
    kind: too-large
    text: Trois résultats et une attente ; la procédure la décrit en une ligne.
    fix: Remplacée par T1, T2 et T3.
```

One finding per defect of the breakdown as it was given; the lists above hold the corrected
cut.

| `kind` | The line as it was given |
|---|---|
| `wrong-level` | Called a task and is a process, called a process and is a routing, called a role and is a process. |
| `too-large` | Several results, a wait, a second person or more than half a day in one line. |
| `too-fine` | A click, a screen, a step of less than five minutes whose result nobody checks. |
| `wait` | A wait or an event written as a step: nobody of the team does it (« signature du contrat par le salarié », « livraison du matériel »). It becomes the `wait_after` of the task before it. |
| `trigger` | What starts the process, written as its first step (« recevoir l'accord de la direction »). It becomes `trigger`. |
| `variant` | A case written as a step (« si c'est un alternant : … »). It becomes a line of `variants`. |
| `routing` | Steps whose order or presence « depends on the case », beyond one step added or skipped. |
| `no-trigger`, `no-exit` | The process does not say what starts it, or how one knows it is over. |
| `no-result`, `no-owner` | A task does not say what it produces, or who does it. |
| `other` | Anything else; `text` says what. |

## 8. What the script checks

Errors (exit code 1): the format and the required keys; ids unique and of the right form; every
id cited exists; the lists the level calls for; a process of one step; a process without a
trigger or an exit proof; `fixed_order: false`; a task without `output`; phases that do not hold
every step once and in order; a role with fewer than two routing cases.

Warnings (to read, exit code 0): the sizes of `references/scale.md` (a task over 240 minutes or
under 5, a process over 7 steps without phases or over 12 steps, a role over 12 cases or 20
tasks, a position over 8 roles); a task name that joins two actions (it opens on two verbs, it
says « puis » or « then », or « et » is followed by a French infinitive; an English name that
joins two actions further on is not seen: read the names yourself); a task without `by`,
without `input` or without `minutes`; a gate held by the person who does the step it follows; a
process whose steps are all done by the same person in 15 minutes or less; a task that no
process and no routing reaches; an `inferred` verdict with no open question.

`--summary` prints the cut as tables, to show the person.
