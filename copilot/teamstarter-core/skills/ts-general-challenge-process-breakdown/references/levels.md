# The levels: task, process, role

Work is described at three levels. Each one is recognized by a question, and the questions are
asked in this order: the first one answered « yes » gives the level.

| # | Question | If yes | Definition |
|---|---|---|---|
| 1 | Is it finished in one go, by one person, one agent or one tool, with an end one can tell? | **Task** | One action, one result. |
| 2 | Are there several tasks, always the same ones, in the same order, started by the same trigger, up to a proof that it is over? | **Process** | At least two tasks, a trigger, a fixed order, an exit proof. |
| 3 | Do different cases arrive, and does someone choose what to do with each? | **Role** | Receives cases and routes them: launch a process, do a task alone, hand over to someone. |

A role is not a person and not a job title: one person holds several roles, and a role can be
held by an agent. A process is not a project: it comes back, with the same steps. A task is not
a click: its result can be checked by someone else.

## 1. How to answer each question

### Question 1, « finished? »

Ask for the result, not for the activity. « Envoyer le devis »
is finished when the quote is sent. « Suivre les devis » is never finished: it is not a task.
Then ask whether it is done in one go. Three things break « one go »:

- someone else must act in the middle (a validation, an answer, a signature);
- a wait of hours or days separates two parts of the work;
- two results come out, used by two different people.

One of them, and the context holds at least two tasks.

### Question 2, « same order? »

Ask about the last three times. If the same things happened in
the same order, it is a process, even when one step is sometimes skipped (a variant, section 3).
If the next step depended on what the case was, it is not a process: it is the choice a role
makes.

« Same order » is about the path, not about the calendar. Tasks that different people do at the
same time, none waiting for another (the computer is ordered while the contract is being
signed), are a fixed path: what changes from one time to the next is which one ends first, not
what is done. Write them in one phase marked `parallel: true`.

### Question 3, « a choice? »

Ask what arrives (requests, events, dates), from whom, and what
is done with each kind. Two kinds of cases or more, handled differently: a role. One kind of
case only, always handled the same way: a process, which belongs to someone else's role.

## 2. What is none of the three

| What was given | How to tell | What it becomes |
|---|---|---|
| A job title or a position (« Office manager », « Responsable ADV ») | It names a person's post, not what is done | Several roles: list what arrives to that person, group by the logic of choice, then treat each role. Level `position`. |
| A team or a department (« le service client ») | It names people | The roles its members hold. Level `position`. |
| An objective (« réduire les impayés », « mieux accueillir les nouveaux ») | It names a result wished for, with no action | Not work yet. Ask what is done today to reach it: the answer is a task, a process or a role. Level `other`. |
| A tool (« notre CRM », « le tableau de suivi ») | It names where work is done | Ask which work is done in it. Level `other`. |
| A rule (« tout devis de plus de 10 000 euros est validé par la direction ») | It says when or who, not what is done | A gate of a process, or a case of a routing. Level `other`. |
| A one-off project (« déménager les bureaux en mars ») | It will happen once | A run with no model. Cut it like a process to follow it (trigger, steps, exit proof), and mark it `recurrence: one-off`. It becomes a process the day it comes back. |

## 3. The traps

Each trap is a context that looks like one level and is another.

### A « task » that hides a process

« Faire la paie » is said in three words and takes four days:
collect the variable items, enter them, have the payslips checked, pay, declare. Signs: several
results, a wait, a second person, a duration over half a day, a name that joins two actions
(« préparer et envoyer »). It is a process; its tasks are the parts between two handoffs.

### A « process » of one step

« Process de relance : envoyer le mail de relance ». One action,
one result: a task. Writing it as a process adds a trigger and an exit proof that say the same
thing as the task.

### A « process » whose path depends on the case

« Traiter une demande client : si c'est une
panne on fait ceci, si c'est une facture on fait cela, sinon on transmet. » The order is not
fixed: it is a routing. It belongs to a role (« Répondre aux clients »), and each branch that has
a fixed path is a process of that role.

### A « role » with one kind of entry

« Gérer les notes de frais » receives expense reports and
does the same thing with each. It is a process (« Rembourser une note de frais ») of the role
that holds it (« Tenir l'administration courante »). Keep it as a role only when the person
confirms that other kinds of cases arrive.

### A variant taken for a step, or for a second process

« Pour un client public, on ajoute le bon
de commande. » The path stays the same with one more step for some cases: a variant of the
process (`variants`), not a second process. When the case changes most of the steps or their
order, they are two processes, and choosing between them is a case of the role's routing.

### A step whose content depends on the case

« Préparer le planning de la première semaine, ça dépend du poste. » The step is always there,
and what it produces changes with the case. It is one task: the case is one of its inputs,
written in `input`. It is not a routing (the path does not change) and not a variant (no step is
added or skipped).

### A process that ends months later

« Accueillir un nouveau salarié », whose last line is the review at the end of the trial period.
The first lines take three weeks and end on the first day; the last one comes months later,
with other people, and has its own proof of completion. They are two processes: the exit proof
of the first (the person has started, with everything ready) is the trigger of the second.
Signs: a wait of weeks before the last tasks, another owner, a result people already call
finished before the end.

### The inside of a tool

What a tool, a script or an AI skill does on its way to its result is
not a task of the person: « le CRM envoie le rappel », then « le rappel arrive » are one
automated task (« Envoyer le rappel »). The same holds for the clicks of a person: « ouvrir le
dossier », « cliquer sur Exporter » are the inside of « Exporter les écritures du mois ».

### The launch

When someone starts the process by a short action of its own (opening a tool to
launch a sequence, creating the folder), that launch is the first task. When the start is the
first real piece of work (the person begins to write the proposal), there is no launch task.

### A recurring meeting

The meeting is one task (it is held, with a result: decisions). What
surrounds it is not: preparing the agenda, holding it, sending the minutes, following the
actions. Most recurring meetings are a process of three or four tasks.

### A verb of responsibility

« Gérer », « suivre », « assurer », « piloter », « s'occuper de »
name a responsibility, not an action: they point to a role (or to nothing done). Ask « what do
you do, concretely, the day something arrives? ». A verb of action with an object you can check
(« envoyer le devis », « rapprocher les paiements ») points to a task.

### A task that waits

« Obtenir la signature du client » is not something the person does: the
client signs. The person's tasks are « Envoyer le contrat pour signature » and, later,
« Relancer le client ». The wait between them is a boundary, written `wait_after`.

### A checklist

A list of ten things to verify before sending is one task (« Vérifier le
dossier avant envoi ») whose method is the checklist. It becomes several tasks only when
different people verify, or when a verification produces a result used elsewhere.

## 4. Examples

| Context given | Level | Why |
|---|---|---|
| « Envoyer la convocation aux participants » | task | One action, finished when the e-mail is sent. |
| « Rédiger le compte rendu du comité » | task | One result, one person, one go. |
| « Valider un devis de plus de 10 000 euros » | task | One decision, finished when it is given. A human judgment, still a task. |
| « Organiser une session de formation » | process | Same trigger (a session is confirmed), same steps in the same order, an exit proof (session held, evaluations collected, invoice sent). |
| « Clôturer le mois » | process | A date triggers it; the same tasks follow each month. |
| « Recruter un commercial » | process | An opening triggers it; sourcing, interviews, offer, in that order. A one-off when the company recruits once every three years. |
| « Faire la paie » | process | Said as a task; four days, three people, two waits. |
| « Traiter les demandes du support » | role | Cases differ (a bug, a question, a refund) and each is routed. |
| « Accompagner les clients après la signature » | role | Receives onboardings, questions, renewals, complaints; chooses what to launch. |
| « Gérer les notes de frais » | process | Named like a role; one kind of entry, always the same path. |
| « Responsable administratif et financier » | position | A post: invoicing, payroll, budget, legal are separate roles. |
| « Réduire le délai de paiement des clients » | other (objective) | A result wished for. The work is « Relancer les factures échues » (a process) and « Facturer à la livraison » (a task). |
| « Le tableau de suivi des projets » | other (tool) | A place. The work is « Mettre à jour l'avancement d'un projet » (a task). |
