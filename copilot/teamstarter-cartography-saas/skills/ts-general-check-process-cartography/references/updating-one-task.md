# Updating one task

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
