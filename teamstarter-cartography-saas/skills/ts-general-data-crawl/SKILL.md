---
name: ts-general-data-crawl
description: "Describe where an organization's data is kept and how it is laid out, tool by tool (Google Drive, Notion, HubSpot, Slack, Gmail, Linear, Jira), from the connectors of the person who runs it: the folders, files, sheets, databases, CRM objects and pipelines, channels, labels and projects, nested as in the tool, with their size, the date of their last change and their column names. Never reads or sends a value of the data: no document content, no message, no record, no client name, no amount. Shows a preview of what will be sent, then, after the person's approval, deposits the data map (rpt/v1 file with containers) in the organization's Cartography in Teamstarter through the Teamstarter connector. Use when someone wants to know or map where the company's data is, which tool holds what, or whether it is up to date. Triggers: 'map our data', 'where is our data', 'crawl my Drive structure', « cartographie nos données », « où est notre donnée », « fais la carte des données »."
metadata:
  version: "1.8 (2026-12-07)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-data-crawl; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Map where the data is

Speak and write to the person in their language; this file is in English. The content of the
file (names of places, what they hold, notes) is written in the person's language; the keys and
the enum values stay as in the format (`references/format-datamap-v1.md`).

The organization keeps its Cartography in Teamstarter: its roles, processes and tasks (RPT), and, next to it, a
**data map**: for each type of data (client accounts, offers and quotes, tickets…), the tools
where it is, and in each tool the places that hold it (a Drive folder, a sheet, a Notion
database, a HubSpot object, a Slack channel, a Gmail label, a Linear team, a Jira project). The
data map answers questions such as "Where are the client quotes, and who creates and updates
them?": the place comes from this skill; who keeps it comes from the Cartography (the roles of
the tasks that write it).

This skill describes the places of the tools the person reaches with their connectors. It reads
**metadata only**: names of folders and files, kinds, counts, dates of last change, column or
property names. It never opens a document, a message or a record, and never sends a value.
It writes one file in the rpt/v1 format, checks it with a script, shows the person a preview of
everything that will be sent, then, after their approval, deposits it in the organization's
Cartography in Teamstarter, through the Teamstarter connector: the platform integrates it
within a minute.

Count 15 to 30 minutes, depending on the number of tools.

## The organization's settings

The skill carries no data of any organization. Everything specific to the organization is in
its Cartography in Teamstarter, which you read through the Teamstarter connector before your
first message.

**The connector.** The Teamstarter connector gives four tools: `list-schema`, `describe-type`,
`run-query` (read) and `run-mutation` (write: only the deposit of step 5, after the person's
approval). A member's access carries their organization: pass no `organizationTag`. An access to
several organizations asks for `organizationTag` in each call: ask the person which organization
the data map is for, and pass its tag. Variables (`where`, `order`, `limit`, inputs) always go
in `variables`, never in the text of the query; a list returns 50 rows at most, read the next
ones with `offset`.

**Without the connector** (it is not in your list of tools, or it answers that the person is not
connected): say so in your first message, and how to connect it: in Teamstarter, their profile,
page « Connexion », panel « Claude »: copy the address of the connector into their assistant
(Claude's settings, Connectors), then come back to this conversation. If they cannot, describe
their tools all the same: the data types are the common ones of `references/data-sources.yaml`,
the file declares the tools it describes, and the data map is given to them at step 5, to deposit
themselves in « Ma carte ».

Read, with `run-query`:

1. **The settings**: `query rpt { cartographySetting { organizationConfig privacy } }`.
   `organizationConfig` holds the organization's `name` and `language`; `privacy` lists what is
   never sent, in addition to the rules below. An empty answer: the Cartography is not open to
   the organization, or the person cannot read it; say it as it is, and go on with the common
   data types.
2. **The catalogues**, each list read in full (`offset` past 50 rows): the tools,
   `cartographyTool { key name type status }`, and the data sources,
   `cartographyDataSource { key nameFr nameEn sensitivity aliases }`. Write them in the folder
   `catalogues/` of your working folder, each a YAML file that starts with `format: rpt/v1`:
   `tools.yaml` (`tools`: `id` = `key`, `name`, `type`, `status`) and `data-sources.yaml`
   (`data_sources`: `id` = `key`, `name` in the organization's language, `sensitivity`,
   `aliases`). These are the entries the platform checks a deposited data map against: a container
   whose tool or type of data is in neither waits for an admin of the Cartography, even when the
   file declares it. An empty list is a missing
   catalogue, which is normal for an organization whose Cartography is new: write no file for
   it; the common data types of `references/data-sources.yaml` take its place, and the file
   declares the tools it describes. Say nothing to the person about a missing catalogue.
3. Pass both to the script: `--catalogues catalogues --lang <language of the organization>`.

## What is never read, never written

The data map describes the **container**, never the **content**. This rule has no exception, and
the person's approval does not lift it.

- **Never open** a document, a page body, a message, an e-mail, a record of a CRM or a ticket.
  The only reading allowed beyond metadata: the **first row** of a spreadsheet (its column
  names), and the **schema** of a database or a CRM object (its property names), when the person
  allowed it at step 1. A tool that can only return a whole file is not used for that: leave
  `fields` empty.
- **Never write a value**: no client, prospect or partner name, no person's name, no amount, no
  e-mail address, no phone number, no title of a deal, a ticket or a message, no subject of an
  e-mail. A folder named after a client becomes a placeholder: `Clients/[Client]/`, with
  `items.count` the number of such folders. A channel `#client-acme` becomes `#client-[client]`.
  A file name with a date becomes a pattern: `Proposition [Client] [YYYY-MM-DD].pdf`
  (`[AAAA-MM-JJ]` in French).
- **Never a person**: not in a path (`Drive de [First name]`), not as an editor. Activity is a
  count (`activity.editors_90d: 4`), never a list of names.
- **Placeholders** for whatever varies or identifies: `[Client]`, `[Projet]`, `[Numéro]` (a file
  or project number such as `2024-017`), `[Ville]`, `[Fournisseur]`, `[Prénom]`, `[AAAA-MM-JJ]`
  (in English `[Client]`, `[Project]`, `[Number]`, `[Town]`, `[Supplier]`, `[First name]`,
  `[YYYY-MM-DD]`). `Projets/2024-017 Dupont Maison Arcachon/` becomes
  `Projets/[Numéro] [Client] [Ville]/`.
- **Private and confidential places are left out entirely**: a person's private folder, HR
  folders and channels (recruitment, reviews, payroll, health), the board's and the
  shareholders' spaces, and the subjects of `privacy` in the settings. Do not describe them,
  not even as a placeholder, and do not name them anywhere in the file: `meta.notes` says only
  "3 places left out (private or confidential)". The summary, which is not sent, says which ones
  and why. The `items.count` of the folder that holds them counts what the person sees in it, as
  the tool gives it, without naming them.
- Places that hold no business data (a personal "Untitled" folder, a test channel, a social
  channel) are not described.

The script refuses e-mail addresses, phone numbers and amounts in every text field of the file
(meta, declared tools and data types, containers), and warns on first names, postal addresses,
file numbers, amounts before HT or TTC and words of private subjects. It does not see a client's,
a family's, a town's or a supplier's name: you do, by replacing it with a placeholder before
writing. The preview shows the whole file, so that the person can see what the script cannot.

## Asking a question

Every question that waits for an answer goes through the question tool (`AskUserQuestion` in
Claude Code and Cowork; in claude.ai, the answer input tool): at most four questions per call,
closed answers, the recommended answer first with "(Recommended)" in the person's language. A
question written at the end of a message reads as a polite formula. Without a question tool,
end the message with the question alone on its last line, in bold.

In some interfaces (Cowork, perhaps claude.ai), the text you write between two tool calls is
folded into a one-line summary: a preview or a table written just before the question tool is
not read. When you have a tool that sends a message shown in full to the person (in Cowork,
the message tool), show what the question is about with that tool, before the question tool.
The question names what it is about and reads alone: never "above" or "the preview above".

## Step 1 — Frame

Look at the connectors available in your tools among Google Drive, Notion, HubSpot, Slack, Gmail,
Linear and Jira (Atlassian). Then, in a single call:

1. "Which tools shall I describe?" (several answers): the connected tools, each named. A tool
   without a connector is not offered; say in the message which ones are missing.
2. "How far in Drive?" (only with Google Drive): "Shared drives and folders shared with the team
   (Recommended)", "Also my own My Drive folders".
3. "May I read the column names of the spreadsheets and the properties of the databases (first
   row and schema only, never the content)?": "Yes (Recommended)", "No".
4. "Is there a place I must leave out?": "No (Recommended)"; the person writes the place
   otherwise.

Say what you will read before reading it: "I will list the folders and files of <tools>, with
their size and the date of their last change, without opening any of them."

**One place only.** When the skill `ts-general-os-place` sends you to describe the folder where
a content was just stored, skip the questions: describe that folder alone, and its parent when
the data map does not have it either (one or two containers, with `parent` set to the id of the
data map's container when it has one). Count five minutes. Steps 3 to 5 do not change.

## Step 2 — Describe each tool

For each tool chosen, follow its procedure. Write each container as you go, in the form of
`references/format-datamap-v1.md`; give it the type of data it holds (`data`, an id of
`catalogues/data-sources.yaml`, else of `references/data-sources.yaml`; a type that is in
neither is declared in `data_sources` of the file, with its name, description and sensitivity).
A container that holds several types of data takes the main one and says the others in `holds`.

Keep the map readable: **30 to 80 containers per tool at most**. Describe the levels that hold
business data, aggregate the repeated ones (one placeholder container for the 46 client
folders), and stop at the level below which every folder looks the same. For each container,
take what the tool gives without opening anything:

- `items`: the number of files, pages, records, channels or threads (`approx: true` when the
  tool gives an estimate or a page of results);
- `freshness.last_modified`: the date of the most recent change among its items, and
  `freshness.modified_90d`: how many changed in the last 90 days, when the tool gives dates;
  `freshness.checked`: today;
- `activity.editors_90d` / `viewers_90d`: counts only, when the tool gives them;
- `url`: the link of the container (folder, database, object list), never of an item;
- `access`: the connector used and whether it worked (`works`).

**Google Drive.** List the shared drives (or the folders shared with the team), then their
folders, level by level, with the search and metadata tools of the connector (name, kind,
modification date of the files, number of children). Never read a file's content. A folder
whose children are named after clients, people or dates becomes one placeholder container.
For a spreadsheet, with the person's approval, read only the first row (column names) when the
tool can read a range; otherwise leave `fields` empty. Kinds: `folder`, `spreadsheet`,
`document`, `presentation`, `file`.

**Notion.** Search the teamspaces and their top pages; for each database, fetch its schema
(property names and types) without querying its rows, and take the number of pages when the
tool gives it. Kinds: `page`, `database`, `view`.

**HubSpot.** For each object (contacts, companies, deals, quotes, tickets, custom objects): its
number of records (the total of a search with one result), the date of the most recent change
(a search sorted by last modification, one result, keeping only its date), and, with the
person's approval, its property names (only the ones the team created or fills, at most 20).
For each pipeline: its stages as `fields`, and the number of open deals. Kinds: `object`,
`pipeline`, `list`.

**Slack.** List the public channels (and the private ones the person is a member of, only with
their approval), with the date of their last activity when the channel list gives it; never
read a message to get a date (leave `freshness` empty instead). The number of members goes in
`notes` ("12 membres"): members are not editors. Group the channels that follow a pattern
(`#client-[client]`, `#proj-[project]`) into one container whose `items.count` is the number of
channels. Kind: `channel`; type of data: the internal messages (`data:messages-internes`), what
they are about in `holds`.

**Gmail.** List the labels the person created (not the system labels), with their number of
threads and the date of the most recent one, taken from the counts and dates of a search on the
label, without opening a message and without writing a subject or a sender. Kind: `label`; type
of data: the e-mails (`data:emails`), what they are about in `holds` ("the returns of signed
quotes"). A personal mailbox is described only through its labels, and only those that hold
business data.

**Jira.** For each project: its key, its issue types (`fields`), its statuses (in `notes`), its
number of issues (the total of a JQL search with one result) and the date of the last update
(a search sorted by `updated`, one result, keeping only its date). Kinds: `project`, `board`.

**Linear.** For each team: its key (in `path`), its statuses with their type (`triage`,
`backlog`, `unstarted`, `started`, `completed`, `canceled`) in `notes`, its label groups and
labels as `fields` (names only), whether it runs cycles (in `notes`), its number of issues (the
issues listed with the largest page the tool allows; `approx: true` when there is a next page)
and the date of the last update (a list sorted by update, one result, keeping only its date).
Kind: `project`, as a Jira project: a Linear team holds the issues, their key and their
statuses. For each project of the team that is not canceled or completed: its name, its status,
its number of issues and the date of its last update; kind `project`, `parent` = the team.
A saved view is a `view`. Never write the title or the description of an issue.
An organization may run Jira and Linear side by side, or keep Jira as a read-only history after
moving to Linear: describe both, and say in `notes` which one is the history.

When a tool refuses (rights, timeout), write the containers you could describe, and say in the
summary which ones are missing and why.

## Step 3 — Write and check the file

1. Read `references/format-datamap-v1.md` and start from the structure of
   `assets/exemple.datamap.yaml`.
2. Tools: reuse the ids of `catalogues/tools.yaml` (`saas:google-drive`, `saas:hubspot`…).
   Without that catalogue, declare in `tools` every tool you describe, with an id `saas:<name>`,
   as in the example.
3. Leave `written_by`, `read_by` and `owner` empty: the Cartography keeps the links it has between
   the places and its tasks and roles. What you learned about who uses a place goes in `notes` as a role,
   never as a person ("the sales team fills it").
4. Name the file `datamap-<first name in lower case without accents>-<YYYY-MM-DD>.yaml`, with
   `meta.authors` = the person (first and last name, as in their Teamstarter account: the platform
   refuses a data map whose first author is not the person who deposits it) then Claude, `meta.updated` =
   today (the platform refuses a data map without it), `meta.detector` =
   `ts-general-data-crawl@` followed by the number of `metadata.version` of this skill, and
   `meta.sources` = the tools read with their scope. Write it where your environment puts the
   files to deliver (in claude.ai: `/mnt/user-data/outputs/`).
5. Check it:

   ```bash
   python3 <skill folder>/scripts/check_datamap.py <file> --catalogues catalogues --lang <language>
   ```

   The script prints its messages in the language given (`--lang en` or `--lang fr`). Fix every
   error and run it again until 0 errors. Handle each warning: replace a name or a number with a
   placeholder, leave out a place that turns out to be private, or keep a word that is the
   ordinary vocabulary of the trade (a « commission de sécurité ») and say so in the summary. If PyYAML is
   missing, run `pip install pyyaml`. Without Python: check by hand that each `tool` and `data`
   is declared or in the catalogues, that each `parent` is a container of the file in the same
   tool, and reread every text with the rules above.

## Step 4 — Summary and sending preview

The destination is the organization's Cartography in Teamstarter, « Ma carte », and nothing else.

**A. The summary**, in the conversation (not sent): the script's figures (containers by tool and
by type of data, freshness), the three to five places that answer the questions the person
asked, the places left out (how many, why, in one line), the tools that could not be read, and
what surprised you (a type of data in three places, a folder untouched for two years).

**B. The preview**, in an artifact:

```bash
python3 <skill folder>/scripts/check_datamap.py <file> --catalogues catalogues --lang <language> \
  --destination "Teamstarter, « Ma carte »" --preview > apercu.md
```

Write `apercu.md` in your working folder, never where your environment puts the files to deliver
(`/mnt/user-data/outputs/` in claude.ai): the person downloads what is there, and a preview
deposited in place of the data map is not a data map. Its first line says it is not
to be sent and names the file that is.

Create an artifact (Markdown document)
whose content is **exactly** `apercu.md`, without rewriting or adding anything. Without
artifacts, paste its content in your answer.

**One preview per person, at one address.** Each run, and each correction, republishes the same
artifact; never create a second one for the same person. Its title is fixed, in the person's
language: « Aperçu de l'envoi — carte des données de <first name> », never the file name
`apercu.md`. To find it, in this order: the preview's artifact of this conversation; with an
artifact tool that lists the person's artifacts and publishes at an address (`list`, then
publish with `url`), the artifact of this title or of a former title of the same preview
(`apercu-carte-des-donnees.md`), the most recent one; the address the person pasted; otherwise
create it and give its address, saying that the next run will republish there. The new content
replaces the old one. Never delete an old preview; when you found several, give their addresses
and say the person can archive all but the one you republished.

## Step 5 — Have the preview reviewed, then send

**Always ask for a review of the preview before sending**, in the person's language:

> "The artifact shows everything that will be sent, and nothing else: places, sizes and dates,
> no content. Check in particular that no name of a client or a person remains. The data map will
> be deposited in your organization's Cartography in Teamstarter, in your name; it is integrated
> within a minute."

then the question tool asks "Shall I deposit the data map in Teamstarter as is?", answers
"Deposit as is" and "Change something" (section "Asking a question": this sentence goes through
the message tool when you have one). Without the connector, do not promise the deposit: "… After
your approval, I give you the file to deposit yourself in « Ma carte ».", and the tool asks
"Shall I give you the file as is?", with the answers "Yes, as is" and "Change something".
Send only after an explicit approval given after this preview; an approval given earlier does
not count. After a correction, run the script and the preview again, replace the artifact and
ask again.

After the approval, deposit **the data map** `datamap-<first name>-<YYYY-MM-DD>.yaml`, in the
version the preview showed (only that file, never `apercu.md`), by the first means you have:

1. **The Teamstarter connector** (its tool `run-mutation` is in your list): call it with
   `mutation rpt($d: cartographyDepositInput!) { cartographyDepositCreate(cartographyDeposit: $d) { id status channel errors warnings pageUrl } }`,
   `$d` = `{"fileName": "<file name>", "content": "<the YAML text>"}` (and `organizationTag` for
   an access to several organizations: section "The organization's settings"). The connector acts
   as the person: the data map is deposited in their name.
2. **Without the connector**: give the file to download (if you cannot create a file, its
   content in a YAML code block) and tell the person to deposit it, as is, in Teamstarter, in the
   Cartography, « Ma carte », « Déposer un fichier ». Do not deposit the preview (`apercu.md`):
   it is only for reading. Say that their assistant deposits it for them once they connect it to
   Teamstarter (section "The organization's settings", "Without the connector").

Read the answer of the deposit and tell the person:

- `RECEIVED` or `INTEGRATED`: "Your data map is received, it will be integrated within a
  minute." (« Votre carte des données est reçue, elle sera intégrée dans la minute. »), then
  `pageUrl` as it is: the link opens « Ma carte » on this deposit. Do not build the address
  yourself.
- `PARTIALLY_INTEGRATED`: the data map is received, and some elements wait for an admin of the
  Cartography: a container whose tool or type of data is not in the catalogues, a container
  whose tool, kind, parent, type of data or path differs from the one the Cartography has at the
  same place, or a declared tool whose name is that of a tool of the catalogue. Nothing of those
  elements is written until then. Read which ones and
  why: `run-query` `cartographyDepositElement(where: $w) { kind localKey outcome reason }` with
  `$w` = `{"depositId": <id>, "outcome": "PENDING"}`, and tell the person, with `pageUrl` (the
  page names the admins).
- `warnings`: say each one (`path`, `code`, `message`); the data map is accepted.
- `REFUSED`: show each error (`path`, `code`, `message`), correct the data map, run the script
  and the preview again, and ask for the approval again before depositing the corrected file.
- `DUPLICATE`: the same file was already deposited; nothing changes.
- An error without an answer (the Cartography not open to the organization, the connector closed
  to members): say it as it is, and go to point 2.

Deposit nothing else: neither the preview nor the summary.

## Files of the skill

| File | When to read it |
|---|---|
| `references/format-datamap-v1.md` | At step 2, before writing the first container: fields, kinds, placeholders, what is refused. |
| `assets/exemple.datamap.yaml` | At step 3: a complete and valid data map whose structure to copy. |
| `references/data-sources.yaml` | At step 2, without the organization's catalogue: the common types of data. |
| `scripts/check_datamap.py` | To run at step 3 (check) and at step 4 (`--preview`). |
| `scripts/build_rpt.py`, `scripts/rpt_i18n.py`, `scripts/preview_rpt.py` | The referential's tool, the messages in each language and the detectors of personal data, called by `check_datamap.py`; no need to read them. |
