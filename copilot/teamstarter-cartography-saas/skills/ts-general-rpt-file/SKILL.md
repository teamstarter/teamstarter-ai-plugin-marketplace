---
name: ts-general-rpt-file
description: "Store the deliverable of a task of the organization's Cartography in Teamstarter at the end of the task, where its entry says: reads the entry through the Teamstarter connector, then updates the fixed file the task maintains, or puts the new file in the right folder (Google Drive, OneDrive, SharePoint, Notion, repository) under the name given by the entry's pattern, and starts from the task's template when it cites one. Proposes the location and the name, and moves, renames or creates nothing without the person's approval. When the entry does not say where the deliverable goes, proposes the folder of the Cartography's data tree that holds the task's data, else asks once, then passes the answer to the skill ts-general-rpt-observe to complete the entry. Use when the deliverable of a work task done with Claude is ready, when the organization's instructions ask for it, or when someone asks 'where do I store this?', 'file this in the right place', « où je range ça ? » or « range ce fichier au bon endroit »."
metadata:
  version: "1.11 (2026-12-07)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-rpt-file; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Store the deliverable of a task

Speak and write to the person in their language; this file is in English.

Each task of the organization's RPT referential can say where its deliverable goes
(`output_files`), where the files it reads are (`input_files`, same form) and which template it
starts from (`templates`):

- **a fixed file** (`kind: file`), which each execution updates: the account tracking sheet, the
  Notion page of the roadmap;
- **a folder** (`kind: folder`), where each execution puts a new file, named according to a
  pattern: `Clients/[Client]/2. Support/meeting-[YYYY-MM-DD].pptx`;
- **a template** (`templates`): the file to start from;
- **no file** (`kind: none`, alone): a person said the task keeps no file on this side;
- **not disclosed** (`kind: private`, alone): the task keeps files on this side, but where is
  confidential (a board reporting, payroll): the referential describes the task, not the place.

This skill stores the deliverable at that location at the end of the task. When the entry says
nothing, it first proposes the folder of the organization's data tree that the referential
proposes for the task (a container of the Cartography that holds its data), else asks; the answer completes the entry through
an observation, and the folder of the data tree gets the task: the location is asked only once
per task.

## When

- The deliverable of a work task done with Claude is ready, and the organization's global context
  asks for it (`globalContext` of the settings of its Cartography, below) or the task's prompt says so.
- Someone asks where to store a file, or to store it in the right place.

Not for a conversation that is not a work task, nor for a deliverable that is not a file: a sent
message or a created ticket is already in its place. Not either in a session where nobody can
answer (autonomous worker, routine): storing requires a person's approval.

## Step 1 — Find the task

The organization's referential is its Cartography, in the Teamstarter platform. The skill carries
no data of any organization: it reads the Cartography through the Teamstarter connector, with
its tool `run-query` (`list-schema` and `describe-type` say what the access can read). A
collaborator's access carries its organization; a multi-organization access passes
`organizationTag` at each call: ask the person which organization when it is not said. Pass
`where`, `order`, `limit` and `offset` in the variables (`where` is of type `SequelizeJSON`); a
list returns 50 rows at most: page with `offset`.

1. **The settings.** `query rpt { cartographySetting { organizationConfig privacy globalContext } }`:
   `organizationConfig` gives the organization's name and language, `privacy` what is never
   written, `globalContext` the organization's instructions. An empty answer, or an access
   error, means the Cartography is not open to the organization or the connector is not
   connected: say it in one sentence, then go on as **without an entry**, below.
2. **The task.** The key given (the prompt copied from the Cartography page names the task,
   « <name> » (<KEY>)); otherwise the skill used in the session:
   `query rpt($w: SequelizeJSON) { cartographyTool(where: $w) { key name taskTools { task { key name state } } } }`
   with `$w` = `{"key": "skill:<name of the skill>"}`; otherwise the tasks of the person's last
   map: `query rpt($w: SequelizeJSON) { cartographyDeposit(where: $w, order: "reverse:id", limit: 1) { fileName elements { kind name entityKey } } }`
   with `$w` = `{"kind": "CARD", "status": ["INTEGRATED", "PARTIALLY_INTEGRATED"]}` (a member
   reads only their own deposits), keeping the elements of kind `task` that have an `entityKey`,
   and the question "Which one is it?".
3. **The entry.** `query rpt($w: SequelizeJSON) { cartographyTask(where: $w) { key name output input state role { key name } files { side kind url pattern toolKey what container position } dataSources { dataSource { key nameFr nameEn } } } }`
   with `$w` = `{"key": "<KEY>"}`. The `files` of side `OUTPUT` are `output_files`, `INPUT` are
   `input_files`, `TEMPLATE` are `templates`, with the fields of the format (`kind`, `url` for the
   link, `pattern`, `toolKey` for the tool, `what`, `container`).
4. **The data tree**, read only when the entry does not say where the files of a side go: the
   containers that hold the task's data types,
   `query rpt($w: SequelizeJSON) { cartographyContainer(where: $w) { key name toolKey kind data path naming url parentKey writtenBy readBy } }`
   with `$w` = `{"data": [<the keys of the task's dataSources>], "state": "active"}`. Then
   decide yourself what the index of a file referential would say:
   - `tree`: containers whose `writtenBy` (the deliverable) or `readBy` (the files read) holds
     the task's key;
   - otherwise, among the containers of kind `folder`, `page` or `database` (a precise place, not
     the root of a tree that holds other containers), those whose name, `path` or `naming` share
     a word with the task's name or its `output` (its `input` for the files read): `proposed`
     when one stands out, `to_choose` when several fit as well, or when none shares a word;
   - `missing`: no container holds this data.

**Without an entry** (the Cartography has no task for this work yet, or cannot be read): go to
step 3 as if the entry said nothing, without looking for pending observations, and skip step 5;
when the deliverable is stored, propose the mapping (`ts-general-check-process-cartography`)
once, so that the task gets an entry.

## Step 2 — At the start, the template

When you come in before the deliverable exists and the entry cites a template (`templates`):
propose to start from this template (a copy, never the original). If the deliverable is already
done without it, say so at step 4 without redoing it.

When the entry says where the files the task reads are (`input_files`), or the data tree places
them (step 1, point 4, for the files read): look for them there first, and name the folder before reading it. When
`input_files` is `kind: private`, do not look for them: ask the person for the files.

## Step 3 — Propose the location and the name

For each entry of `output_files`:

- **Fixed file**: "This deliverable updates <link> (<what>). Shall I put the result in this
  file?" If the work was already done in this file, only check that it is saved.
- **Folder**: fill in the pattern. `[YYYY-MM-DD]` (or `[AAAA-MM-JJ]`) is today's date,
  `[Client]` the client of the session, `[First name]` (or `[Prénom]`) the person; ask for what
  the session does not say. Propose the full path and the file name, with the folder's link.

Ask with the question tool "Shall I store it in <path or file>?", with the answers "Yes",
"Somewhere else" (the person says where) and "Not now". The question carries the path: in
some interfaces (Cowork, perhaps claude.ai), the text written just before the question tool is
folded into a one-line summary, and "there" would point to nothing.

- **Not disclosed** (`kind: private`): propose no place, ask for none and read no folder to find
  one. Say in one sentence that the referential does not give this place and that the person
  stores the deliverable; skip steps 4 and 5 for this side.

**The entry says nothing** (`output_files` missing): first check whether a pending observation
already says it (step 2 of the skill `ts-general-rpt-observe`: `query rpt($w: SequelizeJSON) { cartographyObservation(where: $w) { fileName observedOn content } }`
with `$w` = `{"targetKey": "<KEY>", "state": "PENDING"}`, where `content` is the observation file). If so, propose that
location as above, saying it comes from an observation not yet taken into the Cartography. Otherwise, read the data tree (step 1, point 4), for the deliverable:

- `tree` or `proposed`: "The data tree of <organization> has <folder> (<path>, <link>) for this
  data. Shall I store it there?", with the answers "Yes", "Somewhere else" and "Not now". With
  several folders, the first one, and the others as answers.
- `to_choose`: "Which of these folders?", with the folders and "Somewhere else" as answers.
- `missing`, or no line: ask "Where does this deliverable usually go?", with as answers the
  plausible locations seen in the session and "Somewhere else". The tree has no folder for this
  data: say it in one sentence ("this folder is not described in the data tree yet").

Each of these questions also has the answer "Not disclosed": the place is confidential. Then
store nothing; step 5 writes `kind: private`, never the place.

It is the only question in this case.

## Step 4 — Store, after the approval

With a tool that can write at that location, and only after the "Yes":

- **Google Drive**: create or copy the file in the folder (parent folder id taken from the link),
  under the proposed name;
- **OneDrive, SharePoint** (Microsoft 365 connector): upload or move the file into the folder;
- **Claude Code**: write the file at the repository path given by the pattern.
- **A page published with the artifact tool** (a claude.ai artifact: a view, a dashboard, a
  deck): an artifact is a series, one address and its versions. When the entry gives a fixed
  file with an artifact link, or when the person's artifacts already hold this deliverable
  (same title, or a title that differs only by a date or a period), republish at that address
  (publish with `url`); never create a second artifact for the same deliverable. A deliverable
  made each period (a monthly follow-up) is one page with a period selector, republished at the
  same address, not one artifact per period: propose this at step 3 when the pattern carries a
  date. Without a tool that publishes at an address, give the address to update to the person.

Without a write tool, give the path, the name and the folder's link: the person stores the file
themselves. In every case:

- never replace an existing file without saying so and without approval;
- create a missing subfolder (the client's folder, for example) only with an approval given for
  that subfolder;
- delete nothing.

Then say what was done: the link of the stored file, or what is left for the person to do.

## Step 5 — Complete the entry

What the entry did not say becomes an observation, with the skill `ts-general-rpt-observe`:

- the location given at step 3 when `output_files` was missing, or the actual location when it
  differs from the entry; with `container: <DC-n>` when the location is a folder of the data
  tree (the one proposed at step 3, or a container of step 1, point 4, with the same link: its `key`): the observation
  then also links the task to that folder of the data map;
- where the files it read were (`input_files`), when the session read them from a folder the
  entry does not give;
- `kind: none` when the person says the task keeps no file on this side;
- `kind: private` when the person answers "Not disclosed": neither link, pattern nor
  container, and nothing of the place in the evidence;
- the template used when the entry cites none.

A location that is in no container of the data tree is written with its link only: the skill `ts-general-data-crawl` describes it at the next crawl.

Unless the same value is already pending in an observation: the person stored the file where the
pending observation said, there is nothing new to write.

In the observation, the pattern keeps the brackets: `Clients/[Client]/…`, never the client's
name. The observation skill shows the diff and asks for approval; do not send it yourself.

## Confidentiality

A client's name, the content of the deliverable and personal data stay in the session: they are
used to store the file, never in the observation. Read only the folders needed to check the
location, and name each folder before reading it.
