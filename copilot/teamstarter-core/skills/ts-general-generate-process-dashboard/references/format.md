# The format `process-run/v1`

One YAML file per run of a process: one onboarding, one closing, one hire, one session. It is
the only place where the state of the run is written. The page and the document are built from
it by `scripts/build_dashboard.py`, which also checks it. A filled-in example:
`assets/exemple.run.yaml`.

The keys and the closed values are in English; the texts are in the language of the people who
read the page (`meta.language`, `fr` or `en`).

Quotes: between `{ }` or `[ ]`, a text that holds a comma, a colon or a question mark is written
between quotes; otherwise YAML cuts it at the comma and the script reports an unknown key.
Anywhere, a value written on one line that holds a colon followed by a space (French puts one
before and after « : ») is written between quotes too, or the file cannot be read. Double quotes
suit French text, which is full of apostrophes. A long text is easier on its own lines
(`content: >-`, or `content: |` to keep line breaks and lists).

## 1. The file

```yaml
format: process-run/v1
meta: {…}        # section 2
objects: [ … ]   # section 3, optional
steps: [ … ]     # section 4
questions: [ … ] # section 6, optional
log: [ … ]       # section 7, optional
theme: {…}       # section 8, optional
```

## 2. `meta`

| Key | Required | Meaning |
|---|---|---|
| `title` | yes | What this run is, as people call it: « Session Manager avec l'IA, 9 et 10 décembre 2026 », « Clôture de novembre 2026 ». |
| `short_title` | | The name of the page in a browser tab or a gallery, two to four words. Defaults to `title`. |
| `process` | yes | The process this run follows. When the organization has a referential of its processes, its name there. |
| `updated` | yes | The date of the last change of the file. |
| `owner` | expected | Who drives the run. |
| `goal` | expected | The proof that the run is over: the exit proof of the process, for this run. |
| `started`, `due` | | Dates: the day of the fact that started the run; the day it must be over. A due date nobody gave is left out, and a question is opened. |
| `pitch` | | One or two sentences: what the run is for. |
| `why` | | What started this run, in the requester's words when there are some. |
| `observations` | | A list of texts, each starting with where it comes from: « Lu dans le contrat : … », « Conviction (Inès Lambert, 17 novembre) : … ». |
| `organization`, `sponsor` | | The organization; who decides or validates. |
| `people` | | A list of `{role, name}`: the other people of the run. |
| `state` | | `running` (default), `paused`, `done`, `dropped`. |
| `language` | | `fr` (default) or `en`. |
| `url` | | Where the page is published, once it is. « Prompt me » puts it in the copied text. |
| `links` | | A list of `{label, url}`: the folder of the run, the contract, the board. |
| `sources` | | A list of texts: what the file was written from. |

## 3. `objects`

```yaml
objects:
  - {name: Feuille d'émargement, what: La preuve de présence signée par demi-journée., here: Quatre demi-journées ; elle déclenche la facture.}
```

The main things the run creates, changes or reads, in the words of the people who do the work:
seven at most, one short sentence per cell. Optional: a reader who knows the process does not
need it.

## 4. A step

```yaml
- id: 4
  name: Clôturer
  status: doing
  started: '2026-12-10'
  due: '2026-12-18'
  who: Inès Lambert, Sarah Petit
  produced_by: tâches T6, T7 et T8 du découpage
  output: évaluations lues, attestations et facture envoyées
  mode: C
  gate: {who: Camille Roche, what: valide le bilan avant envoi, state: pending}
  intro: Les réponses au questionnaire sont acceptées jusqu'au 15 décembre.
  items: [ … ]   # section 5
```

The steps are in the order of the process. They are never removed, merged or reordered during a
run: a step that does not apply is `skipped`, with its reason.

| Key | Required | Meaning |
|---|---|---|
| `id` | yes | A number or a short text, unique, that never changes. |
| `name` | yes | The step, in a few words. |
| `status` | yes | `todo`, `doing`, `done`, `skipped`, `blocked`. |
| `output` | yes | What exists when the step is over. A state someone can check. |
| `who` | expected | Who does the step. Several names when several people do its items. |
| `date` | when `done` | The date it was finished. |
| `started` | | The date of the first fact of the step. |
| `due` | | The last day on which the step is still on time: « avant le 4 janvier » is `'2027-01-03'`. The day after, a step that is not done shows « late ». |
| `reason` | when `skipped` or `blocked` | Why it does not apply; what blocks it. |
| `unblock` | | For a blocked step: who can unblock it. |
| `produced_by` | | The tasks, the tool, the skill or the meeting that produce the step. |
| `mode` | | How the step is done today: `A` automated, `S` by the AI with a skill and validated by a person, `C` with the help of an AI, `M` by hand, `J` a human decision. |
| `gate` | | A human validation that closes the step: `{who, what, state, date}`, `state` being `pending`, `passed` or `refused`; `date` required once it is passed or refused. |
| `intro` | | A free text shown before the items. |
| `items` | | What the step must produce or check (section 5). |

## 5. An item

An item is one thing the step must produce or check: a task of a phase, a deliverable, a
verification. Its `state`:

| `state` | Meaning | Required with it |
|---|---|---|
| `todo` | Not done yet. | `fills`: what fills it, who does it and with what. It also holds what is already known (« Erwan Jaffré ; il dit l'avoir en tête, rien d'écrit au 21 décembre »). The page shows it as a block to fill. |
| `proposed` | Said done or produced, and not confirmed yet: it waits for someone's validation, or for the date and the source that would make it `done`. | `content` or `link`. `validator` names who validates. |
| `missing` | Started, and one piece of information is missing. | `missing`: which one. |
| `done` | Done and validated. | `content` or `link`: what was done and when, or the proof. |
| `na` | Does not apply to this run. | Nothing. It does not count in the percentage. |

Other keys: `name` (required), `who`, `date`, `due` (the last day on which the item is still on
time; the day after, an item that is not done shows « late », and so does its step), `source`
(where the fact was read), `link` (an http or https address).

A wait is an item too. What the run waits for from someone outside the team (a signature, a
delivery, an answer) is an item named « Attente : … », to do until it has happened, done with
the date it happened. A step is not over while the thing it waits for has not come.

A `done` item needs a date or a proof, and where the fact was read: « commandé le 14 décembre »,
said by the person who ordered, is `done` with that person as its source. « C'est fait », with
neither date nor proof, is `proposed`.

`content` takes a small subset of markdown: paragraphs, `-` lists, numbered lists, simple
tables, `` `code` ``, `**bold**` and links. No bold label followed by a colon, no em dash.

## 6. A question

```yaml
questions:
  - id: Q2
    text: Le client veut-il une facture pour le groupe ou une facture par participant ?
    owner: Léa Martin
    blocks: 4
    state: open
    asked: '2026-12-11'
```

`state` is `open` or `closed`. An open question names who answers (`owner`) and, when it does,
the step it blocks (`blocks`, a step id). A closed question carries its `answer` and its `date`.
A question is closed in the file, never only by a sentence in a step.

When nobody knows who answers, `owner` is left out, never guessed: the page says « non connu »,
the script warns, and finding who answers is the first thing to ask. A question about one item
names it in its text; `blocks` is for a question that stops a step.

## 7. The log

```yaml
log:
  - {date: '2026-12-04', who: Inès Lambert, what: 'Un participant se désiste ; son remplaçant est convoqué.'}
```

What happened to the run that the steps do not say: a decision, a change of date, an incident.
One line per fact, with its date.

## 8. The theme

```yaml
theme:
  accent: '#0b6e69'
  on_accent: '#ffffff'
  accent_dark: '#7fd6cf'
  on_accent_dark: '#06302d'
  font: 'Gilroy, Avenir Next'
```

The organization's accent color in the light and the dark theme, the text color on it, and its
font names (the page does not load a font: it uses the font when the reader's device has it).
Without a theme, the page uses its neutral tokens. For a full restyle, the organization changes
the tokens at the top of `assets/dashboard.template.html`.

## 9. What is computed, never typed

- The percentage of a step: the share of its items, `na` left out, that are `done`; a gate
  counts as one more unit, done when `passed`. Without items nor gate: 100 when the step is
  `done`, 0 otherwise. A `skipped` step counts 100.
- The global percentage: the mean of the steps.
- The current step: the first one, in order, that is `todo`, `doing` or `blocked`.
- « to complete »: a step whose status is `done` and whose percentage is under 100 shows
  « to complete », not « done ».
- « late »: a `due` before the day the page is built, on a step that is not done nor skipped,
  or on one of its items that is not done. `--today YYYY-MM-DD` builds the page as of another
  day.
- The steps reached: every step that is not `todo`, and the current step. Two steps can be in
  progress at the same time; the header names the first and lists the others.
- The points of « Prompt me »: every item `todo`, `proposed` or `missing`, every blocked
  step, every pending gate of a step that has started, every open question. The button counts
  those of the steps reached; a tick adds those of the steps to come.

## 10. What the script checks

Errors (exit code 1, nothing is written): the format and the required keys; an unknown key; a
date that is not one; fewer than two steps; a step without `output`; `done` without `date`;
`skipped` or `blocked` without `reason`; an item `todo` without `fills`, `done` or `proposed`
without `content` nor `link`, `missing` without `missing`; a closed question without `answer`; a
question that blocks a step that does not exist; a link that is not http or https.

Warnings (to read, exit code 0): no `owner`, no `goal`, a step without `who`; more than 12 steps;
a step `todo` whose items have started; a step `done` with points still open; a step started
while an earlier one is to do; a late step or a late item; an open question without `owner`; a
run `done` with steps that are not; em dashes or middle dots in the texts.
