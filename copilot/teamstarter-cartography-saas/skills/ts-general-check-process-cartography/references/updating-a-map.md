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
| deposited it in the organization's Cartography, and you have the Teamstarter connector | Read their deposits (section "Updating one task", point 2): the starting map is their most recent map that carries every role of the hat; the maps deposited since then, which carry only some tasks, are cited in `meta.sources` with it (point 6). |

Their maps are recognized by their name, `<code>-<first name>-<YYYY-MM-DD>.rpt.yaml`
(`csm-alex-2026-09-24.rpt.yaml`), one per hat; for the same code, take the most recent (the
date, then the suffix `-v2`).
Read nothing else of the Cartography but the person's deposits and the blockers of their tasks
(point 4): neither the maps of others nor the roles of other people.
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
   with `run-query`, `cartographyBlocker(where: $w) { key text type state openedOn tasks { task
   { key name } } }` with `$w` = `{"state": ["open", "in_progress"]}`, keeping those whose tasks
   include a task of the starting map (the register gives the keys of the Cartography, which can
   differ from the ids of the map: compare the task names when no id matches); without the
   connector, review the starting map alone. The register is cited as `blockers.yaml` in
   `sources` below (`blockers.yaml BLK-12`, with the `key` read): it is the name the platform
   knows it by.

   **Check every key the starting map already cites.** A `blockers.yaml BLK-n` written by an
   earlier map can come from another register (the repository's `blockers.yaml`, an import),
   where the same key names another problem; the platform trusts the key and updates that entry,
   tasks and state included (Vincent's maps, 2026-10-16 to 2026-11-24: the Drive sync was filed
   under a blocker about skill projects). Read the entries of these keys,
   `cartographyBlocker(where: {"key": [...]}) { key text state tasks { task { name } } }`: keep a
   key whose entry states the same problem; otherwise look for the entry that does
   (`{"text": {"iLike": "%<a few words of the text>%"}}`) and cite its key, or cite none. Without
   a key, the platform attaches the blocker to the entry that carries the trace of the same local
   id from an earlier deposit of the same person and team (« carte TECH (Vincent) du …, élément
   BLK-7 » in its sources): when that entry is another problem and none of the register is this
   one, give the blocker the next free `BLK-<n>` of the map and say in its `notes` which id it
   had. Name in the summary the wrong attachments already made: only an admin removes them.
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
     --catalogues catalogues --lang <language> --since <starting map>
   ```

   (`--depuis` is accepted in place of `--since`.) The script flags each element of the starting
   map that disappeared (to put back, or to set `retired`) and sums up what changed; reuse this
   summary at step 6.
