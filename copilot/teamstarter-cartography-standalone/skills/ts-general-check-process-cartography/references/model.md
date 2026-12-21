# The model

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
of `catalogues/ai-policy.yaml` (when the organization has one; without it, the rules of the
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
