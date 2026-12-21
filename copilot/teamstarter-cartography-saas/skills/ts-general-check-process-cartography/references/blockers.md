# Blockers

That a task exists is half of what the referential needs; the other half is what keeps it from
moving towards its `target`, since when, and whether it is solved. A **blocker** is one work
problem ("the recruiting software gives no API access", "the sorting criteria are not written"),
with the tasks it holds back and the state of its resolution. The map writes its blockers in the
`blockers` list (`references/format-rpt-v1.md` §11), one entry per problem; the organization
keeps them in a register, which the merge feeds from the maps.

**What to look for.** For each task, the M and S tasks and those with a `target` first: what
keeps it from going one step further (M to S, S to A)? A connector or an access that is missing,
a method that is not written, a decision awaited, a tool to build, data missing or of poor
quality, a licence, a security rule, a budget, the organization (nobody in charge, a team busy
elsewhere), a provider who does not deliver. A J task can be blocked too (the decision cannot be
taken without data).

**Where to find it.** Ask the person (step 4). In full mode, also look for signals in the
sources they authorized (step 1, question 4), with the same reading as step 2 (the last three
months, wide and shallow):

| Source | Signals | What you keep |
|---|---|---|
| Messaging (Slack, Teams) | « je n'ai pas accès », « bloqué », « en attente de », « ça ne marche pas », « toujours pas »; "no access", "blocked", "waiting for", "doesn't work", "still not" | the problem, the channel and the date |
| E-mails | access requests, follow-ups left without an answer, refusals | the problem and the date |
| Tickets (Jira, Linear…) | a ticket in a blocked status, an "is blocked by" link, « en attente » | the problem and the key of the ticket |
| Meeting notes and transcripts | « on n'a pas pu », « il faut une décision de »; "we could not", "we need a decision from" | the problem and the date of the meeting |

Example: on Slack, "Je n'ai pas accès aux données pour faire mes slides" gives a blocker of type
`access` on the task that produces the slides.

**What you keep.** The section "Privacy and personal data" applies in full. Keep the work
problem only, in a sentence of yours: never the content of the message, never the name of a
colleague, a client or a provider, no personal data. A problem you know only through a
confidential case (an HR case, the company's finances) stays out of the map. `evidence` says
where and when the problem was seen, in 300 characters at most: « Slack #csm, 2026-10-08 »,
« ticket DP-6301 », « e-mail, 2026-09-30 », « réunion d'équipe du 2026-10-02 »; no quote, no
name, no link to a private message.

**Confirm before writing.** A blocker you found in a source is inferred: `basis: inferred`, with
its `source` (`slack`, `email`, `ticket`, `meeting`) and its `evidence`. It goes into the map only
after the person confirms it, with the question tool (section "Asking a question"): your message
shows a table of the inferred blockers (the problem, the tasks, the type, where and when you saw
it), and the tool asks, for each one, "Still a problem", "Resolved" or "Not a blocker"; beyond
four, a single question where the person writes their corrections. A rejected blocker leaves the
map. A confirmed blocker keeps `basis: inferred`, `source` and `evidence`: the merge reads there
that it was found in a source. A blocker the person raises themselves is `basis: declared`,
`source: map`.

**How to write it.**

- One problem, one entry: the same problem on several tasks ("the accounting software is not
  connected") is one blocker that lists all of them in `tasks`; two problems on one task are two
  blockers. `tasks` cites tasks of the map only.
- `state`: `open` (nothing moves), `in_progress` (someone works on it: an access requested, a
  method being written), `resolved` (lifted), `dropped` (given up: the task changed, the target
  was abandoned). Ask since when: `opened` is the date it was first seen (the date of the
  message, of the ticket or, failing that, of the interview); `resolved` is the date it was
  lifted or dropped, written only for these two states, with `resolution`: what lifted it
  ("connector enabled", "criteria written") or why it was dropped.
- `type`: `connector` (the AI does not reach the data), `method` (the method is not written),
  `tool` (a skill, an agent or a script to build), `decision` (someone must decide or validate),
  `data` (data missing or of poor quality), `licence`, `access` (a person or the AI lacks a
  right), `security` (a security or compliance rule), `budget`, `organization` (nobody in charge,
  priorities), `provider` (a vendor or a provider), `other`.
- `owner`: the id of the role of the map that can lift it, when there is one; a person or a team
  outside the map goes into `notes`, as a role ("the IT administrator").
- A blocker about what the AI cannot do in a tool (`type: connector` or `access`) names the tool
  and the missing operations: `tool: saas:hubspot`, `crud: U` for « the AI reads HubSpot but
  cannot update the deals », `crud: R` for « the AI does not reach HubSpot ». Reading and
  writing are two blockers, even on the same tool: they are not lifted by the same person.
- Ids are local to the map: `BLK-1`, `BLK-2`…; the merge renumbers them in the register.
- Write blockers in the list, never as a `blocker` text on the task. A starting map that still
  has `blocker` and `blocker_type` on its tasks remains readable: in the update, move each text
  to the list.
- A resolved blocker stays in the map, with its date and its resolution: it says why a task
  moved (a status that went from M to A).
