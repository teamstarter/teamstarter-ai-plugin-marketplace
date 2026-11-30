#!/usr/bin/env python3
"""Check a breakdown of work into roles, processes and tasks (process-breakdown/v1).

    python3 scripts/check_breakdown.py <file.breakdown.yaml>
    python3 scripts/check_breakdown.py <file.breakdown.yaml> --summary

The format is in references/format.md, the sizes in references/scale.md. An ERROR is a
breakdown the model refuses (a process of one step, a task without a result, a routing written
as a process); a WARN is a size to look at again, which the person may keep. `--summary` prints
the cut as tables, in the language of `meta.language` (fr or en), to show the person.

Exit code 0 without error, 1 with at least one error, 2 when the file cannot be read.
Messages are in English. Needs PyYAML.
"""
import argparse
import datetime
import re
import sys

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is missing: pip install pyyaml")

FORMAT = "process-breakdown/v1"
LEVELS = ("task", "process", "role", "position", "other")
ANSWERS = ("yes", "no", "unclear")
QUESTIONS = ("finished", "fixed_order", "choice")
# The question that decides each level: the first one answered yes (references/levels.md).
DECIDES = {"task": "finished", "process": "fixed_order", "role": "choice"}
BASIS = ("observed", "declared", "inferred")
STATUSES = ("A", "S", "C", "M", "J")
TRIGGERS = ("event", "schedule", "manual")
RECURRENCES = ("recurring", "one-off")
FINDING_KINDS = ("too-large", "too-fine", "wrong-level", "wait", "trigger", "variant",
                 "no-trigger", "no-exit", "routing", "no-result", "no-owner", "other")
ID = {"role": re.compile(r"^R\d+$"), "process": re.compile(r"^P\d+$"),
      "task": re.compile(r"^T\d+$")}
ANY_ID = re.compile(r"^[RPT]\d+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# The sizes of references/scale.md, section 2.
TASK_MAX_MINUTES = 240
TASK_MIN_MINUTES = 5
PROCESS_STEPS_WITHOUT_PHASES = 7
PROCESS_MAX_STEPS = 12
SMALL_PROCESS_MINUTES = 15
ROLE_MAX_CASES = 12
ROLE_MAX_TASKS = 20
POSITION_MAX_ROLES = 8

# The keys of each mapping. An unknown key is most often a text cut at a comma between { }.
KEYS = {
    "file": {"format", "meta", "verdict", "roles", "processes", "tasks", "open_questions",
             "findings"},
    "meta": {"title", "date", "language", "organization", "author", "sources"},
    "verdict": {"level", "first_read", "why", "answers", "other", "basis"},
    "answer": {"answer", "evidence"},
    "role": {"id", "name", "mission", "holders", "entries", "routing", "fallback", "notes"},
    "entry": {"what", "from", "frequency"},
    "case": {"case", "to"},
    "process": {"id", "name", "role", "recurrence", "trigger", "steps", "phases", "exit",
                "gates", "variants", "next", "fixed_order", "notes"},
    "trigger": {"what", "type", "frequency", "by"},
    "phase": {"name", "steps", "result", "parallel"},
    "gate": {"after", "who", "what"},
    "variant": {"case", "change"},
    "task": {"id", "name", "role", "by", "input", "output", "minutes", "live", "wait_after",
             "deadline", "tools", "status", "notes"},
    "question": {"about", "question", "assumption"},
    "finding": {"about", "kind", "text", "fix"},
}

# A name that joins two actions: it opens on two verbs (« Préparer et envoyer », "Write and
# send"), it says « puis » / "then", or « et » is followed by a French infinitive (« Accueillir
# la personne et lui faire visiter l'atelier »). « Réserver la salle et le formateur » is one
# action on two objects: an article after « et » is not a verb.
TWO_ACTIONS = re.compile(
    r"^\S+\s+(?:et|and|ou|or|&)\s+\S+|\s(?:puis|then)\s"
    r"|\set\s+(?:(?:lui|leur|en|y|se|me|te|nous|vous)\s+|s')?\w+(?:er|ir|re)\b", re.I)


def text(value):
    return value.strip() if isinstance(value, str) else ""


def answer_of(value):
    """YAML 1.1 reads a bare yes or no as a boolean."""
    if value is True:
        return "yes"
    if value is False:
        return "no"
    return text(value).lower()


def doer(task):
    """Who does a task, as one text: `by` is a name, or a list of names."""
    by = task.get("by")
    if isinstance(by, list):
        return ", ".join(text(b) for b in by if text(b))
    return text(by)


def items(data, key):
    value = data.get(key)
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def keys(self, where, mapping, kind):
        """An error per key the format does not have."""
        if not isinstance(mapping, dict):
            return
        for key in mapping:
            if key not in KEYS[kind]:
                self.error(where, f"unknown key `{str(key)[:60]}`: between {{ }}, a text that "
                                  "holds a comma or a colon needs quotes")

    def error(self, where, message):
        self.errors.append(f"{where}: {message}")

    def warn(self, where, message):
        self.warnings.append(f"{where}: {message}")


def check_meta(data, rep):
    if data.get("format") != FORMAT:
        rep.error("format", f"must be `{FORMAT}`")
    rep.keys("file", data, "file")
    meta = data.get("meta")
    if not isinstance(meta, dict):
        return rep.error("meta", "missing")
    rep.keys("meta", meta, "meta")
    if not text(meta.get("title")):
        rep.error("meta.title", "missing: what was examined, in a few words")
    date = meta.get("date")
    if isinstance(date, (datetime.date, datetime.datetime)):
        date = date.isoformat()[:10]
    if not DATE.match(text(date)):
        rep.error("meta.date", "missing or not YYYY-MM-DD")


def check_verdict(data, rep):
    verdict = data.get("verdict")
    if not isinstance(verdict, dict):
        rep.error("verdict", "missing")
        return None
    rep.keys("verdict", verdict, "verdict")
    level = text(verdict.get("level"))
    if level not in LEVELS:
        rep.error("verdict.level", f"must be one of {', '.join(LEVELS)}")
        level = None
    first = verdict.get("first_read")
    if first is not None and text(first) not in LEVELS:
        rep.error("verdict.first_read", f"must be one of {', '.join(LEVELS)}")
    if not text(verdict.get("why")):
        rep.error("verdict.why", "missing: one or two sentences")
    if text(verdict.get("basis")) not in BASIS:
        rep.error("verdict.basis", f"must be one of {', '.join(BASIS)}")
    if level == "other" and not text(verdict.get("other")):
        rep.error("verdict.other", "missing: say what it is (an objective, a tool, a rule) "
                                   "and what work it points to")
    answers = verdict.get("answers") if isinstance(verdict.get("answers"), dict) else {}
    given = {}
    for question in QUESTIONS:
        entry = answers.get(question)
        if not isinstance(entry, dict):
            rep.error(f"verdict.answers.{question}", "missing")
            continue
        rep.keys(f"verdict.answers.{question}", entry, "answer")
        given[question] = answer_of(entry.get("answer"))
        if given[question] not in ANSWERS:
            rep.error(f"verdict.answers.{question}.answer",
                      "must be 'yes', 'no' or 'unclear'")
        elif given[question] != "unclear" and not text(entry.get("evidence")):
            rep.error(f"verdict.answers.{question}.evidence",
                      "missing: the quote, the fact or the date that gives this answer")
    deciding = DECIDES.get(level)
    if deciding and given.get(deciding) == "no":
        rep.error("verdict", f"level `{level}` and the answer to `{deciding}` is no: the first "
                             "question answered yes gives the level")
    if deciding and given.get(deciding) == "unclear":
        rep.warn("verdict", f"the question that decides `{level}` (`{deciding}`) is unclear: "
                            "ask it before cutting")
    if level in ("process", "role") and given.get("finished") == "yes":
        rep.error("verdict", f"level `{level}` and the answer to `finished` is yes: something "
                             "finished in one go is a task")
    if text(verdict.get("basis")) == "inferred" and not items(data, "open_questions"):
        rep.warn("verdict", "basis is inferred and no open question says what to confirm")
    return level


def check_ids(data, rep):
    """Ids well formed and unique; returns the ids of each list."""
    known = {}
    for key, kind in (("roles", "role"), ("processes", "process"), ("tasks", "task")):
        value = data.get(key)
        if value is not None and not isinstance(value, list):
            rep.error(key, "must be a list")
        seen = set()
        for entry in items(data, key):
            ident = text(entry.get("id"))
            if not ID[kind].match(ident):
                rep.error(key, f"id `{ident or '?'}` must look like "
                               f"{kind[0].upper()}1, {kind[0].upper()}2…")
            elif ident in seen:
                rep.error(ident, "id written twice")
            seen.add(ident)
        known[key] = seen
    return known


def check_level(level, data, rep):
    roles, processes, tasks = (items(data, k) for k in ("roles", "processes", "tasks"))
    if level == "task" and (len(tasks) != 1 or processes or roles):
        rep.error("verdict", "level `task` holds exactly one task, no process and no role")
    if level == "process" and not processes:
        rep.error("verdict", "level `process` and no process is written")
    if level == "role" and not roles:
        rep.error("verdict", "level `role` and no role is written")
    if level == "position":
        if len(roles) < 2:
            rep.error("verdict", "level `position` holds at least two roles; one role alone is "
                                 "level `role`")
        if len(roles) > POSITION_MAX_ROLES:
            rep.warn("verdict", f"{len(roles)} roles for one position (more than "
                                f"{POSITION_MAX_ROLES}): some of them are probably processes")


def check_roles(data, known, rep):
    tasks = items(data, "tasks")
    for role in items(data, "roles"):
        ident = text(role.get("id")) or "role"
        rep.keys(ident, role, "role")
        for entry in role.get("entries") or []:
            rep.keys(f"{ident}.entries", entry, "entry")
        if not text(role.get("name")):
            rep.error(ident, "name missing (verb and object)")
        routing = [c for c in role.get("routing") or [] if isinstance(c, dict)]
        if len(routing) < 2:
            rep.error(ident, f"{len(routing)} routing case: a role receives at least two kinds "
                             "of cases; with one kind it is a process of another role")
        for case in routing:
            rep.keys(f"{ident}.routing", case, "case")
            target = text(case.get("to"))
            if not text(case.get("case")) or not target:
                rep.error(ident, "a routing case needs `case` and `to`")
            elif ANY_ID.match(target) and target not in set().union(*known.values()):
                rep.error(ident, f"routing sends « {text(case.get('case'))} » to `{target}`, "
                                 "which is not written")
        if len(routing) > ROLE_MAX_CASES:
            rep.warn(ident, f"{len(routing)} routing cases (more than {ROLE_MAX_CASES}): look "
                            "for two roles with two different logics of choice")
        own = [t for t in tasks if text(t.get("role")) == ident]
        if len(own) > ROLE_MAX_TASKS:
            rep.warn(ident, f"{len(own)} tasks (more than {ROLE_MAX_TASKS}): look for two roles")
        if not text(role.get("fallback")):
            rep.warn(ident, "no `fallback`: who takes the cases the routing does not list?")


def check_phases(ident, process, steps, rep):
    phases = process.get("phases")
    if phases is None:
        if len(steps) > PROCESS_STEPS_WITHOUT_PHASES:
            rep.warn(ident, f"{len(steps)} steps and no phases: beyond "
                            f"{PROCESS_STEPS_WITHOUT_PHASES} steps, group them in 3 to 5 phases")
        return
    if not isinstance(phases, list) or not all(isinstance(p, dict) for p in phases):
        return rep.error(ident, "`phases` must be a list of {name, steps, result}")
    flat = []
    for phase in phases:
        rep.keys(f"{ident}.phases", phase, "phase")
        if not text(phase.get("name")):
            rep.error(ident, "a phase has no name")
        flat += [text(s) for s in phase.get("steps") or []]
    if flat != steps:
        rep.error(ident, "the phases must hold every step once, in the order of `steps`")


def check_processes(data, known, rep):
    by_id = {text(t.get("id")): t for t in items(data, "tasks")}
    for process in items(data, "processes"):
        ident = text(process.get("id")) or "process"
        rep.keys(ident, process, "process")
        rep.keys(f"{ident}.trigger", process.get("trigger"), "trigger")
        for kind in ("gate", "variant"):
            for entry in process.get(kind + "s") or []:
                rep.keys(f"{ident}.{kind}s", entry, kind)
        if not text(process.get("name")):
            rep.error(ident, "name missing (verb and object)")
        role = process.get("role")
        if role is not None and text(role) not in known["roles"]:
            rep.error(ident, f"role `{role}` is not written")
        trigger = process.get("trigger") if isinstance(process.get("trigger"), dict) else {}
        if not text(trigger.get("what")):
            rep.error(ident, "no trigger (`trigger.what`): what starts it?")
        if trigger.get("type") is not None and text(trigger.get("type")) not in TRIGGERS:
            rep.error(ident, f"trigger.type must be one of {', '.join(TRIGGERS)}")
        if not text(process.get("exit")):
            rep.error(ident, "no exit proof (`exit`): how does one know it is over?")
        if process.get("fixed_order") is False:
            rep.error(ident, "fixed_order is false: the next step depends on the case, so it is "
                             "a routing. Write it as the routing of a role, and one process per "
                             "branch that has a fixed path")
        recurrence = process.get("recurrence")
        if recurrence is not None and text(recurrence) not in RECURRENCES:
            rep.error(ident, f"recurrence must be one of {', '.join(RECURRENCES)}")
        steps = [text(s) for s in process.get("steps") or []] \
            if isinstance(process.get("steps"), list) else []
        if len(steps) < 2:
            rep.error(ident, f"{len(steps)} step: a process has at least two tasks; with one, "
                             "it is a task")
        for step in steps:
            if step not in known["tasks"]:
                rep.error(ident, f"step `{step}` is not a task of the file")
        if len(set(steps)) != len(steps):
            rep.warn(ident, "a task appears twice in `steps`: when a step comes back depending "
                            "on the case, the order is not fixed")
        if len(steps) > PROCESS_MAX_STEPS:
            rep.warn(ident, f"{len(steps)} steps (more than {PROCESS_MAX_STEPS}): probably "
                            "several processes, the exit proof of one being the trigger of the "
                            "next")
        check_phases(ident, process, steps, rep)
        for gate in process.get("gates") or []:
            if not isinstance(gate, dict) or text(gate.get("after")) not in steps:
                rep.error(ident, "a gate needs `after`, a step of this process")
            elif not text(gate.get("who")) or not text(gate.get("what")):
                rep.error(ident, f"the gate after {gate.get('after')} needs `who` and `what`")
            elif text(gate.get("who")) == doer(by_id.get(text(gate.get("after")), {})):
                rep.warn(ident, f"the gate after {gate.get('after')} is held by the person who "
                                "does that task: a validation that is the task itself is "
                                "written once, as the task")
        for variant in process.get("variants") or []:
            if not isinstance(variant, dict) or not text(variant.get("case")) \
                    or not text(variant.get("change")):
                rep.error(ident, "a variant needs `case` and `change`")
        for following in process.get("next") or []:
            if text(following) not in known["processes"]:
                rep.error(ident, f"next `{following}` is not a process of the file")
        done = [by_id[s] for s in steps if s in by_id]
        doers = {doer(t) for t in done}
        minutes = [t.get("minutes") for t in done]
        if len(done) >= 2 and len(doers) == 1 and "" not in doers \
                and all(isinstance(m, (int, float)) for m in minutes) \
                and sum(minutes) <= SMALL_PROCESS_MINUTES:
            rep.warn(ident, f"every step is done by {doers.pop()} in {sum(minutes)} minutes in "
                            "total: probably one task, whose steps are its method")


def check_tasks(data, known, level, rep):
    reached = set()
    for process in items(data, "processes"):
        reached.update(text(s) for s in process.get("steps") or [])
    for role in items(data, "roles"):
        reached.update(text(c.get("to")) for c in role.get("routing") or []
                       if isinstance(c, dict))
    for task in items(data, "tasks"):
        ident = text(task.get("id")) or "task"
        rep.keys(ident, task, "task")
        name = text(task.get("name"))
        if not name:
            rep.error(ident, "name missing (verb and object)")
        elif len(name.split()) < 2:
            rep.warn(ident, f"« {name} »: a task name is a verb and its object")
        elif TWO_ACTIONS.search(name):
            rep.warn(ident, f"« {name} » joins two actions: two tasks when someone can check "
                            "the first result before the second action")
        if not text(task.get("output")):
            rep.error(ident, "no `output`: a task has a result someone can check; without one, "
                             "nobody can tell when it is finished")
        role = task.get("role")
        if role is not None and text(role) not in known["roles"]:
            rep.error(ident, f"role `{role}` is not written")
        status = task.get("status")
        if status is not None and text(status) not in STATUSES:
            rep.error(ident, f"status must be one of {', '.join(STATUSES)}")
        if not task.get("by"):
            rep.warn(ident, "no `by`: who does it (a job, a person, a tool, an agent)?")
        if not text(task.get("input")):
            rep.warn(ident, "no `input`: what does it start from?")
        minutes = task.get("minutes")
        if minutes is None:
            if text(status) != "A":
                rep.warn(ident, "no `minutes`: how long does one execution take, without the "
                                "waits?")
        elif not isinstance(minutes, (int, float)) or isinstance(minutes, bool) or minutes <= 0:
            rep.error(ident, "`minutes` must be a number above 0")
        elif minutes > TASK_MAX_MINUTES and task.get("live") is not True:
            rep.warn(ident, f"{minutes} minutes (more than half a day): look for the "
                            "intermediate result, it is probably a process. A meeting or a "
                            "session held in one go takes `live: true`")
        elif minutes < TASK_MIN_MINUTES:
            rep.warn(ident, f"{minutes} minutes: probably the inside of the task before or after "
                            "it; merge unless someone checks its result")
        if level != "task" and ident not in reached:
            rep.warn(ident, "no process and no routing case reaches this task")


def check_notes(data, rep):
    for i, question in enumerate(items(data, "open_questions"), 1):
        rep.keys(f"open_questions[{i}]", question, "question")
        if not text(question.get("question")):
            rep.error(f"open_questions[{i}]", "`question` missing")
        about = question.get("about")
        if about is not None and ANY_ID.match(text(about)) is None and not text(about):
            rep.error(f"open_questions[{i}]", "`about` is empty")
    for i, finding in enumerate(items(data, "findings"), 1):
        rep.keys(f"findings[{i}]", finding, "finding")
        if text(finding.get("kind")) not in FINDING_KINDS:
            rep.error(f"findings[{i}]", f"kind must be one of {', '.join(FINDING_KINDS)}")
        if not text(finding.get("about")) or not text(finding.get("text")):
            rep.error(f"findings[{i}]", "`about` and `text` are required")
        if not text(finding.get("fix")):
            rep.warn(f"findings[{i}]", "no `fix`: what replaces it in the cut?")


def check(data):
    """(errors, warnings) of a loaded breakdown."""
    rep = Report()
    if not isinstance(data, dict):
        rep.error("file", "not a YAML mapping")
        return rep.errors, rep.warnings
    check_meta(data, rep)
    level = check_verdict(data, rep)
    known = check_ids(data, rep)
    if level:
        check_level(level, data, rep)
    check_roles(data, known, rep)
    check_processes(data, known, rep)
    check_tasks(data, known, level, rep)
    check_notes(data, rep)
    return rep.errors, rep.warnings


LABELS = {
    "en": {"verdict": "Verdict", "first": "first read as", "question": "Question",
           "answer": "Answer", "evidence": "Evidence",
           "finished": "Finished in one go, by one person or one tool?",
           "fixed_order": "Same tasks, same order each time?", "choice": "Does someone choose what to launch?",
           "role": "Role", "case": "Incoming case", "to": "Handled by", "process": "Process",
           "trigger": "Trigger", "exit": "Exit proof", "gate": "Validation", "variant": "Variant",
           "phase": "Phase", "task": "Task", "by": "By", "input": "Starts from", "output": "Result",
           "minutes": "Minutes", "phases": "Phases", "parallel": "tasks done at the same time",
           "frequency": "frequency",
           "wait": "Wait after", "outside": "Tasks outside a process", "questions": "Open questions",
           "assumption": "assumption kept", "findings": "What was wrong in the breakdown given",
           "fix": "fix", "after": "after", "levels": {"task": "a task", "process": "a process",
                                                      "role": "a role", "position": "a position",
                                                      "other": "none of the three"}},
    "fr": {"verdict": "Verdict", "first": "lu d'abord comme", "question": "Question",
           "answer": "Réponse", "evidence": "Preuve",
           "finished": "Fini d'une traite, par une personne ou un outil ?",
           "fixed_order": "Mêmes tâches, même ordre à chaque fois ?", "choice": "Quelqu'un choisit-il quoi lancer ?",
           "role": "Rôle", "case": "Cas qui arrive", "to": "Traité par", "process": "Processus",
           "trigger": "Déclencheur", "exit": "Preuve de sortie", "gate": "Validation", "variant": "Variante",
           "phase": "Phase", "task": "Tâche", "by": "Par", "input": "À partir de", "output": "Résultat",
           "minutes": "Minutes", "phases": "Phases", "parallel": "tâches faites en même temps",
           "frequency": "fréquence",
           "wait": "Attente ensuite", "outside": "Tâches hors processus", "questions": "Questions ouvertes",
           "assumption": "hypothèse gardée", "findings": "Ce qui n'allait pas dans le découpage donné",
           "fix": "correction", "after": "après", "levels": {"task": "une tâche", "process": "un processus",
                                                             "role": "un rôle", "position": "un poste",
                                                             "other": "aucun des trois"}},
}
ANSWER_WORDS = {"en": {"yes": "yes", "no": "no", "unclear": "unclear"},
                "fr": {"yes": "oui", "no": "non", "unclear": "à préciser"}}


def cell(value):
    if isinstance(value, list):
        value = ", ".join(str(v) for v in value)
    return str(value if value is not None else "").replace("|", "/").replace("\n", " ").strip()


def task_rows(tasks, lab, phase_of=None):
    head = [lab["task"], lab["by"], lab["input"], lab["output"], lab["minutes"], lab["wait"]]
    if phase_of is not None:
        head.insert(0, lab["phase"])
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for task in tasks:
        row = [f"{cell(task.get('id'))} {cell(task.get('name'))}", cell(task.get("by")),
               cell(task.get("input")), cell(task.get("output")), cell(task.get("minutes")),
               cell(task.get("wait_after"))]
        if phase_of is not None:
            row.insert(0, cell(phase_of.get(text(task.get("id")))))
        lines.append("| " + " | ".join(row) + " |")
    return lines


def summary(data):
    """The cut as markdown tables, to show the person."""
    meta = data.get("meta") or {}
    lang = "fr" if text(meta.get("language")).lower().startswith("fr") else "en"
    lab, words = LABELS[lang], ANSWER_WORDS[lang]
    verdict = data.get("verdict") or {}
    level = text(verdict.get("level"))
    out = [f"# {cell(meta.get('title'))}", ""]
    line = f"{lab['verdict']} : {lab['levels'].get(level, level)}"
    first = text(verdict.get("first_read"))
    if first and first != level:
        line += f" ({lab['first']} {lab['levels'].get(first, first)})"
    out += [line + ". " + cell(verdict.get("why")), ""]
    if text(verdict.get("other")):
        out += [cell(verdict.get("other")), ""]
    answers = verdict.get("answers") or {}
    out += [f"| {lab['question']} | {lab['answer']} | {lab['evidence']} |", "|---|---|---|"]
    for question in QUESTIONS:
        entry = answers.get(question) or {}
        given = answer_of(entry.get("answer"))
        out.append(f"| {lab[question]} | {words.get(given, given)} | {cell(entry.get('evidence'))} |")
    by_id = {text(t.get("id")): t for t in items(data, "tasks")}
    in_process = set()
    for role in items(data, "roles"):
        out += ["", f"## {lab['role']} {cell(role.get('id'))} : {cell(role.get('name'))}", ""]
        if text(role.get("mission")):
            out += [cell(role.get("mission")), ""]
        out += [f"| {lab['case']} | {lab['to']} |", "|---|---|"]
        for case in role.get("routing") or []:
            target = text(case.get("to"))
            named = by_id.get(target) or next(
                (p for p in items(data, "processes") if text(p.get("id")) == target), None)
            shown = f"{target} {cell(named.get('name'))}" if named else target
            out.append(f"| {cell(case.get('case'))} | {shown} |")
    for process in items(data, "processes"):
        steps = [text(s) for s in process.get("steps") or []]
        in_process.update(steps)
        out += ["", f"## {lab['process']} {cell(process.get('id'))} : {cell(process.get('name'))}",
                ""]
        trigger = process.get("trigger") or {}
        frequency = f" ({lab['frequency']} : {cell(trigger.get('frequency'))})" \
            if text(trigger.get("frequency")) else ""
        out.append(f"{lab['trigger']} : {cell(trigger.get('what'))}{frequency}")
        out.append(f"{lab['exit']} : {cell(process.get('exit'))}")
        for gate in process.get("gates") or []:
            out.append(f"{lab['gate']} ({lab['after']} {cell(gate.get('after'))}) : "
                       f"{cell(gate.get('who'))}, {cell(gate.get('what'))}")
        for variant in process.get("variants") or []:
            out.append(f"{lab['variant']} : {cell(variant.get('case'))}, "
                       f"{cell(variant.get('change'))}")
        phase_of = None
        if isinstance(process.get("phases"), list):
            phases = [p for p in process["phases"] if isinstance(p, dict)]
            phase_of = {text(s): cell(p.get("name")) for p in phases
                        for s in p.get("steps") or []}
            out += ["", f"{lab['phases']} :"]
            for phase in phases:
                line = f"- {cell(phase.get('name'))} : {cell(phase.get('result'))}"
                if phase.get("parallel") is True:
                    line += f" ({lab['parallel']})"
                out.append(line)
        out += [""] + task_rows([by_id[s] for s in steps if s in by_id], lab, phase_of)
    outside = [t for t in items(data, "tasks") if text(t.get("id")) not in in_process]
    if outside and items(data, "processes"):
        out += ["", f"## {lab['outside']}", ""] + task_rows(outside, lab)
    elif outside:
        out += [""] + task_rows(outside, lab)
    if items(data, "open_questions"):
        out += ["", f"## {lab['questions']}", ""]
        for question in items(data, "open_questions"):
            about = cell(question.get("about"))
            line = f"- {about + ' : ' if about else ''}{cell(question.get('question'))}"
            if text(question.get("assumption")):
                line += f" ({lab['assumption']} : {cell(question.get('assumption'))})"
            out.append(line)
    if items(data, "findings"):
        out += ["", f"## {lab['findings']}", ""]
        for finding in items(data, "findings"):
            line = f"- {cell(finding.get('about'))} ({cell(finding.get('kind'))}) : " \
                   f"{cell(finding.get('text'))}"
            if text(finding.get("fix")):
                line += f" ({lab['fix']} : {cell(finding.get('fix'))})"
            out.append(line)
    return "\n".join(out) + "\n"


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file", help="a process-breakdown/v1 file")
    parser.add_argument("--summary", action="store_true",
                        help="print the cut as tables, after the check")
    args = parser.parse_args(argv)
    try:
        data = load(args.file)
    except (OSError, yaml.YAMLError) as exc:
        print(f"ERROR  cannot read {args.file}: {exc}")
        print("       In a value written on one line, a colon followed by a space, or a text "
              "between [ ] or { } that holds a comma, needs quotes.")
        return 2
    errors, warnings = check(data)
    for message in errors:
        print(f"ERROR  {message}")
    for message in warnings:
        print(f"WARN   {message}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    if args.summary and not errors:
        print()
        print(summary(data), end="")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
