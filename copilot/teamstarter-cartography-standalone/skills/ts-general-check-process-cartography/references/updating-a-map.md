# Updating a map already sent

A person who has already sent a map does not redo the whole interview: you start from that map,
you do not ask again what it already says, and you ask only for what is missing (often the
relevance of the tasks, added to the model after the first maps) and what has changed since its
date.

**Finding the map.** Question 2 of step 1 asks the person whether they have already sent a map.
If so, they give it to you in one of these ways:

| The person… | What you do |
|---|---|
| kept the file sent | They add it to the conversation. |
| has the organization's OS on their computer: the Drive folder synchronized by Google Drive for desktop, or the repository | The maps already merged are in the folder of merged maps. In Cowork or Claude Code, they point you to this folder and you read only their maps there; in claude.ai, they add their maps to the conversation. |
| cannot find the file, and you have the Google Drive connector | With their approval, search for the file by its name: in the folder of merged maps if it was merged, in the intake folder otherwise. |

Their maps are recognized by their name, `<code>-<first name>-<YYYY-MM-DD>.rpt.yaml`
(`csm-alex-2026-09-24.rpt.yaml`), one per hat; for the same code, take the most recent (the
date, then the suffix `-v2`).
Read nothing else in the OS: neither the maps of others nor the
source documents; the blocker register is the one exception (point 4). The role files of the
referential (`OS/Operations/<code>-r<n>-….rpt.yaml`) are not a starting point: they mix the maps
of several people and point to roles of other files.
If the person has never sent a map, or
cannot find theirs, it is a first map: normal course.

**Updating.** These points replace steps 2 and 3. Your first message after the framing shows what
the map contains (point 1) and asks the questions of points 2 to 4 with the question tool: it is
the first round of step 4, which has three at most. Steps 5 to 7 follow, with point 6.
No typical week to tell: it would serve to redo the map. The codes are those of the starting
maps; with several hats, one starting map and one updated map per hat.

1. Check the starting map with `validate_rpt.py` (step 5) and show the person what it contains:
   their roles, the number of tasks by status, the tasks without relevance, the questions left
   open (`gaps`).
2. Ask what has changed since its date (`meta.updated`): a new activity, a task or a process
   stopped, a status that changed (a tool, a skill or an automation put in place), a holder; and
   an activity the person already did but that the map does not show. In full mode, read the
   authorized sources over this period to find these changes, not to redo the map.
3. Complete what is missing: the relevance of each task, including the axes an older map does
   not have (`payback`, added on 2026-09-29, and `describability`, which replaces `simplicity`
   on 2026-09-30: remove `simplicity`, its rating does not carry over); rate what you can
   estimate and ask for the rest (section "The model"); the data sources of each task (`data`,
   added on 2026-09-30: step 3, point 6); `by` of an M or J task; the `gaps` left open; and,
   added on 2026-10-02, the handoffs of each process (`handoffs`), the link to the written
   method when you find it (`method`), the sensitivity of the sources the map declares and the
   origin of the facts (`basis`). The facts the starting map marks `inferred` and that matter (a
   status, a data source) are confirmed with the person, in the same questions; a confirmed fact
   becomes `declared`.
4. Review the blockers still open. Take those of the starting map (its `blockers` list, or the
   `blocker` texts of its tasks for an older map) and those of the organization's register:
   `blockers.yaml`, in the referential's folder (`referential.drive_folder` of the
   configuration; in a repository, `referential.repository_path`), only the entries in state
   `open` or `in_progress` whose `tasks` cite an id of the starting map. The person adds the
   register to the conversation or points you to it; with the Google Drive connector and their
   approval, search it by its name in that folder; if it cannot be found, review the starting
   map alone.
   Ask with the question tool whether each one is still open, in progress, resolved
   (when, and what lifted it) or dropped (when, and why); a table and a single question beyond
   four. Write each in the `blockers` list of the updated map with its new state, keeping its
   text, type, `opened`, `source`, `basis` and `evidence`; for an entry of the register, keep in
   `tasks` only the tasks of this map and write its id in `sources` (`blockers.yaml BLK-12`): the
   merge updates this entry instead of opening a new one. Then look for the blockers that
   appeared since the date of the starting map, as for a first map (section "Blockers").
5. Keep every role, process and task id of the starting map: the merge uses them to find the
   elements already merged. A task whose tool or status alone changes keeps its id, and its
   status changes (M → A); replace it with a new task only if its input or its deliverable
   changes. An element that no longer exists becomes `state: retired` (with `replaced_by` if it
   is replaced); it does not disappear from the file. A new element takes the next number of the
   map (`CSM-T2.5` after `CSM-T2.4`). A role the person no longer holds, a task they no longer do
   but that someone else does: keep the element and write it in `notes` ("no longer holds this
   role since 2026-10", in the person's language).
6. Write the updated map as a new map (step 5, named with today's date). `meta.sources` starts
   with the name of the starting file, keeps the sources of the starting map and adds those of
   the update ("answers of <YYYY-MM-DD>", in the person's language: « réponses du
   <AAAA-MM-JJ> »); `meta.notes` starts with "Update of the map of <YYYY-MM-DD>" (« Mise à jour
   de la carte du <AAAA-MM-JJ> »). Check it by giving the starting map, last on the command
   line:

   ```bash
   python3 <skill folder>/scripts/validate_rpt.py <updated map> [--format] \
     --config rpt-config.yaml --catalogues catalogues --since <starting map>
   ```

   (`--depuis` is accepted in place of `--since`.) The script flags each element of the starting
   map that disappeared (to put back, or to set `retired`) and sums up what changed; reuse this
   summary at step 6.
