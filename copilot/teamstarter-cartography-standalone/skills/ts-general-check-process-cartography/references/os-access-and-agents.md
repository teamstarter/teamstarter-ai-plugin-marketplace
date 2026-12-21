# Access to the OS and recurring agents

The map also says how far the AI of the organization reaches the person's work: whether their
AI reads the organization's OS, and which agents run tasks for them without being launched by
hand. The map writes both at the top level of the person's first map (`references/format-rpt-v1.md`
§12): one `people` entry for the person, and one `agents` entry per recurring agent they set up.
The colleagues named at step 4 add their own `people` entries, in any map, first or not: the
organization then counts them in the coverage of their team, as people expected to send a map.
The organization adds them up into its coverage of the OS and its list of recurring agents.

**Access to the OS.** The OS is the folder that holds the referential: the parent of
`referential.drive_folder` in the configuration (for example
`<Organization>/<Organization>-OS/`). Having an OS is not required to map. When the organization
has none yet (the referential folder does not exist, the folder of the configuration holds
`rpt-config.yaml` alone, or the person says so), do not check the access: the `people` entry has
no `os_access`, its `notes` say "no OS yet" (in the person's language), and you tell the person
nothing about what it costs. Otherwise, check each way, without reading the content of the folder:

- **Connector** (`mode: connector`): with the Drive tool, search for the OS folder by its title.
  Found: `state: works`, `checked` = today, `basis: observed`. The connector works but the folder
  is not found while others in the organization reach it (not shared with the person, other
  account): `state: not_found`; tell the person who can share it (the person who maintains the
  referential, in the configuration). No Drive
  tool in this conversation: ask whether the connector is enabled; `state: unchecked`,
  `basis: declared`.
- **Local folder** (`mode: local`): ask whether the OS folder is synchronised on their computer
  (Google Drive for desktop, OneDrive) and shared with Claude (Cowork folder, Claude project,
  Claude Code). If you can list the folder in this conversation, `state: works`.
- **Repository** (`mode: repository`): in Claude Code, the repository that holds the OS
  (`repository_path` of the configuration) is open: `state: works`.
- No way: one entry `mode: none`. Say what it costs: their tasks cannot draw on the OS (offers,
  objections, client records), and what enables it (the connector, the shared folder).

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
