#!/usr/bin/env python3
"""Write a map that carries only some tasks of a map already sent: the update of a task.

    python3 partial_rpt.py <starting map>.rpt.yaml --tasks CSM-T2.3 [CSM-T2.4 …] \\
        --out <code>-<first name>-<YYYY-MM-DD>.rpt.yaml [--source <a map sent since> …]

The Cartography of the platform leaves unchanged what a deposited map does not carry: a map that
carries one task updates that task, and nothing else (study §6, G09). The platform checks a map on
its own, as build_rpt.py does: a process step, a routing case or a blocker that names a task the
map does not hold refuses it. So this script keeps, from the starting map:

- the tasks given, as they are, for you to change afterwards;
- their roles, with the routing cases that go to a task or a process kept;
- the processes with at least one step among the tasks kept, reduced to those steps, and their
  `next` reduced to the processes kept;
- the blockers that cite a task kept, reduced to those tasks;
- the entries of `tools`, `data_sources`, `agents` and `people` that a kept element names (an
  agent's `tasks` reduced to the tasks kept).

`meta.updated` becomes today's date (`--date`), and `meta.sources` starts with the starting map,
then the maps given with `--source` (those deposited since the starting map: the platform finds
the elements of each map cited, server/services/cartography/match/trace.ts), then the sources the
starting map already had. A new task is added to the written file by hand, with the next number of
its process. Check the file with validate_rpt.py, without `--since` (the tasks left out are not
removed). « Cartographie dans Teamstarter », story 6.3 (TEA-3526).
"""
import argparse
import copy
import datetime
import os
import sys

import yaml

REGISTERS = ("tools", "data_sources", "agents", "people")


def cited(value, ids):
    """The ids of `ids` that a value names (a field or a list item equal to the id), at any
    depth. A text that only mentions an id (`notes`, `sources`) does not cite it."""
    found = set()
    if isinstance(value, str):
        found |= {value} & ids
    elif isinstance(value, dict):
        for item in value.values():
            found |= cited(item, ids)
    elif isinstance(value, list):
        for item in value:
            found |= cited(item, ids)
    return found


def reduce_processes(processes, task_ids):
    kept = []
    for process in processes or []:
        steps = [step for step in process.get("steps") or [] if step in task_ids]
        if steps:
            kept.append({**process, "steps": steps})
    keys = {process["id"] for process in kept}
    for process in kept:
        if "next" in process:
            process["next"] = [key for key in process["next"] or [] if key in keys]
            if not process["next"]:
                process.pop("next")
    return kept


def reduce_blockers(blockers, task_ids):
    kept = []
    for blocker in blockers or []:
        tasks = [task for task in blocker.get("tasks") or [] if task in task_ids]
        if tasks:
            kept.append({**blocker, "tasks": tasks})
    return kept


def partial(card, task_ids, date, starting_name=None, sources=()):
    """The map that carries `task_ids` of `card` and what they need to be checked alone."""
    card = copy.deepcopy(card)
    by_id = {task["id"]: task for task in card.get("tasks") or []}
    missing = [key for key in task_ids if key not in by_id]
    if missing:
        raise ValueError(f"not in the starting map: {', '.join(missing)}")
    tasks = [by_id[key] for key in task_ids]
    processes = reduce_processes(card.get("processes"), set(task_ids))
    kept = set(task_ids) | {process["id"] for process in processes}
    role_ids = {task.get("role") for task in tasks}
    roles = []
    for role in card.get("roles") or []:
        if role["id"] in role_ids:
            role["routing"] = [route for route in role.get("routing") or []
                               if route.get("to") in kept]
            if not role["routing"]:
                role.pop("routing")
            roles.append(role)
    result = {key: value for key, value in card.items()
              if key not in ("roles", "processes", "tasks", "blockers") + REGISTERS}
    result["roles"], result["processes"], result["tasks"] = roles, processes, tasks
    blockers = reduce_blockers(card.get("blockers"), set(task_ids))
    if blockers:
        result["blockers"] = blockers
    core = [roles, processes, tasks, blockers]
    # Twice: a data source kept can cite a tool that no task cites.
    for _ in range(2):
        for section in REGISTERS:
            entries = card.get(section) or []
            ids = {entry.get("id") for entry in entries if entry.get("id")}
            used = cited(core + [result.get(s) for s in REGISTERS], ids)
            chosen = [entry for entry in entries if entry.get("id") in used]
            for entry in chosen:
                # An agent lists the tasks it does: only those of this map, or it is refused.
                if isinstance(entry.get("tasks"), list):
                    entry["tasks"] = [task for task in entry["tasks"] if task in task_ids]
                    if not entry["tasks"]:
                        entry.pop("tasks")
            if chosen:
                result[section] = chosen
    meta = dict(result.get("meta") or {})
    meta["updated"] = date
    names = [starting_name] if starting_name else []
    names += list(sources) + list(meta.get("sources") or [])
    meta["sources"] = list(dict.fromkeys(name for name in names if name))
    result["meta"] = meta
    order = ["format", "meta", "roles", "processes", "tasks", "blockers"] + list(REGISTERS)
    return {key: result[key] for key in sorted(result, key=lambda k: (
        order.index(k) if k in order else len(order), k))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("starting", help="the map already sent (.rpt.yaml)")
    parser.add_argument("--tasks", nargs="+", required=True, help="the ids of the tasks to keep")
    parser.add_argument("--out", required=True, help="the map to write")
    parser.add_argument("--source", action="append", default=[],
                        help="a map deposited since the starting map, to cite in meta.sources")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    args = parser.parse_args(argv)
    with open(args.starting, encoding="utf-8") as f:
        card = yaml.safe_load(f)
    try:
        result = partial(card, args.tasks, args.date, os.path.basename(args.starting),
                         args.source)
    except ValueError as e:
        parser.error(str(e))
    with open(args.out, "w", encoding="utf-8") as f:
        yaml.safe_dump(result, f, allow_unicode=True, sort_keys=False, width=100)
    sys.stdout.write(
        f"{args.out}: {len(result['roles'])} role(s), {len(result['processes'])} process(es), "
        f"{len(result['tasks'])} task(s) ({', '.join(args.tasks)}); "
        f"meta.sources: {', '.join(result['meta']['sources'])}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
