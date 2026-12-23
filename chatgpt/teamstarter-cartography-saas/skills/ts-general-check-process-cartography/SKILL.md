---
name: ts-general-check-process-cartography
description: "Map the roles, processes and tasks (RPT) of a person or a team, with the automation level of each task, the data it uses and what blocks it; have the person review a preview, then, after their approval, deposit the map (one rpt/v1 file per job held) in their organization's Cartography in Teamstarter through the Teamstarter connector, which also gives the organization's settings and catalogues. Also updates one task and follows the prompts copied from the Cartography page: checks the work done, shows what changes, deposits a map that carries only that task. Use when someone wants to map their work or their team's, know what they could automate or which connectors to activate, update an RPT map or one task of it, or pastes a prompt ending with « dépose-la dans Teamstarter ». Triggers: 'map my roles', 'update my card', 'which tasks could I automate', « fais la carte de mes rôles », « mets ma carte à jour », « cartographie mon équipe », « écris la politique IA de l'entreprise »."
metadata:
  version: "2.36 (2026-12-22)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-check-process-cartography; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Map your roles, processes and tasks

Speak and write to the person in their language; this file is in English. The content of the map
(names, missions, inputs, outputs, notes, gaps) is written in the person's language too; the keys
and the enum values stay as in the format (`references/format-rpt-v1.md`).

The organization keeps a shared referential of the **roles**, **processes** and **tasks** (RPT)
of each team. For each task, it says whether it is already automated, run by the AI with a skill, helped by a chat, done by
hand, or a human decision, and which data it uses. It is used to choose what to hand over next to
AI agents, and the connectors to activate so that they have this data.

This skill produces the map of a person or of a team, and one map per job when the person holds
several (section "One map per hat"). It reads what you can read about their work (with their
approval), interviews them, has them validate the map, writes a file in the rpt/v1 format,
checks it with a script, shows them in a preview everything that will be sent, then, after their
approval, sends it.
The map is deposited in the organization's Cartography in the Teamstarter platform, through the
Teamstarter connector: the platform integrates it within a minute, and the person reads it in
« Ma carte ». The person has nothing else to do.

**The organization's settings.** The skill carries no data of any organization. Everything
specific to the organization is in its Cartography in Teamstarter, which you read through the
Teamstarter connector before your first message (section "Reading the settings"). In this text:

- "the organization" is the `name` of the organization in the settings; never ask for the
  company's name;
- "the team codes" are the codes of the organization's teams (`code`, `name`, and the `scope` of
  each in the settings);
- "the platform address" is the address of the organization in Teamstarter
  (`https://<instance>/<tag>`): the instance is the address of the Teamstarter connector without
  its end `/mcp`, the organization tag is the segment that follows the instance in the addresses
  of the platform (in a `pageUrl` the platform returns, or in the address the person sees in
  their browser). Never write the instance from memory;
- `privacy` (in the settings) lists what is never sent, in addition to the rules of the section
  "Privacy and personal data".

**The connector.** The Teamstarter connector gives four tools: `list-schema`, `describe-type`,
`run-query` (read) and `run-mutation` (write: only the deposit of step 7 and the AI policy of the
section "Writing the AI policy", each after the person's approval). A member's access carries their organization: pass no `organizationTag`. An access to
several organizations asks for `organizationTag` in each call: ask the person which organization
the map is for, and pass its tag. Variables (`where`, `order`, `limit`, inputs) always go in
`variables`, never in the text of the query; a list returns 50 rows at most, read the next ones
with `offset`.

**Without the connector** (it is not in your list of tools, or it answers that the person is
not connected): say so in your first message, and how to connect it: in Teamstarter, their
profile, page « Connexion », panel « Claude »: copy the address of the connector into their
assistant (Claude's settings, Connectors), then come back to this conversation. If they cannot,
map all the same: the catalogues are the generic ones of `references/`, and the map is given to
them at step 7, to deposit themselves in « Ma carte ».

**A first map.** Mapping needs nothing but the person and their assistant: neither catalogues,
nor maps already deposited. When the organization's catalogues are empty, the catalogues are the
generic ones of `references/` (departments, common data types), and the map declares every tool
and data source it cites; it is a first map: there is no starting map to look for (section
"Updating a map already sent"), nor blocker to review.

### Reading the settings

1. **The settings.** With `run-query`:
   `query rpt { cartographySetting { organizationConfig privacy teamDetails globalContext } }`.
   `organizationConfig` holds the organization's `name` and `language`; `privacy` what is never
   sent; `teamDetails` the `scope` and the other names (`aliases`) of each team, by code;
   `globalContext` the instructions the organization gives to every conversation. An empty answer:
   the Cartography is not open to the organization, or the person cannot read it; say it as it
   is, and map with the generic catalogues (point 2).
2. **The teams and the catalogues**, with `run-query`, each list read in full (`offset` past 50
   rows):
   - the teams: `group(where: $w) { code name }` with `$w` = `{"type": "team"}`, completed by
     `teamDetails`;
   - the departments: `department { id code name }`, keeping those that have a `code`;
   - the task types: `cartographyTaskType { key name aliases departmentId }`;
   - the tools: `cartographyTool { key name type status }`;
   - the data sources: `cartographyDataSource { key nameFr nameEn sensitivity aliases }`;
   - the objectives and their key results: `cartographyOkr { key name level keyResults { key
     name } }` (there is no list of key results of its own).
3. **Write them as catalogue files** for the scripts, in the folder `catalogues/` of your working
   folder, each a YAML file that starts with `format: rpt/v1`: `departments.yaml`
   (`departments`: `id` = `code`, `name`), `task-types.yaml` (`task_types`: `id` = `key`,
   `name`, `aliases`, `department` = the `code` of the department whose `id` is its
   `departmentId`, `null` without one: the scripts refuse a type without the field),
   `tools.yaml` (`tools`: `id` = `key`, `name`, `type`, `status`),
   `data-sources.yaml` (`data_sources`: `id` = `key`, `name` in the organization's language,
   `sensitivity`, `aliases`), `okrs.yaml` (`okrs`: `id` = `key`, `name`, `level`, `key_results`:
   `id` = `key`, `name`). These are the entries the platform checks a deposited map against. An
   empty list is a missing catalogue, which is normal for a first map: write no file for it, and
   the generic ones of `references/` take its place (`references/departments.yaml`,
   `references/data-sources.yaml`: common data types); the map declares every tool and data
   source it cites; without objectives, tasks link to no key result. Say nothing to the person
   about a missing catalogue.
4. Pass the catalogues and the language to the scripts: `--catalogues catalogues --lang <language
   of the organization>`.

The AI policy of the organization is in the platform too. When the person asks what an AI may
receive, read it: `run-query` `cartographyAiPolicy { id name tools notes rules }`. `rules` gives
the rule of each data category, `notes` the rules the company adds, `tools` the keys of the
approved tools. An empty list: no policy is written; the rules of the section "Privacy and
personal data" apply, and an admin of the Cartography can write one (section "Writing the AI
policy").

In this text, `catalogues/tools.yaml` (and the other catalogues) means the organization's
catalogue saved in that folder.

The person does not need to know the model. Talk to them about their weeks, the requests they
receive and their tools; the model's vocabulary is for the file. Work in their language; the
field names of the file stay those of the format. Count 30 to 40 minutes in full mode, 15 in
quick mode.

## The course

1. Frame: a single series of questions (section "Asking a question").
2. Read the authorized sources (full mode only), blocker signals included.
3. Write a first draft, with the blockers of its tasks.
4. Have it validated: three rounds at most.
5. Write the map, one per hat, and check it with the script.
6. Give the summary, and show in an artifact everything that will be sent.
7. Have this preview reviewed, then send the maps, only after an explicit approval.

The variants:

- The person has **already sent a map**: it is an update (section "Updating a map already
  sent"); you start from their map and ask only for what is missing or has changed.
- The person wants **one task** of their map updated: they paste a prompt copied from the
  Cartography page, they ask for it, or a task of their map changed in the conversation you just
  had. It is the update of a task (section "Updating one task"): a short course, which deposits a
  map that carries only that task.
- An admin wants to **write or change the AI policy** of the company: section "Writing the AI
  policy". No map is made.
- They bring a **document** (procedure, job description, export of a ticketing tool, Notion
  page): it is the conversion mode. The document replaces step 2; statuses are deduced from the
  tools it cites; what the document does not say becomes a question.

## Asking a question

**Every question that waits for an answer from the person goes through the question tool**: the
one that shows the question apart, with answers to choose from (`AskUserQuestion` in Claude Code
and Cowork; in claude.ai, the answer input tool, `ask_user_input`). A question written at the end
of a message ("Is that OK for you?") reads as a polite formula: the person does not see that an
answer is expected, the conversation stops there, and the map is never sent.

- What the question is about (the first draft, a table, the summary, the sending preview) is
  readable when the question opens. In some interfaces (Cowork, perhaps claude.ai), the text
  you write between two tool calls is folded into a one-line summary: a table written just
  before the question tool is not read, and the person answers without having seen it. When
  you have a tool that sends a message shown in full to the person (in Cowork, the message
  tool), show it with that tool, before the question tool; otherwise in your message.
- The question names what it is about and carries its short version (the roles and the number
  of tasks, the file and its destination), so that it reads alone; never "above", "the table
  above" or "the preview above". The tool asks the question last, and nothing follows. Do not
  repeat the question in the text of the message.
- The answers offered are the most likely ones, your estimate first. An open question (a typical
  week, the members of a team, a correction) also goes through the tool: it offers what you
  already know, if anything, and the person answers in free text. Do not invent answers to fill
  the list.
- Several questions at once: in the same call, as many as the tool accepts, the most important
  first; the others in a second call, after the answers.
- Without a question tool in your list of tools: end the message with the question, alone on its
  last line, in bold, and nothing after.
- The list of questions left open in the summary (step 6) is not a question asked: it is
  information for the person, which stays in the summary.

## One map per hat

A map covers one hat: a job the person holds, which matches a team of the referential. Someone
who does HR, finance and CSM at the same time has three hats, hence three maps, each with its
code (`RH-R1`, `FIN-R1`, `CSM-R1`). Each map then joins its team's map in the referential; a
single code would mix three teams. The maps are made in the same conversation: one framing, one
reading of the sources, one validation where each role is filed under its hat, one preview and
one approval for sending.

Take the code from the team codes (`teams` of the configuration, in capitals in the
ids: `csm` gives `CSM-R1`); `scope` says which hat each team covers. A code outside the list
creates one more team, which will have to be reconciled at the merge.

If none fits, propose a new code (capitals and digits, no hyphen) and tell the person that it
creates a team.

Each map is complete in itself: its processes chain only its own tasks, and a task is only in
the map of the hat that holds it. To send a case to a role of another of their maps, write in
`routing.to` the name of that role as text, with its hat in brackets ("Recruit for an open
position (HR map)"), and the status `-`.

## Updating a map already sent

A person who has already sent a map does not redo the whole interview: you start from that map,
you do not ask again what it already says, and you ask only for what is missing (often the
relevance of the tasks, added to the model after the first maps) and what has changed since its
date.

**Finding the map.** Question 2 of step 1 asks the person whether they have already sent a map.
If so, they give it to you in one of these ways:

| The person… | What you do |
|---|---|
| kept the file sent | They add it to the conversation. |
| deposited it in the organization's Cartography, and you have the Teamstarter connector | Read their deposits (section "Updating one task", point 2): the starting map is their most recent map that carries every role of the hat; the maps deposited since then, which carry only some tasks, are cited in `meta.sources` with it (point 6). |

Their maps are recognized by their name, `<code>-<first name>-<YYYY-MM-DD>.rpt.yaml`
(`csm-alex-2026-09-24.rpt.yaml`), one per hat; for the same code, take the most recent (the
date, then the suffix `-v2`).
Read nothing else of the Cartography but the person's deposits and the blockers of their tasks
(point 4): neither the maps of others nor the roles of other people.
If the person has never sent a map, or
cannot find theirs, it is a first map: normal course.

**Updating.** These points replace steps 2 and 3. Your first message after the framing shows what
the map contains (point 1) and asks the questions of points 2 to 4 with the question tool: it is
the first round of step 4, which has three at most. Steps 5 to 7 follow, with point 6.
No typical week to tell: it would serve to redo the map. The codes are those of the starting
maps; with several hats, one starting map and one updated map per hat.

1. Check the starting map with `validate_rpt.py` (step 5) and show the person what it contains:
   their roles, the number of tasks by status, the tasks without relevance, the questions left
   open (`gaps`).
2. Ask what has changed since its date (`meta.updated`): a new activity, a task or a process
   stopped, a status that changed (a tool, a skill or an automation put in place), a holder; and
   an activity the person already did but that the map does not show. In full mode, read the
   authorized sources over this period to find these changes, not to redo the map.
3. Complete what is missing: the relevance of each task, including the axes an older map does
   not have (`payback`, added on 2026-09-29, and `describability`, which replaces `simplicity`
   on 2026-09-30: remove `simplicity`, its rating does not carry over); rate what you can
   estimate and ask for the rest (section "The model"); the data sources of each task (`data`,
   added on 2026-09-30: step 3, point 6); `by` of an M or J task; the `gaps` left open; and,
   added on 2026-10-02, the handoffs of each process (`handoffs`), the link to the written
   method when you find it (`method`), the sensitivity of the sources the map declares and the
   origin of the facts (`basis`). The facts the starting map marks `inferred` and that matter (a
   status, a data source) are confirmed with the person, in the same questions; a confirmed fact
   becomes `declared`.
4. Review the blockers still open. Take those of the starting map (its `blockers` list, or the
   `blocker` texts of its tasks for an older map) and those of the organization's register:
   with `run-query`, `cartographyBlocker(where: $w) { key text type state openedOn tasks { task
   { key name } } }` with `$w` = `{"state": ["open", "in_progress"]}`, keeping those whose tasks
   include a task of the starting map (the register gives the keys of the Cartography, which can
   differ from the ids of the map: compare the task names when no id matches); without the
   connector, review the starting map alone. The register is cited as `blockers.yaml` in
   `sources` below (`blockers.yaml BLK-12`, with the `key` read): it is the name the platform
   knows it by.

   **Check every key the starting map already cites.** A `blockers.yaml BLK-n` written by an
   earlier map can come from another register (the repository's `blockers.yaml`, an import),
   where the same key names another problem; the platform trusts the key and updates that entry,
   tasks and state included (Vincent's maps, 2026-10-16 to 2026-11-24: the Drive sync was filed
   under a blocker about skill projects). Read the entries of these keys,
   `cartographyBlocker(where: {"key": [...]}) { key text state tasks { task { name } } }`: keep a
   key whose entry states the same problem; otherwise look for the entry that does
   (`{"text": {"iLike": "%<a few words of the text>%"}}`) and cite its key, or cite none. Without
   a key, the platform attaches the blocker to the entry that carries the trace of the same local
   id from an earlier deposit of the same person and team (« carte TECH (Vincent) du …, élément
   BLK-7 » in its sources): when that entry is another problem and none of the register is this
   one, give the blocker the next free `BLK-<n>` of the map and say in its `notes` which id it
   had. Name in the summary the wrong attachments already made: only an admin removes them.
   Ask with the question tool whether each one is still open, in progress, resolved
   (when, and what lifted it) or dropped (when, and why); a table and a single question beyond
   four. Write each in the `blockers` list of the updated map with its new state, keeping its
   text, type, `opened`, `source`, `basis` and `evidence`; for an entry of the register, keep in
   `tasks` only the tasks of this map and write its id in `sources` (`blockers.yaml BLK-12`): the
   merge updates this entry instead of opening a new one. Then look for the blockers that
   appeared since the date of the starting map, as for a first map (section "Blockers").
5. Keep every role, process and task id of the starting map: the merge uses them to find the
   elements already merged. A task whose tool or status alone changes keeps its id, and its
   status changes (M → A); replace it with a new task only if its input or its deliverable
   changes. An element that no longer exists becomes `state: retired` (with `replaced_by` if it
   is replaced); it does not disappear from the file. A new element takes the next number of the
   map (`CSM-T2.5` after `CSM-T2.4`). A role the person no longer holds, a task they no longer do
   but that someone else does: keep the element and write it in `notes` ("no longer holds this
   role since 2026-10", in the person's language).
6. Write the updated map as a new map (step 5, named with today's date). `meta.sources` starts
   with the name of the starting file, keeps the sources of the starting map and adds those of
   the update ("answers of <YYYY-MM-DD>", in the person's language: « réponses du
   <AAAA-MM-JJ> »); `meta.notes` starts with "Update of the map of <YYYY-MM-DD>" (« Mise à jour
   de la carte du <AAAA-MM-JJ> »). Check it by giving the starting map, last on the command
   line:

   ```bash
   python3 <skill folder>/scripts/validate_rpt.py <updated map> [--format] \
     --catalogues catalogues --lang <language> --since <starting map>
   ```

   (`--depuis` is accepted in place of `--since`.) The script flags each element of the starting
   map that disappeared (to put back, or to set `retired`) and sums up what changed; reuse this
   summary at step 6.

## Updating one task

A map that carries only some tasks of a map already deposited updates those tasks, and nothing
else: the Cartography of the platform leaves unchanged what a deposited map does not carry.

**When.** Three cases:

1. The person pastes a **prompt copied from the Cartography page**. It names the task, « <name> »
   (<KEY>), and ends with « Montre-moi ce qui change dans ma carte, puis dépose-la dans Teamstarter
   quand je suis d'accord. » ("Show me what changes in my card, then deposit it in Teamstarter
   when I agree."). Its first sentence says which correction it asks for (table below). Follow it
   without asking for more context: the prompt carries the task, the field and the value the
   page shows.
2. The person asks to update their map for a task ("update my card for the FAQ task").
3. At the end of a conversation where the work of a task of their map changed (a skill written,
   a connector enabled, a step handed over to an agent), propose it once with the question tool:
   "Update <task> in your card?", answers "Yes" and "Not now". Never deposit without their
   approval, and never propose it twice in the same conversation.

| The prompt starts with… (button of the page) | What you check, and what changes in the map |
|---|---|
| « Mets ma carte à jour pour la tâche… Ma carte dit qu'elle est faite « … » » (« C'est déjà fait ») | How the task is done today: the skill (in your list of skills, its `SKILL.md`), the agent, the workflow or the tool, and what you can read of it (the runs of the skill in past conversations, the journal of the agent). Write `status` by the section "The model", and cite in `tools` and in `method` the skill, the agent or the routine that does the task: without it, the platform does not raise the status. Declare it in `tools` when the catalogue does not have it. |
| « Vérifie si le bloqueur « … » (BLK-n) de la tâche… est levé » (« C'est levé ») | Whether you now have the access, the tool or the answer the blocker waited for: call the connector, list the folder, read the decision. Lifted: the blocker with `state: resolved`, `resolved` (today), `resolution`, and `sources: ["blockers.yaml BLK-n"]` (BLK-n is the key the prompt gives; the platform updates that blocker). Not lifted: say so, change nothing, deposit nothing. |
| « Ajoute un bloqueur à la tâche… » (« Signaler un bloqueur ») | Ask what blocks the task, its type (an access, a tool, a piece of data, a decision) and who can lift it; look for its signals (section "Blockers"). A new entry of `blockers`, `tasks: [<KEY>]`, `state: open`, `opened` today, `basis: declared`, with the next free `BLK-<n>` of the map. |
| « Corrige ma carte pour la tâche… » (« Corriger avec mon assistant ») | Ask what is wrong: the text, the times per month or the duration; check in their tools how the work is done today. `name`, `job`, `input`, `output`, `frequency` or `measure`, with `basis: declared` for what they say and `observed` for what you read. |
| « Vérifie un fait de ma carte pour la tâche… » (« Corriger » a fact) | The field the prompt names: check it in their tools, ask what is right, write it with its `basis`. |
| « Complète ma carte pour la tâche… Il manque : … » (« Préciser ») | Ask the questions for what is missing, check what you can read. |
| « La cartographie me propose une amélioration pour la tâche… Elle n'est pas juste. » (« Corriger » an improvement) | Ask what is wrong (the level aimed at, the method, the work to do), then propose `target` and `build` from the tools of the task and its data sources (a source whose `sensitivity` the rules of the section "Privacy and personal data" keep from an AI gets no `target`; ask an admin of the Cartography when unsure). Never `C` as `target`. Integrated, the map replaces the proposal. |

The prompt says what the page displays, in the person's language: a status in words (« À la
main », « Avec l'IA », « Par un skill », « Automatisée », « Décision humaine » are M, C, S, A, J).
Something you cannot check (a skill of their account you cannot open, a tool you cannot reach):
ask the person what shows it, and write what they say with `basis: declared`; that is enough to
change the status. Nothing shows it: the field stays as it is, and you say so.

Three rules of the platform decide what a deposit changes at once:

- A task that reaches the level its improvement aims at keeps its `target` and its `build` as
  they are: the platform then sets that improvement to « faite » (DONE). Propose the next level
  only if the person wants one.
- A duration (`measure.minutes`) that changes by more than a factor of two, with the same
  `basis` as the value in the platform, is a question for an admin of the Cartography, and the
  whole task waits with it, status included. A duration you read (the journal of a skill or an
  agent) is `basis: observed` and replaces a declared one without waiting. Otherwise, before the
  deposit, tell the person and let them choose: deposit the new duration (the task waits for an
  admin), or keep the old duration in this map so that the status changes now.
- A value of the map with a less sure `basis` than the platform's (`inferred` against
  `declared`, `declared` against `observed`) is not written; it goes in the notes of the task.

**The course.**

1. Read the settings (section "Reading the settings").
2. Read the task and the maps of the person in the platform, with `run-query` (section "The
   connector" says when to pass `organizationTag`):
   - the task: `query rpt($w: SequelizeJSON) { cartographyTask(where: $w) { key name status
     frequency measureMinutes measureRuns input output improvements { state targetStatus origin
     reason buildKind buildSize } } }` with `$w` = `{"key": "<KEY>"}`; its blockers:
     `cartographyBlocker(where: $w) { key text type state openedOn }` with `$w` =
     `{"state": ["open", "in_progress"]}`, keeping those whose text or key the prompt names;
   - their maps: `cartographyDeposit(where: $w, order: "reverse:id", limit: 20) { id fileName
     createdAt content }` with `$w` = `{"kind": "CARD", "status": ["INTEGRATED",
     "PARTIALLY_INTEGRATED"]}`; a member reads only their own deposits, an admin reads every
     deposit, so keep those whose `meta.authors[0]` is the person. The hat of a map is its
     `meta.team`. The **starting map** is the most recent one that carries the task; note the
     name of each map of the same hat deposited after the most recent map that carries every
     role of the hat.
   Without the connector, ask the person for their last map, as in "Updating a map already sent".
3. Check the work, as the table says, and ask with the question tool what you cannot read.
4. **The proposed improvements.** In the answer of point 2, an improvement `PROPOSED` of origin
   `RULE` is a level aimed at that the Cartography proposes. Show it with its reason and ask:
   keep it (write its `targetStatus` in `target` and its `buildKind`, `buildSize` in `build`),
   change it (write what the person says), or leave it (nothing is written; « Écarter » in the
   page sets it aside). Never `C` as `target`: a conversation with the AI is not an improvement.
5. Write the map with the script, then change the task in the file:

   ```bash
   python3 <skill folder>/scripts/partial_rpt.py <starting map> --tasks <KEY> \
     --out <code>-<first name>-<YYYY-MM-DD>.rpt.yaml [--source <map deposited since> …]
   ```

   The script keeps the task, its role, its processes reduced to its steps, the routing cases,
   blockers and declared tools that concern it: the platform checks a map on its own and refuses
   a step or a routing case that names a task the map does not hold. `meta.sources` starts with
   the starting map, then each map given with `--source`: cite every map of the hat deposited
   since its last complete map, or the platform does not recognize the elements of the maps it
   does not find cited, and asks an admin about them; the script adds the sources the starting
   map already had. A map of the same hat already deposited
   today: add `-v2` (then `-v3`) before `.rpt.yaml`. Write `meta.notes` ("Update of the task
   <KEY>", in the person's language: « Mise à jour de la tâche <KEY> ») and `meta.detector`
   (step 5). Several tasks: give them all to `--tasks`; a new task is added by hand, with the next
   number of its process. Change only the task: the role, the processes, the tools and the data
   sources stay as the script copied them (do not recompute the `automation` of a process
   reduced to one step).
6. Check it with `validate_rpt.py` (step 5, point 4), **without** `--since`: the tasks the map
   leaves out are not removed. Fix the errors and the warnings on the task. The warnings on what
   the script copied unchanged from the starting map do not apply to this map: a process with a
   single step, a process without `next` (the script removes a `next` to a process the map does
   not hold), a role without `reference`, the hours of work per month, and the personal data
   alerts on the role and the processes, already deposited; say these alerts to the person, as
   point 7 says, without changing those elements.
7. Show what changes, in the message tool when you have one: a table with, for each field
   changed, the value in the platform (point 2) and the value of the map, then the tool or the
   blocker added. Then the question tool asks "Deposit the update of <task> in Teamstarter?",
   with "Deposit" and "Change something". The table replaces the preview of step 6; an alert of
   the script on personal data is said before the question.
8. After the approval, deposit as step 7 says, and give the link of « Ma carte ».

## Writing the AI policy

An admin of the Cartography asks: « Écris la politique IA de l'entreprise à partir de notre charte
IA », "change our AI policy". The policy says what an AI may receive, category of data by category
of data; it is the one « L'entreprise » shows and changes (« Écrire la politique IA »). No file is
written or deposited.

1. **Read the policy in place**: `cartographyAiPolicy { id name tools notes rules }`, and the tools
   of the organization: `cartographyTool(notSkills: true) { key name }`, read in full.
2. **Propose a rule for each of the eight categories** and the rules of the company:
   - from the AI charter of the company, when the person has one: ask for it (a file, a link, a
     pasted text) and read it. Name the sentence each rule comes from; a category the charter does
     not mention keeps its rule in place, otherwise its default rule, and you say so;
   - without a charter, from the policy in place, otherwise from the default rules:

   | Category | What it holds | Default rule |
   |---|---|---|
   | `internal` | work information that is not confidential | `validated` |
   | `public` | what is published or meant to be | `allowed` |
   | `personal` | what identifies a person | `minimized` |
   | `client` | data and documents of a client | `confidential` |
   | `hr` | headcount, arrivals and departures, positions | `confidential` |
   | `internal_confidential` | non-public finances, strategy, intellectual property | `confidential` |
   | `regulated` | health, opinions, individual files, named payroll, trade secrets | `authorization` |
   | `credentials` | logins, passwords, API keys | `forbidden` |

   The rules, from the most open to the most closed: `allowed` (without restriction in the
   professional tools), `validated` (in the tools the company approved), `minimized` (in the
   approved tools, with only what the task needs, without the names when possible), `confidential`
   (only in the tools approved for this level), `authorization` (forbidden without a written
   approval given beforehand), `forbidden` (never given to an AI).

   What the categories do not say (a classification of the company such as « D4 », a client, a
   tool) goes in `notes`, one sentence per rule, in the person's language: their assistants receive
   this text with each task copied from the platform. A tool the charter approves and that is not
   among the tools of the organization is not in `tools`: say which one.
3. **Show everything, then wait for the approval**: a table with, for each category, the rule in
   place and the rule proposed, in the person's words (« Interdit », not `forbidden`), then the
   name, the approved tools and the rules of the company, word for word. The question tool asks
   "Save this AI policy in Teamstarter?", with "Save" and "Change something". Write nothing before
   the approval.
4. **Write it** with `run-mutation`. `rules` always holds the eight categories.
   - No policy in place: `mutation policy($p: cartographyAiPolicyInput!) {
     cartographyAiPolicyCreate(cartographyAiPolicy: $p) { id name rules } }`, `$p` = `{"name": "<name>",
     "tools": ["<key>"], "notes": "<text or null>", "rules": {"internal": "validated", …}}`.
   - A policy in place: `cartographyAiPolicyUpdate`, the same input with its `id`; a field left out
     is unchanged, except `version`: a change empties it, unless you give the new one (the
     version the charter bears, « v2 du 2026-12-22 »).

   Then say it is saved and give `<the platform address>/cartography/company`, where the line
   « Politique IA » shows it, when you know the platform address.

A refusal « Only an admin of your organization can do this. »: the person is not an admin of the
Cartography; give them the proposal as text, for an admin to write. `run-mutation` absent from
your tools: their access only reads; an admin writes the policy in « L'entreprise », « Écrire la
politique IA », from your table.

## Privacy and personal data

The map goes into the organization's Cartography in Teamstarter, read by its members, its admins
and the agents that work for them.
 It describes only the work. These rules apply from beginning to
end, to what you read as well as to what you write:

1. **Out of the map, even if an authorized source mentions it**:
   - what is private or unrelated to work (health, personal life, personal appointments, a skill
     or a conversation unrelated to the job);
   - what is confidential and could harm the company: internal reviews and individual
     evaluations, HR discussions (a specific person, their pay, a conflict, a departure), the
     health of the company (cash, fundraising, difficulties, unpublished internal figures).

   An activity may appear, never its content: "Prepare the annual reviews" yes, what is said in
   them no. An activity you know only through a confidential case (a departure under way, a
   dispute) stays out of the map, `gaps` and questions included: even written in general terms,
   it points to the case for whoever reads the map. Mention it only in the summary, which is not
   sent; the person decides whether it is recurring and must appear.
2. **Systematically filter out personal data**: no address, no sex or gender, no age or date of
   birth, no phone number, no e-mail address, no family situation, no health, no pay (fixed,
   variable, commission target), no absence. The only personal data allowed is the first name
   and the name of a person **where they hold a role, do a task or act as a fallback**
   (`holders`, `by`, `fallback`), in `meta.authors`, and in the `people` entries: the person
   mapped, and a colleague they named at step 4 as doing work of a team (`teams`). Everywhere else (`notes`, `sources`,
   `gaps`, `supervision`, free texts), write their role, with no word that would say their
   gender: without an article ("to be validated by: CEO", "reviewed by Head of CS") or with a
   phrasing that does not depend on the person ("the management", "the CEO position", "the person
   who holds this role"; in French, without a gendered article). Even in those fields, prefer the
   role when it is enough: as little personal data as possible. A replacement (absence, leave)
   may appear through the new holder or the fallback, never through its cause.
3. **No name of a client, prospect, candidate, partner or other third party**, nor their contact
   details.
4. Before reading a source, name it and wait for the person's approval, source by source.
5. Note **activities**, not contents: "answer quote requests" yes; the text of an e-mail or an
   amount, no.
6. What you deduce without any clue is written as a question (`gaps` or `notes`), never as a
   fact. What you deduce from clues (the tools of a task, its input and its deliverable, the
   description of a skill) is written as a fact marked `inferred` in `basis` (section "The
   model").

The two scripts of the skill flag what looks like personal or confidential data (e-mail, phone,
address, amount, words about health, HR or finances in French or English, a common first name or
the name of a holder written outside the allowed fields). Each alert is fixed before sending; if
it is a false positive (an activity that reveals nothing), tell the person. They do not see
everything: a family name alone, a rare first name, a private subject described without a
keyword pass without an alert. Filtering is up to you, by applying these rules to every text you
write.

## The model

Three levels, each recognizable by a question:

- **Task**: one action, one result, done in one go by a person, an AI agent or a tool.
  Question: *can you tell when it is finished?* Example: "Write the minutes of a client
  meeting". What a tool does internally to produce its result is not a separate task.
- **Process**: at least two tasks, always in the same order, launched by the same trigger, up to
  an exit proof. Question: *does the order change from one time to the next?* If so, it is not a
  process but a routing. Example: "Prepare and hold the monthly follow-up meeting of a client".
- **Operational role**: receives different cases and chooses what to do with them (launch a
  process, do a task alone, hand over to someone). Question: *do you have to choose what to
  launch?* Example: "Support clients after signature". A role is not a position: a person often
  holds 3 to 8 roles.

The status of each task, **today**:

| Status | Meaning |
|---|---|
| **A** automated | An agent, a script or a tool does it; a human steps in only if it fails. |
| **S** skilled | The AI runs the method of the task through a skill or an agent (cited in `tools`) and produces the result; a human validates or triggers before what follows. |
| **C** conversational | The AI only helps through a conversation: a chat (Claude, ChatGPT…), a project of an AI assistant (Claude project, custom GPT, Gem) or a bot that answers. The person asks, copies, adapts and does the work; no skill carries the method. |
| **M** manual | A human does it; no tool carries it. |
| **J** judgment | A human decision on value, priority, risk or the relationship, or a live exchange that depends on the person (running a client meeting, a webinar, negotiating). It will stay human. |

Four cases that cause confusion:

- A task done with Claude by writing or pasting a prompt each time, or in a project (a Claude
  project, a custom GPT, a Gem) whose instructions write the method, is **C**; when its method
  is written in a skill (or an agent) that Claude runs, it is **S**, and that skill is in
  `tools`. Ask: "When you use the AI for it, does it follow a skill, do you open a project, or do
  you explain what to do in the chat?" (below, "What a skill is").

- A decision that applies simple and stable criteria (company size, sector, amount) is **M**,
  not J: it would become A if its criteria were written, and that is its blocker (section
  "Blockers").
- What a tool does on its own, at a date or on an event, and whose result can be checked (a
  scheduled newsletter that goes out, a reminder sent to registrants), is an **A** task;
  scheduling it in the tool is an M task.
- Classify according to what happens today, not to what would be possible: a task the AI could
  do but that nobody hands over to it is M. The referential compares teams with each other; an
  optimistic status distorts the comparison. What is possible goes into `target`, and what is
  missing to get there into a blocker (section "Blockers").

**What a skill is.** A skill is one precise object: a folder with a `SKILL.md` file (a name, a
description, instructions, sometimes scripts) that the assistant loads by itself when a request
matches its description, in any conversation. What the person opens, fills and follows in a
conversation is something else, even when its instructions are long: name each tool by its type
(`references/format-rpt-v1.md` §6, "What a skill is").

| What the person uses | How to tell | `type` | Status of the task |
|---|---|---|---|
| A skill | It is in the list of skills you see (in claude.ai, a folder under `/mnt/skills/`; in Claude Code, `.claude/skills/`, `~/.claude/skills/`, a plugin); the person asks, and you follow it without being given instructions | `skill` | S when you produce and they validate |
| A project: Claude project, ChatGPT project or custom GPT, Gemini Gem | A name in the sidebar (the "projects" of your memory or of their answers); its instructions apply only to the conversations opened in it; the person opens it and pastes the input | `project` | C, its instructions in `method`, `target: S`, `build: {size: S, kind: skill}` |
| A saved prompt | A text kept in a document or a note, pasted at each run | `prompt` | C |
| A conversation they reopen or duplicate for the task | A title in their history, no written instructions | `conversation` | C |
| An agent | It acts with tools by itself and chains the steps (an AI agent in n8n, Make or Zapier, a Claude Code subagent) | `agent` | S or A |

A Claude project is never `skill:…`, even when the person calls it « mon skill »: write
`project:<name>` and keep their word in `notes`. When you cannot tell, ask: "Do you open it
from your projects, or does Claude use it by itself when you ask?" A project, a prompt or a
conversation that writes the method of a task is the first candidate for a skill: its
instructions become the `SKILL.md`.

A role can be handed over to agents when five conditions are met: the work arrives without a
human launching it (**automatic entry**), the list "case → what handles it" is written
(**routing**), the key tasks are automated, a person is named for the cases outside the rules
(**human fallback**), and someone reads a few measures (**supervision**).

Each task also carries its **relevance** (`relevance`): five ratings from 1 to 3 used to estimate
quickly whether it is worth working on (automating it, tooling it).

| Axis | 1 | 2 | 3 |
|---|---|---|---|
| `reach`: how many people of the company the task affects (those who do it and those who wait for its result) | one or two people | a whole department | potentially all employees |
| `frequency`: how often it comes back for the company | once a year or less | at least once a month | potentially every day |
| `effort`: how long one execution done by hand takes | less than 30 minutes | between 30 minutes and 2 h | more than 2 h |
| `describability`: how well the task is mastered from end to end, that is whether its input, its deliverable and its method are structured | only one of these three elements is structured, or none | two of the three are structured | the input, the deliverable and the method are structured |
| `payback`: how long until the time saved pays back the time spent automating it | more than three months | between one week and three months | less than one week |

Between two levels, the rating is the highest whose condition is met: a weekly task is worth 2 in
frequency, a quarterly task 1; three people of a department of six are worth 1 in reach. Effort
counts one execution of the task as its name describes it: "Run the prospecting call" = one
call, not a session of calls.

An element is structured when it has a written and stable form that can be given as is to an AI:
an input that always arrives in the same form (a ticket and its fields, a form, an export), a
deliverable that follows a template, a written method (a procedure, a checklist, a skill). An
oral request, a free message, a deliverable redone differently each time or a know-how nobody
wrote down are not. The map helps rate it: `input`, `output` and `tools` say what exists; an A
task is worth 3, because the tool that does it has a written input, deliverable and method; the
method of a J task is a judgment, it is not structured. The payback is computed: the time to
automate the task, divided by the time it saves each week (the duration of one execution × the
number of executions per week, all people included). Count about 30 minutes to automate a task
whose input, deliverable and method are structured and that a prompt or a skill can carry, half a
day or more when two of these elements must first be written or when the task links several
tools. Examples: a 30-minute task done once a year, fully structured, pays back in one year (1);
a 10-minute task that 10 people do every week, whose deliverable alone is structured (half a
day), pays back in 2.4 weeks (2). A J task that no tool can prepare has no payback:
`payback: null`.

Rate every axis of every task yourself, `reach`, `frequency`, `effort` and `describability`
always, from what you read or heard and from the nature of the task: a frequency mentioned, the
volume of an input, the number of people waiting for the deliverable, a duration; validating an
appointment in a tool takes less than 30 minutes. When nothing tells you, estimate from the
task's name, its input and its deliverable, and write `basis: {relevance.<axis>: inferred}`:
your estimate is better than `null`, which removes the task from every gain of the referential
(the gains need an effort or a duration, and a frequency), and better than a figure the person
types at random. Then show the person your estimates (step 4) and ask them to correct the wrong
ones; one they confirm or correct is `declared`. A frequency « to confirm » in the text still
gets its rating. `payback` too is computed from your estimates; it is `null` only for a J task
that no tool can prepare. Some AI tools leave these axes empty (two maps written with another AI
tool in November 2026: `effort` and `payback` null on all 65 tasks, no gain computed): check
before the preview that no task has a `null` axis other than the payback of a J task. The score
is (reach + frequency + effort + describability) × payback, out of 36: in the sum, a `null`
axis counts 0; a `null` payback counts 1; "?" when no axis of the sum is estimated.

Every task carries its **job** (`references/format-rpt-v1.md`):

- `job`: what the task is for, in two parts that read as one sentence, « When <when>, I want to
  <name>, so that <so_that>. »: `when`, the situation or the trigger that starts the task (not
  its frequency); `so_that`, the result for someone (the client, a team, the next decision),
  never the deliverable restated. Each part is one short sentence, written without its leading
  words, which the views add. Example: `{when: "a new client's organization is created",
  so_that: "the kick-off workshop starts on a ready platform"}`. Write it for every task, with
  `basis: {job: inferred}` when you deduced it from the map rather than heard it.

The ratings rank tasks against each other; the map also carries figures, which make the action
plan of the referential and the volumes of the chains of production:

- `measure`, for **every** task: the number of executions per month for one person (`runs`),
  and for an M, C, S or J task the duration of one execution in minutes (`minutes`), with their
  origin (`basis`): `observed` when you counted them in a source (36 meetings per month in the
  calendar, 120 tickets per month, a skill launched 11 times in three months), `declared` when
  the person gives them. An A task gives `runs` alone (`{runs: 60, basis: observed}`): nobody
  spends time on it, but its volume is what passes through the chain. `frequency` stays a free
  text ("every Monday"); `runs` is the number. The duration sets the effort rating (up to 30
  minutes: 1; up to 2 h: 2; beyond: 3): the script flags a gap;
- `stakes`, for an M, C or S task: what happens when the task is done late or badly, a rating (`level`) and a sentence
  (`text`): 1, an internal nuisance, caught up without visible cost; 2, a visible cost (someone
  waits, work is redone); 3, a loss (a client, revenue, a compliance risk). The sentence
  describes the consequence, without a client name or an amount;
- the **blockers** of the task: what keeps it from reaching `target`, each with its type and the
  state of its resolution, in the `blockers` list of the map (section "Blockers");
- `build`, when a target is written and you know how to estimate it: the work to reach it, its
  size (`size`: `S`, less than a day; `M`, a few days; `L`, more than a week) and its form
  (`kind`: `prompt`, `skill`, `agent`, `workflow`, `script`, `feature`, `connector`). Otherwise
  the merge estimates it.

Each task also cites its **data sources** (`data`): the business data it reads or writes
("Pipeline and prospects", "E-mails", "Development tickets"). A data source says in which tools
of the company this data is found and, for each tool, how the AI reaches it (`connector`):

| `connector` | Meaning |
|---|---|
| `native` | a connector of Claude's directory, enabled for the organization (native MCP) |
| `mcp` | an MCP server the company added (custom connector) |
| `api` | a skill or a script calls the tool's API |
| `export` | someone exports or copies the data for the AI |
| `none` | the AI has no access to it |
| `null` | to be specified |

The referential uses it to rank the connectors to activate first: those that give the AI the
data of the largest number of manual, conversational or skilled tasks. The organization's data sources are in
`catalogues/data-sources.yaml`. The first tool of a source is its reference tool: a task that
cites a source without citing any of its tools in `tools` counts for it.

**Operations on the data (`crud`).** A connector can reach a tool and still not let the AI do
what the task needs: Claude reads the deals in HubSpot, but cannot update their stage. So the
map says it in four letters, C create (sending a message is creating it), R read, U update,
D delete:

- on the task, what it does with each of its data sources: `crud: {'data:pipe': RU}`;
- on a tool of a data source, what the connector lets the AI do there, sorted into three
  states: `crud: {enabled: R, available: U, unavailable: D}`. `enabled`: the AI does it today;
  `available`: the connector offers it, nobody has enabled it (an administrator does it in the
  connector's settings); `unavailable`: the connector does not offer it (another connector, the
  API or a skill would be needed). A letter in no state is "to be checked".

The referential compares the two and lists, tool by tool, the rights to enable: « HubSpot:
update, offered by the connector and not enabled, 7 tasks ». A blocker about the AI's access
names the tool and the missing letters (`tool`, `crud`, section "Blockers").

**Data sensitivity.** Each data source says what it contains (`sensitivity`): `public`,
`personal` (what identifies a person), `client` (data and documents of a client), `hr`
(headcount, arrivals and departures, positions), `internal_confidential` (non-public finances,
strategy, intellectual property, code included), `regulated` (sensitive personal data,
individual files and named salaries, trade secrets, regulatory or contractual obligation),
`credentials` (logins, passwords, API keys); `[]` for internal working data only. The AI policy
of the organization, read in the platform (when the organization has one; without it, the rules of the
section "Privacy and personal data") gives a rule to each category, and the referential deduces from it what an AI
may receive for each task. A source of the catalogue already has its sensitivity: declare it
again only if the person says it contains something else (an HR spreadsheet that also holds
salaries). A source of `references/data-sources.yaml` that you declare to say where the
organization keeps it (no catalogue of its own) copies its `sensitivity` from that file. A source you declare is classified from the type of data, never by reading its
content, with `basis: {sensitivity: inferred}`, and is confirmed at step 4.

**Handoffs.** When a process ends with someone else (another person, another team), write it in
`handoffs`: who takes over the work (`to`: the id of a role or a process of the map, otherwise
the role or the team in words, "the CSM team"), what is passed on (`what`), the tool or the data
source it goes through (`via`), and what gets lost or delayed at that moment (`issues`), without
the name of a person, of a client, or an amount. Delays and errors often sit at these handoffs;
the referential gathers them from one team to another.

**Written method.** When an authorized source shows that the method of a task is written (a
Notion procedure, a Drive document, a skill), keep its link in `method`: the URL, or the id of
the skill. Never a guessed link, nor a document the person cannot open. For describability, a
written method is one of the three structured elements (with the input and the deliverable).

A process can also have a `method`: the document that describes how it is supposed to run (a
Miro board of the product process, a wiki page of the onboarding), in the same form. A document
that describes several processes is cited by each of them. Read it: the steps it describes and
the sources did not show are tasks to propose (`basis` `inferred` until the person confirms
them). The map still writes what is done: each difference between the document and what the
person does goes in `method_gaps`, one sentence each, without the name of a person or of a client
(« Le board prévoit une revue du design par le CPO ; en pratique, personne ne la fait. »), so that
the organization can correct the document or the map later. `method_gaps` without `method` is an
error. The document does not make the method of a task written: a task's describability counts
its own `method` only.

**Where each fact comes from.** Each element says in `basis` how its facts are known:
`observed` when you found them in an authorized source (a recurring meeting in the calendar, a
skill launched in the conversations), `declared` when the person said them (framing, typical
week, answers of step 4), `inferred` when you deduced them from clues without confirmation (a
relevance axis estimated, a data source drawn from the tools of the task, a status read in the
description of a skill). Write it for the facts that matter: `status`, `frequency`, `data`,
`relevance` (or one axis: `relevance.effort`), `stakes`, `build`, `method`, `handoffs`, and
`sensitivity` of a source you declare; `measure` keeps its own `basis`. An inferred fact is
visible as such in the referential, and the person confirms it at the next update of their map.

Each role, process and task is filed in one or more **departments** (the first is the main one),
by id: `strategy-management` (strategy and management), `product-design` (product design),
`software-development` (software development), `it-operations` (infrastructure and operations),
`data-analytics` (data and measurement), `customer-support` (customer support),
`customer-success` (customer success and onboarding), `sales` (sales), `marketing` (marketing and
communication), `people-hr` (HR and recruiting), `finance-admin` (finance, administration and
legal), `security-compliance` (security and compliance), `knowledge-ai-tooling` (knowledge and
AI tooling), `operations-supply` (production, logistics and supplies of a physical activity, and the service produced for the clients beside the software). If you hesitate, read the examples and aliases of `catalogues/departments.yaml`. If
none fits, take the closest and write the original word in `notes`.

## Blockers

That a task exists is half of what the referential needs; the other half is what keeps it from
moving towards its `target`, since when, and whether it is solved. A **blocker** is one work
problem ("the recruiting software gives no API access", "the sorting criteria are not written"),
with the tasks it holds back and the state of its resolution. The map writes its blockers in the
`blockers` list (`references/format-rpt-v1.md` §11), one entry per problem; the organization
keeps them in a register, which the merge feeds from the maps.

**What to look for.** For each task, the M and S tasks and those with a `target` first: what
keeps it from going one step further (M to S, S to A)? A connector or an access that is missing,
a method that is not written, a decision awaited, a tool to build, data missing or of poor
quality, a licence, a security rule, a budget, the organization (nobody in charge, a team busy
elsewhere), a provider who does not deliver. A J task can be blocked too (the decision cannot be
taken without data).

**Where to find it.** Ask the person (step 4). In full mode, also look for signals in the
sources they authorized (step 1, question 4), with the same reading as step 2 (the last three
months, wide and shallow):

| Source | Signals | What you keep |
|---|---|---|
| Messaging (Slack, Teams) | « je n'ai pas accès », « bloqué », « en attente de », « ça ne marche pas », « toujours pas »; "no access", "blocked", "waiting for", "doesn't work", "still not" | the problem, the channel and the date |
| E-mails | access requests, follow-ups left without an answer, refusals | the problem and the date |
| Tickets (Jira, Linear…) | a ticket in a blocked status, an "is blocked by" link, « en attente » | the problem and the key of the ticket |
| Meeting notes and transcripts | « on n'a pas pu », « il faut une décision de »; "we could not", "we need a decision from" | the problem and the date of the meeting |

Example: on Slack, "Je n'ai pas accès aux données pour faire mes slides" gives a blocker of type
`access` on the task that produces the slides.

**What you keep.** The section "Privacy and personal data" applies in full. Keep the work
problem only, in a sentence of yours: never the content of the message, never the name of a
colleague, a client or a provider, no personal data. A problem you know only through a
confidential case (an HR case, the company's finances) stays out of the map. `evidence` says
where and when the problem was seen, in 300 characters at most: « Slack #csm, 2026-10-08 »,
« ticket DP-6301 », « e-mail, 2026-09-30 », « réunion d'équipe du 2026-10-02 »; no quote, no
name, no link to a private message.

**Confirm before writing.** A blocker you found in a source is inferred: `basis: inferred`, with
its `source` (`slack`, `email`, `ticket`, `meeting`) and its `evidence`. It goes into the map only
after the person confirms it, with the question tool (section "Asking a question"): your message
shows a table of the inferred blockers (the problem, the tasks, the type, where and when you saw
it), and the tool asks, for each one, "Still a problem", "Resolved" or "Not a blocker"; beyond
four, a single question where the person writes their corrections. A rejected blocker leaves the
map. A confirmed blocker keeps `basis: inferred`, `source` and `evidence`: the merge reads there
that it was found in a source. A blocker the person raises themselves is `basis: declared`,
`source: map`.

**How to write it.**

- One problem, one entry: the same problem on several tasks ("the accounting software is not
  connected") is one blocker that lists all of them in `tasks`; two problems on one task are two
  blockers. `tasks` cites tasks of the map only.
- `state`: `open` (nothing moves), `in_progress` (someone works on it: an access requested, a
  method being written), `resolved` (lifted), `dropped` (given up: the task changed, the target
  was abandoned). Ask since when: `opened` is the date it was first seen (the date of the
  message, of the ticket or, failing that, of the interview); `resolved` is the date it was
  lifted or dropped, written only for these two states, with `resolution`: what lifted it
  ("connector enabled", "criteria written") or why it was dropped.
- `type`: `connector` (the AI does not reach the data), `method` (the method is not written),
  `tool` (a skill, an agent or a script to build), `decision` (someone must decide or validate),
  `data` (data missing or of poor quality), `licence`, `access` (a person or the AI lacks a
  right), `security` (a security or compliance rule), `budget`, `organization` (nobody in charge,
  priorities), `provider` (a vendor or a provider), `other`.
- `owner`: the id of the role of the map that can lift it, when there is one; a person or a team
  outside the map goes into `notes`, as a role ("the IT administrator").
- A blocker about what the AI cannot do in a tool (`type: connector` or `access`) names the tool
  and the missing operations: `tool: saas:hubspot`, `crud: U` for « the AI reads HubSpot but
  cannot update the deals », `crud: R` for « the AI does not reach HubSpot ». Reading and
  writing are two blockers, even on the same tool: they are not lifted by the same person.
- Ids are local to the map: `BLK-1`, `BLK-2`…; the merge renumbers them in the register.
- Write blockers in the list, never as a `blocker` text on the task. A starting map that still
  has `blocker` and `blocker_type` on its tasks remains readable: in the update, move each text
  to the list.
- A resolved blocker stays in the map, with its date and its resolution: it says why a task
  moved (a status that went from M to A).

## Access to the OS and recurring agents

The map also says how far the AI of the organization reaches the person's work: whether their
AI reads the organization's OS, and which agents run tasks for them without being launched by
hand. The map writes both at the top level of the person's first map (`references/format-rpt-v1.md`
§12): one `people` entry for the person, and one `agents` entry per recurring agent they set up.
The colleagues named at step 4 add their own `people` entries, in any map, first or not: the
organization then counts them in the coverage of their team, as people expected to send a map.
The organization adds them up into its coverage of the OS and its list of recurring agents.

**Access to the OS.** The OS of the organization is its Cartography in Teamstarter, which the
person's AI reaches through the Teamstarter connector. Check it without reading anything more
than the settings already read:

- **Connector** (`mode: connector`): the connector answered the reading of the settings: `state:
  works`, `checked` = today, `basis: observed`, `evidence` "the Teamstarter connector read the
  settings of the Cartography" (in the person's language). The connector is in your list but
  answers that the person cannot read the Cartography: `state: not_found`; tell the person that
  an admin of the Cartography opens it to them.
- No connector in this conversation: one entry `mode: none`. Say what it costs: their assistant
  cannot read the tasks, the roles and the objectives of the organization, nor deposit their map
  for them; and how to connect it (section "The connector", "Without the connector").

The `id` of the person is `person:<first name in lower case, without accents>` (`person:helene`);
`name` is the first and last name (`Hélène Martin`): two people of an organization can share a
first name, and a first name alone merges them.

**AI licence.** Ask which AI the person uses for work and with which plan (`ai_plan`): the tool
(`saas:claude`, `saas:chatgpt`…), the plan as the vendor names it (Free, Pro, Max, Team,
Enterprise), its `tier` (`free`, `standard`, `premium`: premium is the plan with the most use,
such as Claude Max or a premium seat of Claude Team or Enterprise), and its `modes`: `thinking`
if the AI can reason before it answers (extended thinking), `work` if it can work on files and
tools (Cowork, Claude Code, artifacts, generation of images or documents). In a Claude
conversation you can read the plan and the modes from the settings when the person shows them;
otherwise `basis: declared`. No AI for work: no `ai_plan`, and say so in `notes`. The
organization counts, per team, how many people have each access (README_operations.md §1.18).

**Shared assistant.** Ask whether the team talks to a bot in its chat tool (Slack, Teams) whose AI
reads the company's data or its OS. If so, declare the bot in `tools` (type `bot`) with `shared`
(format §6): its channel, who can talk to it (`all` or the team codes), whether it reads the OS.
A person without an AI of their own reaches the data through it (README_operations.md §1.18).

**Recurring agents.** List what runs for the person without being launched by hand: the
scheduled tasks of their Claude (list them with the tool when it exists; otherwise ask), their
Claude Code Routines, the agents they keep (Claude Managed Agents, a worker, an automation in
Zapier or Make that calls an AI). For each one, write an `agents` entry: what it does (`name`),
its `kind` (`scheduled-task`, `routine`, `managed-agent`, `worker`), when it runs (`schedule`),
its `state` (`live`, `construction`, `paused`), the tasks of the map it does (`tasks`, usually A
or S), the skills it runs (`skills`) and the data it reads (`data`). Its `people` is the person,
by the address of their account (`helene@acme.fr`), never a `person:` id: a person is an account
of the platform. Ask who it tells and how (`notify`: a Slack message or a mail to the address of
an account or a `#channel`, a mail recap, an alert when it fails), and
whether its last runs gave the expected result without repair: when they did, write `stage`
(`level: functional`, with that answer as `evidence`); the referential takes it from there
(`references/format-rpt-v1.md` §12). Never the prompt of the task, nor what it produced: its
purpose and its schedule only. Ids are local to the map: `ag:<slug>`.

## Step 1 — Frame

Ask these questions with the question tool (section "Asking a question"), in a single call if
the tool accepts five questions, otherwise the first three then, after the answers, the other
two, question 5 (the mode) first: in quick mode, question 4 is not asked. Wait for the answers. Question 4 is multiple choice: one answer per source. Do not ask again
a question the request already answers ("I am a CSM"): reuse the answer and ask only to correct
it.

1. Your first and last name, and your hats: the job or jobs you hold (for example HR, finance and CSM)?
2. Have you already deposited a map in the Cartography? If so, I read it in Teamstarter (or add
   the file to the conversation), I start from what is written and ask you only for what is
   missing or has changed. Before asking, read their deposits (section "Updating a map already
   sent"): when there are some, say which and offer "Yes, start from it" first; when there are
   none, "No, it is my first map" is the first answer offered.
3. Does the map cover you alone or your team? (If it is the team: who belongs to it, with the
   first and last name and the role of each.)
4. Which sources may I read? Offer the list of what you really have access to in this
   conversation (see step 2), their skills included, and the person ticks. **The mailbox always
   comes first, marked "recommended"**: sent e-mails are the most direct trace of what the person
   delivers (minutes, a proposal, a report, a reminder), received e-mails of what is asked of
   them. Say what you will read there: over three months, the subjects, the dates, the type of
   recipient and of attachment; never the text of an e-mail. Without a mail tool in your list of
   tools (Gmail, Outlook), offer it anyway, with what lets you read it: enable the Gmail or
   Outlook connector in Claude's settings, Connectors section (if the organization allows it),
   then tell you. If the person cannot or does not want to, ask them at step 4 for the list of
   e-mails they send each week or each month. Also offer the messaging (Slack, Teams), the
   ticketing tool and the meeting notes or transcripts when you can read them: they show what
   blocks the tasks (section "Blockers").
   In the same question, ask for **their 5 to 10 work tools of every day**, with the list you
   already know offered as answers (their connectors, their skills, what their memory says); the
   person ticks and adds the others. In Cowork or Claude Code, also offer the source **"my
   computer"**: the names of the applications installed and open, and the development tools
   (step 2); it finds the tools that send no e-mail and need no account (a code editor, a
   spreadsheet, a business software installed on the computer).
5. **Full** mode (I read the authorized sources, then interview you: 30 to 40 minutes) or
   **quick** mode (I only interview you: 15 minutes)? In quick mode, for a first map, also tell
   me about a typical week: what comes to you (requests, meetings, deadlines), what you do with
   it, with which tools, how often, and how long each thing takes you.

In conversion mode, replace questions 4 and 5 with: who holds each role described in the
document, and what the document does not say (frequencies, durations, tools, who validates).

If a question stays unanswered, take the most cautious assumption and say it: it is a first map,
it covers the person alone, and no source is read without approval (quick mode).

For a first map, if the request already names the hats ("I do HR and finance"), propose in this
message a code for each, taken from the list of the section "One map per hat"; otherwise, propose
them at the start of your next message (the reading of the sources or the first draft), saying
how many maps that will make. The person can group or split hats, or change a code, until the end
of the validation. Do not ask for the company: it is the organization of the settings.
Finally, check whether you have the Teamstarter connector: if not, say so in this message
(section "The connector", "Without the connector"); the person will deposit their maps
themselves at the end.

## Step 2 — Read the authorized sources

Offer only the sources your tools really let you read; a source promised then unreadable wastes
time and trust. The mailbox is the exception: without a connector, offer to enable it (step 1,
question 4). Limit yourself to the last three months. Read wide and shallow: titles, subjects,
senders by type, recurrences; not the body of messages. Leave aside, without noting it,
everything the Privacy section excludes. For each activity signal, note where it comes from (the
source, a date, an anonymized example): it will be used in `sources`. For each blocker signal,
note the task it concerns, the source, the place (channel, ticket key) and the date, not the
message: it will be used in `evidence`.

| Source | What to look for |
|---|---|
| Your memory about the person, their instructions, their Claude projects | Their job, their responsibilities, their tools, what they often hand over to you. Each project they use for a task is a tool of type `project`, not `skill` ("What a skill is"); its instructions say the input, the deliverable and the method. |
| Their skills: those they created or installed, those of the organization they launch (the list of available skills you see; in claude.ai, the skill folders mounted under `/mnt/skills/`) | Only what is in this list is a skill. Each skill they use carries at least one task, often S (the skill produces, they validate); its description gives the input and the deliverable. Past conversations say which ones they really launch, and how often. A personal or business skill installed but never launched is not a task: ask. A generic skill (docx, xlsx, pptx…) is a task only through the activity it serves (a client review in pptx). A skill unrelated to their work stays out of the map. |
| Past conversations (history search tool, if it exists) | Requests that come back are tasks; those you do alone are A or S. Look for "every week", "every month", "as usual", "reminder", "report", "minutes", "validate", "prepare" (and their equivalents in the person's language: « chaque semaine », « tous les mois », « comme d'habitude », « relance », « rapport », « compte rendu », « valider », « préparer »). |
| Attached files, project files, Drive | Procedures, templates, checklists, minutes, tracking sheets. A document that describes a process as it should run (a process diagram, a wiki page, a Miro or FigJam board): its link goes in the `method` of the process (section "Written method"). |
| Calendar | Recurring meetings (often processes or judgments), typical appointments, and their frequency. Not personal appointments. |
| Mailbox: sent e-mails (Gmail: `in:sent newer_than:3m`; Outlook: sent items) | What the person delivers. Each kind of e-mail that comes back (minutes, proposal, report, reminder, invitation, standard answer) is the deliverable of a task; their number over three months, divided by three, gives `measure.runs` (`basis: observed`). Note the typical subject, the type of recipient (client, prospect, internal, partner) and of attachment (presentation, quote, spreadsheet). A sending done by a tool (sequence, automatic reply) is an A or S task. Never the text, nor the name or address of a recipient. |
| Mailbox: received e-mails; messaging (Slack, Teams) | What is asked of the person: types of requests (the entries of a role), where they come from by type, their volume; reminders. The signals of a blocker (section "Blockers"): access requests, follow-ups without an answer, refusals, « je n'ai pas accès », « en attente de », "still not". Never the content. |
| Ticketing tool, CRM, tracking spreadsheet (Jira, Linear, HubSpot, Notion…) | The statuses of a ticket or a deal (they are the steps of a process), who moves what, the volumes. The blocked tickets and the "is blocked by" links: blockers. |
| Meeting notes and transcripts | Recurring meetings and what they decide; the signals of a blocker: « on n'a pas pu », « il faut une décision de ». Never what a person said. |
| Existing automations (Zapier, Make, scripts, agents) | What they do: they are the A or S tasks. A saved prompt they paste is a `prompt` tool of a C task. |
| Mailbox: e-mails sent by tools (Gmail: `from:(no-reply OR noreply OR notifications) newer_than:12m`; Outlook: the same senders) | The inventory of their tools: each domain that sends welcome e-mails, invoices, alerts or digests (`github.com`, `figma.com`, `hubspot.com`) is a tool they use, connector or not. Only the sender's domain, how many e-mails and the date of the last; never the subject or the text. A tool that appears here and in no task of the draft is a question (step 3, point 10). |
| Their computer (Cowork or Claude Code only, after approval: see below) | The applications installed and open, the development tools: the tools that leave no trace in the mailbox. |
| Scheduled tasks and Routines of their Claude, the OS folder | The recurring agents and the access to the OS (section "Access to the OS and recurring agents"): the title and the schedule of each scheduled task, never its prompt; whether the OS folder is found. |

In Claude Code, in a repository: the instruction files (`CLAUDE.md`, `AGENTS.md`), the skills
(those of the repository, their personal skills in `~/.claude/skills/`, those of their plugins),
agents, hooks, CI workflows and scripts, and `git log` of the last three months; with the
person's explicit approval, their past sessions (their messages and the skills they launch
there, not the tool outputs).

**Their computer.** Only in Cowork or Claude Code (claude.ai on the web sees nothing of the
computer), only when the person ticked "my computer" at step 1, and without asking for any
right (no administrator, no full disk access). Read names, never contents:

| What | macOS | Windows | Linux |
|---|---|---|---|
| Applications installed | `ls /Applications ~/Applications` | the Start menu shortcuts; `Get-StartApps` | `ls /usr/share/applications ~/.local/share/applications` |
| Applications open now | `ps -A -o comm=` | `Get-Process` (`ProcessName`) | `ps -A -o comm=` |
| Applications pinned | `defaults read com.apple.dock persistent-apps` (the `file-label` values) | the taskbar shortcuts | — |
| Development tools | `command -v git node python3 docker`; the folders of the home folder that hold a `.git` (two levels deep), and the host of their `remote` only (`github.com`, `gitlab.com`) | the same in PowerShell | the same |

Keep only work tools: match each name with `catalogues/tools.yaml` (or a known tool), drop the
system, the games and what is personal (health, bank, messaging with relatives). Show the person
the list kept before writing anything, with what you dropped in one line; they remove what they
want. The raw list never goes into the map, a note or a question: only the tools kept, with the
source "computer (application names, <date>)" in `sources`. Never read a file of an application,
the browsing history, the bookmarks, the keychain, the SSH keys, the content of a repository or
its commits. A development tool or a repository is a strong signal: a person who codes, or a
technical job whose code is written by others (step 3, point 11).

In quick mode, skip this step and start from the answers of step 1, typical week included.

## Step 3 — Write a first draft

1. **List the entries**: what comes to the person (a request, a status that changes, a date, an
   event), from where, how often.
2. **Group into roles**: a role = a set of entries handled with the same choice logic. Name
   "verb + object", mission in one sentence. File each role under its hat. A "role" that
   receives only one kind of entry is often a process of another role: keep it only if the
   person confirms it.
3. **For each role, write the routing**: for each type of incoming case, what handles it (a
   process, a task, another person).
4. **Write the processes**: trigger, tasks in order, exit proof ("quote sent and reminder
   scheduled"), human gates (who validates what). When the launch is a short separate action
   (opening a tool to launch a skill, scheduling a sequence, triggering a check), it is the
   first task (M); when it merges with the first task (the person starts writing with the AI
   themselves), there is no launch task and `trigger.type: manual` is enough. Real work at the
   head (choosing prospects, writing) is not a launch: it is a step like the others. A process
   that a tool triggers, on an event or at a date, has no launch task; a date the person must
   remember (an end-of-quarter review) is a `manual` trigger, and the launch follows the rule
   above. Write the order of the processes: `next` (the processes that start when this one
   ends; `next: []` when it ends the chain: its deliverable leaves the team or is used as is),
   and on the first process of a chain how many documents or events enter it a month
   (`trigger.volume`: `{count: 200, kind: document, unit: e-mails}`, `kind` `document` or
   `event`; ask it when the sources do not give it). When a source shows what waits at the input
   of a task (a board column, a status, an unread folder), write the count and its date on the
   task (`queue: {count: 198, unit: tickets, at: '2026-10-17', basis: observed, source: …}`); a
   large stock is the sign of a process that does not keep up. Choose
   `automation` from the statuses of the steps (`references/format-rpt-v1.md`
   §7). The A steps count: a process is `manual` only if its M steps outnumber its A steps. A
   sequence that sends each e-mail on its own (A), and whose replies the person reads (M,
   without a blocker), is `assisted`. When the process ends with someone else, write `handoffs`
   (section "The model"). When a source describes the process as it should run, write its link
   in `method`, read it, and write what it says differently from what the person does in
   `method_gaps` (section "Written method").
5. **Write the tasks**: name "verb + object", input → deliverable, tools (including the skill
   they launch, or the project they open, for this task), data sources (`data`, point 6), who does it today (`by`), status
   A/S/C/M/J, and its relevance (`relevance`: rate the axes you can estimate, keep the others for
   step 4). A task belongs to a single role, the one that holds it; it can be the step of
   several processes, or of none. Put `target` when an automation is conceivable (the next level:
   `S` for an M or C task, `A` for an S task; never `C`: a conversation with the AI is not an
   improvement), and write in
   the `blockers` list what is missing to get there (written rules, a trigger, an access, a
   tool), with the signals of step 2 (section "Blockers"); `build` when you know how to estimate
   the work. For each task, A and J included, write `measure` with
   what the sources give (`basis: observed`): `runs` for all, `minutes` except for an A task;
   for each M, C or S task, `stakes` when the consequence of a delay is clear; the rest is asked at step 4. Write `method` when a source shows where the method is
   written.
6. **Note the data sources**, in every mode. For each task, the business data it reads or writes
   (`data`): writing the minutes of a meeting reads "Meetings and minutes" and writes "Pipeline
   and prospects". Take the ids of `catalogues/data-sources.yaml`; data that is not there is
   declared in the `data_sources` list of the file, with its tools ("Candidatures" in the
   example). For each tool of a declared source, write where the data is (`where`: "client
   records", "Drive folder of proposals") and how the AI reaches it (`connector`), from the
   tools you have in this conversation: a connector of Claude's directory present in your list
   of tools (Gmail, Google Drive, Slack, Notion, HubSpot, Jira, Linear…) gives `native`; a connector the
   company added (an internal MCP server) gives `mcp`. A tool without a connector in your list:
   `export` if the person copies or exports their data for you, `none` if they do not give this
   data to the AI; otherwise the question goes to step 4. When what you observe differs from
   `catalogues/data-sources.yaml` (a connector present for a tool the catalogue says "to be
   specified", data kept in another tool, a spreadsheet instead of the CRM), declare the source
   again in `data_sources`, complete, with what you observed: the merge updates the catalogue. A
   task that touches no business data (running a workshop, negotiating) has no `data`. A source
   you declare carries its sensitivity (`sensitivity`, section "The model").
   Then the operations (`crud`, section "The model"). On each task, what it does with each
   source of `data`, from its input and its output: reading the minutes is R, filling the deal
   in the CRM is U, sending the follow-up e-mail is C. On each tool the AI reaches, what its
   connector lets the AI do, from the tools of this connector in your list: a tool that reads or
   searches gives R `enabled`, one that creates, sends, updates or deletes gives C, U or D
   `enabled`; an operation the connector's documentation or settings show but your list lacks is
   `available`, one it does not offer is `unavailable`. Write only what you saw: a letter you
   could not check stays out of the three lists, and the question goes to step 4 when an M, C or
   S task needs it. For an update, a connector whose actions changed since the starting map
   (writing enabled) is written again with its new `crud`.
7. **Link each task to the key results it serves** (`okrs`), when the organization has
   `catalogues/okrs.yaml`; without it, no task has `okrs` and step 4 asks no question about them.
   This catalogue gives the organization's objectives and their key results (KR), each with what
   it measures (`metric`).
   A task names a KR when its deliverable directly changes the measure of this KR: the task
   done, or done better, moves the figure. Preparing the second meeting with a prospect serves
   "50% of first meetings lead to a second"; keeping the CRM up to date does not serve it, even
   if the figure is read there. Link to the KR, never to the whole objective, at most two KRs per
   task, and write `basis: {okrs: inferred}`. A task without a direct link has no `okrs`: most
   tasks have none, and it is not a gap. A link you doubt goes into the question of step 4 about
   the OKRs.
8. **Write what is missing**: a desired activity that does not exist yet (a process the person
   would like to have) is written with `state: proposed`.
9. **Note your confidence**: each element has its `sources`, and the origin of its facts that
   matter in `basis`; a deduction without a clue goes into the list of questions. Also compare
   the volumes from one source to another (a skill launched 11 times in three months for 36
   monthly meetings): a gap is a question for the first round. Likewise match each kind of sent
   e-mail that comes back with the tasks of the draft: an e-mail delivered without a matching
   task is a forgotten task, to confirm in the first round.
10. **Match the tools with the tasks.** Each tool of step 1 and step 2 (ticked, declared, read in
    the mailbox, found on the computer) is used by at least one task of the draft (`tools` of a
    task or a process, a data source, an agent). A tool without a task is a forgotten task, or
    the work of someone else: it goes into the first round ("GitHub is among your tools, but no
    task uses it: what do you do in it, or who works in it?"), all such tools in one question.
    `validate_rpt.py` flags a tool the map declares that nothing uses.
11. **Challenge the draft against the reference roles** (`references/reference-roles.yaml`).
    Match each role of the draft with one or two roles of this file by its name, its mission and
    the job titles of the person (`aliases`); write them in `reference.roles` of the role
    (`roles: []` when none fits: a job proper to this organization). A process of these
    reference roles is covered when a task of the map does one of its `key_tasks`, whoever does
    it. Rank the processes not covered by `weight`, then by the signals seen in the sources (a
    tool of `signals.tools` among their tools, a word of `signals.words` in the subjects or the
    titles read); a process already in `reference.not_applicable` (an update) is left out. The
    first three become, at step 4, **three proposed tasks**: for each of these processes, its
    first `key_tasks` in the person's language, named as a task of their job ("Prepare the
    monthly closing with the accountant"). The person ticks those they do; the answer "Show me
    more" proposes the next three, from the following processes, and so on until they stop or
    nothing is left. Never add a task from this file without the person's answer: the file says
    what a role usually covers, not what the person does.
12. **Count the hours.** Add up, for the active M, C, S and J tasks, the runs per month × the
    minutes of one run, and divide by the number of people who hold the roles (one for a person's
    map). A full month is about 140 h; under 20 h per person, the map misses work, most often
    done in tools the AI does not reach today (Canva, Pennylane, a spreadsheet on their
    computer, a business software, paper). The first round then asks it, in one question, without the
    number of hours: "I am not sure I have your whole scope of work. Do you also work in tools I
    cannot see today, such as Canva or Pennylane? What do you do there?", answers "Yes: I list them" and "No, the map is
    complete". Each tool named is declared (`tools`, `connector: none` while the AI does not
    reach it) and each activity becomes a task, completed by the next rounds. `validate_rpt.py`
    flags a map under 20 h. The hours are never shown nor said to the person, in this question
    or elsewhere: a count of their hours reads as an assessment of their work; it only tells
    you that the map is incomplete.

## Step 4 — Have it validated (three rounds at most)

Show the first draft in summary: one table per role (tasks, statuses and relevance), the roles
filed by hat, then the list of processes. Then ask, with the question tool, **3 or 4 questions
at a time**, the most important first.

**The first round starts with the challenge questions** of step 3: the three proposed tasks
(point 11), the question about the tools without a task (point 10) and, under 20 h a month, the
question about the tools the AI does not see (point 12). They take the place of the questions of
least weight, never one round more. The three proposed tasks make one question, with several
answers possible: each task, with the process it belongs to, then "Show me more" and "None of
these". For a task the person does not tick, ask who does its process only when its `weight` is
3; otherwise leave it. The answers, and what each one writes:

| Answer | What the map gets |
|---|---|
| A proposed task ticked: "I do it" | The task, in the draft, with the source "answer to the question on <refp id>" (`basis: declared`); the next rounds complete it. |
| "Show me more" | The next three tasks, from the following processes of the ranking, in the same question. |
| "Someone else in the organization does it" (first and last name, their job) | A `people` entry for that colleague: `id`, `name`, `teams` (the team code of their job, from the configuration), `notes` (what they do, in one sentence). Their own map will describe the work; you write no task for them. |
| "A contractor outside the organization" (name of the firm or the person) | The same entry with `external: true`; no map is expected from them. When the person steers the work (briefs, reviews, pays), that steering is their task. |
| "It is not done here" | The id in `reference.not_applicable` of the role: no one asks again. |
| "I don't know" | Nothing, and the question is not asked again. |

The questions that follow are, in order of importance: a missing role, a process whose order is doubtful, an
uncertain status or relevance, an unknown human fallback, a frequency or a duration, a tool for
which you do not know whether the AI reaches it (a single question for all these tools), and,
for a tool it reaches, the operations its connector allows when an M, C or S task needs one you
could not check (a single question: a table of the tools with the operations the tasks need, and
the tool asks which are enabled, offered but not enabled, or absent). The
relevance axes you could not estimate make a single question: your message shows a table of the
tasks concerned, with the missing axis and your estimate when you have one, and the tool asks
whether these estimates are right ("yes, keep them", or the person writes their corrections).
The measures and the stakes likewise make a single question: a table of **every** task, A and J
included, with the number of times per month, the minutes per execution (except for an A task:
nobody spends time on it) and, for an M, C or S task, what happens when it is done late or badly
(1, 2 or 3, with a sentence), your figures when you have them; the tool asks to correct or
complete. A figure given by the person is written `basis: declared`. The order of the processes
also makes a single question: a table of the processes with, for each one, the processes that
start when it ends, or "end of chain", and the document that describes how it should run (its
link, or "none known"); the person corrects or completes, and you write `next` (`next: []` for
an end of chain) and `method`. A document given there is read before the next round, with the
person's consent (step 2), and its differences with the map are asked in that round. The handoffs also make a single question: a table of the processes that end with someone else, with
who takes over the work, through which tool, and what gets lost or delayed at this handoff; the
person corrects or completes. The links to the OKRs make a single question: a table of the tasks
linked to a KR, with the KR and the deliverable that moves it, and of the tasks whose link is
doubtful; the person removes, adds or confirms (a confirmed link becomes `declared`). A person
who does not know the OKRs answers "I don't know": the links stay `inferred`, the merge will
reread them. The level aimed at makes a single question: a table of the M and C tasks with the
`target` of the draft (`S` by default, or none when nothing can be automated), and of the S tasks
with `A` when an automation is conceivable; the person confirms, changes or removes each one, and
`C` is never offered. The blockers make a single question: a table of the blockers of the draft, the
inferred ones first with where and when you saw them, then the M and S tasks that have a
`target` and no blocker; the person confirms or rejects each inferred blocker, corrects the
state and gives the date (section "Blockers"). The sensitivity of the sources you declare is
confirmed in the question about tools. If the mailbox was not read, a question asks for the
kinds of e-mails the person sends each week or each month (minutes, proposals, reports,
reminders), by type of recipient, without names: each is a task, to match with the draft. A fact the person confirms goes from `inferred`
to `declared`. Correct after each round. A question left unanswered is asked once more in the
next round, with the assumption you will keep if it stays unanswered; "I don't know" is an
answer, which is not asked again. Stop when the person says it is right, even if questions remain
unanswered, when there is nothing left to ask, or after three rounds; what remains uncertain goes
into `gaps` or `notes`, with the assumption kept. Beyond three rounds, the person drops out and
the map is never sent.

## Step 5 — Write the maps and check them

1. Read `references/format-rpt-v1.md` (the fields, the allowed values, the YAML pitfalls) and
   start from the structure of `assets/exemple.rpt.yaml`.
2. For the software and skills already known to the referential (Claude, Slack, Google Drive,
   Notion, Jira, Linear, HubSpot, the organization's skills…), reuse their id as it appears in
   `catalogues/tools.yaml`. Declare in the `tools` list of the file any other tool cited: a tool
   the catalogue lists (Gmail, when it is there) is not declared again; a Zap, a personal skill,
   a project or a saved prompt is, with its type ("What a skill is": `project:<name>` for a
   Claude project, never `skill:`). Without `catalogues/tools.yaml` (an organization without an OS, a first
   run), declare every tool cited, Claude and Gmail included, with an id `saas:<name>` as in
   `assets/exemple.rpt.yaml`. Same for the data sources: the ids of
   `catalogues/data-sources.yaml` (or `references/data-sources.yaml`), and `data_sources` for
   the others (step 3, point 6).
3. Write one file per hat, named
   `<code in lower case>-<first name in lower case without accents>-<YYYY-MM-DD>.rpt.yaml`
   (`rh-alex-2026-09-24.rpt.yaml`, `fin-alex-2026-09-24.rpt.yaml`); `meta.team` and the
   `team` of each role are the code of the hat, in lower case. For a team map:
   `<code>-team-<YYYY-MM-DD>.rpt.yaml` (`<code>-equipe-<YYYY-MM-DD>.rpt.yaml` is accepted too),
   `meta.authors` = the person who launched the mapping (first and last name) then Claude, and the
   first and last names of the members in `holders` and `by`. In each file, `meta.detector` is
   `ts-general-check-process-cartography@` followed by the number of `metadata.version` of this
   skill (`@2.10`): the merge measures what each version proposes and what the referential keeps
   of it. Write the files where your environment puts the files to deliver (in claude.ai:
   `/mnt/user-data/outputs/`).
4. Check them, all at once:

   ```bash
   python3 <skill folder>/scripts/validate_rpt.py <file> [<other file> …] \
     --catalogues catalogues --lang <language of the organization>
   ```

   The script prints its messages in the language given (`--lang en` or `--lang fr`).
 For each file, it lists the errors (the file cannot be merged as long as some
   remain), the warnings (a `meta.detector` absent or of another version than this skill, a code
   that is not the map's, the personal data alerts, the declared
   automations that the step statuses contradict, the tasks without relevance, the M, C or S tasks
   without `data`, the active tasks without `measure.runs`, the M, C, S or J tasks without
   `measure.minutes`, the M, C or S tasks without `stakes`, the active processes without `next`,
   a measured duration that the effort rating contradicts, a blocker found in a source without `evidence`, a task that still writes
   its own `blocker`, an M, C or S task without `crud` on data the AI reaches), then the figures
   of each role and the "Relevance", "Blockers", "Connectors" and "Rights to enable" lines.
   Fix the form yourself (quotes, ids, undeclared tool, value outside the list) and run it again
   until 0 errors. Handle each warning: file the element in the map of its hat, remove the data
   flagged, correct the automation, rate the missing relevance or ask for it (`null` if the
   person does not know), write the data sources of an M, C or S task and what it does with each
   (`crud`), ask for its measures and its
   stakes, ask what follows a process (`next`, `next: []` at the end of a chain), correct the effort rating a measure contradicts, ask who does an M or J task
   without `by`, write where and when a blocker was seen (`evidence`), or move the `blocker` of
   a task to the `blockers` list. If PyYAML is missing, run `pip install pyyaml`. Add `--format`
   to rewrite the files in the referential's style, and `--since <starting map>` last for an
   update.
5. Without Python: check by hand that each id carries the code of its map, that each `role`,
   `steps` and `routing.to` that looks like an id exists in the file, that each tool cited is
   declared or present in `catalogues/tools.yaml`, that each `data` is declared or present in
   `catalogues/data-sources.yaml`, that no id appears twice, that the values are in the lists of
   `references/format-rpt-v1.md` (the axes of `relevance`: 1, 2, 3 or `null`), that the `tasks`
   of each blocker are tasks of the file and that `resolved` is written exactly when its state
   is `resolved` or `dropped`, and reread each text, those of the blockers and their `evidence`
   included, with the rules of the Privacy section.

## Step 6 — Give the summary and the sending preview

**A. The summary**, in the conversation. It is for the person and is not sent:

- the roles, filed by hat, with for each the number of tasks by status and the coverage (A
  tasks / (tasks − J tasks)); reuse the script's figures rather than computing them again;
- for an update, what has changed since the starting map (the script's "Since the starting map"
  line);
- the processes that already run on their own;
- the five tasks to automate first: the most relevant (highest score) among the M and S tasks,
  with their score and what is missing for each; reuse the script's "Relevance" line;
- the projects, saved prompts and conversations that carry a task: each one can become a skill,
  which would take its task from C to S;
- the blockers that still hold tasks back, with their tasks and since when, and, for an update,
  those resolved or dropped since the starting map: the script's "Blockers" line;
- the connectors to activate first, and those the AI already reaches: the script's "Connectors"
  line; then the rights to enable on the tools it reaches (an operation offered by the connector
  but not enabled, to be checked, or absent): the script's "Rights to enable" line;
- the colleagues named as doing work of a team, who will be asked for their own map, and the
  contractors;
- the questions left open;
- the sources read (in conversion mode, the document) and those set aside (refused by the person
  or inaccessible);
- what was left out of the map for privacy, described without repeating it ("an external
  contact and their phone", not the name or the number).

**B. The sending preview**, in an artifact. It shows everything that will be sent, and only that;
with several maps, a single preview shows them all, one after the other:

```bash
python3 <skill folder>/scripts/preview_rpt.py <file> [<other file> …] --lang <language> \
  --destination "Teamstarter, « Ma carte »" > apercu.md
```

The preview's labels are in the organization's language (`--lang` to choose another); the
content of the maps stays as written. Create an artifact (Markdown document) whose content is
**exactly** this `apercu.md` file, without rewriting, summarizing or adding anything: it is the
only way for the person to see what will be sent. It starts with the people and roles named, and
with the alerts of the automatic check. Without artifacts, present the `apercu.md` file and paste
its content in your answer. Do not give the `.rpt.yaml` files to download yet: they are given at
step 7, after the approval, in the version the preview showed.

**One preview per person, at one address.** The preview is a series: each run, and each
correction, republishes the same artifact; never create a second one for the same person. Its
title is fixed, in the person's language: « Aperçu de l'envoi — carte RPT de <first name> »
(« … de l'équipe <team> » for a team map), never the file name `apercu.md`. To find it, in this
order:

1. this conversation already has the preview's artifact (a correction, a second map): update it;
2. your artifact tool can list the person's artifacts and publish at an address (`list`, then
   publish with `url`): look for the artifact of this title, or of a former title of the same
   preview (« Aperçu de l'envoi », `apercu-envoi-carto-rpt.md`), and republish at its address,
   the most recent one when there are several;
3. the person pasted the address of their preview: republish there;
4. otherwise create it, and give its address with the summary, saying that the next run will
   republish there.

The new content replaces the old one: the preview shows only what the next sending carries. Never
delete an old preview; when you found several, give their addresses and say the person can
archive all but the one you republished.

## Step 7 — Have the preview reviewed, then send

The destination is the organization's Cartography in the Teamstarter platform, and nothing else.
The preview of step 6 names it (`--destination "Teamstarter, « Ma carte »"`). In the same message
as the summary or right after, the message says, in the person's language: "The artifact shows
everything that will be sent, and nothing else. Review it, in particular the people named and the
alerts. The map will be deposited in your Cartography in Teamstarter, in your name; it is
integrated within a minute." Then the question tool asks "Shall I deposit the map in Teamstarter
as is?", with "Deposit as is" and "Change something" (the person writes what); the preview
sentence goes through the message tool when you have one (section "Asking a question"). Neither
is recommended. With several maps, say it in the plural and name the files. Without the
connector and without a token, do not promise the deposit: "… After your approval, I give you the
file to deposit yourself in « Ma carte ».", and the tool asks "Shall I give you the file as is?",
with the answers "Yes, as is" and "Change something".

- Send only after an explicit approval given **after** this preview: "Deposit as is" (or "Yes, as
  is") chosen in the tool, or "yes", "send it" written. An ambiguous answer or a question is not
  an approval; an approval given earlier in the conversation does not count.
- If an alert remains, say what it flags before asking for the approval.
- If the person asks for a correction: correct the map, run `validate_rpt.py` and
  `preview_rpt.py` again on all the files, replace the artifact, and ask again. Send only the
  files as the last preview showed them.

After the approval, deposit each file, in the version the preview showed, by the first means you
have:

1. **The Teamstarter connector** (its tool `run-mutation` is in your list): call it with
   `mutation rpt($d: cartographyDepositInput!) { cartographyDepositCreate(cartographyDeposit: $d) { id status channel errors warnings pageUrl } }`,
   `$d` = `{"fileName": "<file name>", "content": "<the YAML text>"}` (and `organizationTag` for
   an access to several organizations: section "The connector"). The connector acts as the
   person: the map is deposited in their name.
2. **The script, with a token** (Claude Code, Cowork, a terminal where `TS_TOKEN` holds the
   person's token for the connector; never ask for a token in the conversation):

   ```bash
   python3 <skill folder>/scripts/deposit_rpt.py <file> [<other file> …] --url https://<instance>
   ```

   The instance is the address of the Teamstarter connector without its end `/mcp`, or the
   address of Teamstarter the person opens in their browser, without the organization tag and
   what follows it. The
   script deposits each file, waits up to a minute for its integration and prints the same
   answer, with the counts. With a token and no connector, the queries of this text go to
   `<instance>/api/token/read-write` with the same token; `organizationTag` is not needed there.
   Exit code 2: it could not deposit (no token, the platform unreachable); go to point 3. The
   address must be `https` (`http` for localhost only), and the script does not follow a
   redirection: with « HTTP 301 … redirected to », give `--url` the address it names, once you
   have checked it is the platform of the organization.
3. **Neither**: give the files to download (if you cannot create a file, their content in YAML
   code blocks) and tell the person to deposit them in Teamstarter, in the Cartography, « Ma
   carte », « Déposer un fichier » (`<the platform address>/cartography/my-work/card` when you
   know the platform address). Say that their assistant deposits it for them once they connect it
   to Teamstarter (section "The connector", "Without the connector").

Read the answer of each deposit and tell the person:

- `RECEIVED` or `INTEGRATED`: "Your map is received, it will be integrated within a minute."
  (« Votre carte est reçue, elle sera intégrée dans la minute. »), then `pageUrl` as it is: the
  link opens « Ma carte » on this deposit. Do not build the address yourself.
- `PARTIALLY_INTEGRATED`: the map is received, and an element waits for an admin of the
  Cartography; nothing of that element is written until then. Read which one and why:
  `run-query` `cartographyDepositElement(where: $w) { localKey outcome reason }` with `$w` =
  `{"depositId": <id>, "outcome": "PENDING"}`, and tell the person, with `pageUrl` (the page
  names the admins).
- `warnings`: say each one (`path`, `code`, `message`), for example a task without `job`; the map
  is accepted. Propose to complete it in the next update.
- `REFUSED`: show each error (`path`, `code`, `message`), correct the map, run `validate_rpt.py`
  and the preview again, and ask for the approval again before depositing the corrected file.
- `DUPLICATE`: the same file was already deposited; nothing changes.
- An error without an answer (the Cartography not open to the organization, the connector closed
  to members): say it as it is, and go to point 3.

Send nothing but the maps: neither the preview, nor the sources read, nor the summary.
If they correct a map after sending, redo the preview, ask for the approval again and send
the new version of this file with the suffix `-v2` before `.rpt.yaml`.

## Files of the skill

| File | When to read it |
|---|---|
| `references/format-rpt-v1.md` | At step 3 to choose `automation` (§7), at step 5 before writing the file: fields, allowed values, YAML pitfalls, script messages, the `blockers` list (§11). |
| `assets/exemple.rpt.yaml` | At step 5: a complete and valid map whose structure to copy. |
| `references/reference-roles.yaml` | At step 3 (point 11): the reference roles and processes, the tasks proposed for the processes the map does not cover. |
| The settings of the Cartography (`cartographySetting`, read through the connector) | Before your first message: the organization, its team codes, what is never sent (section "Reading the settings"). |
| `catalogues/departments.yaml` | When an element hesitates between two departments: examples and aliases of each (without the organization's catalogue: `references/departments.yaml`). |
| `catalogues/tools.yaml` | At step 5: ids of the tools and skills already known to the referential. |
| `catalogues/data-sources.yaml` | At step 3 (point 6): the organization's data sources, their tools, the AI's access to each and their sensitivity (without the organization's catalogue: the common data types of `references/data-sources.yaml`). |
| `catalogues/okrs.yaml` | At step 3 (point 7), if the organization has one: its objectives and their key results, to link to the tasks. |
| The AI policy (`cartographyAiPolicy`, read through the connector) | When the person asks what an AI may receive, or an admin writes the policy (section "Writing the AI policy"). |
| `scripts/validate_rpt.py` | To run at step 5; with `--since <starting map>` for an update. |
| `scripts/preview_rpt.py` | To run at step 6: the sending preview. |
| `scripts/deposit_rpt.py` | At step 7, when you have a token instead of the connector: deposits the maps, prints `pageUrl`, the errors, the warnings and the counts of the integration. |
| `scripts/partial_rpt.py` | To update one task (section "Updating one task"): writes the map that carries only that task, with what the platform needs to check it alone. |
| `scripts/build_rpt.py`, `scripts/rpt_i18n.py` | The referential's tool, called by `validate_rpt.py`, and the messages of the scripts in each language; no need to read them. |
