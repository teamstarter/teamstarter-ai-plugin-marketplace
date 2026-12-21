---
name: ts-general-generate-process-dashboard
description: "Build and keep up to date the follow-up page of one run of a process: one onboarding, one monthly closing, one hire, one project. The page has the architecture of the process, one section per step in order, and fills step by step: where the run is, what is expected now, by whom and by when, what each step produced with its proof, what blocks, the open questions, a completion percentage computed from what is done, and a questionnaire of the open points to send to the people who know. Writes the run file (process-run/v1), checks it and builds the page with a script, and updates it each time a step advances. Use when someone wants to follow, track or pilot the execution of a process, a procedure or a recurring project, asks where a run is, or wants a dashboard or a tracking page for a process. Triggers: 'track this process', 'process dashboard', « suis ce processus », « tableau de bord du processus », « où en est », « mets à jour le suivi »."
metadata:
  version: "1.0 (2026-11-30)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-generate-process-dashboard; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Generate a process dashboard

Speak and write to the person in their language; this file is in English. The texts of the run
file and of the page are in the language of the people who read the page (`meta.language`); the
keys and the closed values stay as in the format (`references/format.md`).

A process cut into tasks is not yet a process that is followed. Three weeks into a run, people
ask where it is, nobody knows what is expected of them now, and a step said to be done has its
proof in someone's mailbox. This skill gives one run of a process one page, built on the steps of
the process: each step shows its state, who does it, what it produced and where the proof is,
and the page says at the top what is expected now.

It produces:

1. the run file (`process-run/v1`, YAML): the only place where the state of the run is
   written;
2. the page: one self-contained HTML file built from the run file by the script, published
   at one address and rebuilt at each change;
3. on request, **the document**: the same content in markdown, for a folder, a wiki or an
   e-mail.

One page follows one run of one process. It is not a description of the process in general, and
not a board of several runs.

## Skill files

| File | When to read it |
|---|---|
| `references/format.md` | Before writing or changing a run file: the keys, the states, what is computed, what the script checks. |
| `references/page.md` | Before the first build: what the page shows, the ten rules the run file follows, the checks before publishing. |
| `assets/exemple.run.yaml` | The form of a filled-in run file (fictitious organization). Never copy its content. |
| `assets/dashboard.template.html` | The template the script fills. An organization changes its tokens to restyle the page; nothing else is edited by hand. |
| `scripts/build_dashboard.py` | Every step below: check, build, start from a breakdown, get a run file back from a page. |
| `PROMPT.md` | Not for you: the standalone version of this skill, for a person whose AI assistant has no skills. |

## Rules

1. The page is a projection of the run file. Change the file, then build. Never edit the
   page.
2. One section per step, in the order of the process, from the first day. A step is never
   removed, merged or moved during a run; a step that does not apply is `skipped`, with its
   reason.
3. Filled step by step. A step not reached holds what is known about it: who will do it,
   what it must produce, what fills each item. Never write a step from what you expect it to
   contain.
4. A status comes from a fact: a message, a document, a date someone gave, something you did
   in this conversation. « Probably done » is `todo` or a question.
5. « Done » carries its proof, « to do » says what fills it. A done item says what was done
   and when and where that was read; an item to do names who does it, with what, for which
   result.
6. What is not known is written as missing, or as an open question with the person who
   answers. Never a plausible value.
7. Read before asking. What a document, a message or a connected tool says is read. Ask only
   for what is missing, in one round of three or four questions, with the question tool when you
   have one; each question names what it is about and never says « above ».
8. One run, one page, one address. An update rebuilds the same page at the same address.

## Step 0: What is followed

Settle three things before writing, from the conversation first:

- The run. Which occurrence: « l'intégration de Brume & Fils », « la clôture de novembre ».
  Its name is the title of the page.
- Is it a process? A single action with one result is a task: it is followed by its result,
  and needs no page; say so. Steps that « depend on the case », or that nobody can list, are not
  ready to be followed: cut the process first, with `ts-general-challenge-process-breakdown`
  when it is installed, otherwise with the short rules of step 1.
- Does a run file exist? Look for it before creating one: a `.run.yaml` file in the
  conversation or in the folder of the run, or the page already published (step « Updating a
  run »). Two files for one run is the first cause of a page that lies.

## Step 1: Get the steps

Take them from the first source that exists:

1. A breakdown (`process-breakdown/v1`, from `ts-general-challenge-process-breakdown`):

   ```bash
   python3 scripts/build_dashboard.py --init <cut>.breakdown.yaml --title "<the run>" --out <run>.run.yaml
   ```

   The phases become the steps and their tasks the items; without phases, each task is a step.
   Every step is `todo`. `--process P2` chooses the process when the file holds several. What
   the command carries over, and what you then do with it:

   - a wait after a task becomes an item « Attente : … », to tick with the date it happened;
   - a validation becomes the `gate` of the step that holds its task;
   - who does each task, what it starts from and its deadline go into the `fills` of its item;
   - each variant becomes an observation: rewrite it to say whether it applies to this run
     (« Variante alternant : ne s'applique pas, Jeanne Collin est en CDI »), or leave it out;
   - the open questions about a task of the process become open questions of the run, without
     an owner: name who answers, or close those this run does not meet;
   - nothing else: no start date, no due date, no owner. No fact of the breakdown gives them.
2. The organization's referential of processes, when it has one: the tasks of the process in
   order, who does each, its result, the exit proof of the process, its human validations.
3. A procedure, a checklist, a template of the tool the team uses. Check it against the
   short rules below before using it as it is.
4. The person, with three questions: what starts it; the steps in order and who does each;
   how one knows it is over.

The short rules of a list of steps that can be followed:

- 3 to 12 steps, in a fixed order. Beyond 12, group the tasks in phases: one step per phase, one
  item per task.
- Each step has a result someone can check, and a person or a tool that does it.
- A wait (a signature, a delivery, an answer) is not a step: it is an item « Attente : … » of
  the step whose work it ends, done with the date it happened.
- A validation that can stop the run, by someone who does not do the step, is the `gate` of the
  step it closes. A meeting where someone decides is an item, with no gate on it.
- A step is finished before the next one starts. An item that can stay open while the next step
  runs belongs to that next step: otherwise the page names as current a step that waits for one
  late item while the work is elsewhere.
- A case that changes most of the steps is another process, with its own page.

## Step 2: Write the run file

Read `references/format.md` and `references/page.md`. Then, for this run:

1. `meta`: the title, the process, who drives the run, what started it (`why`), the proof
   that it will be over (`goal`), the due date, the links to the documents of the run.
2. Each step, from the facts you can read: its status, its date, who, its output. Read the
   documents and the messages of the run, and the tools you can reach, before asking.
3. The items of each step: one per thing the step must produce or check. `done` with what
   was done, when, and where you read it; `proposed` when it was said done with neither date
   nor proof, or waits for someone's validation; `missing` with the information that is
   missing; `todo` with what fills it and what is already known; `na` when it does not apply to
   this run.
4. The dates. `due` is the last day on which a step or an item is still on time: « avant le 4
   janvier » is `'2027-01-03'`. A deadline that only one item has goes on that item.
5. The questions nobody could answer, each with who answers and the step it blocks. When nobody
   knows who answers, leave `owner` out and say so to the person: never a likely name.
6. The log: what happened that the steps do not say.

Then ask the person, in one round, only what the sources did not give and the page needs now:
the owner, the due date, the state of the current step. What they do not know is not written:
an item is `missing`, a due date nobody gave is left out and becomes an open question.

Write literally: no em dash, no middle dot between facts, no bold label followed by a colon.

## Step 3: Check and build

```bash
python3 scripts/build_dashboard.py <run>.run.yaml --html <run>.html
```

Correct every `ERROR`: the script writes nothing while one remains. Read every `WARN`: a step
done with points still open, a step started while an earlier one waits, a late step, a missing
owner. Correct it, or keep it and tell the person. Then go through « Before publishing » in
`references/page.md`.

Add `--standalone` for a complete HTML document, to open from a folder or to host elsewhere;
without it, the file is the form a publishing tool wraps in its own document. `--md <run>.md`
writes the document. The page is dated the day it is built: a due date is late against that
day, and `--today YYYY-MM-DD` builds it as of another one.

## Step 4: Show, publish, file

1. Publish the page with the tool that publishes a page at an address (an artifact), when you
   have one: the file built without `--standalone`, under the short title of the run. Write the
   address in `meta.url`, build again and publish again at the same address: « Prompt me » then
   carries the address in the text people copy. Without such a tool, build with `--standalone`
   and give the file.
2. Give the run file, named `<date>-<slug>.run.yaml`, and say where it lives: next to the
   documents of the run, in the folder the person names. When the organization files its
   deliverables with a skill (`ts-general-rpt-file`, `ts-general-os-place`), use it. The run file
   is also embedded in the page: a page alone is enough to resume.
3. Say in three lines where the run is: the current step and the other steps in progress,
   what is expected now and from whom, the number of open points (the one on the « Prompt me »
   button). Then ask, with the question tool, whether the current step and the person who does
   it are right. No answer: give the files and say the state was not confirmed.

## Updating a run

Do this when the person says a step advanced, pastes the answers of « Prompt me », asks to update
the follow-up, or when you have just done the work of a step in this conversation.

1. Get the run file: the file of the conversation, else the folder of the run, else the
   published page:

   ```bash
   python3 scripts/build_dashboard.py --extract <page>.html --out <run>.run.yaml
   ```

2. Change only what the facts change. One fact, one change, with its date and its source.
   In a pasted « Prompt me » text, `[4.3]` is the third item of step 4, `[4.B]` what blocks step
   4, `[4.V]` its validation, `[Q2]` the question Q2. An answer that says « c'est fait » with
   neither a date nor a proof makes the item `proposed`, not `done`: ask for the proof once.
3. Move the statuses that follow: a step whose items are all done and whose validation is
   passed becomes `done`, with its date; the next one becomes `doing` when someone started it.
   A question answered is closed, with its answer.
4. Set `meta.updated`, add a line to the log when something happened that the steps do not
   say, then check, build and publish at the same address, with a label that names the step.
5. Say what changed in two lines, then the current step and what is expected now.

## Answering « where are we? »

Read the run file and answer from it, without building: the current step, who does it, its due
date and whether it is late, what is expected, what blocks, the open questions and who answers
each. When the file is older than what the conversation says, say so and propose the update.

## What the skill does not do

- It does not do the steps, and does not notify anyone: the questionnaire of « Prompt me » is
  sent by the person.
- It does not show several runs on one page. One page per run; the list of the runs is the
  folder where the organization keeps them.
- It does not change the process. A step added for one run is written in the log; a change of
  the process itself goes back to its breakdown.
- It never writes a status, a date or a name that no fact gives.
