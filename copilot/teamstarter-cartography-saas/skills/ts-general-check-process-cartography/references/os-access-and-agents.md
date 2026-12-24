# Access to the OS and recurring agents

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
