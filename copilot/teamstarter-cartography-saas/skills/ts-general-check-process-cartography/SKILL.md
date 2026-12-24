---
name: ts-general-check-process-cartography
description: "Map the roles, processes and tasks (RPT) of a person or a team, with the automation level of each task, the data it uses and what blocks it; have the person review a preview, then, after their approval, deposit the map (one rpt/v1 file per job held) in their organization's Cartography in Teamstarter through the Teamstarter connector, which also gives the organization's settings and catalogues. Also updates one task and follows the prompts copied from the Cartography page: checks the work done, shows what changes, deposits a map that carries only that task. Use when someone wants to map their work or their team's, know what they could automate or which connectors to activate, update an RPT map or one task of it, or pastes a prompt ending with « dépose-la dans Teamstarter ». Triggers: 'map my roles', 'update my card', 'which tasks could I automate', « fais la carte de mes rôles », « mets ma carte à jour », « cartographie mon équipe »."
metadata:
  version: "2.35 (2026-12-14)"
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
`run-query` (read) and `run-mutation` (write: only the deposit of step 7, after the person's
approval). A member's access carries their organization: pass no `organizationTag`. An access to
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

The AI policy of the organization is kept in the platform, which the skill does not read: the
rules of the section "Privacy and personal data" apply, and a question about what an AI may
receive goes to an admin of the Cartography.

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

Three variants:

- The person has **already sent a map**: it is an update (section "Updating a map already
  sent"); you start from their map and ask only for what is missing or has changed.
- The person wants **one task** of their map updated: they paste a prompt copied from the
  Cartography page, they ask for it, or a task of their map changed in the conversation you just
  had. It is the update of a task (section "Updating one task"): a short course, which deposits a
  map that carries only that task.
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

Read `references/updating-a-map.md` and follow it: this whole section is there. It was moved out of this file so that it stays within the 64,000 characters Copilot accepts for a SKILL.md.

## Updating one task

Read `references/updating-one-task.md` and follow it: this whole section is there. It was moved out of this file so that it stays within the 64,000 characters Copilot accepts for a SKILL.md.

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

Read `references/model.md` and follow it: this whole section is there. It was moved out of this file so that it stays within the 64,000 characters Copilot accepts for a SKILL.md.

## Blockers

Read `references/blockers.md` and follow it: this whole section is there. It was moved out of this file so that it stays within the 64,000 characters Copilot accepts for a SKILL.md.

## Access to the OS and recurring agents

Read `references/os-access-and-agents.md` and follow it: this whole section is there. It was moved out of this file so that it stays within the 64,000 characters Copilot accepts for a SKILL.md.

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
| `scripts/validate_rpt.py` | To run at step 5; with `--since <starting map>` for an update. |
| `scripts/preview_rpt.py` | To run at step 6: the sending preview. |
| `scripts/deposit_rpt.py` | At step 7, when you have a token instead of the connector: deposits the maps, prints `pageUrl`, the errors, the warnings and the counts of the integration. |
| `scripts/partial_rpt.py` | To update one task (section "Updating one task"): writes the map that carries only that task, with what the platform needs to check it alone. |
| `scripts/build_rpt.py`, `scripts/rpt_i18n.py` | The referential's tool, called by `validate_rpt.py`, and the messages of the scripts in each language; no need to read them. |
