---
name: ts-general-rpt-observe
description: "Propose the diff of a task of the organization's Cartography in Teamstarter when a work session with Claude learned something its entry does not say: duration, frequency, tools, data and AI access, method, where the deliverable goes, template, status, a missing task, or a blocker (a new problem that keeps the task from progressing, a known blocker in progress, resolved or dropped). Reads the task through the Teamstarter connector, compares the session with its entry and the observations already pending, shows the diff and, after the person's approval, deposits an observation (rpt-observation/v1) in the Cartography, where it waits pending. Use at the end of a work task done with Claude, after a skill, a scheduled task, an agent or a connector of a task was created or changed (the agent's own entry included), when the organization's instructions ask for it, or when someone says 'update this task's entry', « mets à jour la fiche de cette tâche » or « ce bloqueur est levé »."
metadata:
  version: "1.21 (2026-12-08)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-rpt-observe; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Propose the diff of a task of the RPT referential

Speak and write to the person in their language; this file is in English.

The organization describes each task of the company in the RPT referential: its input, its
deliverable, its tools, its data, its duration, its automation status. Most entries have gaps:
83% of tasks have no measured duration, 92% have no link to a written method. A session that does
the task sees them. This skill reports them without an interview.

It also reports what keeps the task from progressing. The organization keeps its **blockers** in
a register of its Cartography: one entry per
problem, with the tasks it holds back, its type and the state of its resolution. A session that
hits a problem (access refused, data missing, decision awaited, tool broken) proposes a new
blocker; a session that sees a known blocker move (someone works on it, it was lifted, it no
longer matters) proposes its new state.

It never writes in the referential. It writes an **observation**: a file that proposes changes,
field by field, with the value before, the value after and the sentence that proves them.

The observation is deposited in the organization's Cartography in Teamstarter through the
Teamstarter connector (`kind: OBSERVATION`) and waits there, pending. Nothing is written in a
folder or a PR.

The person sees everything that is sent and gives their approval before it is sent.

**The organization's Cartography.** The skill carries no data of any organization. Everything it
reads and sends goes through the Teamstarter connector, with the person's own account: its tools
`list-schema`, `describe-type`, `run-query` (read) and `run-mutation` (write). A member's access
carries their organization: pass nothing. An access to several organizations (Teamstarter's team)
passes `organizationTag`, the organization's tag, in each call. Queries take their `where` in the
variables (type `SequelizeJSON`), and lists stop at 50 rows unless `limit` says more.

Read first the settings of the Cartography, set by its admins in the platform:
`query { cartographySetting { organizationConfig privacy owners } }`. `organizationConfig` is the
organization (its `name`, its `language`), `privacy` what is never sent, `owners.referential` the
person in charge of the Cartography. Never guess a value.

**Without the connector** (its tools are not in your list): nothing can be read nor sent. Say so in
one sentence and tell the person how to connect it: in Teamstarter, their profile, page
`/<tag>/person/me/connection`, panel « Claude », copy the address of the connector into their
assistant. Then write in one line per task what would change in its entry, so that they can come
back to it, and stop. An error that says the Cartography is not open to the organization: say it
as it is, and stop the same way.

**Without tasks yet.** An observation completes an entry of the Cartography. When it holds no task
yet (`query { cartographyTaskCount }` answers 0, which is normal before the first maps are
deposited), there is no entry to complete: say so in one sentence and propose the mapping
(`ts-general-check-process-cartography`) instead. Write no observation.

## When

- At the end of a work task done with Claude, when the organization's global context asks for it
  (the instructions of the organization), or when the task's prompt says so.
- After a change to the **tooling** of a task, even when the session felt like maintenance: a
  skill written or changed, a scheduled task or a routine created or changed, an agent improved,
  a connector added. These change what the entry says (status, tools, method, who does it,
  frequency, blockers). Find the tasks first: those whose `tools` or `method` cite the skill
  (step 1, point 2), or whose blockers name the tool.
- When someone asks to update a task's entry, or to note what was just learned.

Not for a conversation that is not a work task, nor in a session where nobody can answer
(autonomous worker, routine): sending requires a person's approval. There, write in the run's
recap, in one line per task, what would change in its entry ("TECH-T11.16: status M → S,
blocker BLK-102 lifted"), so that the person who reads the recap can launch this skill. If the session learned
nothing that the entry does not already say, say so in one sentence and stop.

## Step 1 — Find the task

In this order:

1. **The id is given**: in a prompt ("task CSM-T6.19 of the Cartography", « tâche CSM-T6.19 de
   la Cartographie »), on the sheet of the task in the Cartography page, in a ticket or in a
   message.
2. **A skill used in the session serves a task**: read the tasks whose tools name it,
   `query rpt($w: SequelizeJSON) { cartographyTool(where: $w) { key name taskTools { task { key name status } } } }`
   with `$w` = `{"key": "skill:<skill name>"}`.
3. **Otherwise, search the Cartography** for the tasks whose name matches the work done, one
   word at a time:
   `query rpt($w: SequelizeJSON) { cartographyTask(where: $w, limit: 20) { key name status typeKey replacedByKey role { key name teamCode } } }`
   with `$w` = `{"name": {"iLike": "%<word>%"}}`. Keep those of the person's team first. Propose
   one to three tasks and ask which one with the question tool; the last answer is "None: it is a
   new task".

A task whose `replacedByKey` is set was replaced: use the task of that key.

## Step 2 — Read the entry, then what is already pending

Read the task's entry in the Cartography, with its blockers, whatever their state:

```
query rpt($w: SequelizeJSON) { cartographyTask(where: $w) { key name status frequency
  measureMinutes measureRuns input output method stakesLevel stakesText jobWhen jobSoThat okrs
  role { key name } performers { label } tools { tool { key } }
  dataSources { crud dataSource { key } } files { side kind url pattern toolKey what container }
  improvements { state targetStatus buildKind buildSize }
  blockerTasks { blocker { key text type state openedOn resolvedOn resolution ownerRoleKey } } } }
```

with `$w` = `{"key": "<KEY>"}`. In `files`, `side` is `OUTPUT` (`output_files`), `INPUT`
(`input_files`) or `TEMPLATE` (`templates`); `performers` gives `by`; the `target` of the task is
the `targetStatus` of its improvement `CONFIRMED` or `DONE`. For a change to the AI's access to a
data source, also read the source:
`cartographyDataSource(where: $w) { key nameEn nameFr tools { connector crudEnabled crudAvailable crudUnavailable tool { key } } }`
with `$w` = `{"key": "data:<…>"}`. Keep the values as read, written the way the observation
format writes them (`references/format-observation.md`): they become the `before` values.

The platform keeps each observation pending and does not apply it by itself: the entry does not
change with it, and other sessions may already have proposed what you are about to see. Read them
before comparing. The platform files each observation under the element its first change names
(`targetKey`):
`query rpt($w: SequelizeJSON) { cartographyObservation(where: $w) { fileName observedOn content } }`
with `$w` = `{"targetKey": "<KEY>", "state": "PENDING"}`; `content` is the observation file. Read
the task's, then those of each blocker of the task (`$w` = `{"targetKey": "BLK-12", "state":
"PENDING"}`). A new blocker is in the file of the first task it holds back, so it shows up with
the task's own changes.

In these files, ignore changes that have a `result`: they are already processed. The others are
**pending**: count their values as already known.

## Step 3 — Compare the session with the entry and with what is pending

For each field of the table in `references/format-observation.md`, ask yourself whether the
session showed it differently from the entry. The most frequent cases:

- the duration of the work (`measure`), when the entry has none;
- a skill, a project, an agent or a software used (`tools`), with its type: a Claude project, a
  custom GPT or a Gem is a `project`, not a `skill` (README_operations.md §1.21); a data source
  read (`data`), what the task did with it (`crud`: created, read, updated, deleted), and the
  AI's access to that source: the connector worked, was missing, or reached the tool without the
  right the task needed (reading worked, updating was refused: `crud` of the source's tool, and
  a blocker with `tool` and `crud` when it holds the task back);
- the link to the method followed or written (`method`);
- where the deliverable was stored (`output_files`), where the files the task read were
  (`input_files`) and the template it started from (`templates`): the skill
  `ts-general-rpt-file` passes you what it recorded, with the folder of the data tree
  (`container`) when it is one;
- an OKR key result that the deliverable moves directly (`okrs`), when the entry names none.

**Blockers.** Then ask yourself whether the session hit a problem that keeps the task from
progressing, or saw a known blocker move. Two shapes (reference, "Blockers"):

- **A new blocker** (`blocker: new`): the session hit a problem that no blocker of the task
  describes: an access refused, data missing or out of reach, a decision awaited, a tool broken
  or missing, a connector absent, a licence, a provider that does not answer. `after` gives its
  text (the problem in one sentence, in the organization's language), its type, the tasks it
  holds back, and, when known, the role that can lift it (`owner`). A problem that a blocker of
  the task already describes is not a new blocker: if it now holds back another task too,
  propose its `tasks` with that task added.
- **A known blocker that moves** (`blocker: BLK-12`, one field per change): `state` to
  `in_progress` (someone works on it), `resolved` (it was lifted: also propose `resolution`, what
  lifted it: "connector enabled", "access granted by the admin", "decision taken at the
  committee") or `dropped` (it no longer matters: `resolution` says why); `open` again if a
  resolved blocker is back. Also `text`, `type`, `tasks` or `owner` when the session shows them
  differently.

The skill never deletes a blocker. A blocker that no longer applies is `resolved` or `dropped`;
the register keeps it, with its dates, so that one can see what was lifted and how long it took.

Only the work problem goes into a blocker: no content of a message, of an e-mail or of a
document, no client name, no name of the person who refused or did not answer. "No access to the
CRM exports", not what was said or by whom. A problem the person mentions without the session
seeing it is `declared`; a problem you only suppose is not written: ask the person, and write it
as `declared` if they confirm it.

The `blocker` and `blocker_type` fields of a task are no longer proposed: in the referential, they
are computed from the register.

**Automating a task.** When the session builds or changes a skill, an agent or a scheduled task
for the task, the automation needs to know where the task reads and writes its files. If the
entry has neither `input_files` nor `output_files`, ask once where they are: propose first the
folders of the data map that hold this kind of file (`cartographyContainer(where: $w) { key name toolKey path url holds naming state }`, with `$w` on `toolKey` or `name`),
and write the answer in the same observation, with `container` when it is a folder of the data
tree, `kind: none` when the task keeps no file on that side, or `kind: private` when the person
does not disclose where (a confidential place: no link, pattern or container).

**Agents.** When the session created or changed a scheduled task, a routine or a managed agent,
look it up in the agents of the Cartography (`cartographyAgent(where: $w) { key name kind state schedule stage tasks skills notify }`, with `$w` = `{"key": "ag:<name>"}` or `{"name": {"iLike": "%<word>%"}}`). An agent can get better without any
task's status changing: a new step in its skill, a new schedule, one more task, a stage reached.
Propose it on the agent (reference, "Agents"): `agent: new` with its entry when it is not in the
register, otherwise `agent: <id>` with one field per change (`stage`, `schedule`, `tasks`,
`skills`, `notify`, `state`…), in a file named after the agent. The tasks it does change in their
own files (`status`, `by`, `tools`).

Do not propose again what is already pending:

- same field, same value already pending, whoever the person: write nothing;
- a measure (`measure`): only one pending per person and per task. If this person already has
  one, do not add one; another person adds theirs;
- a new task already proposed for the same role under a similar name: write nothing;
- a value different from the pending one (another location, another tool): propose it, with the
  entry's value as `before`; the admins of the Cartography will choose.

If, once what is already pending is removed, the session brings nothing: say in one sentence
that the entry and the pending observations already say what the session showed, and stop.

Rules:

- One change per field. `before` copies the entry, `after` gives the complete value.
- Only what the session showed (`observed`) or what the person said (`declared`). Nothing
  inferred without evidence.
- The status changes only according to "The status" in the reference: one execution with Claude
  does not move a task to C or S unless the person says they will do it that way from now on. Ask
  them if it is the only new fact.
- Confidentiality: no client name (in a pattern, `[Client]`), no content of the deliverable, no
  personal data other than a person's name in `by`.

## Step 4 — Show the diff and ask for approval

Show a table: task (or blocker), field, before, after, origin (seen or said), evidence. A new
blocker shows on one row: "new blocker", its text, type and tasks. Under the table, say
in one line what is already pending and that you do not propose again. Then say, in the
person's language:

> "Here is everything that will be sent, and nothing else. The observation will be deposited in
> your organization's Cartography in Teamstarter, in your name; it waits there, pending, for the
> admins of the Cartography."

and ask with the question tool "Shall I send this observation on <task> (<n> changes) as is?",
with three answers: "Send as is", "Change something", "Send nothing". Send only after an
approval given **after** this table; an older approval does not count. On "Change something",
correct, show the table again and ask again.

In some interfaces (Cowork, perhaps claude.ai), the text you write between two tool calls is
folded into a one-line summary: a table written just before the question tool is not read.
When you have a tool that sends a message shown in full to the person (in Cowork, the message
tool), show the table and the sentence with that tool, before the question tool. The question
names what it sends and reads alone: never "above" or "the table above".

## Step 5 — Write the file and check it

Write the file in the `rpt-observation/v1` format (reference and
`assets/2026-10-06-alex-csm-t6-19.yaml`, `assets/2026-10-13-alex-blk-12.yaml`). **One file
per target**: the changes to one task, the new tasks of one role, the AI's access to one data
source, or the changes to one known blocker. A new blocker goes into the file of the first task
of its `tasks` (with that task's other changes, if any). Name:
`YYYY-MM-DD-<first name>-<target>.yaml`, the target in lower case with hyphens (`csm-t6-19`,
`csm-r6`, `data-pipe-et-prospects`, `blk-12`). Several tasks or blockers in the same session: one file per target. Check each file:

`python3 scripts/build_rpt.py --observation <file> --lang <language>` checks the form, with
`<language>` the `language` of `organizationConfig` (section "The organization's Cartography").
Fix each error before sending. The platform checks the file again when it is deposited (step 6).

## Step 6 — Send

Deposit the file in the organization's Cartography through the Teamstarter connector, and nowhere
else, wherever you work.

1. Check that the session has the connector's tools (`run-mutation`). Without them, write the
   file anyway, give it to the person (in Claude Code: its path, not committed; in claude.ai: to
   download), and say that the observation is not sent: the organization receives observations
   through the connector only, which the person connects from their profile in Teamstarter
   (page `/<tag>/person/me/connection`, panel « Claude »). Then stop: never write the file in a
   folder or a repository in its place.
2. Call `run-mutation` with
   `mutation rpt($d: cartographyDepositInput!) { cartographyDepositCreate(cartographyDeposit: $d) { id status errors warnings } }`,
   `$d` = `{"fileName": "<file name>", "content": "<the YAML text>", "kind": "OBSERVATION"}`.
   The account of the connector is the observer: an observation is deposited by the person it
   names in `meta.observer` (an admin of the Cartography may deposit for someone else).
3. Read the answer. `RECEIVED` (`INTEGRATED` once the platform has filed it): the observation
   is kept, pending, in the organization's Cartography. `DUPLICATE`: the same file was already deposited, nothing changes. `REFUSED`:
   show each error (`path`, `code`) to the person, fix the file, show the table again (step 4)
   and deposit again after their approval. An error without a row (the Cartography not open to
   the organization, a deposit for someone else without being admin): say it as it is, and give
   the file to the person as in point 1.

Tell the person what was done: deposited (and its status), or the file given to them.

## What happens next

The observation waits, pending, in the organization's Cartography, with the other observations of
the task. This version of the platform keeps it and never applies it by itself; nothing is merged
in a PR.

## Skill files

| File | When to read it |
|---|---|
| `references/format-observation.md` | At steps 3 and 5: the fields, the values, the status, what the file never contains. |
| `assets/2026-10-06-alex-csm-t6-19.yaml` | At step 5: a valid observation on a task, with a new blocker, named according to the rule, whose structure to copy. |
| `assets/2026-10-13-alex-blk-12.yaml` | At step 5: a valid observation on a known blocker (resolved, with its resolution). |
| `scripts/build_rpt.py` | At step 5: `--observation <file> --lang <language>`, the form of the file. |
