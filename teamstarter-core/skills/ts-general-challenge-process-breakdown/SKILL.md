---
name: ts-general-challenge-process-breakdown
description: "Say whether a piece of work someone describes is a task, a process or a role, with the evidence, then, when it is not a task, question the person about it and cut it into roles, processes and tasks at a scale people can follow, delegate or hand over to an AI. Also challenges a breakdown that already exists (a procedure, a checklist, a job description, a process map): what is cut too large, too fine or at the wrong level, and the corrected cut. Checks the result with a script and gives a process-breakdown/v1 file. Use when someone describes a process, a procedure, a mission, a job or a recurring activity and wants to structure, delegate, follow or automate it, or before building a process dashboard, a skill or a process map. Triggers: 'cut this process into tasks', 'is this a task or a process', « découpe ce processus en tâches », « est-ce une tâche, un processus ou un rôle ? », « challenge mon découpage »."
metadata:
  version: "1.0 (2026-11-30)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-challenge-process-breakdown; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Challenge a process breakdown

Speak and write to the person in their language; this file is in English. The names, the
results and the questions of the breakdown are written in their language too; the keys and the
closed values stay as in the format (`references/format.md`).

Most work that is hard to follow, to delegate or to automate was described at the wrong level. A
« task » that hides a process is never finished, because three people and two waits sit inside
it. A « process » whose next step depends on the case cannot be followed, because it is the choice
a person makes each time. A list cut too fine is a transcript of clicks that nobody keeps up to
date. This skill finds the level of what the person describes, then cuts it so that each task can
be given to someone else with what it starts from, the result expected and the rules to follow.

It produces three things, in this order:

1. the verdict: task, process or role (or a position, or none of the three), with the
   evidence taken from what the person gave;
2. the cut, when it is not a task: the roles with their routing, the processes with their
   trigger, their tasks in order and their exit proof, the tasks with who does each and its
   result;
3. the file: a `process-breakdown/v1` file, checked by the script, that the person keeps.

## Skill files

| File | When to read it |
|---|---|
| `references/levels.md` | Before the verdict (step 2): the three questions, what is none of the three, the traps, examples. |
| `references/scale.md` | Before cutting (step 5): where a task starts and ends, the sizes to expect, the signs of a cut too large or too fine, phases, the three tests. |
| `references/format.md` | Before writing the file (step 5): the keys, the closed values, what the script checks. |
| `assets/exemple.breakdown.yaml` | The form of a filled-in file (fictitious organization). Never copy its content. |
| `scripts/check_breakdown.py` | Step 6: `python3 scripts/check_breakdown.py <file> --summary`. |
| `PROMPT.md` | Not for you: the standalone version of this skill, for a person whose AI assistant has no skills. |

## Rules

1. The verdict comes first. Say the level in one sentence, with its evidence, before asking
   anything. The person learns something at once, and corrects you at once if you are wrong.
2. Read before asking. What the document, the conversation or a connected tool already says
   is read, not asked. A question whose answer was readable is a fault.
3. Ask about the last time. « La dernière fois, qu'est-ce qui s'est passé en premier ? » gets
   what was done. « Comment ça se passe ? » gets the procedure as it should be, which is not what
   people follow.
4. A task is not cut finer. When the verdict is « task », the work is to check that it is a
   well-formed one (step 3), then to stop.
5. Nothing is invented. A step nobody described, a duration nobody gave, a person nobody
   named is not written as a fact: it is an open question, with the assumption you keep.
6. Three rounds of questions at most, three or four questions per round. Beyond that the
   person drops out; what is left goes to the open questions.
7. The person's words. A task keeps the name the person uses, put as a verb and its object.
   The model's vocabulary (routing, exit proof) is for the file; say « ce qui arrive et ce que tu
   en fais », « comment tu sais que c'est fini ».
8. Every question that waits for an answer goes through the question tool when you have one
   (`AskUserQuestion`, `ask_user_input`). The question names what it is about and carries its
   short version; it never says « above ». Without such a tool, the question is the last line of
   the message, alone and in bold.

## Step 1: Read what was given

The context is whatever the person brings: a sentence (« je gère les sessions »), a procedure, a
checklist, a job description, a list of to-dos, a page of a process tool, an existing map, the
transcript of a meeting. Read all of it, and what it links to when you can open it.

Note three things while reading: the words used for the work (they become names), the people and
tools named, and every sign of the level (a wait, a validation, a « ça dépend », a « chaque
mois », a « quand un client demande »).

When the person gives nothing but a name, do not ask them to describe everything: go to step 2
with what the name tells, and say what you could not tell.

## Step 2: Give the verdict

Read `references/levels.md`. Ask yourself its three questions in order; the first one answered
yes gives the level:

1. Is it finished in one go, by one person, one agent or one tool, with an end one can tell?
   → a **task**. Both halves: a process has an end too, and is not done in one go.
2. Several tasks, always the same ones in the same order, started by the same trigger, up to a
   proof that it is over? → a **process**.
3. Do different cases arrive, and does someone choose what to do with each? → a **role**.

A job title or a team is a **position**: several roles. An objective, a tool or a rule is none of
the three: say what it is and ask what work it points to (`references/levels.md`, section 2).

Say the verdict in one or two sentences, with the evidence quoted from the context:

> « Faire la paie » est un processus, pas une tâche : elle prend quatre jours, passe par trois
> personnes et attend deux validations. Ses tâches sont ce qui se fait entre deux passages de
> main.

When the context called it something else (a « task » in a to-do tool, a « process » in a
procedure), say so: it is `first_read`, and often the most useful thing the person hears.

Answer the three questions in the file even when the first yes gave the level: the two others
are what the person checks the verdict against.

When the evidence is missing for the question that decides, say what you lean towards and ask
that question only, with the question tool, before going further: « La dernière fois, est-ce que
ça s'est fait d'une traite, ou est-ce que tu as attendu quelqu'un au milieu ? ». Check the traps
of `references/levels.md`, section 3, before you conclude: most wrong verdicts are one of them.

## Step 3: When it is a task

Check that it is well formed, from what you read, and ask only for what is missing:

- its name is a verb and its object (« Envoyer la convocation aux participants ») ;
- it has a result someone else can check (« convocation reçue par chaque inscrit ») ;
- one person, one agent or one tool does it, in one go;
- what it starts from is known.

Write the file with this single task, tell the person it does not need to be cut, and say what
would be the next useful thing: who could do it instead of them, or what an AI would need to do
it (its input as it arrives, its deliverable and its template, its written method). Then go to
step 6.

## Step 4: When it is not a task: question the person

Ask what the sources do not say, in this order, and skip what you already know.

### For a process

Take the last real occurrence and walk it:

1. When was the last time, and for whom or what? What started it?
2. What was done first? By whom? With what in hand? What existed at the end of that? And then?
   Repeat until the end. Do not propose steps: let the person tell them, then check the order.
3. Where did someone wait (an answer, a signature, a delivery, a date)? Who could have said no?
   Which parts were done at the same time, by different people?
4. How did they know it was over? Who received what?
5. Was the time before different? What changes with the kind of client, the amount, the season?
6. How often does it start, and how long does each part take, waits apart?

### For a role

Start from what arrives:

1. What came in last week (requests, events, dates), from whom, how often?
2. What was done with each kind? Which kinds always follow the same path?
3. Who takes the cases that fit nowhere?

Then cut **one** process of the role fully, the one the person cares about most, with the
questions above. The other processes are named in the routing with their trigger, and left to be
cut in another conversation (`references/format.md`, section 3): a role cut in full in one
sitting is cut badly.

### For a position

Ask for the kinds of things that arrive to the person or the team, group them
by the logic of choice into roles (`references/scale.md`, section 2: one to eight roles), then
treat the role the person picks.

« Je ne sais pas » is an answer: it is not asked again, and it becomes an open question with your
assumption. When the person already gave a list (a checklist, a procedure), the same questions
are asked with the list as the support: « la dernière fois, la ligne 5 a pris combien de
temps, et qui l'a faite ? ».

## Step 5: Cut

Read `references/scale.md`, then write the file (`references/format.md`).

- A boundary between two tasks is one of four events: a result someone can check or use on
  its own, the work passing to another person or tool, a wait that is not in the person's hands,
  a decision that can stop or redirect the work. A change of screen, a field filled, an item of a
  checklist, what a tool does on its way to its result are not boundaries.
- Sizes to expect: a task takes from 5 minutes to half a day of work in one go; a process
  has 3 to 7 tasks, two at least; a role receives two kinds of cases at least. A meeting or a
  session held with other people is one task whatever its length (`live: true`).
- Beyond 7 tasks, group them in 3 to 5 phases, each ending on a result that has a name.
  Cut the phases by time, not by subject: a phase is finished before the next one starts, and
  tasks done at the same time by different people are in one phase, marked `parallel: true`.
  The phase names are yours: say so, they are validated at step 7.
- Beyond 12 tasks, or when the last tasks come weeks after the others with other people, look
  for two processes: the exit proof of the first is the trigger of the second.
- A task that merges several lines of the person's list takes the name of the last action
  whose result someone can check, in their words: « ouvrir le modèle », « remplir le contrat »
  and « cliquer sur Envoyer pour signature » are « Envoyer le contrat pour signature ».
- A result is written as a state someone can check: « facture envoyée au client et
  enregistrée », not « facturation ».
- A wait is written after the task that starts it (`wait_after`), never as a task: nobody
  « does » the client's signature. A wait to a date, or whose length nobody knows, is written
  the same way and says so.
- A case that adds or skips one step is a variant of the process. A case that changes most
  of the steps is another process, and choosing between the two is a line of the role's routing.
  A case that changes what one task produces, the step staying (« ça dépend du poste »), is an
  input of that task.
- A validation by someone who does not do the task is a gate after it. A validation that is a
  piece of work of its own (a meeting where someone decides) is a task, with no gate on it.
- A result nobody gave is the task's name turned into a state (« point de fin de semaine
  tenu »), with an open question: it is the weakest part of the cut, say so.
- The launch is a task only when it is a short action of its own (opening the tool that
  starts a sequence). When the start is the first real piece of work, there is no launch task.
- What nobody could tell goes to `open_questions`, with the assumption kept.

One cut serves every use: following a run, mapping a team, handing a task to an AI. Do not make
a coarser one « for the dashboard » and a finer one « for the automation »; group in phases where a
reader needs fewer lines (`references/scale.md`, section 6).

## Step 6: Challenge the cut

```bash
python3 scripts/check_breakdown.py <file>.breakdown.yaml --summary
```

Correct every `ERROR`: the model refuses a process of one step, a process without a trigger or
an exit proof, a task without a result, a path that depends on the case written as a process.
Read every `WARN`: it is a size to look at again (a task over half a day, a name that joins two
actions, eight steps without phases). Correct it, or keep it and tell the person why.

Then run the three tests of `references/scale.md`, section 5, on your own before showing
anything:

1. The last time: each thing that happened in the last occurrence falls in exactly one task.
   When the person did not tell it step by step, walk the occurrence in progress, or say that
   this test was not run.
2. The newcomer: someone who never did it can tell, for each task, what they must have in
   hand and what they must give back.
3. The handoff: each task could be given tomorrow to another person or to an AI agent. When
   it could not because the method lives in one person's head, the cut is right and the method
   is what is missing: say so.

## Step 7: Show, correct, give the file

Show the summary the script printed, in full: the verdict and its three answers, the routing,
each process with its phases and its tasks, the open questions. Add the warnings you kept, and
why. In an interface that folds the text written
between two tool calls, show it with the tool that sends a message shown in full, before the
question.

Then ask, with the question tool, whether it matches what they do. The question carries the
short version (« 1 rôle, 1 processus de 8 tâches en 3 phases, 2 tâches hors processus »), and its
answers are « Oui, c'est ça », « Presque, je corrige » and « Non, ce n'est pas ça ». Apply the
corrections, run the script again, show what changed.

After their approval, give the file, named `<date>-<slug>.breakdown.yaml` with today's date: as
a file of the conversation, or in the folder they name. Nothing is sent anywhere else. End with
the open questions that remain, as information, not as a question. When nobody answers (an
agent working alone, a person who left), give the file with one more open question, « découpage
non validé par <the person> », and say it was not validated.

## Challenging a breakdown that already exists

The context is already cut: a procedure in ten steps, a checklist, a process map, the steps of a
workflow tool. Give the verdict for the whole first (steps 1 and 2), ask the questions of step 4
with the list as their support, then read each line of the breakdown as it was given and write
one entry of `findings` per defect. Steps 5 to 7 follow as for any context.

| `kind` | The line as it was given |
|---|---|
| `wrong-level` | Called a task and is a process, called a process and is a routing, called a role and is a process. |
| `too-large` | Several results, a wait, a second person or more than half a day in one line. |
| `too-fine` | A click, a screen, a step of less than five minutes whose result nobody checks. |
| `wait` | A wait or an event written as a step: nobody of the team does it. It becomes the `wait_after` of the task before it. |
| `trigger` | What starts the process, written as its first step. It becomes `trigger`. |
| `variant` | A case written as a step (« si c'est un alternant : … »). It becomes a line of `variants`. |
| `routing` | Steps whose order or presence depends on the case, beyond one step added or skipped. |
| `no-trigger`, `no-exit` | The process does not say what starts it, or how one knows it is over. |
| `no-result`, `no-owner` | A task does not say what it produces, or who does it. |
| `other` | Anything else. |

Show the findings first, each with its correction, in the order of the table (the most serious
first); then the corrected cut. The person's document is never rewritten here: the file holds the corrected cut, and they
decide what to do with their procedure.

## What comes next

Propose one of these when it fits what the person wanted, and only when the skill is installed:

- Follow a run of the process (where it is, who does what, what is missing):
  `ts-general-generate-process-dashboard` starts from this file; its steps are the phases, or
  the tasks when there are no phases.
- Add it to the organization's map of roles, processes and tasks:
  `ts-general-check-process-cartography`, to which the person brings this file as a document to
  convert.
- Hand a task to an AI: a task of the file with its input, its result and its method is the
  brief of a skill.

## What the skill does not do

- It does not do the work, and does not judge how well people do it: it describes what is done.
- It does not rate the automation of each task for the organization's referential: that is the
  mapping skill. `status` is optional here, and only says how a task is done today.
- It does not cut a task finer, and does not cut every process of a role in one sitting.
- It writes no step, no duration and no name the person or a source did not give.
