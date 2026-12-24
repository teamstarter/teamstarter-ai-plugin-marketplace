#!/usr/bin/env python3
"""Check a process run file (process-run/v1) and build its page.

    python3 scripts/build_dashboard.py run.yaml                       # check only
    python3 scripts/build_dashboard.py run.yaml --html page.html      # check, then the page
    python3 scripts/build_dashboard.py run.yaml --html page.html --standalone
    python3 scripts/build_dashboard.py run.yaml --md run.md           # the same, as a document
    python3 scripts/build_dashboard.py --init cut.breakdown.yaml --title "…" --out run.yaml
    python3 scripts/build_dashboard.py --extract page.html --out run.yaml

The format is in references/format.md, what the page shows in references/page.md. The page is a
projection of the run file: every status, percentage and count on it is computed here, never
typed. Without --standalone the page has no <html> or <body> tag: the tool that publishes it
(an artifact) adds the document around it; --standalone writes a complete document, to open
from a folder or to host elsewhere. --init starts a run file from a process-breakdown/v1 file
(every step to do). --extract gives back the run file a page was built from.

`--today YYYY-MM-DD` sets the date against which a due date is late (default: today).
Exit code 0 without error, 1 with at least one error (nothing is written), 2 when a file
cannot be read. Messages are in English; the page is in the language of `meta.language`
(fr or en). Needs PyYAML.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
import unicodedata

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is missing: pip install pyyaml")

FORMAT = "process-run/v1"
BREAKDOWN = "process-breakdown/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "dashboard.template.html")
VERSION = "1.0"

STEP_STATUSES = ("todo", "doing", "done", "skipped", "blocked")
ITEM_STATES = ("todo", "proposed", "missing", "done", "na")
RUN_STATES = ("running", "paused", "done", "dropped")
GATE_STATES = ("pending", "passed", "refused")
QUESTION_STATES = ("open", "closed")
MODES = ("A", "S", "C", "M", "J")
OPEN_ITEMS = ("todo", "proposed", "missing")
MAX_STEPS = 12
MAX_OBJECTS = 7
COLOR = re.compile(r"^#[0-9a-fA-F]{3,8}$")
FONT = re.compile(r"^[\w\s,\"'.-]+$")
URL = re.compile(r"^https?://\S+$")
MARKS = re.compile("[—―]|[  ][·•][  ]")

# The keys of each mapping. An unknown key is most often a text cut at a comma between { }.
KEYS = {
    "file": {"format", "meta", "objects", "steps", "questions", "log", "theme"},
    "meta": {"title", "short_title", "process", "organization", "pitch", "why", "goal",
             "observations", "owner", "sponsor", "people", "started", "due", "updated", "state",
             "language", "url", "links", "sources"},
    "person": {"role", "name"},
    "link": {"label", "url"},
    "object": {"name", "what", "here"},
    "step": {"id", "name", "status", "date", "started", "due", "who", "produced_by", "output",
             "mode", "reason", "unblock", "gate", "intro", "items"},
    "gate": {"who", "what", "state", "date"},
    "item": {"name", "state", "fills", "content", "missing", "source", "who", "date", "due",
             "validator", "link"},
    "question": {"id", "text", "owner", "blocks", "state", "answer", "date", "asked"},
    "log": {"date", "who", "what"},
    "theme": {"accent", "on_accent", "accent_dark", "on_accent_dark", "font"},
}

LABELS = {
    "fr": {
        "status": {"todo": "à faire", "doing": "en cours", "done": "fait", "skipped": "sauté",
                   "blocked": "bloqué"},
        "incomplete": "à compléter", "late": "en retard",
        "item": {"todo": "à faire", "proposed": "à valider", "missing": "information manquante",
                 "done": "fait", "na": "sans objet"},
        "mode": {"A": "automatisé", "S": "fait par l'IA avec un skill, validé par une personne",
                 "C": "fait avec l'aide d'une IA", "M": "fait à la main", "J": "décision humaine"},
        "state": {"running": "en cours", "paused": "en pause", "done": "terminé",
                  "dropped": "abandonné"},
        "gate": {"pending": "validation attendue", "passed": "validé", "refused": "refusé"},
        "months": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                   "septembre", "octobre", "novembre", "décembre"],
        "completion": "complétion", "now": "Étape en cours", "finished": "Processus terminé",
        "paused": "Processus en pause", "dropped": "Processus abandonné",
        "expected": "Attendu", "due": "échéance", "done_on": "fait le", "started_on": "démarré le",
        "produced_by": "produit par", "output": "sortie", "open_step": "Voir l'étape",
        "blocked_by": "Ce qui bloque", "unblock": "Qui peut débloquer", "skipped_why": "Pourquoi",
        "fills": "Ce qui le remplit", "missing": "Il manque", "validator": "à valider par",
        "source": "Source", "proof": "Preuve", "overview": "Vue d'ensemble", "objects": "Objets",
        "object": "Objet", "what": "Ce que c'est", "here": "Dans ce processus",
        "why_fold": "Pourquoi, objectif et observations", "why": "Pourquoi", "goal": "Objectif",
        "observations": "Observations", "questions": "Questions",
        "q_open": "{n} question ouverte", "q_opens": "{n} questions ouvertes",
        "q_none": "Aucune question ouverte", "q_closed": "Questions tranchées ({n})",
        "question": "Question", "owner": "Qui répond", "blocks": "Bloque", "answer": "Réponse",
        "date": "Date", "open": "ouverte", "closed": "tranchée", "log": "Journal",
        "about": "Fiche", "process": "Processus", "organization": "Organisation", "state_l": "État",
        "run_owner": "Responsable", "sponsor": "Sponsor", "started": "Démarré le",
        "due_l": "Échéance", "updated": "Mis à jour le", "resources": "Ressources",
        "sources": "Sources", "generated": "Page générée le {date} depuis le fichier de suivi",
        "step": "Étape", "steps_left": "{n} point à compléter dans les étapes déjà passées",
        "steps_lefts": "{n} points à compléter dans les étapes déjà passées",
        "all_done": "Toutes les étapes sont faites.", "and_more": "et {n} de plus",
        "q_blocking": "{n} question ouverte bloque cette étape",
        "q_blockings": "{n} questions ouvertes bloquent cette étape",
        "progress": "Avancement", "pct": "%", "who": "Qui", "status_l": "Statut",
        "js": {"promptMe": "Prompt me", "promptTitle": "Points à compléter, à valider ou à débloquer",
               "close": "Fermer", "copy": "Copier le texte", "forWhom": "Pour qui ?",
               "later": "inclure les étapes à venir", "nothing": "Rien à compléter à ce stade.",
               "answer": "Réponse", "see": "voir dans la page", "pointsHead": "points à compléter",
               "forLine": "Pour :", "pageLine": "Page :",
               "pasteBack": "Pour mettre le suivi à jour : colle ce texte, avec tes réponses, "
                            "dans une conversation avec ton assistant IA et demande de mettre à "
                            "jour le suivi.",
               "selectAndCopy": "Texte sélectionné : copie-le (Ctrl+C ou Cmd+C).",
               "copied": "Copié", "foldAll": "Tout replier", "unfoldAll": "Tout déplier"},
        "kind_blocked": "bloqué", "kind_gate": "validation attendue",
        "kind_question": "question ouverte", "answer_from": "Réponse attendue de",
        "variant": "Variante connue du processus", "tbd": "à préciser",
        "from_breakdown": "découpage du {date} ({title}), processus {process}",
        "colon": " : ", "semi": " ; ", "also": "Aussi en cours", "unknown": "non connu",
        "from": "à partir de", "deadline": "échéance", "wait": "Attente",
        "wait_fills": "Ce n'est pas un travail de l'équipe : noter ici la date à laquelle "
                      "c'est arrivé.",
        "assumption": "hypothèse gardée", "people": "Personnes",
    },
    "en": {
        "status": {"todo": "to do", "doing": "in progress", "done": "done", "skipped": "skipped",
                   "blocked": "blocked"},
        "incomplete": "to complete", "late": "late",
        "item": {"todo": "to do", "proposed": "to validate", "missing": "information missing",
                 "done": "done", "na": "not applicable"},
        "mode": {"A": "automated", "S": "done by the AI with a skill, validated by a person",
                 "C": "done with the help of an AI", "M": "done by hand", "J": "human decision"},
        "state": {"running": "running", "paused": "paused", "done": "finished",
                  "dropped": "dropped"},
        "gate": {"pending": "validation expected", "passed": "validated", "refused": "refused"},
        "months": ["January", "February", "March", "April", "May", "June", "July", "August",
                   "September", "October", "November", "December"],
        "completion": "completion", "now": "Current step", "finished": "Process finished",
        "paused": "Process paused", "dropped": "Process dropped",
        "expected": "Expected", "due": "due", "done_on": "done on", "started_on": "started on",
        "produced_by": "produced by", "output": "output", "open_step": "See the step",
        "blocked_by": "What blocks it", "unblock": "Who can unblock it", "skipped_why": "Why",
        "fills": "What fills it", "missing": "Missing", "validator": "to be validated by",
        "source": "Source", "proof": "Proof", "overview": "Overview", "objects": "Objects",
        "object": "Object", "what": "What it is", "here": "In this process",
        "why_fold": "Why, goal and observations", "why": "Why", "goal": "Goal",
        "observations": "Observations", "questions": "Questions",
        "q_open": "{n} open question", "q_opens": "{n} open questions",
        "q_none": "No open question", "q_closed": "Closed questions ({n})",
        "question": "Question", "owner": "Who answers", "blocks": "Blocks", "answer": "Answer",
        "date": "Date", "open": "open", "closed": "closed", "log": "Log",
        "about": "About", "process": "Process", "organization": "Organization", "state_l": "State",
        "run_owner": "Owner", "sponsor": "Sponsor", "started": "Started on",
        "due_l": "Due", "updated": "Updated on", "resources": "Resources",
        "sources": "Sources", "generated": "Page generated on {date} from the run file",
        "step": "Step", "steps_left": "{n} point to complete in the steps already passed",
        "steps_lefts": "{n} points to complete in the steps already passed",
        "all_done": "Every step is done.", "and_more": "and {n} more",
        "q_blocking": "{n} open question blocks this step",
        "q_blockings": "{n} open questions block this step",
        "progress": "Progress", "pct": "%", "who": "Who", "status_l": "Status",
        "js": {"promptMe": "Prompt me", "promptTitle": "Points to complete, validate or unblock",
               "close": "Close", "copy": "Copy the text", "forWhom": "For whom?",
               "later": "include the steps to come", "nothing": "Nothing to complete at this point.",
               "answer": "Answer", "see": "see in the page", "pointsHead": "points to complete",
               "forLine": "For:", "pageLine": "Page:",
               "pasteBack": "To update the follow-up: paste this text, with your answers, in a "
                            "conversation with your AI assistant and ask it to update the "
                            "follow-up.",
               "selectAndCopy": "Text selected: copy it (Ctrl+C or Cmd+C).",
               "copied": "Copied", "foldAll": "Fold all", "unfoldAll": "Unfold all"},
        "kind_blocked": "blocked", "kind_gate": "validation expected",
        "kind_question": "open question", "answer_from": "Answer expected from",
        "variant": "Known variant of the process", "tbd": "to be specified",
        "from_breakdown": "breakdown of {date} ({title}), process {process}",
        "colon": ": ", "semi": "; ", "also": "Also in progress", "unknown": "not known",
        "from": "starting from", "deadline": "due", "wait": "Wait",
        "wait_fills": "Not a piece of work of the team: write here the date it happened.",
        "assumption": "assumption kept", "people": "People",
    },
}


# ---------------------------------------------------------------------------- small helpers

def text(value):
    if isinstance(value, bool) or value is None:
        return ""
    return str(value).strip()


NBSP = re.compile(r"(?<=«) | (?=[»;:?!])")


def typo(value):
    """A no-break space where French puts a space before ; : ? ! » and after «, so that the
    sign never starts or ends a line alone."""
    return NBSP.sub("\u00a0", value)


def esc(value):
    return typo(html.escape(text(value), quote=True))


def names(value):
    """A name, or a list of names, as one text."""
    if isinstance(value, list):
        return ", ".join(text(v) for v in value if text(v))
    return text(value)


def dicts(value):
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


def parse_date(value):
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    try:
        return datetime.date.fromisoformat(text(value))
    except ValueError:
        return None


def language(data):
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    return "fr" if text(meta.get("language") or "fr").lower().startswith("fr") else "en"


def fmt_date(value, lang):
    day = parse_date(value)
    if not day:
        return text(value)
    month = LABELS[lang]["months"][day.month - 1]
    if lang == "fr":
        return f"{'1er' if day.day == 1 else day.day} {month} {day.year}"
    return f"{day.day} {month} {day.year}"


def slug(value):
    plain = unicodedata.normalize("NFKD", text(value)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-") or "run"


def plural(lab, key, n):
    return lab[key + "s" if n > 1 else key].format(n=n)


# ------------------------------------------------------------------- a small markdown subset

INLINE = re.compile(r"`([^`\n]+)`|\*\*([^*\n]+)\*\*|\[([^\]\n]+)\]\((https?://[^)\s]+)\)"
                    r"|(https?://[^\s<>()]+[^\s<>().,;:!?])")


def link(url, label):
    href = html.escape(text(url), quote=True)
    return f'<a class="ext" href="{href}" target="_blank" rel="noopener">{esc(label)}</a>'


def inline(value):
    """Code, bold and http(s) links; everything else is escaped."""
    source, out, pos = text(value), [], 0
    for match in INLINE.finditer(source):
        out.append(typo(html.escape(source[pos:match.start()])))
        code, bold, label, url, bare = match.groups()
        if code:
            out.append(f"<code>{html.escape(code)}</code>")
        elif bold:
            out.append(f"<b>{typo(html.escape(bold))}</b>")
        elif url:
            out.append(link(url, label))
        else:
            out.append(link(bare, bare))
        pos = match.end()
    out.append(typo(html.escape(source[pos:])))
    return "".join(out)


def table(lines):
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    out = ['<div class="scroll"><table><thead><tr>']
    out += [f"<th>{inline(c)}</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for row in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


BULLET = re.compile(r"^\s*[-*]\s+")
NUMBER = re.compile(r"^\s*\d+[.)]\s+")


def md(value):
    """Paragraphs, lists, numbered lists and simple tables, as HTML."""
    out = []
    for block in re.split(r"\n\s*\n", text(value)):
        lines = [line for line in block.split("\n") if line.strip()]
        if not lines:
            continue
        if len(lines) >= 2 and lines[0].lstrip().startswith("|") \
                and re.match(r"^\s*\|?[\s:|-]+$", lines[1]) and "-" in lines[1]:
            out.append(table(lines))
            continue
        for marker, tag in ((BULLET, "ul"), (NUMBER, "ol")):
            if marker.match(lines[0]):
                entries = []
                for line in lines:
                    if marker.match(line):
                        entries.append(marker.sub("", line, count=1))
                    else:
                        entries[-1] += " " + line.strip()
                out.append(f"<{tag}>" + "".join(f"<li>{inline(e)}</li>" for e in entries)
                           + f"</{tag}>")
                break
        else:
            out.append("<p>" + "<br>".join(inline(line) for line in lines) + "</p>")
    return "".join(out)


def plain(value, limit=280):
    flat = re.sub(r"\s+", " ", re.sub(r"[`*|]", "", text(value)))
    return flat if len(flat) <= limit else flat[:limit - 1].rstrip() + "…"


# ------------------------------------------------------------------------------- the check

class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, message):
        self.errors.append(f"{where}: {message}")

    def warn(self, where, message):
        self.warnings.append(f"{where}: {message}")

    def keys(self, where, mapping, kind):
        if not isinstance(mapping, dict):
            return
        for key in mapping:
            if key not in KEYS[kind]:
                self.error(where, f"unknown key `{str(key)[:60]}`: between {{ }}, a text that "
                                  "holds a comma or a colon needs quotes")

    def date(self, where, value, required=False):
        if value is None or text(value) == "":
            if required:
                self.error(where, "missing (YYYY-MM-DD)")
            return None
        day = parse_date(value)
        if not day:
            self.error(where, f"`{value}` is not a date (YYYY-MM-DD)")
        return day


def step_points(step):
    """(units done, units counted) of a step: its items that are not `na`, and its gate."""
    items = [i for i in dicts(step.get("items")) if text(i.get("state")) != "na"]
    done = sum(1 for i in items if text(i.get("state")) == "done")
    total = len(items)
    gate = step.get("gate")
    if isinstance(gate, dict):
        total += 1
        done += text(gate.get("state")) == "passed"
    return done, total


def step_pct(step):
    status = text(step.get("status"))
    if status == "skipped":
        return 100
    done, total = step_points(step)
    if not total:
        return 100 if status == "done" else 0
    return round(100 * done / total)


def check_meta(data, rep):
    rep.keys("file", data, "file")
    if data.get("format") != FORMAT:
        rep.error("format", f"must be `{FORMAT}`")
    meta = data.get("meta")
    if not isinstance(meta, dict):
        return rep.error("meta", "missing")
    rep.keys("meta", meta, "meta")
    if not text(meta.get("title")):
        rep.error("meta.title", "missing: what this run is, as people call it")
    if not text(meta.get("process")):
        rep.error("meta.process", "missing: the process this run follows")
    rep.date("meta.updated", meta.get("updated"), required=True)
    rep.date("meta.started", meta.get("started"))
    rep.date("meta.due", meta.get("due"))
    if meta.get("state") is not None and text(meta.get("state")) not in RUN_STATES:
        rep.error("meta.state", f"must be one of {', '.join(RUN_STATES)}")
    if not text(meta.get("owner")):
        rep.warn("meta.owner", "missing: who drives this run?")
    if not text(meta.get("goal")):
        rep.warn("meta.goal", "missing: the proof that the run is over (the exit proof of the "
                              "process)")
    if meta.get("url") is not None and not URL.match(text(meta.get("url"))):
        rep.error("meta.url", "must start with http:// or https://")
    for person in meta.get("people") or []:
        rep.keys("meta.people", person, "person")
        if not isinstance(person, dict) or not text(person.get("name")):
            rep.error("meta.people", "each person needs `name` (and `role`)")
    for entry in meta.get("links") or []:
        rep.keys("meta.links", entry, "link")
        if not isinstance(entry, dict) or not text(entry.get("label")) \
                or not URL.match(text(entry.get("url"))):
            rep.error("meta.links", "each link needs `label` and an http(s) `url`")
    if meta.get("observations") is not None and not isinstance(meta.get("observations"), list):
        rep.error("meta.observations", "must be a list of texts")


def check_item(where, item, today, rep):
    rep.keys(where, item, "item")
    name, state = text(item.get("name")), text(item.get("state"))
    if not name:
        rep.error(where, "an item has no `name`")
    where = f"{where} « {name} »" if name else where
    if state not in ITEM_STATES:
        return rep.error(where, f"state must be one of {', '.join(ITEM_STATES)}")
    has_proof = text(item.get("content")) or text(item.get("link"))
    if state == "todo" and not text(item.get("fills")):
        rep.error(where, "to do and no `fills`: say what fills it, who does it and with what")
    if state == "done" and not has_proof:
        rep.error(where, "done and neither `content` nor `link`: say what was done and when, or "
                         "link the proof")
    if state == "proposed" and not has_proof:
        rep.error(where, "proposed and nothing to validate: `content` or `link`")
    if state == "missing" and not text(item.get("missing")):
        rep.error(where, "state missing and no `missing`: say which information is missing")
    if item.get("link") is not None and not URL.match(text(item.get("link"))):
        rep.error(where, "`link` must start with http:// or https://")
    rep.date(f"{where}.date", item.get("date"))
    due = rep.date(f"{where}.due", item.get("due"))
    if due and due < today and state in OPEN_ITEMS:
        rep.warn(where, f"late: due on {due.isoformat()}")


def check_step(index, step, seen, today, rep):
    ident = text(step.get("id"))
    where = f"step {index}" + (f" (id {ident})" if ident else "")
    rep.keys(where, step, "step")
    if not ident:
        rep.error(where, "`id` missing")
    elif ident in seen:
        rep.error(where, "id written twice")
    seen.add(ident)
    if not text(step.get("name")):
        rep.error(where, "`name` missing")
    status = text(step.get("status"))
    if status not in STEP_STATUSES:
        return rep.error(where, f"status must be one of {', '.join(STEP_STATUSES)}")
    if not text(step.get("output")):
        rep.error(where, "no `output`: what exists when this step is over?")
    if not text(step.get("who")) and status != "skipped":
        rep.warn(where, "no `who`: who does this step?")
    done_on = rep.date(f"{where}.date", step.get("date"))
    rep.date(f"{where}.started", step.get("started"))
    due = rep.date(f"{where}.due", step.get("due"))
    if status == "done" and not done_on:
        rep.error(where, "done and no `date`")
    if status in ("skipped", "blocked") and not text(step.get("reason")):
        rep.error(where, f"{status} and no `reason`")
    if step.get("mode") is not None and text(step.get("mode")) not in MODES:
        rep.error(where, f"mode must be one of {', '.join(MODES)}")
    gate = step.get("gate")
    if gate is not None:
        rep.keys(f"{where}.gate", gate, "gate")
        if not isinstance(gate, dict) or not text(gate.get("who")) or not text(gate.get("what")):
            rep.error(f"{where}.gate", "needs `who` and `what`")
        elif text(gate.get("state")) not in GATE_STATES:
            rep.error(f"{where}.gate", f"state must be one of {', '.join(GATE_STATES)}")
        else:
            rep.date(f"{where}.gate.date", gate.get("date"),
                     required=text(gate.get("state")) != "pending")
    if step.get("items") is not None and not isinstance(step.get("items"), list):
        rep.error(where, "`items` must be a list")
    items = dicts(step.get("items"))
    for item in items:
        check_item(where, item, today, rep)
    started = [i for i in items if text(i.get("state")) in ("done", "proposed", "missing")]
    if status == "todo" and started:
        rep.warn(where, f"to do and {len(started)} item(s) started: the status is `doing`")
    done, total = step_points(step)
    if status == "done" and done < total:
        rep.warn(where, f"done and {total - done} point(s) still open: the page shows it "
                        "« to complete », not « done »")
    if due and due < today and status in ("todo", "doing", "blocked"):
        rep.warn(where, f"late: due on {due.isoformat()}")


def check_order(steps, rep):
    waiting = None
    for index, step in enumerate(steps, 1):
        status = text(step.get("status"))
        if status == "todo" and waiting is None:
            waiting = index
        elif status in ("doing", "done") and waiting is not None:
            rep.warn(f"step {index}", f"is {status} while step {waiting} is to do: say why step "
                                      f"{waiting} waits, mark it skipped with its reason, or "
                                      "check that the order of the process is fixed")
            break


def check_rest(data, ids, rep):
    seen = set()
    if data.get("questions") is not None and not isinstance(data.get("questions"), list):
        rep.error("questions", "must be a list")
    for question in dicts(data.get("questions")):
        ident = text(question.get("id"))
        where = f"question {ident or '?'}"
        rep.keys(where, question, "question")
        if not ident or ident in seen:
            rep.error(where, "`id` missing or written twice")
        seen.add(ident)
        if not text(question.get("text")):
            rep.error(where, "`text` missing")
        state = text(question.get("state"))
        if state not in QUESTION_STATES:
            rep.error(where, f"state must be one of {', '.join(QUESTION_STATES)}")
        if state == "closed" and not text(question.get("answer")):
            rep.error(where, "closed and no `answer`")
        if state == "open" and not text(question.get("owner")):
            rep.warn(where, "open and no `owner`: who answers?")
        if question.get("blocks") is not None and text(question.get("blocks")) not in ids:
            rep.error(where, f"blocks `{question.get('blocks')}`, which is not a step id")
        rep.date(f"{where}.date", question.get("date"))
        rep.date(f"{where}.asked", question.get("asked"))
    for i, entry in enumerate(dicts(data.get("log")), 1):
        rep.keys(f"log[{i}]", entry, "log")
        rep.date(f"log[{i}].date", entry.get("date"), required=True)
        if not text(entry.get("what")):
            rep.error(f"log[{i}]", "`what` missing")
    objects = dicts(data.get("objects"))
    for i, entry in enumerate(objects, 1):
        rep.keys(f"objects[{i}]", entry, "object")
        if not text(entry.get("name")):
            rep.error(f"objects[{i}]", "`name` missing")
    if len(objects) > MAX_OBJECTS:
        rep.warn("objects", f"{len(objects)} objects: keep the {MAX_OBJECTS} main ones")
    theme = data.get("theme")
    if theme is not None:
        rep.keys("theme", theme, "theme")
        for key, value in (theme.items() if isinstance(theme, dict) else []):
            if key == "font" and not FONT.match(text(value)):
                rep.error("theme.font", "a list of font names only")
            elif key != "font" and key in KEYS["theme"] and not COLOR.match(text(value)):
                rep.error(f"theme.{key}", "must be a hex color (#1a2b3c)")


def texts(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from texts(item)
    elif isinstance(value, str):
        yield value


def check(data, today=None):
    """(errors, warnings) of a loaded run file."""
    rep = Report()
    today = today or datetime.date.today()
    if not isinstance(data, dict):
        rep.error("file", "not a YAML mapping")
        return rep.errors, rep.warnings
    check_meta(data, rep)
    steps = dicts(data.get("steps"))
    if not isinstance(data.get("steps"), list) or len(steps) < 2:
        rep.error("steps", f"{len(steps)} step: a run of a process has at least two steps. One "
                           "step alone is a task: it is followed by its result, not by a page")
    if len(steps) > MAX_STEPS:
        rep.warn("steps", f"{len(steps)} steps (more than {MAX_STEPS}): group the tasks in "
                          "phases, one step per phase and one item per task")
    ids = set()
    for index, step in enumerate(steps, 1):
        check_step(index, step, ids, today, rep)
    check_order(steps, rep)
    check_rest(data, ids, rep)
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    state = text(meta.get("state")) or "running"
    moving = [s for s in steps if text(s.get("status")) in ("todo", "doing", "blocked")]
    if state == "done" and moving:
        rep.warn("meta.state", f"done while {len(moving)} step(s) are not done nor skipped")
    if state == "running" and steps and not moving and not rep.errors:
        rep.warn("meta.state", "every step is done or skipped: the run is `done`")
    marks = sum(len(MARKS.findall(value)) for value in texts(data))
    if marks:
        rep.warn("texts", f"{marks} em dash(es) or « · » separator(s): write a comma, a colon, "
                          "parentheses or two sentences")
    return rep.errors, rep.warnings


# ---------------------------------------------------------------------- the computed model

def item_late(item, today):
    due = parse_date(item.get("due"))
    return bool(due and due < today and text(item.get("state")) in OPEN_ITEMS)


def model_of(data, today=None):
    """What the page and the document show, computed from the run file."""
    today = today or datetime.date.today()
    lang = language(data)
    lab = LABELS[lang]
    meta = data.get("meta") or {}
    steps, current = [], 0
    for index, step in enumerate(dicts(data.get("steps")), 1):
        status = text(step.get("status"))
        pct = step_pct(step)
        due = parse_date(step.get("due"))
        late = bool(due and due < today and status in ("todo", "doing", "blocked"))
        late_items = [i for i in dicts(step.get("items")) if item_late(i, today)]
        late = late or bool(late_items and status != "skipped")
        if status == "skipped":
            tone, shown = "skip", lab["status"]["skipped"]
        elif status == "blocked":
            tone, shown = "bad", lab["status"]["blocked"]
        elif status == "done":
            tone = "ok" if pct == 100 else "wip"
            shown = lab["status"]["done"] if pct == 100 else lab["incomplete"]
        elif status == "doing":
            tone, shown = "wip", lab["status"]["doing"]
        else:
            tone, shown = "", lab["status"]["todo"]
        if late:
            tone = "bad"
        if not current and status in ("todo", "doing", "blocked"):
            current = index
        steps.append({"index": index, "step": step, "status": status, "pct": pct, "tone": tone,
                      "shown": shown, "late": late})
    # A step is reached when it has started, or when it is the current one: the points of two
    # steps that run at the same time are both asked.
    for entry in steps:
        entry["reached"] = entry["status"] != "todo" or entry["index"] == current
    state = text(meta.get("state")) or "running"
    questions = dicts(data.get("questions"))
    opened = [q for q in questions if text(q.get("state")) == "open"]
    closed = [q for q in questions if text(q.get("state")) == "closed"]
    behind = 0
    for entry in steps:
        if entry["status"] == "done":
            done, total = step_points(entry["step"])
            behind += total - done
    return {"lang": lang, "lab": lab, "meta": meta, "steps": steps, "current": current,
            "state": state, "open": opened, "closed": closed, "behind": behind, "today": today,
            "global": round(sum(s["pct"] for s in steps) / len(steps)) if steps else 0}


# ------------------------------------------------------------------------------- the page

def tag(label, tone=""):
    return f'<span class="tag{" " + tone if tone else ""}">{esc(label)}</span>'


def step_meta(entry, lab, lang):
    step, parts = entry["step"], []
    if text(step.get("date")):
        parts.append(f"<b>{esc(lab['done_on'])} {esc(fmt_date(step.get('date'), lang))}</b>")
    elif text(step.get("due")):
        parts.append(f"{esc(lab['due'])} <b>{esc(fmt_date(step.get('due'), lang))}</b>")
    if text(step.get("started")) and not text(step.get("date")):
        parts.append(f"{esc(lab['started_on'])} {esc(fmt_date(step.get('started'), lang))}")
    if text(step.get("who")):
        parts.append(f"<b>{esc(step.get('who'))}</b>")
    if text(step.get("produced_by")):
        parts.append(f"{esc(lab['produced_by'])} {inline(step.get('produced_by'))}")
    parts.append(f"{esc(lab['output'])} : {inline(step.get('output'))}")
    if text(step.get("mode")) in MODES:
        parts.append(esc(lab["mode"][text(step.get("mode"))]))
    line = typo(" ; ").join(parts)
    match = re.match(r"((?:<b>)?)(\w)", line)
    if match:
        line = match.group(1) + match.group(2).upper() + line[match.end():]
    return f'<p class="meta">{line}</p>'


def point(code, reached, title, kind, body=""):
    """The attributes « Prompt me » reads on a block still open. `reached`: the point belongs
    to a step that has started, or to no step."""
    anchor = "p-" + re.sub(r"[^A-Za-z0-9]+", "-", code)
    return (f' id="{anchor}" data-point="{esc(code)}" data-reached="{1 if reached else 0}" '
            f'data-title="{esc(title)}" data-kind="{esc(kind)}" data-text="{esc(body)}"')


ITEM_TONE = {"todo": "", "proposed": "wip", "missing": "bad", "done": "ok", "na": ""}


def render_item(entry, rank, item, lab, lang, today):
    state, name = text(item.get("state")), text(item.get("name"))
    step_name = text(entry["step"].get("name"))
    attrs, body = "", []
    code = f"{entry['index']}.{rank}"
    title = f"{step_name} / {name}"
    if state == "todo":
        attrs = point(code, entry["reached"], title, lab["item"]["todo"],
                      f"{lab['fills']} : {plain(item.get('fills'))}")
        body.append(f'<div class="empty">{inline(item.get("fills"))}</div>')
    else:
        if text(item.get("content")):
            body.append(f'<div class="prose">{md(item.get("content"))}</div>')
        if text(item.get("link")):
            body.append(f"<p>{link(text(item.get('link')), lab['proof'])}</p>")
    if state == "missing":
        attrs = point(code, entry["reached"], title, lab["item"]["missing"],
                      f"{lab['missing']} : {plain(item.get('missing'))}")
        body.append(f'<div class="note bad">{esc(lab["missing"])} : '
                    f'{inline(item.get("missing"))}</div>')
    if state == "proposed":
        kind = f"{lab['validator']} {text(item.get('validator'))}" \
            if text(item.get("validator")) else lab["item"]["proposed"]
        attrs = point(code, entry["reached"], title, kind,
                      plain(item.get("content") or item.get("link")))
    if text(item.get("source")):
        body.append(f'<p class="source">{esc(lab["source"])} : {inline(item.get("source"))}</p>')
    shown = lab["item"].get(state, state)
    if state == "proposed" and text(item.get("validator")):
        shown = f"{shown} ({text(item.get('validator'))})"
    who = " ; ".join(p for p in (
        text(item.get("who")), fmt_date(item.get("date"), lang) if item.get("date") else "",
        f"{lab['deadline']} {fmt_date(item.get('due'), lang)}"
        if item.get("due") and state in OPEN_ITEMS else "") if p)
    late = tag(lab["late"], "bad") if item_late(item, today) else ""
    head = (f'<div class="item-head"><h3>{esc(name)}</h3>{tag(shown, ITEM_TONE.get(state, ""))}'
            + late + (f'<span class="who">{esc(who)}</span>' if who else "") + "</div>")
    return f'<div class="item" data-state="{esc(state)}"{attrs}>{head}{"".join(body)}</div>'


def render_step(entry, model, question_count):
    lab, lang = model["lab"], model["lang"]
    step, index = entry["step"], entry["index"]
    name = text(step.get("name"))
    tone = "ok" if entry["tone"] == "ok" else "bad" if entry["tone"] == "bad" else \
        "wip" if entry["tone"] == "wip" else ""
    tags = [tag(entry["shown"], "bad" if entry["status"] == "blocked" else
                "ok" if entry["tone"] == "ok" else
                "wip" if entry["status"] in ("doing", "done") else "")]
    if entry["late"]:
        tags.append(tag(lab["late"], "bad"))
    body = [step_meta(entry, lab, lang)]
    if entry["status"] == "blocked":
        unblock = f" {lab['unblock']} : {text(step.get('unblock'))}." \
            if text(step.get("unblock")) else ""
        attrs = point(f"{index}.B", entry["reached"], name, lab["kind_blocked"],
                      f"{lab['blocked_by']} : {plain(step.get('reason'))}.{unblock}")
        body.append(f'<div class="note bad"{attrs}>{esc(lab["blocked_by"])} : '
                    f'{inline(step.get("reason"))}{esc(unblock)}</div>')
    if entry["status"] == "skipped":
        body.append(f'<div class="note">{esc(lab["skipped_why"])} : '
                    f'{inline(step.get("reason"))}</div>')
    gate = step.get("gate")
    if isinstance(gate, dict):
        state = text(gate.get("state"))
        sentence = f"{text(gate.get('who'))} {text(gate.get('what'))}"
        when = f" ({fmt_date(gate.get('date'), lang)})" if gate.get("date") else ""
        attrs, tone_g = "", "ok"
        if state != "passed":
            tone_g = "bad" if state == "refused" else "wip"
            if entry["status"] != "todo":
                attrs = point(f"{index}.V", entry["reached"], name, lab["kind_gate"], sentence)
        body.append(f'<div class="note {tone_g}"{attrs}>{esc(lab["gate"].get(state, state))} : '
                    f'{inline(sentence)}{esc(when)}</div>')
    if question_count:
        body.append(f'<p class="muted"><a href="#questions">'
                    f'{esc(plural(lab, "q_blocking", question_count))}</a></p>')
    if text(step.get("intro")):
        body.append(f'<div class="prose">{md(step.get("intro"))}</div>')
    items = dicts(step.get("items"))
    if items:
        body.append('<div class="items">' + "".join(
            render_item(entry, rank, item, lab, lang, model["today"])
            for rank, item in enumerate(items, 1))
            + "</div>")
    opened = " open" if index == model["current"] else ""
    return (f'<section class="card step" id="step-{index}" data-status="{esc(entry["status"])}" '
            f'data-tone="{tone}" data-pct="{entry["pct"]}"><details{opened}>'
            f'<summary class="step-head"><span class="caret"></span>'
            f'<span class="badge">{index}</span><span class="step-name">{esc(name)}</span>'
            f'<span class="step-tags">{"".join(tags)}</span>'
            f'<span class="pct"><span class="bar"><i style="width:{entry["pct"]}%"></i></span>'
            f'<span class="num">{entry["pct"]} %</span></span></summary>'
            f'<div class="step-body">{"".join(body)}</div></details></section>')


def render_now(model):
    lab, lang, meta = model["lab"], model["lang"], model["meta"]
    lines = []
    if model["state"] in ("done", "paused", "dropped") or not model["current"]:
        head = {"paused": lab["paused"], "dropped": lab["dropped"]}.get(model["state"],
                                                                        lab["finished"])
        lines.append(f'<div class="line"><span class="what">{esc(head)}</span></div>')
        if model["state"] in ("done", "running") and text(meta.get("goal")):
            lines.append(f"<p>{inline(meta.get('goal'))}</p>")
        if model["behind"]:
            lines.append(f"<p>{esc(plural(lab, 'steps_left', model['behind']))}</p>")
        return '<div class="now">' + "".join(lines) + "</div>"
    entry = model["steps"][model["current"] - 1]
    step = entry["step"]
    tags = [tag(entry["shown"], "bad" if entry["status"] == "blocked" else
                "wip" if entry["status"] == "doing" else "")]
    if entry["late"]:
        tags.append(tag(lab["late"], "bad"))
    lines.append(f'<div class="line"><span class="muted">{esc(lab["now"])}</span>'
                 f'<span class="what">{entry["index"]}. {esc(step.get("name"))}</span>'
                 f'{"".join(tags)}</div>')
    facts = [f"<b>{esc(step.get('who'))}</b>"] if text(step.get("who")) else []
    if text(step.get("due")):
        facts.append(f"{esc(lab['due'])} <b>{esc(fmt_date(step.get('due'), lang))}</b>")
    if facts:
        lines.append("<p>" + " ; ".join(facts) + "</p>")
    lines.append(f"<p>{esc(lab['expected'])} : {inline(step.get('output'))}</p>")
    if entry["status"] == "blocked":
        lines.append(f"<p>{esc(lab['blocked_by'])} : {inline(step.get('reason'))}</p>")
    waiting = [i for i in dicts(step.get("items"))
               if text(i.get("state")) in ("todo", "missing", "proposed")]
    if waiting:
        rows = []
        for item in waiting[:4]:
            state = text(item.get("state"))
            detail = item.get("fills") if state == "todo" else item.get("missing") \
                if state == "missing" else lab["item"]["proposed"]
            rows.append(f"<li>{esc(item.get('name'))} : {inline(detail)}</li>")
        if len(waiting) > 4:
            rows.append(f"<li>{esc(lab['and_more'].format(n=len(waiting) - 4))}</li>")
        lines.append("<ul>" + "".join(rows) + "</ul>")
    others = [e for e in model["steps"] if e["index"] != entry["index"]
              and e["status"] in ("doing", "blocked")]
    if others:
        lines.append(f"<p>{esc(lab['also'])} : " + ", ".join(
            f'<a href="#step-{e["index"]}">{e["index"]}. {esc(e["step"].get("name"))}</a>'
            for e in others) + "</p>")
    if model["behind"]:
        lines.append(f'<p class="muted">{esc(plural(lab, "steps_left", model["behind"]))}</p>')
    lines.append(f'<p><a href="#step-{entry["index"]}">{esc(lab["open_step"])}</a></p>')
    return '<div class="now">' + "".join(lines) + "</div>"


def render_header(model):
    lab, meta = model["lab"], model["meta"]
    strip = []
    for entry in model["steps"]:
        tip = f"{lab['step']} {entry['index']}, {text(entry['step'].get('name'))} : " \
              f"{entry['shown']}, {entry['pct']} %"
        if entry["late"]:
            tip += f", {lab['late']}"
        strip.append(f'<a class="seg" href="#step-{entry["index"]}" data-tone="{entry["tone"]}" '
                     f'title="{esc(tip)}" aria-label="{esc(tip)}">'
                     f'<i style="width:{entry["pct"]}%"></i><span>{entry["index"]}</span></a>')
    out = ['<header class="card head" id="overview">',
           f'<div class="titlerow"><h1>{esc(meta.get("title"))}</h1>'
           f'<div class="global"><b>{model["global"]} %</b>'
           f'<span>{esc(lab["completion"])}</span></div></div>']
    if text(meta.get("pitch")):
        out.append(f'<p class="pitch">{inline(meta.get("pitch"))}</p>')
    out.append(render_now(model))
    out.append(f'<div class="strip" role="navigation" aria-label="{esc(lab["progress"])}">'
               + "".join(strip) + "</div>")
    observations = [o for o in meta.get("observations") or [] if text(o)]
    folded = []
    for key in ("why", "goal"):
        if text(meta.get(key)):
            folded.append(f'<p class="label">{esc(lab[key])}</p>{md(meta.get(key))}')
    if observations:
        folded.append(f'<p class="label">{esc(lab["observations"])}</p><ul>'
                      + "".join(f"<li>{inline(o)}</li>" for o in observations) + "</ul>")
    if folded:
        out.append(f'<details class="fold"><summary><span class="caret"></span>'
                   f'{esc(lab["why_fold"])}</summary><div class="prose">'
                   + "".join(folded) + "</div></details>")
    out.append("</header>")
    return "".join(out)


def render_objects(data, lab):
    objects = dicts(data.get("objects"))
    if not objects:
        return ""
    rows = "".join(f"<tr><td><b>{esc(o.get('name'))}</b></td><td>{inline(o.get('what'))}</td>"
                   f"<td>{inline(o.get('here'))}</td></tr>" for o in objects)
    return (f'<section class="card" id="objects"><details class="fold"><summary>'
            f'<span class="caret"></span>{esc(lab["objects"])} ({len(objects)})</summary>'
            f'<div class="scroll" style="padding-top:12px"><table><thead><tr>'
            f'<th>{esc(lab["object"])}</th><th>{esc(lab["what"])}</th>'
            f'<th>{esc(lab["here"])}</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div></details></section>")


def step_number(model, ident):
    for entry in model["steps"]:
        if text(entry["step"].get("id")) == text(ident):
            return entry["index"]
    return 0


def render_questions(model):
    lab, lang = model["lab"], model["lang"]
    if not model["open"] and not model["closed"]:
        return ""
    count = len(model["open"])
    head = plural(lab, "q_open", count) if count else lab["q_none"]
    out = [f'<section class="card" id="questions" style="display:flex;flex-direction:column;'
           f'gap:14px"><h2>{esc(lab["questions"])}</h2>'
           f'<div class="note {"wip" if count else "ok"}">{esc(head)}</div>']
    if count:
        rows = []
        for question in model["open"]:
            number = step_number(model, question.get("blocks"))
            blocks = f'<a href="#step-{number}">{esc(lab["step"])} {number}</a>' if number else ""
            owner = text(question.get("owner")) or lab["unknown"]
            body = f"{lab['answer_from']} {owner}"
            reached = not number or model["steps"][number - 1]["reached"]
            attrs = point(text(question.get("id")), reached, text(question.get("text")),
                          lab["kind_question"], body)
            rows.append(f'<tr class="q-open"{attrs}><td><b>{esc(question.get("id"))}</b></td>'
                        f'<td>{inline(question.get("text"))}</td>'
                        f'<td>{esc(owner)}</td><td>{blocks}</td></tr>')
        out.append(f'<div class="scroll"><table><thead><tr><th></th>'
                   f'<th>{esc(lab["question"])}</th><th>{esc(lab["owner"])}</th>'
                   f'<th>{esc(lab["blocks"])}</th></tr></thead><tbody>'
                   + "".join(rows) + "</tbody></table></div>")
    if model["closed"]:
        rows = "".join(
            f'<tr><td><b>{esc(q.get("id"))}</b></td><td>{inline(q.get("text"))}</td>'
            f'<td>{inline(q.get("answer"))}</td>'
            f'<td class="num">{esc(fmt_date(q.get("date"), lang))}</td></tr>'
            for q in model["closed"])
        out.append(f'<details class="fold"><summary><span class="caret"></span>'
                   f'{esc(lab["q_closed"].format(n=len(model["closed"])))}</summary>'
                   f'<div class="scroll" style="padding-top:12px"><table><thead><tr><th></th>'
                   f'<th>{esc(lab["question"])}</th><th>{esc(lab["answer"])}</th>'
                   f'<th>{esc(lab["date"])}</th></tr></thead><tbody>{rows}</tbody></table>'
                   f"</div></details>")
    out.append("</section>")
    return "".join(out)


def render_log(data, model):
    lab, lang = model["lab"], model["lang"]
    entries = sorted(dicts(data.get("log")), key=lambda e: text(e.get("date")), reverse=True)
    if not entries:
        return ""
    rows = "".join(
        f'<tr><td class="num" style="white-space:nowrap"><b>{esc(fmt_date(e.get("date"), lang))}'
        f'</b></td><td>{inline(e.get("what"))}</td><td>{esc(e.get("who"))}</td></tr>'
        for e in entries)
    return (f'<section class="card" id="log" style="display:flex;flex-direction:column;gap:14px">'
            f'<h2>{esc(lab["log"])}</h2><div class="scroll"><table><tbody>{rows}</tbody></table>'
            f"</div></section>")


def render_rail(data, model):
    lab, lang, meta = model["lab"], model["lang"], model["meta"]
    out = ['<aside class="rail">', '<button class="btn pm-open" type="button" id="pm-rail">'
           '</button>', "<nav>", f'<a href="#overview">{esc(lab["overview"])}</a>']
    if dicts(data.get("objects")):
        out.append(f'<a href="#objects">{esc(lab["objects"])}</a>')
    for entry in model["steps"]:
        classes = " ".join(c for c in ("full" if entry["pct"] == 100 else "",
                                       "current" if entry["index"] == model["current"] else "")
                           if c)
        out.append(f'<a href="#step-{entry["index"]}"'
                   + (f' class="{classes}"' if classes else "")
                   + f'><span class="n">{entry["index"]}</span>'
                   f'{esc(entry["step"].get("name"))}</a>')
    if model["open"] or model["closed"]:
        count = len(model["open"])
        label = plural(lab, "q_open", count) if count else lab["q_none"]
        out.append(f'<a href="#questions"><span class="q-open-count'
                   f'{"" if count else " none"}">{esc(label)}</span></a>')
    if dicts(data.get("log")):
        out.append(f'<a href="#log">{esc(lab["log"])}</a>')
    out.append("</nav>")
    out.append(f'<button class="btn quiet all" type="button" id="all">'
               f'{esc(lab["js"]["unfoldAll"])}</button>')
    facts = [(lab["process"], meta.get("process")), (lab["organization"], meta.get("organization")),
             (lab["state_l"], lab["state"].get(model["state"], model["state"])),
             (lab["run_owner"], meta.get("owner")), (lab["sponsor"], meta.get("sponsor"))]
    facts += [(p.get("role") or "", p.get("name")) for p in dicts(meta.get("people"))]
    facts += [(lab["started"], fmt_date(meta.get("started"), lang) if meta.get("started") else ""),
              (lab["due_l"], fmt_date(meta.get("due"), lang) if meta.get("due") else ""),
              (lab["updated"], fmt_date(meta.get("updated"), lang))]
    out.append(f'<div class="group"><h2>{esc(lab["about"])}</h2>' + "".join(
        f"<p>{esc(label)} <b>{esc(value)}</b></p>" for label, value in facts if text(value))
        + "</div>")
    links = dicts(meta.get("links"))
    if links:
        out.append(f'<div class="group"><h2>{esc(lab["resources"])}</h2>' + "".join(
            f"<p>{link(text(entry.get('url')), text(entry.get('label')))}</p>" for entry in links)
            + "</div>")
    out.append("</aside>")
    return "".join(out)


def theme_css(data):
    theme = data.get("theme") if isinstance(data.get("theme"), dict) else {}
    names = {"accent": "--accent", "on_accent": "--on-accent"}
    light = [f"{var}: {text(theme[key])}" for key, var in names.items() if text(theme.get(key))]
    if text(theme.get("font")):
        light.append(f"--font: {text(theme['font'])}, system-ui, sans-serif")
    dark = [f"{var}: {text(theme[key + '_dark'])}" for key, var in names.items()
            if text(theme.get(key + "_dark"))]
    out = []
    if light:
        out.append(":root { " + "; ".join(light) + " }")
    if dark:
        rule = "{ " + "; ".join(dark) + " }"
        out.append('@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) '
                   + rule + " }")
        out.append(':root[data-theme="dark"] ' + rule)
    return "\n".join(out)


def punctuate(markup, lang):
    """The separators the script writes between a label and its value: French puts a no-break
    space before « : » and « ; », English no space."""
    if lang == "fr":
        return markup.replace(" : ", "\u00a0: ").replace(" ; ", "\u00a0; ")
    return markup.replace(" : ", ": ").replace(" ; ", "; ")


def embed(value):
    """JSON for a <script> element: no « < », so that no text of the run file can close the
    element or open another one."""
    return json.dumps(value, ensure_ascii=False, default=str).replace("<", "\\u003c")


def render_html(data, today=None, standalone=False, template=TEMPLATE):
    model = model_of(data, today)
    lab, lang, meta = model["lab"], model["lang"], model["meta"]
    blocking = {}
    for question in model["open"]:
        number = step_number(model, question.get("blocks"))
        blocking[number] = blocking.get(number, 0) + 1
    main = [render_header(model), render_objects(data, lab)]
    main += [render_step(entry, model, blocking.get(entry["index"], 0))
             for entry in model["steps"]]
    main += [render_questions(model), render_log(data, model)]
    sources = [s for s in meta.get("sources") or [] if text(s)]
    footer = ["<footer>"]
    if sources:
        footer.append(f"<p>{esc(lab['sources'])} : " + " ; ".join(inline(s) for s in sources)
                      + "</p>")
    footer.append(f"<p>{esc(lab['generated'].format(date=fmt_date(model['today'], lang)))} "
                  f"(<code>{FORMAT}</code>).</p></footer>")
    main.append("".join(footer))
    js = dict(lab["js"], key=slug(meta.get("title")), title=text(meta.get("title")),
              url=text(meta.get("url")))
    with open(template, encoding="utf-8") as f:
        page = f.read()
    fill = {"TITLE": esc(meta.get("short_title") or meta.get("title")), "LANG": lang,
            "THEME": theme_css(data), "RAIL": punctuate(render_rail(data, model), lang),
            "MAIN": punctuate("\n".join(part for part in main if part), lang),
            "DATA": embed(data), "LABELS": embed(js)}
    for key, value in fill.items():
        page = page.replace("{{" + key + "}}", value)
    if standalone:
        head, body = page.split("</style>", 1)
        page = (f'<!doctype html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1, '
                'viewport-fit=cover">\n' + head + "</style>\n</head>\n<body>" + body
                + "</body>\n</html>\n")
    return page


# --------------------------------------------------------------------------- the document

def render_md(data, today=None):
    """The same projection as a markdown document, for a folder, a wiki or an e-mail."""
    model = model_of(data, today)
    lab, lang, meta = model["lab"], model["lang"], model["meta"]
    out = [f"# {text(meta.get('title'))}", ""]
    if text(meta.get("pitch")):
        out += [text(meta.get("pitch")), ""]
    facts = [(lab["process"], meta.get("process")), (lab["organization"], meta.get("organization")),
             (lab["state_l"], f"{lab['state'].get(model['state'], model['state'])}, "
                              f"{model['global']} % ({lab['completion']})"),
             (lab["run_owner"], meta.get("owner")), (lab["sponsor"], meta.get("sponsor")),
             (lab["started"], fmt_date(meta.get("started"), lang) if meta.get("started") else ""),
             (lab["due_l"], fmt_date(meta.get("due"), lang) if meta.get("due") else ""),
             (lab["updated"], fmt_date(meta.get("updated"), lang)), ("Page", meta.get("url"))]
    facts[5:5] = [(text(p.get("role")) or lab["people"], p.get("name"))
                  for p in dicts(meta.get("people"))]
    out += [f"- {label} : {text(value)}" for label, value in facts if text(value)]
    if model["current"] and model["state"] == "running":
        entry = model["steps"][model["current"] - 1]
        step = entry["step"]
        line = [f"{lab['now']} : {entry['index']}. {text(step.get('name'))} ({entry['shown']}"
                + (f", {lab['late']})" if entry["late"] else ")")]
        if text(step.get("who")):
            line.append(text(step.get("who")))
        if text(step.get("due")):
            line.append(f"{lab['due']} {fmt_date(step.get('due'), lang)}")
        line.append(f"{lab['expected'].lower()} : {text(step.get('output'))}")
        out += ["", " ; ".join(line)]
        others = [e for e in model["steps"] if e["index"] != entry["index"]
                  and e["status"] in ("doing", "blocked")]
        if others:
            out += ["", f"{lab['also']} : " + ", ".join(
                f"{e['index']}. {text(e['step'].get('name'))}" for e in others)]
    for key in ("why", "goal"):
        if text(meta.get(key)):
            out += ["", f"{lab[key]} : {text(meta.get(key))}"]
    observations = [o for o in meta.get("observations") or [] if text(o)]
    if observations:
        out += ["", f"{lab['observations']} :", ""] + [f"- {text(o)}" for o in observations]
    out += ["", f"## {lab['progress']}", "",
            f"| # | {lab['step']} | {lab['status_l']} | {lab['pct']} | {lab['who']} | "
            f"{lab['output'].capitalize()} |", "|---|---|---|---|---|---|"]
    cell = lambda value: text(value).replace("|", "/").replace("\n", " ")  # noqa: E731
    for entry in model["steps"]:
        step = entry["step"]
        shown = entry["shown"] + (f", {lab['late']}" if entry["late"] else "")
        out.append(f"| {entry['index']} | {cell(step.get('name'))} | {shown} | {entry['pct']} | "
                   f"{cell(step.get('who'))} | {cell(step.get('output'))} |")
    for entry in model["steps"]:
        step = entry["step"]
        out += ["", f"## {entry['index']}. {text(step.get('name'))}", ""]
        line = [f"{lab['status_l']} : {entry['shown']}"]
        if text(step.get("date")):
            line.append(f"{lab['done_on']} {fmt_date(step.get('date'), lang)}")
        elif text(step.get("due")):
            line.append(f"{lab['due']} {fmt_date(step.get('due'), lang)}")
        if text(step.get("started")) and not text(step.get("date")):
            line.append(f"{lab['started_on']} {fmt_date(step.get('started'), lang)}")
        if text(step.get("who")):
            line.append(text(step.get("who")))
        if text(step.get("produced_by")):
            line.append(f"{lab['produced_by']} {text(step.get('produced_by'))}")
        line.append(f"{lab['output']} : {text(step.get('output'))}")
        out.append(" ; ".join(line))
        if entry["status"] in ("blocked", "skipped"):
            label = lab["blocked_by"] if entry["status"] == "blocked" else lab["skipped_why"]
            out += ["", f"{label} : {text(step.get('reason'))}"]
        gate = step.get("gate")
        if isinstance(gate, dict):
            out += ["", f"{lab['gate'].get(text(gate.get('state')), '').capitalize()} : "
                        f"{text(gate.get('who'))} {text(gate.get('what'))}"]
        if text(step.get("intro")):
            out += ["", text(step.get("intro"))]
        for item in dicts(step.get("items")):
            state = text(item.get("state"))
            out += ["", f"### {text(item.get('name'))} ({lab['item'].get(state, state)})"]
            facts = [text(item.get("who")),
                     fmt_date(item.get("date"), lang) if item.get("date") else "",
                     f"{lab['deadline']} {fmt_date(item.get('due'), lang)}"
                     if item.get("due") and state in OPEN_ITEMS else "",
                     f"{lab['validator']} {text(item.get('validator'))}"
                     if state == "proposed" and text(item.get("validator")) else ""]
            if any(facts):
                out += ["", " ; ".join(f for f in facts if f)]
            if state == "todo":
                out += ["", f"{lab['fills']} : {text(item.get('fills'))}"]
            if text(item.get("content")):
                out += ["", text(item.get("content"))]
            if text(item.get("link")):
                out += ["", f"{lab['proof']} : {text(item.get('link'))}"]
            if state == "missing":
                out += ["", f"{lab['missing']} : {text(item.get('missing'))}"]
            if text(item.get("source")):
                out += ["", f"{lab['source']} : {text(item.get('source'))}"]
    if model["open"] or model["closed"]:
        out += ["", f"## {lab['questions']}", ""]
        for question in model["open"]:
            number = step_number(model, question.get("blocks"))
            extra = [lab["open"],
                     f"{lab['owner'].lower()} : {text(question.get('owner')) or lab['unknown']}"]
            if number:
                extra.append(f"{lab['blocks'].lower()} : {lab['step'].lower()} {number}")
            out.append(f"- {text(question.get('id'))} : {text(question.get('text'))} "
                       f"({' ; '.join(extra)})")
        for question in model["closed"]:
            out.append(f"- {text(question.get('id'))} : {text(question.get('text'))} "
                       f"({lab['closed']}"
                       + (f" {fmt_date(question.get('date'), lang)}" if question.get("date")
                          else "") + f") : {text(question.get('answer'))}")
    entries = sorted(dicts(data.get("log")), key=lambda e: text(e.get("date")), reverse=True)
    if entries:
        out += ["", f"## {lab['log']}", ""]
        out += [f"- {fmt_date(e.get('date'), lang)} : {text(e.get('what'))}"
                + (f" ({text(e.get('who'))})" if text(e.get("who")) else "") for e in entries]
    sources = [text(s) for s in meta.get("sources") or [] if text(s)]
    if sources:
        out += ["", f"## {lab['sources']}", ""] + [f"- {source}" for source in sources]
    document = "\n".join(out) + "\n"
    return document if lang == "fr" else document.replace(" : ", ": ").replace(" ; ", "; ")


# --------------------------------------------------------- starting from a breakdown, a page

def init_from_breakdown(breakdown, title, process_id=None, today=None):
    """A run file with every step to do, from a process-breakdown/v1 file.

    The phases become the steps and their tasks the items (without phases, each task is a
    step). A wait after a task becomes an item to tick when it has happened; a gate goes to the
    step that holds its task; the variants become observations; the open questions about a task
    of the process become open questions of the run. No start date is written: no fact gives it.
    """
    today = today or datetime.date.today()
    if not isinstance(breakdown, dict) or breakdown.get("format") != BREAKDOWN:
        raise ValueError(f"not a {BREAKDOWN} file")
    processes = dicts(breakdown.get("processes"))
    if process_id:
        processes = [p for p in processes if text(p.get("id")) == process_id]
    if len(processes) != 1:
        raise ValueError("the breakdown holds no process to follow" if not processes else
                         "several processes: name one with --process "
                         f"({', '.join(text(p.get('id')) for p in processes)})")
    process = processes[0]
    tasks = {text(t.get("id")): t for t in dicts(breakdown.get("tasks"))}
    order = [text(s) for s in process.get("steps") or []]
    gates = {text(g.get("after")): g for g in dicts(process.get("gates"))}
    source_meta = breakdown.get("meta") if isinstance(breakdown.get("meta"), dict) else {}
    lab = LABELS[language(breakdown)]

    def named(value):
        """A text of the breakdown, with the name of each task in place of its id."""
        return re.sub(r"\bT\d+\b", lambda m: "« " + text(tasks[m.group(0)].get("name")) + " »"
                      if m.group(0) in tasks else m.group(0), text(value))

    def gate_of(ids):
        for ident in ids:
            if ident in gates:
                return {"who": text(gates[ident].get("who")), "what": text(gates[ident].get("what")),
                        "state": "pending"}
        return None

    def fills(task):
        line = " : ".join(p for p in (names(task.get("by")), text(task.get("output"))) if p)
        if text(task.get("input")):
            line += f" ({lab['from']} : {text(task.get('input'))})"
        if text(task.get("deadline")):
            line += f" ; {lab['deadline']} : {text(task.get('deadline'))}"
        return line or lab["tbd"]

    def wait_item(task):
        return {"name": f"{lab['wait']} : {text(task.get('wait_after'))}", "state": "todo",
                "fills": lab["wait_fills"]}

    def items_of(ids):
        out = []
        for ident in ids:
            task = tasks.get(ident)
            if not task:
                continue
            out.append({"name": text(task.get("name")), "state": "todo", "fills": fills(task)})
            if text(task.get("wait_after")):
                out.append(wait_item(task))
        return out

    steps, step_of = [], {}
    phases = dicts(process.get("phases"))
    if phases:
        for number, phase in enumerate(phases, 1):
            ids = [text(s) for s in phase.get("steps") or []]
            doers = []
            for ident in ids:
                step_of[ident] = number
                for doer in [d.strip() for d in names(tasks.get(ident, {}).get("by")).split(",")]:
                    if doer and doer not in doers:
                        doers.append(doer)
            step = {"id": number, "name": text(phase.get("name")), "status": "todo",
                    "who": ", ".join(doers),
                    "produced_by": ", ".join(text(tasks[i].get("name")) for i in ids if i in tasks),
                    "output": text(phase.get("result")) or lab["tbd"], "items": items_of(ids)}
            gate = gate_of(ids)
            if gate:
                step["gate"] = gate
            steps.append(step)
    else:
        for number, ident in enumerate(order, 1):
            task = tasks.get(ident, {})
            step_of[ident] = number
            step = {"id": number, "name": text(task.get("name")) or ident, "status": "todo",
                    "who": names(task.get("by")),
                    "output": text(task.get("output")) or lab["tbd"]}
            if text(task.get("status")) in MODES:
                step["mode"] = text(task.get("status"))
            if text(task.get("input")) or text(task.get("deadline")):
                step["intro"] = " ; ".join(p for p in (
                    f"{lab['from'].capitalize()} : {text(task.get('input'))}"
                    if text(task.get("input")) else "",
                    f"{lab['deadline'].capitalize()} : {text(task.get('deadline'))}"
                    if text(task.get("deadline")) else "") if p)
            if text(task.get("wait_after")):
                step["items"] = [{"name": text(task.get("name")), "state": "todo",
                                  "fills": fills(task)}, wait_item(task)]
            gate = gate_of([ident])
            if gate:
                step["gate"] = gate
            steps.append(step)
    questions = []
    for question in dicts(breakdown.get("open_questions")):
        about = text(question.get("about"))
        if about not in step_of and about != text(process.get("id")):
            continue
        entry = {"id": f"Q{len(questions) + 1}", "text": named(question.get("question")),
                 "state": "open"}
        if text(question.get("assumption")):
            entry["text"] += f" ({lab['assumption']} : {named(question.get('assumption'))})"
        if about in step_of:
            entry["blocks"] = step_of[about]
        questions.append(entry)
    meta = {"title": title, "process": text(process.get("name")),
            "organization": text(source_meta.get("organization")),
            "goal": text(process.get("exit")), "state": "running", "updated": today.isoformat(),
            "language": text(source_meta.get("language")) or "fr",
            "observations": [f"{lab['variant']} : {named(v.get('case'))}, "
                             f"{named(v.get('change'))}" for v in dicts(process.get("variants"))],
            "sources": [lab["from_breakdown"].format(
                date=text(source_meta.get("date")), title=text(source_meta.get("title")),
                process=text(process.get("id")))]}
    run = {"format": FORMAT, "meta": {k: v for k, v in meta.items() if v}, "steps": steps}
    if questions:
        run["questions"] = questions
    return run


EMBEDDED = re.compile(r'<script type="application/(json|yaml)" id="process-run">(.*?)</script>',
                      re.S)


def extract(page):
    """The run file embedded in a page: as JSON by this script, as YAML in a page written by
    hand from PROMPT.md."""
    match = EMBEDDED.search(page)
    if not match:
        raise ValueError("no run file is embedded in this page")
    kind, body = match.groups()
    data = json.loads(body) if kind == "json" else yaml.safe_load(body)
    if not isinstance(data, dict):
        raise ValueError("the run file embedded in this page cannot be read")
    return data


def dump(data):
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100)


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"written: {path}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file", nargs="?", help="a process-run/v1 file")
    parser.add_argument("--html", metavar="PAGE", help="write the page")
    parser.add_argument("--standalone", action="store_true",
                        help="with --html: a complete HTML document")
    parser.add_argument("--md", metavar="DOC", help="write the markdown document")
    parser.add_argument("--today", help="the date a due date is compared with (YYYY-MM-DD)")
    parser.add_argument("--init", metavar="BREAKDOWN",
                        help="start a run file from a process-breakdown/v1 file")
    parser.add_argument("--title", help="with --init: the title of the run")
    parser.add_argument("--process", help="with --init: the id of the process to follow")
    parser.add_argument("--extract", metavar="PAGE", help="give back the run file of a page")
    parser.add_argument("--out", metavar="RUN", help="with --init or --extract: the file written")
    args = parser.parse_args(argv)
    today = parse_date(args.today) if args.today else datetime.date.today()
    if args.today and not today:
        parser.error("--today must be YYYY-MM-DD")
    try:
        if args.init:
            if not args.title or not args.out:
                parser.error("--init needs --title and --out")
            data = init_from_breakdown(load(args.init), args.title, args.process, today)
            write(args.out, dump(data))
        elif args.extract:
            if not args.out:
                parser.error("--extract needs --out")
            with open(args.extract, encoding="utf-8") as f:
                data = extract(f.read())
            write(args.out, dump(data))
        elif args.file:
            data = load(args.file)
        else:
            parser.error("give a run file, --init or --extract")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR  {exc}")
        print("       In a value written on one line, a colon followed by a space, or a text "
              "between [ ] or { } that holds a comma, needs quotes.")
        return 2
    errors, warnings = check(data, today)
    for message in errors:
        print(f"ERROR  {message}")
    for message in warnings:
        print(f"WARN   {message}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    if errors:
        return 1
    if args.html:
        write(args.html, render_html(data, today, args.standalone))
    if args.md:
        write(args.md, render_md(data, today))
    return 0


if __name__ == "__main__":
    sys.exit(main())
