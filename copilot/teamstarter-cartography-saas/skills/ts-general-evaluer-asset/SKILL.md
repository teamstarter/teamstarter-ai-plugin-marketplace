---
name: ts-general-evaluer-asset
description: "Evaluate a skill or an artifact of the organization's Cartography in Teamstarter against the good practices that apply to it: read them with their answers and what is to review through the Teamstarter connector (list-good-practices), answer the checks the skill's files or the published artifact prove with their evidence, show the answers, and deposit them in the Cartography after the person's approval. Use when someone asks to evaluate a skill or an artifact, to do the next step of its evaluation, or pastes the prompt of « Évaluer avec mon assistant »."
metadata:
  version: "0.2 (2026-12-20)"
  owner: "Teamstarter product team"
  source: "teamstarter repository, teamstarter-os/skills/ts-general-evaluer-asset; packaged by teamstarter-os/tools/package_rpt_skill.py"
---

# Evaluate a skill or an artifact of the Cartography

Speak and write to the person in their language; this file is in English.

A skill or an artifact (a page, a deck, a sheet the organization publishes) of the Cartography
is evaluated against good practices, on six axes (utility, reliability, security, clarity,
maintenance, cost) and three levels. Some practices are measures
the platform computes each day; the others are checks a person or an assistant answers, with the
evidence. A practice applies to every asset of its sort, to an asset that reads (or shows) data
of a given sensitivity, or to an asset that produces (or is) a given format. An artifact also has
a lifetime, read in its refresh cycle: ephemeral (made once) or living (made again on a cycle);
a practice can be for one lifetime only. An answer goes back « À revoir » when the asset changes
version (for an artifact, a new publication), when the practice is reworded, or six months after
it was given.

This skill answers the checks of one skill that its files can prove, or of one artifact that its
published version can prove, and nothing else. It never writes a review file: the answers go to
the Cartography, where the sheet of the skill or of the artifact shows them.

## Rules

1. **Only the practices the platform lists.** The practices, their questions and what they ask
   come from the platform, never from memory or from another set of rules.
2. **An answer has its evidence.** `yes`, `no` or `not_applicable`, with the file and the section
   (or the part of the artifact) that show it, or why the check does not apply. A check that
   cannot be proved this way stays out: the owner declares it on the sheet, with their own
   evidence.
3. **Never a measure, never a practice of another lifetime.** The platform computes the
   measures, and refuses an answer to one, or to a practice that is not for the lifetime of the
   artifact.
4. **Nothing leaves without approval.** Show the person the table of the answers before the
   deposit.
5. **Nothing confidential in an evidence**: no identifier, no data of a client; the file and the
   section are enough.

## Step 1: Name the asset

Take the key from the prompt the person pasted (the sheet copies it with the key), or ask for
it: a skill, `relance-devis` or `skill:relance-devis`; an artifact, `suivi-ventes-hebdo` or
`art:suivi-ventes-hebdo`.

- **A skill**: find its files, its SKILL.md and the files it ships (the person's skills folder,
  the plugin, the repository). Without its files, say so and stop: nothing can be checked.
- **An artifact**: it is read at its address, which the answer of Step 2 gives (the `url` of the
  artifact in the Cartography). Open the published version there, as a reader sees it (a
  claude.ai artifact, a page, a shared file). Without an address, or when the artifact cannot be
  opened, ask the person for it; without it, stop: nothing can be checked.

## Step 2: Read the practices

Call `list-good-practices` of the Teamstarter connector with the key: `skill` for a skill,
`artifact` for an artifact. The answer is the evaluation of the asset and its instructions, as
markdown: for an artifact, its lifetime first; where each axis stands, the next step,
the checks to answer (no answer, « À revoir », expired or answered no) with their question and
what they ask, the checks already held, the measures, and how to deposit. Follow it: it is the
same text a client's assistant reads, and it wins over this file if they differ.

An asset the organization does not have, or a Cartography that is not open: say the answer of
the tool as it is, and stop. An artifact whose next step is RETIRE (made once, still in use 30
days after its last publication): say so to the person first; the owner retires it in the map,
and answering more checks does not change its level.

## Step 3: Answer what the asset proves

Read the SKILL.md and the files of the skill, or the published artifact, then go through the
checks to answer, next step first. For each one the asset proves, write the answer and the
evidence. Leave out the others, and list them for the person: the owner declares them on the
sheet. For an artifact whose formats are not said yet, propose them (`output_formats`: webpage,
presentation, spreadsheet, text, image, data), as the answer of the tool says.

## Step 4: Show, then deposit

Show the table: key, axis, answer, evidence; then the checks left out. After the person's
approval, deposit the card the tool's answer gives (`asset_evaluations`: `asset: skill:…` for a
skill, `artifact: art:…` for an artifact, and the version the answers are for) with
`run-mutation`, as the answer says. An access that cannot write: give
the file to the person, who deposits it on « Ma carte ».

## Step 5: Say what happened

`RECEIVED`: the answers reach the sheet of the skill or of the artifact once the deposit is
integrated; the person reloads the sheet to see the new levels. `REFUSED`: show each error, fix
the card, show it again and deposit after approval. An answer refused alone (a measure, a
practice that does not apply, a practice of the other lifetime, an unknown key) is listed with
its reason on the page of the deposit.

## Related skills

- `ts-general-avis-resilience` and `ts-general-avis-usabilite` give a review of an automation
  against their own rules (RES-n, USA-n). For a skill or an artifact of the Cartography, this skill replaces them:
  its practices are the ones the platform counts for the levels.
