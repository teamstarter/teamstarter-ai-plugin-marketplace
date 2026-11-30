# The page: what it shows, and the rules it follows

The page is built by `scripts/build_dashboard.py` from the run file. Nothing on it is typed by
hand. This file says what a reader finds on it, and the rules the run file must follow for the
page to be true. Each rule comes from a failure seen on pages that follow a process.

## 1. What a reader finds

From top to bottom:

1. The header. The title of the run and its global percentage. The pitch. Then the block
   « current step »: its name, its status, who does it, its due date, what is expected, the
   first points still open, and the other steps in progress when there are some. A reader who stops here knows where the run is and what is expected
   now. Then the strip: one segment per step, in order, colored by its state, each a link to its
   step. Folded under it: why the run exists, its goal, the observations.
2. The objects, folded: the main things the run creates, changes or reads.
3. One section per step, in the order of the process. Folded, except the current one. The
   head shows the number, the name, the status and the percentage. Inside: the line of the step
   (date or due date, who, what produces it, its output), what blocks it or why it was skipped,
   its validation, then its items. An item to do is a block with a dashed border that says what
   fills it.
4. The questions: the open ones first, with who answers and the step each blocks; the closed
   ones folded, with their answer.
5. The log: what happened to the run, the most recent first.
6. The rail, on the left on a wide screen: « Prompt me », the steps with a check on those at
   100 %, the count of open questions, then the facts of the run (process, owner, dates) and its
   links.

« Prompt me » lists every point still open in the steps reached (every step that has started,
and the current one): an item to do, to validate
or with a missing information, a blocked step, a validation expected, an open question. Each
has an answer field. « Copy the text » gives a questionnaire to send by message or e-mail to the
people who know. Their answers, pasted back into a conversation, update the run file. The
answers typed in the page stay in the reader's browser: they are a draft, the copied text is
what leaves.

## 2. The rules

### R1. The page is a projection of the run file

One source: the file. A status changed on the
page and not in the file is lost at the next build; that is why the page has no field that
changes a status.

### R2. One section per step, in the order of the process, from the first day

A page created at
step 1 already shows every step. A step is never removed, merged or moved during a run: it is
`skipped`, with its reason. A reader must see what is still to come, and what was left out on
purpose.

### R3. Filled step by step, never all at once

A step that is not reached holds what is known
about it and nothing else: who will do it, what it must produce, what fills each item. Never
write a step from what you expect it to contain.

### R4. A block to do says what fills it

« À faire » alone tells the reader nothing. `fills`
names who does it, with what, and the result expected: « Sarah Petit, à partir des feuilles
d'émargement signées et du bon de commande : facture envoyée au client ».

### R5. « Done » carries its proof

A done item says what was done and when, or links the proof,
and names where the fact was read (`source`). A tick without a proof is what makes a follow-up
page lie after three weeks.

### R6. « Done » only at 100 %

A step whose status is `done` and whose items are not all done
shows « to complete ». The reader takes the tag for the state of the step, not for the calendar.

### R7. What is not known is written as missing

An unknown date, an owner nobody named, a
result nobody saw: the item is `missing` and says which information is missing, or a question is
opened. Never a plausible value.

### R8. A question is open or closed, with a name

An open question names who answers and the
step it blocks. It is closed in the file with its answer and its date. A question answered in a
conversation and still open on the page is a defect of the update.

### R9. The header holds what the reader needs to act

It says where the run is, what is expected now, by whom and by when. It holds no count of
sections and no summary of the page.

### R10. The texts say things literally

No em dash, no middle dot between facts, no bold label
followed by a colon, no emoji as an icon. A fact, then its source in parentheses or after
« Source : ». The script counts the first two.

## 3. Before publishing

- The script printed no error. Each warning was read: corrected, or kept and said to the person.
- The current step is the one the person would name. When it is not (the header names a step
  that waits for one late item while the work is in the next), the steps are cut by subject
  instead of by time: move the item to the step it is done in, or go back to the breakdown.
- A date, a name or a result that no fact gave is not in the file: it is `missing`, or a
  question.
- Every item `todo` of the steps reached has a `fills` someone could act on.
- Every `done` has a proof a stranger to the run could find.
- No open question was answered in the conversation and left open in the file.
- `meta.updated` is today's date.

## 4. Sizes

A page reads well with 3 to 12 steps. A process of more than 12 tasks is shown by phases: one
step per phase, one item per task. A step with more than 8 items is a phase that hides two.
A run of one step is a task: it needs no page.
