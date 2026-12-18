---
name: ts-general-evaluer-asset
description: "Evaluate a skill of the organization's Cartography in Teamstarter against the good practices that apply to it: read them with their answers and what is to review through the Teamstarter connector (list-good-practices), answer the checks the skill's files prove with their evidence, show the answers, and deposit them in the Cartography after the person's approval. Use when someone asks to evaluate a skill, to do the next step of its evaluation, or pastes the prompt of « Évaluer avec mon assistant »."
metadata:
  version: "0.1 (2026-12-18)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-evaluer-asset; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Evaluate a skill of the Cartography

Speak and write to the person in their language; this file is in English.

A skill of the Cartography is evaluated against good practices, on six axes (utility,
reliability, security, clarity, maintenance, cost) and three levels. Some practices are measures
the platform computes each day; the others are checks a person or an assistant answers, with the
evidence. A practice applies to every skill, to a skill that reads data of a given sensitivity,
or to a skill that produces a given format. An answer goes back « À revoir » when the skill
changes version, when the practice is reworded, or six months after it was given.

This skill answers the checks of one skill that its files can prove, and nothing else. It never
writes a review file: the answers go to the Cartography, where the sheet of the skill shows them.

## Rules

1. **Only the practices the platform lists.** The practices, their questions and what they ask
   come from the platform, never from memory or from another set of rules.
2. **An answer has its evidence.** `yes`, `no` or `not_applicable`, with the file and the section
   that show it, or why the check does not apply. A check the files cannot prove stays out: the
   owner declares it on the sheet of the skill, with their own evidence.
3. **Never a measure.** The platform computes the measures and refuses an answer to one.
4. **Nothing leaves without approval.** Show the person the table of the answers before the
   deposit.
5. **Nothing confidential in an evidence**: no identifier, no data of a client; the file and the
   section are enough.

## Step 1: Name the skill

Take the key of the skill from the prompt the person pasted (the sheet of the skill copies it
with the key), or ask for it: `relance-devis` or `skill:relance-devis`. Find the files of the
skill: its SKILL.md and the files it ships (the person's skills folder, the plugin, the
repository). Without its files, say so and stop: nothing can be checked.

## Step 2: Read the practices

Call `list-good-practices` of the Teamstarter connector with the key. The answer is the
evaluation of the skill and its instructions, as markdown: where each axis stands, the next step,
the checks to answer (no answer, « À revoir », expired or answered no) with their question and
what they ask, the checks already held, the measures, and how to deposit. Follow it: it is the
same text a client's assistant reads, and it wins over this file if they differ.

A skill the organization does not have, or a Cartography that is not open: say the answer of the
tool as it is, and stop.

## Step 3: Answer what the files prove

Read the SKILL.md and the files of the skill, then go through the checks to answer, next step
first. For each one the files prove, write the answer and the evidence. Leave out the others, and
list them for the person: the owner declares them on the sheet of the skill.

## Step 4: Show, then deposit

Show the table: key, axis, answer, evidence; then the checks left out. After the person's
approval, deposit the card the tool's answer gives (`asset_evaluations`, the version of the skill
the answers are for) with `run-mutation`, as the answer says. An access that cannot write: give
the file to the person, who deposits it on « Ma carte ».

## Step 5: Say what happened

`RECEIVED`: the answers reach the sheet of the skill once the deposit is integrated; the person
reloads the sheet to see the new levels. `REFUSED`: show each error, fix the card, show it again
and deposit after approval. An answer refused alone (a measure, a practice that does not apply,
an unknown key) is listed with its reason on the page of the deposit.

## Related skills

- `ts-general-avis-resilience` and `ts-general-avis-usabilite` give a review of an automation
  against their own rules (RES-n, USA-n). For a skill of the Cartography, this skill replaces them:
  its practices are the ones the platform counts for the levels.
