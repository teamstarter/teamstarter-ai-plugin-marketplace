# A reasonable scale

A breakdown is at the right scale when each task can be given to someone else (a colleague, a
newcomer, an AI agent) with three things: what it starts from, the result expected, and the
rules to follow. Cut too large, a task hides waits and handoffs, and nobody can say where the
work is. Cut too fine, the list is a transcript of clicks that nobody keeps up to date.

## 1. Where a task starts and ends

A boundary between two tasks is one of these four events:

| Boundary | Example |
|---|---|
| A result that someone can check or use on its own | The quote exists and can be read before it is sent. |
| The work passes to another person, agent or tool | The accountant enters, the manager validates. |
| A wait: the next action depends on something that is not in the person's hands | The contract is sent; the client signs three days later. |
| A decision or a validation that can stop or redirect the work | Go or no-go after the interviews. |

These are not boundaries:

- a change of screen or of tool inside the same piece of work (copy from the mailbox, paste in
  the CRM);
- each field filled, each line checked, each item of a checklist;
- what a tool, a script or an AI skill does on its way to its result;
- a pause the person chooses (lunch, the next morning) when nothing else is waited for.

## 2. The sizes to expect

The figures in the last column were measured on 2026-11-30 on Teamstarter's own referential: 83
roles, 115 processes and 869 tasks in use, mapped with the people who do the work and corrected
by them. They describe what a cut looks like once people have corrected it; they are not limits.

| Level | Expect | Look again when | Measured |
|---|---|---|---|
| **Task** | From 5 minutes to half a day of work in one go, by one person, one agent or one tool, with one result. | It takes more than half a day (240 minutes): look for the intermediate result. It takes less than 5 minutes: it is probably the inside of the task before or after it. | Median 45 minutes for one execution (575 tasks timed); 86 in 100 take between 10 minutes and 2 hours; fewer than 1 in 100 takes more than half a day or less than 5 minutes. |
| **Process** | From 3 to 7 tasks. Two is the minimum. | More than 7: group the tasks in phases (section 4). More than 12: it is several processes that follow each other. | Median 4 tasks; 3 processes in 4 have between 3 and 7, 9 in 10 have 7 or fewer; 5 have more than 12, the longest 17. |
| **Role** | From 2 kinds of incoming cases, and usually 4 to 13 tasks, of which some belong to no process. | More than 12 kinds of cases or more than 20 tasks: look for two roles with two different logics of choice. Only one kind of case: it is a process. | Median 7 tasks and 5 kinds of cases per role; 3 roles in 4 have 13 tasks or fewer, 10 have more than 20; 46 tasks in 100 belong to no process. |
| **Position** (a person's post) | From 1 to 8 roles. | More than 8: some « roles » are processes. | |

A task done by a tool or an agent has no duration for a person: its size is its result. A
meeting, a workshop, a call or a training session held with other people is one task whatever
its length: it is held in one go and its result is known at the end.

## 3. Signs that the cut is at the wrong scale

### Too large: split


| Sign | What it hides |
|---|---|
| A task whose name joins two actions (« préparer et envoyer », « collecter puis saisir ») | Two tasks, when someone can check the first result before the second action. One task when nobody ever does one without the other in the same go. |
| A task with two people in « who does it » | A handoff. Exception: a meeting, which is one task held by several people. |
| A task that contains a wait or a validation | Two tasks around the wait, and the wait written between them. |
| A task that takes more than half a day | A process, or a task whose intermediate result was not named. |
| A task nobody can say is finished (« suivre », « gérer », « s'assurer que ») | A role, or the monitoring of a process: ask what is done when something arrives. |
| A process whose steps « depend on the case » | A routing: a role, and one process per branch that has a fixed path. |
| A process of more than 12 steps | Several processes; the exit proof of one is the trigger of the next. |
| A process whose last tasks come weeks after the others, with other people | Two processes: people already call the first one finished. The exit proof of the first is the trigger of the second. |

### Too fine: merge


| Sign | What to do |
|---|---|
| A task of less than 5 minutes whose result nobody checks | Merge it into the task it prepares or completes. |
| Several tasks in a row by the same person, with no wait, whose intermediate results nobody uses | One task; the list becomes its method. |
| A task named after a click or a screen (« ouvrir le dossier », « cliquer sur Valider ») | The inside of a task: name the result instead. |
| A process whose every step is done by the same person in less than 15 minutes in total | One task. |
| A step that only says a tool did something | The inside of the automated task that precedes it. |

## 4. Phases

A process of 8 to 12 tasks stays one process when it has one trigger and one exit proof, and
its tasks are grouped in phases: 3 to 5 groups of tasks, in order, each ending on a result that
has a name (« Préparation : salle réservée, formateur confirmé, convocations envoyées »). A phase
is a way to read the process, not a level of the model: the tasks keep their order and their
owners.

Phases are what a follow-up page shows as its steps when the process is long: the reader sees
five phases and opens one to see its tasks. So cut them by time, not by subject:

- a phase is finished before the next one starts. A task that can stay open while the next
  phase runs belongs to that next phase (the declaration to file before the first day goes with
  the preparation of the arrival, not with the contract it follows on paper);
- tasks that run at the same time, done by different people, are in the same phase, marked
  `parallel: true`;
- a follow-up page names the first unfinished phase as the current step: phases cut by subject
  make it name a phase that is waiting for one late task while the real work is in the next.

## 5. Three tests before showing the cut

1. The last time. Take the last real occurrence (the session of last month, the last hire,
   the last closing) and walk it through the cut. When the person did not tell it step by step,
   use the occurrence in progress, or say that this test was not run. Each thing that happened falls in exactly one
   task. Something that falls nowhere is a missing task or a variant. Something that falls in two
   tasks shows a boundary in the wrong place.
2. The newcomer. Someone who has never done it reads the list. They can tell, for each task,
   what they must have in hand and what they must give back. A task they would have to ask
   « and then what? » about is too large; a task they would do without reading is too fine.
3. The handoff. Each task could be given to another person or to an AI agent tomorrow. If it
   cannot because its result is not defined, the cut is wrong. If it cannot because the method
   lives in one person's head, the cut is right and the method is what is missing: note it.

## 6. One cut, several uses

The same cut serves three uses, which differ by what they add to each task, never by where the
boundaries are.

| Use | What it adds |
|---|---|
| Following a run of the process (a page that shows where it is) | A status, a date and a person per task or per phase. |
| Mapping the work of a team | The automation status of each task today, its tools, its data. |
| Handing a task to an AI (a skill, an agent) | The input as it arrives, the deliverable and its template, the written method. |

A cut made « for the dashboard » with coarser tasks, and another « for the automation » with finer
ones, describe two different processes: the two will drift apart. Keep one, and group it in
phases where a reader needs fewer lines.
