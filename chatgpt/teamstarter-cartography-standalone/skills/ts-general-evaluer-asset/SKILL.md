---
name: ts-general-evaluer-asset
description: "Say that the evaluation of a skill or an artifact against the good practices of the Cartography needs the Cartography in the Teamstarter platform, where the practices, their answers and the levels of each skill and artifact live; a referential held in files has none. Use when someone asks to evaluate a skill or an artifact of the Cartography or pastes the prompt of « Évaluer avec mon assistant »."
metadata:
  version: "0.3 (2026-12-25)"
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
5. **The version you read is the version you write.** The deposit of the owner of the skill, or
   of an admin of the Cartography, for a newer version gives the skill that version: never copy
   the version of the Cartography without reading the one of the skill.
6. **Nothing confidential in an evidence**: no identifier, no data of a client; the file and the
   section are enough.

## In a referential held in files

The good practices, their answers and the levels of each skill and artifact live in the Cartography of the
Teamstarter platform. A referential held in files has none of them: say so to the person, and
evaluate nothing. A review of a skill against written rules is the job of the review skills of
the organization, when it has some.

## Related skills

- `ts-general-avis-resilience` and `ts-general-avis-usabilite` give a review of an automation
  against their own rules (RES-n, USA-n). For a skill or an artifact of the Cartography, this skill replaces them:
  its practices are the ones the platform counts for the levels.
